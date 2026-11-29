import json
from functools import wraps
from sqlalchemy import func
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from models import db
from models.user import User, StudentProfile, Village
from models.world import World
from models.lesson import Lesson, LessonCompletion
from models.quiz import Quiz, QuizQuestion, QuizAttempt
from models.challenge import Challenge, TestCase, Hint, Submission, StudentHintUsage
from models.progress import (Announcement, TopicPerformance, XPTransaction, AdminActivityLog,
                             StudentMission, Notification, CoinTransaction, Streak)
from models.achievement import StudentAchievement
from models.daily_quiz import CustomDailyQuizQuestion, DailyQuizAnswer
from services import daily_quiz_bank, boss_service, string_boss_service, numeric_boss_service, boolean_boss_service, function_scope_boss_service, loops_sequence_boss_service, dictionaries_sets_boss_service, classes_object_boss_service, oop_boss_service
from services.xp_service import award_xp_and_coins, notify
from services.level_service import xp_required_for_level
from services.admin_activity_service import log_admin_activity
from services import interactive_service, onboarding_service

# Worlds whose boss fight is actually playable — kept in sync with the same
# set routes/student.py checks to decide whether a world counts as "complete".
BOSS_READY_SLUGS = {boss_service.WORLD_SLUG, string_boss_service.WORLD_SLUG, numeric_boss_service.WORLD_SLUG,
                    boolean_boss_service.WORLD_SLUG, function_scope_boss_service.WORLD_SLUG,
                    loops_sequence_boss_service.WORLD_SLUG, dictionaries_sets_boss_service.WORLD_SLUG,
                    classes_object_boss_service.WORLD_SLUG, oop_boss_service.WORLD_SLUG}

bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return fn(*args, **kwargs)
    return wrapper


@bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    total_students = User.query.filter_by(role="student").count()
    active_students = User.query.filter_by(role="student", is_active_account=True).count()
    challenges_completed = Submission.query.filter_by(is_success=True).count()
    quiz_attempts = QuizAttempt.query.all()
    avg_score = round(sum(a.score_percent for a in quiz_attempts) / len(quiz_attempts), 1) if quiz_attempts else 0

    topic_rows = TopicPerformance.query.all()
    topic_agg = {}
    for r in topic_rows:
        if r.topic not in topic_agg:
            topic_agg[r.topic] = {"correct": 0, "total": 0}
        topic_agg[r.topic]["correct"] += r.correct_points
        topic_agg[r.topic]["total"] += r.total_points
    topic_performance = sorted(
        [
            {"topic": t, "percent": round((v["correct"] / v["total"]) * 100, 1) if v["total"] else 0}
            for t, v in topic_agg.items()
        ],
        key=lambda x: x["percent"],
    )

    top_students = (
        StudentProfile.query.order_by(StudentProfile.total_xp.desc()).limit(5).all()
    )

    worlds = World.query.order_by(World.order_index).all()
    world_completion = []
    for w in worlds:
        lesson_ids = [l.id for l in w.lessons]
        if not lesson_ids or total_students == 0:
            world_completion.append({"world": w, "rate": 0})
            continue
        completions = LessonCompletion.query.filter(LessonCompletion.lesson_id.in_(lesson_ids)).count()
        possible = len(lesson_ids) * total_students
        rate = round((completions / possible) * 100, 1) if possible else 0
        world_completion.append({"world": w, "rate": rate})

    return render_template(
        "admin/dashboard.html",
        total_students=total_students, active_students=active_students,
        challenges_completed=challenges_completed, avg_score=avg_score,
        topic_performance=topic_performance, top_students=top_students,
        world_completion=world_completion,
    )


@bp.route("/students")
@login_required
@admin_required
def students():
    q = request.args.get("q", "").strip()
    village_filter = request.args.get("village", "").strip()  # "" = all, "none" = unassigned, or a village id
    view = request.args.get("view", "grouped")                # grouped | list
    if view not in ("grouped", "list"):
        view = "grouped"

    query = User.query.filter_by(role="student")
    if q:
        query = query.filter(
            (User.full_name.ilike(f"%{q}%")) | (User.username.ilike(f"%{q}%")) | (User.email.ilike(f"%{q}%"))
        )
    if village_filter == "none":
        query = query.filter(User.village_id.is_(None))
    elif village_filter.isdigit():
        query = query.filter(User.village_id == int(village_filter))
    student_list = query.order_by(User.created_at.desc()).all()

    all_villages = Village.query.order_by(Village.name).all()
    village_counts = dict(
        db.session.query(User.village_id, func.count(User.id))
        .filter(User.role == "student").group_by(User.village_id).all()
    )

    # Group the (already filtered) students by village; Unassigned goes last.
    by_village = {}
    for s in student_list:
        by_village.setdefault(s.village_id, []).append(s)
    groups = [{"village": v, "students": by_village[v.id]} for v in all_villages if v.id in by_village]
    if None in by_village:
        groups.append({"village": None, "students": by_village[None]})

    return render_template(
        "admin/students.html", students=student_list, q=q, groups=groups, view=view,
        villages=all_villages, village_filter=village_filter, village_counts=village_counts,
    )


