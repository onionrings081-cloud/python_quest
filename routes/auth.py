import smtplib
from datetime import datetime, timedelta

from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, login_required, current_user

from models import db
from models.user import User, StudentProfile, PendingSignup, Village
from services import onboarding_service
from services.email_service import (
    generate_code, hash_code, code_matches, send_verification_email, EmailNotConfigured,
)

bp = Blueprint("auth", __name__, url_prefix="/auth")


def _is_gmail(email):
    return email.endswith("@gmail.com") or email.endswith("@googlemail.com")


def _active_villages():
    return Village.query.filter_by(is_active=True).order_by(Village.name).all()


def _mask_email(email):
    """juan.delacruz@gmail.com -> ju********@gmail.com"""
    name, _, domain = email.partition("@")
    return f"{name[:2]}{'*' * max(len(name) - 2, 1)}@{domain}"


def _send_code(pending, full_name):
    """Make a fresh code for `pending`, save its hash, and email it.
    Returns True if the email was sent, False (with a flash message) if not."""
    cfg = current_app.config
    code = generate_code()
    pending.code_hash = hash_code(pending.email, code)
    pending.expires_at = datetime.utcnow() + timedelta(minutes=cfg["VERIFICATION_CODE_EXPIRY_MINUTES"])
    pending.attempts = 0
    pending.last_sent_at = datetime.utcnow()
    db.session.commit()

    try:
        send_verification_email(pending.email, full_name, code)
        return True
    except EmailNotConfigured:
        current_app.logger.error("Gmail is not configured: set MAIL_USERNAME and MAIL_APP_PASSWORD in .env")
        flash("Email sending is not set up yet. Please contact the administrator.", "error")
    except smtplib.SMTPAuthenticationError:
        current_app.logger.exception("Gmail rejected the login - check MAIL_USERNAME / MAIL_APP_PASSWORD")
        flash("Could not send the verification email (mail login failed). Please contact the administrator.", "error")
    except Exception:
        current_app.logger.exception("Could not send verification email")
        flash("Could not send the verification email. Please check your email address and try again.", "error")
    return False


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("student.dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip().lower()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        villages = _active_villages()
        village_id = request.form.get("village_id", type=int)

        errors = []
        if not full_name or not username or not email or not password:
            errors.append("All fields are required.")
        # A village is required whenever the admin has set up at least one.
        if villages:
            if not village_id or not any(v.id == village_id for v in villages):
                errors.append("Please select your village.")
        else:
            village_id = None
        if current_app.config["REQUIRE_GMAIL_ONLY"] and email and not _is_gmail(email):
            errors.append("Please use a Gmail address (example: yourname@gmail.com).")
        if password != confirm:
            errors.append("Passwords do not match.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if User.query.filter_by(username=username).first():
            errors.append("That username is already taken.")
        if User.query.filter_by(email=email).first():
            errors.append("That email is already registered.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("auth/register.html", form=request.form, villages=villages)

        # Step 1 of 2: don't create the account yet. Save the details as a
        # "pending signup" and email a 6-digit code to the Gmail address.
        # (If they signed up before but never verified, that old attempt is replaced.)
        PendingSignup.query.filter_by(email=email).delete()
        pending = PendingSignup(
            email=email,
            full_name=full_name,
            username=username,
            password_hash="",
            village_id=village_id,
            code_hash="",
            expires_at=datetime.utcnow(),
        )
        temp_user = User()
        temp_user.set_password(password)
        pending.password_hash = temp_user.password_hash  # already hashed, never plain text
        db.session.add(pending)
        db.session.commit()

        if not _send_code(pending, full_name):
            db.session.delete(pending)
            db.session.commit()
            return render_template("auth/register.html", form=request.form, villages=villages)

        session["pending_signup_email"] = email
        flash(f"We sent a 6-digit OTP code to {_mask_email(email)}.", "info")
        return redirect(url_for("auth.verify"))

    return render_template("auth/register.html", form={}, villages=_active_villages())


@bp.route("/verify", methods=["GET", "POST"])
def verify():
    """Step 2 of 2: user types the code from their Gmail; only then is the account created."""
    if current_user.is_authenticated:
        return redirect(url_for("student.dashboard"))

    email = session.get("pending_signup_email")
    pending = PendingSignup.query.filter_by(email=email).first() if email else None
    if not pending:
        flash("Please sign up first.", "info")
        return redirect(url_for("auth.register"))

    cfg = current_app.config

    if request.method == "POST":
        code = request.form.get("code", "").strip().replace(" ", "")

        if datetime.utcnow() > pending.expires_at:
            flash("That OTP has expired. Click 'Resend OTP' to get a new one.", "error")
            return render_template("auth/verify.html", masked_email=_mask_email(email))

        if pending.attempts >= cfg["VERIFICATION_MAX_ATTEMPTS"]:
            flash("Too many wrong attempts. Click 'Resend OTP' to get a new one.", "error")
            return render_template("auth/verify.html", masked_email=_mask_email(email))

        if not code_matches(email, code, pending.code_hash):
            pending.attempts += 1
            db.session.commit()
            left = cfg["VERIFICATION_MAX_ATTEMPTS"] - pending.attempts
            if left > 0:
                flash(f"Wrong OTP. {left} attempt(s) left.", "error")
            else:
                flash("Too many wrong attempts. Click 'Resend OTP' to get a new one.", "error")
            return render_template("auth/verify.html", masked_email=_mask_email(email))

        # Correct code. Someone could have taken the username/email while we
        # were waiting, so check once more before creating the account.
        if User.query.filter_by(username=pending.username).first() or User.query.filter_by(email=email).first():
            db.session.delete(pending)
            db.session.commit()
            session.pop("pending_signup_email", None)
            flash("That username or email was just taken. Please sign up again.", "error")
            return redirect(url_for("auth.register"))

        # Keep the picked village only if it still exists (admin may have removed it meanwhile).
        village = Village.query.get(pending.village_id) if pending.village_id else None
        user = User(
            full_name=pending.full_name, username=pending.username, email=email, role="student",
            village_id=village.id if village else None,
        )
        user.password_hash = pending.password_hash
        db.session.add(user)
        db.session.flush()  # get user.id

        profile = StudentProfile(user_id=user.id)
        onboarding_service.start_for_new_account(profile)  # brand-new account -> first-time onboarding
        db.session.add(profile)
        db.session.delete(pending)
        db.session.commit()
        session.pop("pending_signup_email", None)

        login_user(user)
        # Cinematic intro + Mike the Great tutorial (replaces the plain welcome toast)
        return redirect(url_for("onboarding.welcome"))

    return render_template("auth/verify.html", masked_email=_mask_email(email))


@bp.route("/verify/resend", methods=["POST"])
def resend_code():
    email = session.get("pending_signup_email")
    pending = PendingSignup.query.filter_by(email=email).first() if email else None
    if not pending:
        return redirect(url_for("auth.register"))

    wait = current_app.config["VERIFICATION_RESEND_SECONDS"]
    elapsed = (datetime.utcnow() - pending.last_sent_at).total_seconds()
    if elapsed < wait:
        flash(f"Please wait {int(wait - elapsed) + 1} seconds before asking for a new code.", "error")
        return redirect(url_for("auth.verify"))

    if _send_code(pending, pending.full_name):
        flash(f"A new OTP was sent to {_mask_email(email)}.", "info")
    return redirect(url_for("auth.verify"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard") if current_user.is_admin else url_for("student.dashboard"))

    if request.method == "POST":
        identifier = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter(
            (User.username == identifier) | (User.email == identifier)
        ).first()

        if not user or not user.check_password(password):
            flash("Invalid username/email or password.", "error")
            return render_template("auth/login.html")

        if not user.is_active_account:
            flash("This account has been deactivated. Contact your administrator.", "error")
            return render_template("auth/login.html")

        login_user(user)
        if not user.is_admin and onboarding_service.needs_onboarding(user.profile):
            # Unfinished onboarding (closed the browser, logged out mid-way): resume where they stopped.
            return redirect(url_for("onboarding.welcome"))
        flash(f"Welcome back, {user.full_name}!", "success")
        return redirect(url_for("admin.dashboard") if user.is_admin else url_for("student.dashboard"))

    return render_template("auth/login.html")


@bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        flash("If that email exists in our system, a reset link has been sent.", "info")
        return redirect(url_for("auth.login"))
    return render_template("auth/forgot_password.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out. See you next quest!", "info")
    return redirect(url_for("main.landing"))