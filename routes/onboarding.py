"""Routes for the first-time onboarding (cinematic intro, Mike the Great tutorial,
profile + welcome screens). Every route needs a logged-in student and only ever
reads/writes the CURRENT user's own profile: there is no user id in any URL or
payload, so one student can't touch another student's onboarding."""
import os
from functools import wraps

from flask import Blueprint, render_template, redirect, url_for, request, jsonify, abort, current_app
from flask_login import login_required, current_user

from models import db
from services import onboarding_service as ob
from services.character_service import active_tier
from services.level_service import xp_progress

bp = Blueprint("onboarding", __name__, url_prefix="/app")


def _student_only(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if current_user.is_admin or current_user.profile is None:
            abort(403)
        return fn(*args, **kwargs)
    return wrapper


def _save():
    try:
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Could not save onboarding progress")
        return False


def _fail(message, code=400):
    return jsonify({"ok": False, "error": message}), code


@bp.route("/welcome")
@login_required
@_student_only
def welcome():
    """Single entry point. Always resumes at the stage saved on the server, so a
    refresh, a logout/login or a closed browser never restarts or skips anything."""
    profile = current_user.profile
    if not ob.needs_onboarding(profile):
        return redirect(url_for("student.dashboard"))
    if profile.onboarding_stage == "tour":
        return redirect(url_for("student.dashboard"))  # the tour runs over the real UI

    xp_into, xp_needed = xp_progress(profile)
    tier = active_tier(profile)
    # Custom intro video: drop a file at static/video/intro.mp4 (or intro.webm). If none
    # exists, the built-in animated 14-second intro is used instead.
    intro_video = None
    for fname in ("intro.mp4", "intro.webm"):
        if os.path.isfile(os.path.join(current_app.static_folder, "video", fname)):
            intro_video = url_for("static", filename="video/" + fname)
            break
    state = {
        "introVideo": intro_video,
        "story": ob.story_slides(),
        "stage": profile.onboarding_stage,
        "step": profile.onboarding_step or 0,
        "nickname": ob.default_nickname(current_user),
        "hasNickname": bool(profile.display_nickname),
        "level": profile.level,
        "xp": profile.xp,
        "xpNeeded": xp_needed,
        "rank": profile.title,
        "min": ob.NICK_MIN, "max": ob.NICK_MAX,
        "urls": {
            "advance": url_for("onboarding.advance_stage"),
            "step": url_for("onboarding.save_step"),
            "nickname": url_for("onboarding.save_nickname"),
            "finish": url_for("onboarding.finish_onboarding"),
            "dashboard": url_for("student.dashboard"),
            "welcome": url_for("onboarding.welcome"),
        },
        "img": {
            "mike": url_for("static", filename="images/characters/mike_the_great.png"),
            "hero": url_for("static", filename="images/characters/" + tier["portrait"]),
            "logo": url_for("static", filename="images/logo.png"),
        },
    }
    return render_template("student/onboarding.html", state=state)


@bp.route("/onboarding/stage", methods=["POST"])
@login_required
@_student_only
def advance_stage():
    """Moves forward to a later stage (also used by the Skip buttons). Never backwards."""
    profile = current_user.profile
    if not ob.needs_onboarding(profile):
        return jsonify({"ok": True, "stage": "done", "next": url_for("student.dashboard")})
    data = request.get_json(silent=True) or {}
    target = data.get("to")
    if target not in ob.STAGES or target == "done":
        return _fail("Unknown stage.")
    stage = ob.advance(profile, target, skipped=bool(data.get("skipped")))
    if not _save():
        return _fail("Could not save your progress. Please try again.", 500)
    # "tour" is shown on the dashboard (real navigation); everything else on /welcome
    nxt = url_for("student.dashboard") if stage == "tour" else url_for("onboarding.welcome")
    return jsonify({"ok": True, "stage": stage, "next": nxt})


@bp.route("/onboarding/step", methods=["POST"])
@login_required
@_student_only
def save_step():
    """Remembers which tutorial/tour step the student is on (resume after refresh)."""
    profile = current_user.profile
    if not ob.needs_onboarding(profile):
        return jsonify({"ok": True})
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return _fail("Bad step.")
    profile.onboarding_step = max(0, min(step, 50))
    if not _save():
        return _fail("Could not save your progress.", 500)
    return jsonify({"ok": True})


@bp.route("/onboarding/nickname", methods=["POST"])
@login_required
@_student_only
def save_nickname():
    """Saves the display nickname ONLY. Username, email and full name are never touched."""
    profile = current_user.profile
    data = request.get_json(silent=True) or {}
    nick, error = ob.validate_nickname(data.get("nickname"))
    if error:
        return _fail(error)
    profile.display_nickname = nick
    if not _save():
        return _fail("Could not save your nickname. Please try again.", 500)
    return jsonify({"ok": True, "nickname": nick})


@bp.route("/onboarding/finish", methods=["POST"])
@login_required
@_student_only
def finish_onboarding():
    """'Start My Adventure': marks onboarding complete (idempotent)."""
    profile = current_user.profile
    ob.finish(profile)
    if not _save():
        return _fail("Could not save your progress. Please try again.", 500)
    return jsonify({"ok": True, "next": url_for("student.dashboard")})