@bp.route("/students/<int:user_id>")
@login_required
@admin_required
def student_detail(user_id):
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    submissions = Submission.query.filter_by(user_id=user_id).order_by(Submission.submitted_at.desc()).limit(20).all()
    quiz_attempts = QuizAttempt.query.filter_by(user_id=user_id).order_by(QuizAttempt.completed_at.desc()).limit(20).all()
    topic_breakdown = TopicPerformance.query.filter_by(user_id=user_id).all()
    villages = Village.query.order_by(Village.name).all()
    return render_template(
        "admin/student_detail.html", student=student, submissions=submissions,
        quiz_attempts=quiz_attempts, topic_breakdown=topic_breakdown, villages=villages,
    )


@bp.route("/students/<int:user_id>/toggle-active", methods=["POST"])
@login_required
@admin_required
def toggle_student_active(user_id):
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    student.is_active_account = not student.is_active_account
    log_admin_activity(
        "Deactivated student" if not student.is_active_account else "Reactivated student",
        target_type="student", target_name=f"{student.full_name} (@{student.username})",
    )
    db.session.commit()
    flash(f"{student.full_name} is now {'active' if student.is_active_account else 'deactivated'}.", "success")
    return redirect(url_for("admin.students"))


# Every table that holds one row-per-student data. The student's profile is removed by the
# User.profile cascade; these have no cascade, so they are cleared here before the user row.
_STUDENT_DATA_MODELS = (
    QuizAttempt, LessonCompletion, StudentAchievement, StudentMission, Notification,
    XPTransaction, CoinTransaction, TopicPerformance, Streak, DailyQuizAnswer,
    Submission, StudentHintUsage,
)


@bp.route("/students/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_student(user_id):
    """Permanently deletes a student account and ALL of their data (progress, XP, quiz and
    coding history, achievements, notifications...). Admin accounts can't be deleted here."""
    student = User.query.filter_by(id=user_id, role="student").first_or_404()

    # The student detail page makes the admin type the username to confirm.
    typed = request.form.get("confirm_username")
    if typed is not None and typed.strip().lower() != student.username.lower():
        flash("The username you typed does not match. Nothing was deleted.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))

    label = f"{student.full_name} (@{student.username})"
    interactive_service.stop(student.id)  # kill any practice program they have running
    for model in _STUDENT_DATA_MODELS:
        model.query.filter_by(user_id=student.id).delete(synchronize_session=False)
    log_admin_activity("Deleted student account", target_type="student", target_name=label,
                       detail=student.email)
    db.session.delete(student)  # also removes the StudentProfile (cascade)
    db.session.commit()
    flash(f"Deleted {label} and all of their data.", "success")
    return redirect(url_for("admin.students"))


@bp.route("/students/<int:user_id>/reset-password", methods=["POST"])
@login_required
@admin_required
def reset_password(user_id):
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    new_password = request.form.get("new_password", "").strip()
    if len(new_password) < 6:
        flash("Password must be at least 6 characters.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))
    student.set_password(new_password)
    log_admin_activity(
        "Reset password", target_type="student", target_name=f"{student.full_name} (@{student.username})",
    )
    db.session.commit()
    flash(f"Password reset for {student.full_name}.", "success")
    return redirect(url_for("admin.student_detail", user_id=user_id))


@bp.route("/students/<int:user_id>/set-level", methods=["POST"])
@login_required
@admin_required
def set_level(user_id):
    """Instantly levels a student up (or down) to an exact target level.

    Leveling up grants exactly the XP that a real level-up chain would have
    paid out (via level_service.apply_xp / xp_service.award_xp_and_coins),
    so coin rewards, HP scaling, and the XPTransaction history all behave
    the same as if the student had earned it normally. Leveling down just
    sets the level and zeroes the XP bar, since there's no real inverse for
    "un-earning" XP.
    """
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    profile = student.profile
    if not profile:
        flash(f"{student.full_name} has no player profile yet.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))

    try:
        target = int(request.form.get("level", profile.level))
    except (TypeError, ValueError):
        flash("Enter a valid level number.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))
    target = max(1, min(50, target))

    if target > profile.level:
        while profile.level < target:
            needed = xp_required_for_level(profile.level) - profile.xp
            award_xp_and_coins(profile, needed, 0, reason=f"Admin level-up (by {current_user.username})", boost=False)
        log_admin_activity(
            f"Leveled up to Level {target}", target_type="student",
            target_name=f"{student.full_name} (@{student.username})",
        )
        db.session.commit()
        flash(f"{student.full_name} leveled up to Level {target}.", "success")
    elif target < profile.level:
        profile.level = target
        profile.xp = 0
        log_admin_activity(
            f"Set level down to Level {target}", target_type="student",
            target_name=f"{student.full_name} (@{student.username})",
        )
        db.session.commit()
        flash(f"{student.full_name} set down to Level {target}.", "success")
    else:
        flash(f"{student.full_name} is already Level {target}.", "info")
    return redirect(url_for("admin.student_detail", user_id=user_id))


@bp.route("/students/<int:user_id>/give-coins", methods=["POST"])
@login_required
@admin_required
def give_coins(user_id):
    """Gives a student a fixed number of coins (never doubled by the Double Coins boost).
    Recorded in the student's coin history, announced to them as a notification, and logged."""
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    profile = student.profile
    if not profile:
        flash(f"{student.full_name} has no player profile yet.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))

    try:
        amount = int(request.form.get("amount", ""))
    except (TypeError, ValueError):
        flash("Enter a valid number of coins.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))
    if amount < 1 or amount > 1000000:
        flash("Coins must be between 1 and 1,000,000.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))

    note = (request.form.get("note") or "").strip()[:120]
    reason = f"Admin gift (by {current_user.username})" + (f": {note}" if note else "")
    award_xp_and_coins(profile, 0, amount, reason=reason, boost=False)
    notify(student.id, "🪙 You received coins!",
           f"An admin gave you {amount} coins." + (f" Note: {note}" if note else ""), "success")
    log_admin_activity(
        f"Gave {amount} coins", target_type="student",
        target_name=f"{student.full_name} (@{student.username})", detail=note or None,
    )
    db.session.commit()
    flash(f"Gave {amount} coins to {student.full_name}. They now have {profile.coins}.", "success")
    return redirect(url_for("admin.student_detail", user_id=user_id))


@bp.route("/students/<int:user_id>/onboarding", methods=["POST"])
@login_required
@admin_required
def toggle_student_onboarding(user_id):
    """ON/OFF switch: make an existing student watch the intro + Mike's tutorial again
    (or cancel it). Touches only onboarding fields, never XP, levels or progress."""
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    profile = student.profile
    if not profile:
        flash(f"{student.full_name} has no player profile yet.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))
    if request.form.get("action") == "on":
        onboarding_service.replay_for_existing_account(profile)
        msg, label = f"{student.full_name} will see the intro and tutorial again.", "Enabled intro + tutorial replay"
    else:
        onboarding_service.finish(profile)
        msg, label = f"Intro and tutorial turned off for {student.full_name}.", "Disabled intro + tutorial replay"
    log_admin_activity(label, target_type="student", target_name=f"{student.full_name} (@{student.username})")
    db.session.commit()
    flash(msg, "success")
    return redirect(url_for("admin.student_detail", user_id=user_id))


@bp.route("/students/<int:user_id>/complete-all-worlds", methods=["POST"])
@login_required
@admin_required
def complete_all_worlds(user_id):
    """Marks every published world/island as fully passed for one student:
    every lesson read, every quiz in it passed at 100%, and (for worlds with
    a playable boss) the boss marked defeated — exactly the conditions
    routes/student.py's _world_progress() checks to unlock the next island,
    so the student's World Map shows every island cleared immediately."""
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    profile = student.profile
    if not profile:
        flash(f"{student.full_name} has no player profile yet.", "error")
        return redirect(url_for("admin.student_detail", user_id=user_id))

    already_lessons = {
        lc.lesson_id for lc in LessonCompletion.query.filter_by(user_id=user_id).all()
    }
    already_boss_reasons = {
        t.reason for t in XPTransaction.query.filter_by(user_id=user_id).all()
    }
    # Quizzes this student has already passed (>= 70%, the same bar _mission_list uses).
    passed_quiz_ids = {
        a.quiz_id for a in QuizAttempt.query.filter_by(user_id=user_id).all()
        if (a.score_percent or 0) >= 70
    }
    # Code exercises this student has already solved.
    solved_challenge_ids = {
        sub.challenge_id for sub in
        Submission.query.filter_by(user_id=user_id, is_success=True).all()
    }

    worlds = World.query.filter_by(is_published=True).all()
    lessons_added = 0
    quizzes_added = 0
    exercises_added = 0
    for world in worlds:
        for lesson in world.lessons:
            if lesson.id not in already_lessons:
                db.session.add(LessonCompletion(user_id=user_id, lesson_id=lesson.id))
                already_lessons.add(lesson.id)
                lessons_added += 1

        for quiz in world.quizzes:
            total = len(quiz.questions)
            if total == 0 or quiz.id in passed_quiz_ids:
                continue
            db.session.add(QuizAttempt(
                user_id=user_id, quiz_id=quiz.id, score_percent=100.0,
                correct_count=total, total_count=total, xp_earned=0,
            ))
            passed_quiz_ids.add(quiz.id)
            quizzes_added += 1

        # Mission code exercises: a mission that has an exercise only counts as
        # complete once the exercise has a successful submission (see
        # routes/student.py _mission_list). Without this, every code-exercise
        # mission stayed "not complete" and the islands after it stayed locked.
        for challenge in world.challenges:
            if challenge.lesson_id is None or challenge.id in solved_challenge_ids:
                continue
            total = len(challenge.test_cases)
            db.session.add(Submission(
                user_id=user_id, challenge_id=challenge.id,
                code="# Marked as passed by an admin",
                passed_count=total, total_count=total, is_success=True, xp_earned=0,
            ))
            solved_challenge_ids.add(challenge.id)
            exercises_added += 1

        if world.boss_name and world.slug in BOSS_READY_SLUGS:
            reason = f"Boss defeated: {world.boss_name}"
            if reason not in already_boss_reasons:
                db.session.add(XPTransaction(user_id=user_id, amount=0, reason=reason))
                already_boss_reasons.add(reason)
                profile.bosses_defeated += 1

    profile.quizzes_completed += quizzes_added
    profile.challenges_solved += exercises_added
    summary = (f"{lessons_added} lessons, {quizzes_added} quizzes, "
               f"{exercises_added} code exercises recorded")
    log_admin_activity(
        f"Marked all {len(worlds)} islands as passed ({summary})",
        target_type="student", target_name=f"{student.full_name} (@{student.username})",
    )
    db.session.commit()
    flash(f"{student.full_name}: all {len(worlds)} islands marked as passed ({summary}).", "success")
    return redirect(url_for("admin.student_detail", user_id=user_id))


# ---------------- Villages (student sections) ----------------

@bp.route("/students/<int:user_id>/set-village", methods=["POST"])
@login_required
@admin_required
def set_student_village(user_id):
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    village_id = request.form.get("village_id", type=int)
    village = Village.query.get(village_id) if village_id else None
    student.village_id = village.id if village else None
    log_admin_activity(
        f"Moved to village: {village.name if village else 'Unassigned'}",
        target_type="student", target_name=f"{student.full_name} (@{student.username})",
    )
    db.session.commit()
    flash(f"{student.full_name} is now in {village.name if village else 'Unassigned'}.", "success")
    return redirect(url_for("admin.student_detail", user_id=user_id))


@bp.route("/villages", methods=["GET", "POST"])
@login_required
@admin_required
def villages():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()[:255]
        if not name:
            flash("Village name is required.", "error")
        elif len(name) > 100:
            flash("Village name is too long (100 characters max).", "error")
        elif Village.query.filter(func.lower(Village.name) == name.lower()).first():
            flash("A village with that name already exists.", "error")
        else:
            v = Village(name=name, description=description or None)
            db.session.add(v)
            log_admin_activity("Created village", target_type="village", target_name=name)
            db.session.commit()
            flash(f"Village '{name}' created.", "success")
        return redirect(url_for("admin.villages"))

    all_villages = Village.query.order_by(Village.name).all()
    counts = dict(
        db.session.query(User.village_id, func.count(User.id))
        .filter(User.role == "student").group_by(User.village_id).all()
    )
    return render_template(
        "admin/villages.html", villages=all_villages, counts=counts, unassigned=counts.get(None, 0),
    )


@bp.route("/villages/<int:village_id>/rename", methods=["POST"])
@login_required
@admin_required
def village_rename(village_id):
    v = Village.query.get_or_404(village_id)
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()[:255]
    if not name or len(name) > 100:
        flash("Enter a valid village name (1-100 characters).", "error")
    elif Village.query.filter(func.lower(Village.name) == name.lower(), Village.id != v.id).first():
        flash("Another village already uses that name.", "error")
    else:
        old = v.name
        v.name = name
        v.description = description or None
        if old != name:
            log_admin_activity("Renamed village", target_type="village", target_name=name,
                                detail=f"Previously: {old}")
        else:
            log_admin_activity("Edited village", target_type="village", target_name=name)
        db.session.commit()
        flash("Village updated.", "success")
    return redirect(url_for("admin.villages"))


@bp.route("/villages/<int:village_id>/toggle-active", methods=["POST"])
@login_required
@admin_required
def village_toggle_active(village_id):
    v = Village.query.get_or_404(village_id)
    v.is_active = not v.is_active
    log_admin_activity(
        "Enabled village" if v.is_active else "Disabled village",
        target_type="village", target_name=v.name,
    )
    db.session.commit()
    flash(f"{v.name} is now {'open for sign up' if v.is_active else 'hidden from sign up'}.", "success")
    return redirect(url_for("admin.villages"))


@bp.route("/villages/<int:village_id>/delete", methods=["POST"])
@login_required
@admin_required
def village_delete(village_id):
    v = Village.query.get_or_404(village_id)
    # Students in this village are not deleted, they just become Unassigned.
    User.query.filter_by(village_id=v.id).update({"village_id": None})
    log_admin_activity("Deleted village", target_type="village", target_name=v.name)
    db.session.delete(v)
    db.session.commit()
    flash(f"Village '{v.name}' deleted. Its students are now Unassigned.", "success")
    return redirect(url_for("admin.villages"))


# ---------------- Worlds ----------------

@bp.route("/worlds")
@login_required
@admin_required
def worlds():
    all_worlds = World.query.order_by(World.order_index).all()
    return render_template("admin/worlds.html", worlds=all_worlds)


@bp.route("/worlds/new", methods=["GET", "POST"])
@login_required
@admin_required
def world_new():
    if request.method == "POST":
        w = World(
            name=request.form["name"], slug=request.form["slug"],
            description=request.form.get("description", ""), topic=request.form["topic"],
            order_index=int(request.form.get("order_index", 0)), icon=request.form.get("icon", "map"),
            boss_name=request.form.get("boss_name", ""), boss_description=request.form.get("boss_description", ""),
            boss_xp_reward=int(request.form.get("boss_xp_reward", 500)),
            boss_coin_reward=int(request.form.get("boss_coin_reward", 200)),
        )
        db.session.add(w)
        db.session.flush()
        log_admin_activity("Created world", target_type="world", target_name=w.name)
        db.session.commit()
        flash(f"World '{w.name}' created.", "success")
        return redirect(url_for("admin.worlds"))
    return render_template("admin/world_form.html", world=None)


@bp.route("/worlds/<int:world_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def world_edit(world_id):
    w = World.query.get_or_404(world_id)
    if request.method == "POST":
        w.name = request.form["name"]
        w.slug = request.form["slug"]
        w.description = request.form.get("description", "")
        w.topic = request.form["topic"]
        w.order_index = int(request.form.get("order_index", 0))
        w.icon = request.form.get("icon", "map")
        w.boss_name = request.form.get("boss_name", "")
        w.boss_description = request.form.get("boss_description", "")
        w.boss_xp_reward = int(request.form.get("boss_xp_reward", 500))
        w.boss_coin_reward = int(request.form.get("boss_coin_reward", 200))
        w.is_published = request.form.get("is_published") == "on"
        log_admin_activity("Edited world", target_type="world", target_name=w.name)
        db.session.commit()
        flash("World updated.", "success")
        return redirect(url_for("admin.worlds"))
    return render_template("admin/world_form.html", world=w)


@bp.route("/worlds/<int:world_id>/delete", methods=["POST"])
@login_required
@admin_required
def world_delete(world_id):
    w = World.query.get_or_404(world_id)
    log_admin_activity("Deleted world", target_type="world", target_name=w.name)
    db.session.delete(w)
    db.session.commit()
    flash("World deleted.", "success")
    return redirect(url_for("admin.worlds"))


# ---------------- Lessons ----------------

@bp.route("/lessons")
@login_required
@admin_required
def lessons():
    all_lessons = Lesson.query.join(World).order_by(World.order_index, Lesson.order_index).all()
    return render_template("admin/lessons.html", lessons=all_lessons)


@bp.route("/lessons/new", methods=["GET", "POST"])
@login_required
@admin_required
def lesson_new():
    worlds_list = World.query.order_by(World.order_index).all()
    if request.method == "POST":
        lesson = Lesson(
            world_id=int(request.form["world_id"]), title=request.form["title"],
            explanation=request.form["explanation"], code_example=request.form.get("code_example", ""),
            expected_output=request.form.get("expected_output", ""),
            mini_challenge=request.form.get("mini_challenge", ""),
            order_index=int(request.form.get("order_index", 0)),
            xp_reward=int(request.form.get("xp_reward", 30)),
            is_published=request.form.get("is_published") == "on",
        )
        db.session.add(lesson)
        db.session.flush()
        log_admin_activity("Created lesson", target_type="lesson", target_name=lesson.title)
        db.session.commit()
        flash("Lesson created.", "success")
        return redirect(url_for("admin.lessons"))
    return render_template("admin/lesson_form.html", lesson=None, worlds=worlds_list)


@bp.route("/lessons/<int:lesson_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def lesson_edit(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    worlds_list = World.query.order_by(World.order_index).all()
    if request.method == "POST":
        lesson.world_id = int(request.form["world_id"])
        lesson.title = request.form["title"]
        lesson.explanation = request.form["explanation"]
        lesson.code_example = request.form.get("code_example", "")
        lesson.expected_output = request.form.get("expected_output", "")
        lesson.mini_challenge = request.form.get("mini_challenge", "")
        lesson.order_index = int(request.form.get("order_index", 0))
        lesson.xp_reward = int(request.form.get("xp_reward", 30))
        lesson.is_published = request.form.get("is_published") == "on"
        log_admin_activity("Edited lesson", target_type="lesson", target_name=lesson.title)
        db.session.commit()
        flash("Lesson updated.", "success")
        return redirect(url_for("admin.lessons"))
    return render_template("admin/lesson_form.html", lesson=lesson, worlds=worlds_list)


@bp.route("/lessons/<int:lesson_id>/delete", methods=["POST"])
@login_required
@admin_required
def lesson_delete(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    log_admin_activity("Deleted lesson", target_type="lesson", target_name=lesson.title)
    db.session.delete(lesson)
    db.session.commit()
    flash("Lesson deleted.", "success")
    return redirect(url_for("admin.lessons"))


# ---------------- Quizzes ----------------

@bp.route("/quizzes")
@login_required
@admin_required
def quizzes():
    all_quizzes = Quiz.query.join(World).order_by(World.order_index).all()
    return render_template("admin/quizzes.html", quizzes=all_quizzes)


@bp.route("/quizzes/new", methods=["GET", "POST"])
@login_required
@admin_required
def quiz_new():
    worlds_list = World.query.order_by(World.order_index).all()
    if request.method == "POST":
        quiz = Quiz(
            world_id=int(request.form["world_id"]), title=request.form["title"],
            difficulty=request.form.get("difficulty", "easy"),
            is_published=request.form.get("is_published") == "on",
        )
        db.session.add(quiz)
        db.session.flush()
        log_admin_activity("Created quiz", target_type="quiz", target_name=quiz.title)
        db.session.commit()
        flash("Quiz created. Now add questions.", "success")
        return redirect(url_for("admin.quiz_edit", quiz_id=quiz.id))
    return render_template("admin/quiz_form.html", quiz=None, worlds=worlds_list)


@bp.route("/quizzes/<int:quiz_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def quiz_edit(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    worlds_list = World.query.order_by(World.order_index).all()
    if request.method == "POST":
        quiz.world_id = int(request.form["world_id"])
        quiz.title = request.form["title"]
        quiz.difficulty = request.form.get("difficulty", "easy")
        quiz.is_published = request.form.get("is_published") == "on"
        log_admin_activity("Edited quiz", target_type="quiz", target_name=quiz.title)
        db.session.commit()
        flash("Quiz updated.", "success")
        return redirect(url_for("admin.quizzes"))
    return render_template("admin/quiz_form.html", quiz=quiz, worlds=worlds_list)


@bp.route("/quizzes/<int:quiz_id>/delete", methods=["POST"])
@login_required
@admin_required
def quiz_delete(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    log_admin_activity("Deleted quiz", target_type="quiz", target_name=quiz.title)
    db.session.delete(quiz)
    db.session.commit()
    flash("Quiz deleted.", "success")
    return redirect(url_for("admin.quizzes"))


@bp.route("/quizzes/<int:quiz_id>/questions/new", methods=["POST"])
@login_required
@admin_required
def question_new(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    options_raw = request.form.get("options", "")
    options = [o.strip() for o in options_raw.split(",") if o.strip()]
    question = QuizQuestion(
        quiz_id=quiz.id, question_type=request.form.get("question_type", "multiple_choice"),
        prompt=request.form["prompt"], code_snippet=request.form.get("code_snippet", ""),
        options_json=json.dumps(options) if options else None,
        correct_answer=request.form["correct_answer"], explanation=request.form.get("explanation", ""),
        xp_reward=int(request.form.get("xp_reward", 50)), coin_reward=int(request.form.get("coin_reward", 10)),
        order_index=len(quiz.questions),
    )
    db.session.add(question)
    log_admin_activity("Added quiz question", target_type="quiz", target_name=quiz.title,
                        detail=question.prompt[:150])
    db.session.commit()
    flash("Question added.", "success")
    return redirect(url_for("admin.quiz_edit", quiz_id=quiz.id))


@bp.route("/questions/<int:question_id>/delete", methods=["POST"])
@login_required
@admin_required
def question_delete(question_id):
    q = QuizQuestion.query.get_or_404(question_id)
    quiz_id = q.quiz_id
    log_admin_activity("Deleted quiz question", target_type="quiz", target_name=q.quiz.title,
                        detail=q.prompt[:150])
    db.session.delete(q)
    db.session.commit()
    flash("Question deleted.", "success")
    return redirect(url_for("admin.quiz_edit", quiz_id=quiz_id))


# ---------------- Daily Quiz ----------------

@bp.route("/daily-quiz")
@login_required
@admin_required
def daily_quiz_list():
    questions = CustomDailyQuizQuestion.query.order_by(CustomDailyQuizQuestion.created_at.desc()).all()
    return render_template("admin/daily_quiz.html", questions=questions, topics=daily_quiz_bank.TOPICS)


@bp.route("/daily-quiz/new", methods=["POST"])
@login_required
@admin_required
def daily_quiz_new():
    topic = request.form.get("topic", "")
    topic_label = dict(daily_quiz_bank.TOPICS).get(topic)
    if not topic_label:
        flash("Pick a valid topic.", "error")
        return redirect(url_for("admin.daily_quiz_list"))

    question_text = request.form.get("question", "").strip()
    correct = request.form.get("correct", "").strip()
    wrong = [w.strip() for w in [
        request.form.get("wrong1", ""), request.form.get("wrong2", ""), request.form.get("wrong3", "")
    ] if w.strip()]
    if not question_text or not correct or len(wrong) != 3:
        flash("Fill in the question, the correct answer, and all 3 wrong answers.", "error")
        return redirect(url_for("admin.daily_quiz_list"))
    if len({correct, *wrong}) != 4:
        flash("The correct answer and the 3 wrong answers must all be different.", "error")
        return redirect(url_for("admin.daily_quiz_list"))

    q = CustomDailyQuizQuestion(
        topic=topic, topic_label=topic_label,
        diff=request.form.get("diff", "easy"),
        question=question_text,
        code=request.form.get("code", "").strip() or None,
        correct=correct,
        wrong_json=json.dumps(wrong),
        why=request.form.get("why", "").strip() or None,
        created_by=current_user.id,
    )
    db.session.add(q)
    log_admin_activity("Added Daily Quiz question", target_type="daily_quiz", target_name=topic_label,
                        detail=question_text[:150])
    db.session.commit()
    flash("Daily Quiz question added — it'll start showing up in students' daily rotation right away.", "success")
    return redirect(url_for("admin.daily_quiz_list"))


@bp.route("/daily-quiz/<int:question_id>/toggle-active", methods=["POST"])
@login_required
@admin_required
def daily_quiz_toggle_active(question_id):
    q = CustomDailyQuizQuestion.query.get_or_404(question_id)
    q.is_active = not q.is_active
    log_admin_activity(
        "Enabled Daily Quiz question" if q.is_active else "Disabled Daily Quiz question",
        target_type="daily_quiz", target_name=q.topic_label, detail=q.question[:150],
    )
    db.session.commit()
    flash(f"Question is now {'active' if q.is_active else 'disabled'}.", "success")
    return redirect(url_for("admin.daily_quiz_list"))


@bp.route("/daily-quiz/<int:question_id>/delete", methods=["POST"])
@login_required
@admin_required
def daily_quiz_delete(question_id):
    q = CustomDailyQuizQuestion.query.get_or_404(question_id)
    log_admin_activity("Deleted Daily Quiz question", target_type="daily_quiz", target_name=q.topic_label,
                        detail=q.question[:150])
    db.session.delete(q)
    db.session.commit()
    flash("Daily Quiz question deleted.", "success")
    return redirect(url_for("admin.daily_quiz_list"))


# ---------------- Coding Challenges ----------------

@bp.route("/challenges")
@login_required
@admin_required
def challenges():
    all_challenges = Challenge.query.join(World).order_by(World.order_index, Challenge.order_index).all()
    return render_template("admin/challenges.html", challenges=all_challenges)


@bp.route("/challenges/new", methods=["GET", "POST"])
@login_required
@admin_required
def challenge_new():
    worlds_list = World.query.order_by(World.order_index).all()
    if request.method == "POST":
        difficulty = request.form.get("difficulty", "easy")
        challenge = Challenge(
            world_id=int(request.form["world_id"]), title=request.form["title"],
            description=request.form["description"], difficulty=difficulty,
            starter_code=request.form.get("starter_code", ""),
            xp_reward=int(request.form.get("xp_reward") or Challenge.xp_for_difficulty(difficulty)),
            coin_reward=int(request.form.get("coin_reward", 20)),
            time_limit_seconds=int(request.form.get("time_limit_seconds", 5)),
            is_boss_challenge=request.form.get("is_boss_challenge") == "on",
            order_index=int(request.form.get("order_index", 0)),
            is_published=request.form.get("is_published") == "on",
        )
        db.session.add(challenge)
        db.session.flush()
        log_admin_activity("Created coding challenge", target_type="challenge", target_name=challenge.title)
        db.session.commit()
        flash("Challenge created. Now add test cases.", "success")
        return redirect(url_for("admin.challenge_edit", challenge_id=challenge.id))
    return render_template("admin/challenge_form.html", challenge=None, worlds=worlds_list)


@bp.route("/challenges/<int:challenge_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def challenge_edit(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    worlds_list = World.query.order_by(World.order_index).all()
    if request.method == "POST":
        challenge.world_id = int(request.form["world_id"])
        challenge.title = request.form["title"]
        challenge.description = request.form["description"]
        challenge.difficulty = request.form.get("difficulty", "easy")
        challenge.starter_code = request.form.get("starter_code", "")
        challenge.xp_reward = int(request.form.get("xp_reward", 50))
        challenge.coin_reward = int(request.form.get("coin_reward", 20))
        challenge.time_limit_seconds = int(request.form.get("time_limit_seconds", 5))
        challenge.is_boss_challenge = request.form.get("is_boss_challenge") == "on"
        challenge.order_index = int(request.form.get("order_index", 0))
        challenge.is_published = request.form.get("is_published") == "on"
        log_admin_activity("Edited coding challenge", target_type="challenge", target_name=challenge.title)
        db.session.commit()
        flash("Challenge updated.", "success")
        return redirect(url_for("admin.challenges"))
    return render_template("admin/challenge_form.html", challenge=challenge, worlds=worlds_list)


@bp.route("/challenges/<int:challenge_id>/delete", methods=["POST"])
@login_required
@admin_required
def challenge_delete(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    log_admin_activity("Deleted coding challenge", target_type="challenge", target_name=challenge.title)
    db.session.delete(challenge)
    db.session.commit()
    flash("Challenge deleted.", "success")
    return redirect(url_for("admin.challenges"))


@bp.route("/challenges/<int:challenge_id>/test-cases/new", methods=["POST"])
@login_required
@admin_required
def test_case_new(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    tc = TestCase(
        challenge_id=challenge.id, stdin_input=request.form.get("stdin_input", ""),
        expected_output=request.form["expected_output"], is_hidden=request.form.get("is_hidden") == "on",
        order_index=len(challenge.test_cases),
    )
    db.session.add(tc)
    log_admin_activity("Added test case", target_type="challenge", target_name=challenge.title)
    db.session.commit()
    flash("Test case added.", "success")
    return redirect(url_for("admin.challenge_edit", challenge_id=challenge.id))


@bp.route("/test-cases/<int:tc_id>/delete", methods=["POST"])
@login_required
@admin_required
def test_case_delete(tc_id):
    tc = TestCase.query.get_or_404(tc_id)
    challenge_id = tc.challenge_id
    log_admin_activity("Deleted test case", target_type="challenge", target_name=tc.challenge.title)
    db.session.delete(tc)
    db.session.commit()
    return redirect(url_for("admin.challenge_edit", challenge_id=challenge_id))


@bp.route("/challenges/<int:challenge_id>/hints/new", methods=["POST"])
@login_required
@admin_required
def hint_new(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    hint = Hint(
        challenge_id=challenge.id, content=request.form["content"],
        coin_cost=int(request.form.get("coin_cost", 10)), order_index=len(challenge.hints),
    )
    db.session.add(hint)
    log_admin_activity("Added hint", target_type="challenge", target_name=challenge.title)
    db.session.commit()
    flash("Hint added.", "success")
    return redirect(url_for("admin.challenge_edit", challenge_id=challenge.id))


@bp.route("/hints/<int:hint_id>/delete", methods=["POST"])
@login_required
@admin_required
def hint_delete(hint_id):
    hint = Hint.query.get_or_404(hint_id)
    challenge_id = hint.challenge_id
    log_admin_activity("Deleted hint", target_type="challenge", target_name=hint.challenge.title)
    db.session.delete(hint)
    db.session.commit()
    return redirect(url_for("admin.challenge_edit", challenge_id=challenge_id))


# ---------------- Announcements ----------------

@bp.route("/announcements", methods=["GET", "POST"])
@login_required
@admin_required
def announcements():
    if request.method == "POST":
        ann = Announcement(
            title=request.form["title"], body=request.form["body"], created_by=current_user.id,
        )
        db.session.add(ann)
        db.session.flush()
        log_admin_activity("Published announcement to all students", target_type="announcement",
                            target_name=ann.title, detail=ann.body[:200])

        # Notify every student
        from models.progress import Notification
        students = User.query.filter_by(role="student").all()
        for s in students:
            db.session.add(Notification(
                user_id=s.id, title=f"Announcement: {ann.title}", message=ann.body, category="announcement",
            ))
        db.session.commit()
        flash("Announcement published to all students.", "success")
        return redirect(url_for("admin.announcements"))

    all_announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template("admin/announcements.html", announcements=all_announcements)


@bp.route("/activity-log")
@login_required
@admin_required
def activity_log():
    """Accurate audit trail of admin actions that touched the student
    portal — student accounts/progress, worlds, lessons, quizzes, daily
    quiz questions, coding challenges, and announcements. Only ever
    populated by the real actions above (see log_admin_activity), never
    seeded or reset with fake rows, so every entry here really happened."""
    q = request.args.get("q", "").strip()
    query = AdminActivityLog.query
    if q:
        query = query.filter(
            (AdminActivityLog.action.ilike(f"%{q}%"))
            | (AdminActivityLog.target_name.ilike(f"%{q}%"))
            | (AdminActivityLog.admin_name.ilike(f"%{q}%"))
        )
    entries = query.order_by(AdminActivityLog.created_at.desc()).limit(300).all()
    return render_template("admin/activity_log.html", entries=entries, q=q)


@bp.route("/reports/<int:user_id>")
@login_required
@admin_required
def student_report(user_id):
    student = User.query.filter_by(id=user_id, role="student").first_or_404()
    from services.recommendation_service import get_topic_breakdown, recommend_next_topic
    topic_breakdown = get_topic_breakdown(user_id)
    recommendation = recommend_next_topic(user_id)
    from models.achievement import StudentAchievement
    achievements = StudentAchievement.query.filter_by(user_id=user_id).all()
    return render_template(
        "admin/student_report.html", student=student, topic_breakdown=topic_breakdown,
        recommendation=recommendation, achievements=achievements,
    )