import json
import random
import re
from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, abort, session, current_app, g
from flask_login import login_required, current_user
from functools import wraps

from models import db
from models.world import World
from models.user import User, Village
from models.lesson import Lesson, LessonCompletion
from models.quiz import Quiz, QuizQuestion, QuizAttempt
from models.challenge import Challenge, TestCase, Submission, Hint
from models.achievement import StudentAchievement
from models.progress import Notification, Mission, StudentMission, Announcement, Streak, XPTransaction
from services.xp_service import (award_xp_and_coins, record_topic_result, notify, touch_streak, spend_coins,
                                 boost_multiplier, boost_seconds_left, add_boost_hour)
from services import daily_login_service
from services.recommendation_service import recommend_next_topic, get_topic_breakdown
from services.challenge_service import run_against_test_cases, SecurityViolation
from services import mission_dialogue, i18n, onboarding_service
from flask import render_template as _flask_render_template
from services import interactive_service, practice_service
from services.achievement_service import check_and_award_achievements
from services.level_service import xp_progress, xp_required_for_level, settle_levels
from services.markdown_lite import render_markdown
from services.character_service import tier_for_level, gallery_for_level, active_tier, tier_by_key
from services import daily_quiz_service, boss_service, string_boss_service, numeric_boss_service, boolean_boss_service, function_scope_boss_service, loops_sequence_boss_service, dictionaries_sets_boss_service, classes_object_boss_service, oop_boss_service, final_boss_service

def render_template(name, **context):
    """flask.render_template, with plain lists/dicts (boss-fight steps, hints, ...)
    translated first. ORM objects are left alone, so nothing translated can be saved."""
    lang = i18n.get_lang()
    if lang != i18n.DEFAULT_LANG:
        context = {k: (i18n.tr_deep(v, lang) if isinstance(v, (list, dict, tuple)) else v)
                   for k, v in context.items()}
    return _flask_render_template(name, **context)


bp = Blueprint("student", __name__, url_prefix="/app")


def student_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if current_user.is_admin:
            abort(403)
        return fn(*args, **kwargs)
    return wrapper


def _profile():
    profile = current_user.profile
    if profile is not None:
        settle_levels(profile)  # catch up accounts whose XP already exceeds the requirement
    return profile


# Keys for the intro cutscenes tracked server-side in StudentProfile.seen_intros
# (world map Mike/player intro + the three village first-visit scenes).
INTRO_KEYS = {"worldmap", "vv", "nv", "sv", "bv", "fv", "lv", "dv", "cv", "ov"}


def _intro_seen(profile, key):
    return key in (profile.seen_intros or "").split(",")


@bp.route("/api/intro-seen/<key>", methods=["POST"])
@login_required
@student_required
def mark_intro_seen(key):
    """Records that this account has now seen a given intro cutscene, so it
    won't be offered again — even from a different browser/device, and even
    if an old account's localStorage flag happens to still be sitting in
    this browser."""
    if key not in INTRO_KEYS:
        return jsonify({"ok": False, "error": "unknown key"}), 400
    profile = _profile()
    seen = set(filter(None, (profile.seen_intros or "").split(",")))
    if key not in seen:
        seen.add(key)
        profile.seen_intros = ",".join(sorted(seen))
        db.session.commit()
    return jsonify({"ok": True})


def _safe_commit():
    """Commits and returns True; on a database error rolls back and returns False
    so the student is told the save failed instead of silently losing progress."""
    try:
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Could not save student progress")
        return False


def _mission_list(world):
    """For mission_mode worlds: ordered list of {lesson, quiz, unlocked, ...}
    dicts describing each mission's reading + quiz and whether the current
    user can access it yet. A mission unlocks once the previous mission's
    lesson is read AND its quiz is passed (score >= 70%)."""
    completed_ids = {
        lc.lesson_id for lc in LessonCompletion.query.filter_by(user_id=current_user.id).all()
    }
    best_attempt = {}
    for att in (
        QuizAttempt.query.join(Quiz)
        .filter(Quiz.world_id == world.id, QuizAttempt.user_id == current_user.id)
        .all()
    ):
        best = best_attempt.get(att.quiz_id)
        if best is None or att.score_percent > best.score_percent:
            best_attempt[att.quiz_id] = att

    solved_exercise_ids = {
        sub.challenge_id for sub in
        Submission.query.join(Challenge, Challenge.id == Submission.challenge_id)
        .filter(Challenge.world_id == world.id, Challenge.lesson_id.isnot(None),
                Submission.user_id == current_user.id, Submission.is_success.is_(True)).all()
    }

    missions = []
    unlocked = True
    for lesson in world.lessons:
        quiz = next((q for q in world.quizzes if q.lesson_id == lesson.id), None)
        exercise = next((c for c in world.challenges if c.lesson_id == lesson.id), None)
        lesson_done = lesson.id in completed_ids
        attempt = best_attempt.get(quiz.id) if quiz else None
        quiz_passed = bool(attempt and attempt.score_percent >= 70)
        exercise_passed = bool(exercise and exercise.id in solved_exercise_ids)
        # A code-exercise mission is finished by solving its exercise; a normal
        # mission is finished by passing its quiz.
        passed = exercise_passed if exercise else quiz_passed
        missions.append({
            "number": len(missions) + 1,
            "lesson": lesson,
            "quiz": quiz,
            "exercise": exercise,
            "unlocked": unlocked,
            "lesson_done": lesson_done,
            "attempt": attempt,
            "quiz_passed": quiz_passed,
            "exercise_passed": exercise_passed,
            "mission_complete": lesson_done and passed,
        })
        # Use the same rule as "mission_complete": a code-exercise mission has no quiz,
        # so checking quiz_passed here kept every mission after it locked forever even
        # though the exercise was solved and the card said "Complete".
        if not (lesson_done and passed):
            unlocked = False  # next mission stays locked until this one is finished
    return missions


def _mission_dialogue_ctx(lesson, **extra):
    """Template context for the per-mission dialogue (empty dict if this lesson
    isn't a mission of a village that has a script)."""
    world = lesson.world
    if not world.mission_mode:
        return {}
    mission = next((m for m in _mission_list(world) if m["lesson"].id == lesson.id), None)
    if not mission:
        return {}
    pack = mission_dialogue.build(world, mission["number"], i18n.get_lang())
    if not pack:
        return {}
    return {"md_pack": pack, "md_lesson_id": lesson.id,
            "hero_portrait": active_tier(_profile())["portrait"],
            "mission_state": mission, "mission_total": len(_mission_list(world)), **extra}


def _ensure_daily_missions():
    """Assigns today's active missions to the student if not already assigned."""
    today = date.today()
    active_missions = Mission.query.filter_by(is_active=True, mission_type="daily").all()
    existing_ids = {
        sm.mission_id for sm in StudentMission.query.filter_by(
            user_id=current_user.id, mission_date=today
        ).all()
    }
    for m in active_missions:
        if m.id not in existing_ids:
            db.session.add(StudentMission(user_id=current_user.id, mission_id=m.id, mission_date=today))
    db.session.commit()


def _bump_missions(action_type):
    today = date.today()
    rows = (
        StudentMission.query.join(Mission)
        .filter(
            StudentMission.user_id == current_user.id,
            StudentMission.mission_date == today,
            StudentMission.is_completed.is_(False),
            Mission.action_type == action_type,
        )
        .all()
    )
    completed = []
    for sm in rows:
        sm.progress_count += 1
        if sm.progress_count >= sm.mission.target_count:
            sm.is_completed = True
            events = award_xp_and_coins(_profile(), sm.mission.xp_reward, 0, reason=f"Mission: {sm.mission.title}")
            notify(current_user.id, "Mission Complete!", sm.mission.title, category="mission")
            completed.append({"mission": sm.mission.title, "xp": sm.mission.xp_reward, "level_events": events})
    return completed


@bp.route("/dashboard")
@login_required
@student_required
def dashboard():
    profile = _profile()
    if onboarding_service.needs_onboarding(profile) and profile.onboarding_stage != "tour":
        return redirect(url_for("onboarding.welcome"))  # brand-new student: finish onboarding first
    _ensure_daily_missions()
    touch_streak(current_user.id)
    db.session.commit()

    xp_into, xp_needed = xp_progress(profile)
    recommendation = recommend_next_topic(current_user.id)
    unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    today_missions = StudentMission.query.filter_by(
        user_id=current_user.id, mission_date=date.today()
    ).join(Mission).all()
    streak = Streak.query.filter_by(user_id=current_user.id).first()
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    daily_quiz = daily_quiz_service.build_daily_quiz(current_user.id)

    return render_template(
        "student/dashboard.html",
        profile=profile,
        xp_into=xp_into,
        xp_needed=xp_needed,
        daily_quiz=daily_quiz,
        recommendation=recommendation,
        unread_count=unread_count,
        missions=today_missions,
        streak=streak,
        announcements=announcements,
        daily_login=daily_login_service.status(profile),
        coin_boost_left=boost_seconds_left(profile, "coin"),
        exp_boost_left=boost_seconds_left(profile, "exp"),
    )


@bp.route("/daily-login/claim", methods=["POST"])
@login_required
@student_required
def daily_login_claim():
    """Claims today's Daily Login reward (once per day)."""
    profile = _profile()
    ok, payload = daily_login_service.claim(profile, db)
    if not ok:
        return jsonify({"ok": False, **payload})
    db.session.commit()
    xp_into, xp_needed = xp_progress(profile)
    return jsonify({
        "ok": True, **payload,
        "coins": profile.coins, "xp": xp_into, "xp_needed": xp_needed,
        "level": profile.level, "title": profile.title,
        "hint_tokens": profile.hint_tokens or 0, "life_potions": profile.life_potions or 0,
        "days": daily_login_service.status(profile)["days"],
    })


@bp.route("/daily-quiz/answer", methods=["POST"])
@login_required
@student_required
def daily_quiz_answer():
    """Grades one Daily Quiz answer and pays XP + coins for a correct one."""
    data = request.get_json(silent=True) or {}
    try:
        slot = int(data.get("slot"))
        choice = int(data.get("choice"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    status, payload = daily_quiz_service.submit_answer(_profile(), current_user.id, slot, choice)
    return jsonify(payload), status


# Worlds whose boss fight is actually playable. A world in this set only counts
# as "complete" (and unlocks the next village) once its boss has been defeated.
# Add a slug here when a new boss fight goes live.
BOSS_READY_SLUGS = {boss_service.WORLD_SLUG, string_boss_service.WORLD_SLUG, numeric_boss_service.WORLD_SLUG,
                    boolean_boss_service.WORLD_SLUG, function_scope_boss_service.WORLD_SLUG,
                    loops_sequence_boss_service.WORLD_SLUG, dictionaries_sets_boss_service.WORLD_SLUG,
                    classes_object_boss_service.WORLD_SLUG, oop_boss_service.WORLD_SLUG}


def _boss_defeated(world):
    return XPTransaction.query.filter_by(
        user_id=current_user.id, reason=f"Boss defeated: {world.boss_name}"
    ).first() is not None


def _world_progress(world, completed_lesson_ids):
    """Real completion state of one world: every mission (lesson read AND quiz
    passed) plus the boss fight, when the world has a playable boss."""
    if world.mission_mode:
        missions = _mission_list(world)
        total = len(missions)
        done = sum(1 for m in missions if m["mission_complete"])
    else:
        total = len(world.lessons)
        done = sum(1 for l in world.lessons if l.id in completed_lesson_ids)
    content_done = total > 0 and done == total
    boss_required = world.slug in BOSS_READY_SLUGS
    boss_done = _boss_defeated(world) if (boss_required and content_done) else False
    completed = content_done and (boss_done or not boss_required)
    return {
        "progress": done,
        "total": total,
        "content_done": content_done,
        "boss_pending": content_done and boss_required and not boss_done,
        "completed": completed,
    }


def _world_status_list():
    worlds = World.query.filter_by(is_published=True).order_by(World.order_index).all()
    completed_lesson_ids = {
        lc.lesson_id for lc in LessonCompletion.query.filter_by(user_id=current_user.id).all()
    }
    world_status = []
    unlocked = True
    for w in worlds:
        info = _world_progress(w, completed_lesson_ids)
        world_status.append({"world": w, "unlocked": unlocked, **info})
        if not info["completed"]:
            unlocked = False  # next world stays locked until missions AND boss are done
    return world_status


@bp.route("/worlds")
@login_required
@student_required
def world_map():
    _p = _profile()
    if onboarding_service.needs_onboarding(_p) and _p.onboarding_stage != "tour":
        return redirect(url_for("onboarding.welcome"))
    return render_template("student/world_map.html", world_status=_world_status_list(),
                            final_battle=_fb_status(),
                            hero_tier=active_tier(_profile()), hero_level=_profile().level,
                            intro_seen=_intro_seen(_profile(), "worldmap"))


@bp.route("/worlds/<slug>")
@login_required
@student_required
def world_detail(slug):
    world = World.query.filter_by(slug=slug, is_published=True).first_or_404()
    status = next((s for s in _world_status_list() if s["world"].id == world.id), None)
    if status and not status["unlocked"]:
        flash("Finish the previous village (all missions and its boss) to unlock this one.", "error")
        return redirect(url_for("student.world_map"))
    completed_ids = {
        lc.lesson_id for lc in LessonCompletion.query.filter_by(user_id=current_user.id).all()
    }
    missions = _mission_list(world) if world.mission_mode else None
    village_intro_key = {
        "variables-village": "vv", "numeric-village": "nv", "string-village": "sv",
        "boolean-village": "bv", "function-scope-village": "fv",
        "loops-sequence-village": "lv",
        "dictionaries-sets-village": "dv",
        "classes-object-village": "cv",
        "oop-village": "ov",
    }.get(world.slug)
    intro_seen = _intro_seen(_profile(), village_intro_key) if village_intro_key else True
    boss_image = (mission_dialogue.DATA.get(world.slug) or {}).get("boss_image")
    return render_template(
        "student/world_detail.html", world=world, completed_ids=completed_ids, missions=missions,
        boss_image=boss_image,
        hero_tier=active_tier(_profile()), hero_level=_profile().level,
        intro_seen=intro_seen, village_intro_key=village_intro_key,
    )


@bp.route("/lessons/<int:lesson_id>")
@login_required
@student_required
def lesson_view(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    if lesson.world.mission_mode:
        mission = next((m for m in _mission_list(lesson.world) if m["lesson"].id == lesson.id), None)
        if mission and not mission["unlocked"]:
            flash("Finish the previous mission first.", "error")
            return redirect(url_for("student.world_detail", slug=lesson.world.slug))
    is_done = LessonCompletion.query.filter_by(user_id=current_user.id, lesson_id=lesson.id).first() is not None
    explanation_html = render_markdown(i18n.tr_markdown(lesson.explanation))
    return render_template(
        "student/lesson.html", lesson=lesson, is_done=is_done, explanation_html=explanation_html,
        **_mission_dialogue_ctx(lesson, md_autoplay="intro"),
    )


@bp.route("/lessons/<int:lesson_id>/complete", methods=["POST"])
@login_required
@student_required
def lesson_complete(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    already = LessonCompletion.query.filter_by(user_id=current_user.id, lesson_id=lesson.id).first()
    if already:
        flash("You already completed this lesson.", "info")
        return redirect(url_for("student.world_detail", slug=lesson.world.slug))

    db.session.add(LessonCompletion(user_id=current_user.id, lesson_id=lesson.id))
    events = award_xp_and_coins(_profile(), lesson.xp_reward, 5, reason=f"Lesson: {lesson.title}")
    mission_events = _bump_missions("lesson")
    newly_earned = check_and_award_achievements(_profile(), current_user.id)
    touch_streak(current_user.id)
    if not _safe_commit():
        flash("Your progress could not be saved. Please press Mark as Complete again.", "error")
        return redirect(url_for("student.lesson_view", lesson_id=lesson.id))

    flash(f"Lesson complete! +{lesson.xp_reward} XP", "success")
    for e in events:
        flash(f"LEVEL UP! You reached Level {e['level']} — {e['title']}", "levelup")
    for a in newly_earned:
        flash(f"Achievement Unlocked: {a.name}", "achievement")

    return redirect(url_for("student.world_detail", slug=lesson.world.slug))


QUIZ_QUESTIONS_PER_ATTEMPT = 4


def _pick_quiz_questions(quiz):
    """Random set of questions from the quiz's pool. Prefers questions the
    student did NOT just see, so a retake shows new questions."""
    pool = list(quiz.questions)
    n = min(QUIZ_QUESTIONS_PER_ATTEMPT, len(pool))
    last = set(session.get(f"quiz_last_{quiz.id}", []))
    fresh = [q for q in pool if q.id not in last]
    if len(fresh) >= n:
        picked = random.sample(fresh, n)
    else:
        rest = [q for q in pool if q.id in last]
        picked = fresh + random.sample(rest, n - len(fresh))
    random.shuffle(picked)
    return picked


@bp.route("/quizzes/<int:quiz_id>")
@login_required
@student_required
def quiz_take(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz.world.mission_mode:
        if quiz.lesson_id:
            lesson_done = LessonCompletion.query.filter_by(
                user_id=current_user.id, lesson_id=quiz.lesson_id
            ).first() is not None
            if not lesson_done:
                flash("Read that mission first before taking its quiz.", "error")
                return redirect(url_for("student.world_detail", slug=quiz.world.slug))
        mission = next((m for m in _mission_list(quiz.world) if m["quiz"] and m["quiz"].id == quiz.id), None)
        if mission and not mission["unlocked"]:
            flash("Finish the previous mission first.", "error")
            return redirect(url_for("student.world_detail", slug=quiz.world.slug))
    served = _pick_quiz_questions(quiz)
    session[f"quiz_served_{quiz.id}"] = [q.id for q in served]
    session[f"quiz_last_{quiz.id}"] = [q.id for q in served]
    questions = []
    for q in served:
        options = json.loads(q.options_json) if q.options_json else []
        if q.question_type != "true_false":
            random.shuffle(options)  # answer order changes on every attempt
        questions.append({"q": q, "options": options})
    return render_template("student/quiz.html", quiz=quiz, questions=questions)


@bp.route("/quizzes/<int:quiz_id>/submit", methods=["POST"])
@login_required
@student_required
def quiz_submit(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    correct = 0
    xp_earned = 0
    review = []

    # Grade exactly the questions this student was served (random sample).
    served_ids = session.pop(f"quiz_served_{quiz.id}", None)
    if served_ids:
        by_id = {q.id: q for q in quiz.questions}
        graded = [by_id[i] for i in served_ids if i in by_id]
    else:
        graded = [q for q in quiz.questions if f"question_{q.id}" in request.form] or list(quiz.questions)
    total = len(graded)

    for q in graded:
        answer = request.form.get(f"question_{q.id}", "").strip()
        is_correct = answer.strip().lower() == q.correct_answer.strip().lower()
        if is_correct:
            correct += 1
            xp_earned += q.xp_reward
            _profile().coins += q.coin_reward * boost_multiplier(_profile(), "coin")
        else:
            _profile().hp = max(0, _profile().hp - 1)
        review.append({"question": q, "your_answer": answer, "is_correct": is_correct})
        record_topic_result(current_user.id, quiz.world.topic, 1 if is_correct else 0, 1)

    score_percent = round((correct / total) * 100, 1) if total else 0
    attempt = QuizAttempt(
        user_id=current_user.id, quiz_id=quiz.id, score_percent=score_percent,
        correct_count=correct, total_count=total, xp_earned=xp_earned,
    )
    db.session.add(attempt)
    _profile().quizzes_completed += 1

    # Perfect-score bonus on top of the per-question XP
    if total and correct == total:
        xp_earned += int(round(xp_earned * current_app.config.get("QUIZ_PERFECT_BONUS", 0.25)))
    # Actually pay the XP (it used to be calculated and shown but never granted)
    xp_earned *= boost_multiplier(_profile(), "exp")
    attempt.xp_earned = xp_earned
    events = award_xp_and_coins(_profile(), xp_earned, 0, reason=f"Quiz: {quiz.title}", boost=False)
    mission_events = _bump_missions("quiz")
    if score_percent >= 80:
        mission_events += _bump_missions("quiz_score")
    newly_earned = check_and_award_achievements(_profile(), current_user.id)
    touch_streak(current_user.id)
    if not _safe_commit():
        flash("Your quiz result could not be saved. Please take the quiz again.", "error")
        return redirect(url_for("student.quiz_take", quiz_id=quiz.id))

    md_ctx = {}
    if quiz.lesson_id and score_percent >= 70:
        md_ctx = _mission_dialogue_ctx(quiz.lesson, md_autoplay="clear")
    return render_template(
        "student/quiz_result.html", quiz=quiz, review=review, score_percent=score_percent,
        correct=correct, total=total, xp_earned=xp_earned, newly_earned=newly_earned, **md_ctx,
    )


@bp.route("/practice")
@login_required
@student_required
def practice():
    """Free-form Python compiler — no challenge, no grading, just a place
    to run code and see the output in a terminal. Nothing is saved."""
    return render_template(
        "student/practice.html",
        problem_counts=practice_service.counts(),
        difficulty_labels=practice_service.DIFFICULTY_LABELS,
        difficulty_order=practice_service.DIFFICULTY_ORDER,
    )


@bp.route("/practice/start", methods=["POST"])
@login_required
@student_required
def practice_start():
    """Launches whatever code is in the practice compiler as a live
    process. Returns whatever it prints before it finishes or blocks on
    its first input() call."""
    code = request.form.get("code", "")
    try:
        result = interactive_service.start(current_user.id, code)
    except SecurityViolation as e:
        return jsonify({"ok": False, "error": str(e)})
    return jsonify({"ok": True, **result})


@bp.route("/practice/input", methods=["POST"])
@login_required
@student_required
def practice_input():
    """Sends one line the student typed straight into the terminal to
    their running program's stdin, and returns whatever it prints next."""
    text = request.form.get("text", "")
    result = interactive_service.send_input(current_user.id, text)
    if result.get("error"):
        return jsonify({"ok": False, "error": result["error"]})
    return jsonify({"ok": True, **result})


@bp.route("/practice/stop", methods=["POST"])
@login_required
@student_required
def practice_stop():
    """Kills the student's running practice program, if any (Reset button,
    or starting a fresh run)."""
    interactive_service.stop(current_user.id)
    return jsonify({"ok": True})


@bp.route("/practice/problem")
@login_required
@student_required
def practice_problem():
    """The Random Problem button: returns ONE random practice problem.
    ?difficulty=any|super_easy|easy|mid|hard  and  ?exclude=id1,id2 (ids the
    student already got this visit, so it doesn't repeat right away)."""
    difficulty = request.args.get("difficulty", "any")
    exclude = [x for x in request.args.get("exclude", "").split(",") if x]
    problem, cycle_reset = practice_service.pick_random(difficulty, exclude)
    return jsonify({"ok": True, "problem": problem, "cycle_reset": cycle_reset})


@bp.route("/practice/check", methods=["POST"])
@login_required
@student_required
def practice_check():
    """Checks the code in the practice compiler against the current random
    problem's tests (sample + hidden). Nothing is saved, no XP is given."""
    problem_id = request.form.get("problem_id", "")
    code = request.form.get("code", "")
    return jsonify(practice_service.check(problem_id, code))


def _exercise_locked_reason(challenge):
    """For a mission's code exercise: why the student can't open it yet (or None)."""
    if not challenge.lesson_id:
        return None
    world = challenge.world
    mission = next((m for m in _mission_list(world) if m["lesson"].id == challenge.lesson_id), None)
    if mission and not mission["unlocked"]:
        return "Finish the previous mission first."
    if mission and not mission["lesson_done"]:
        return "Read that mission first before starting its code exercise."
    return None


@bp.route("/challenges/<int:challenge_id>")
@login_required
@student_required
def challenge_view(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    reason = _exercise_locked_reason(challenge)
    if reason:
        flash(reason, "error")
        return redirect(url_for("student.world_detail", slug=challenge.world.slug))
    used_hint_ids = set()  # simplified: hints purchase tracked client-session-less for demo clarity
    last_submission = (
        Submission.query.filter_by(user_id=current_user.id, challenge_id=challenge.id)
        .order_by(Submission.submitted_at.desc())
        .first()
    )
    md_ctx = {}
    if challenge.lesson_id:
        md_ctx = _mission_dialogue_ctx(Lesson.query.get(challenge.lesson_id), md_autoplay="")
    # First visible test case's input, so the console can offer "Run with Sample Input".
    first_visible = next((tc for tc in challenge.test_cases if not tc.is_hidden and (tc.stdin_input or "").strip()), None)
    sample_input = first_visible.stdin_input if first_visible else None
    # Where the "Proceed" button goes once the exercise is solved: the next mission's
    # lesson, or back to the village (boss fight) when this was the last mission.
    next_mission_url = None
    next_mission_is_last = False
    if challenge.lesson_id and challenge.world.mission_mode:
        missions = _mission_list(challenge.world)
        idx = next((i for i, m in enumerate(missions) if m["lesson"].id == challenge.lesson_id), None)
        if idx is not None:
            if idx + 1 < len(missions):
                next_mission_url = url_for("student.lesson_view", lesson_id=missions[idx + 1]["lesson"].id)
            else:
                next_mission_url = url_for("student.world_detail", slug=challenge.world.slug)
                next_mission_is_last = True
    return render_template(
        "student/challenge.html", challenge=challenge, last_submission=last_submission,
        sample_input=sample_input, next_mission_url=next_mission_url,
        next_mission_is_last=next_mission_is_last, **md_ctx,
    )


@bp.route("/challenges/<int:challenge_id>/run", methods=["POST"])
@login_required
@student_required
def challenge_run(challenge_id):
    """Runs code against VISIBLE test cases only, without saving/awarding XP."""
    challenge = Challenge.query.get_or_404(challenge_id)
    if _exercise_locked_reason(challenge):
        return jsonify({"ok": False, "error": _exercise_locked_reason(challenge)})
    code = request.form.get("code", "")
    visible_cases = [tc for tc in challenge.test_cases if not tc.is_hidden]

    try:
        passed, total, results, error = run_against_test_cases(code, visible_cases, timeout=challenge.time_limit_seconds)
    except SecurityViolation as e:
        return jsonify({"ok": False, "error": str(e)})

    if error:
        return jsonify({"ok": False, "error": error})

    return jsonify({"ok": True, "passed": passed, "total": total, "results": results})


@bp.route("/challenges/<int:challenge_id>/submit", methods=["POST"])
@login_required
@student_required
def challenge_submit(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    if _exercise_locked_reason(challenge):
        return jsonify({"ok": False, "error": _exercise_locked_reason(challenge)})
    code = request.form.get("code", "")
    all_cases = list(challenge.test_cases)

    try:
        passed, total, results, error = run_against_test_cases(code, all_cases, timeout=challenge.time_limit_seconds)
    except SecurityViolation as e:
        error = str(e)
        passed, total, results = 0, len(all_cases), []

    is_success = total > 0 and passed == total
    xp_earned = challenge.xp_reward if is_success else 0

    submission = Submission(
        user_id=current_user.id, challenge_id=challenge.id, code=code,
        passed_count=passed, total_count=total, is_success=is_success,
        xp_earned=xp_earned, error_message=error,
    )
    db.session.add(submission)

    events = []
    newly_earned = []
    if is_success:
        events = award_xp_and_coins(_profile(), challenge.xp_reward, challenge.coin_reward,
                                     reason=f"Challenge: {challenge.title}")
        _profile().challenges_solved += 1
        record_topic_result(current_user.id, challenge.world.topic, 1, 1)
        if challenge.is_boss_challenge:
            _profile().bosses_defeated += 1
            notify(current_user.id, "BOSS DEFEATED!", f"{challenge.world.boss_name} has been defeated!",
                   category="boss")
        _bump_missions("challenge")
        newly_earned = check_and_award_achievements(_profile(), current_user.id)
        touch_streak(current_user.id)
    else:
        _profile().challenges_failed += 1
        record_topic_result(current_user.id, challenge.world.topic, 0, 1)
        if not error:
            _profile().hp = max(0, _profile().hp - 1)

    db.session.commit()

    return jsonify({
        "ok": True,
        "success": is_success,
        "passed": passed,
        "total": total,
        "results": results,
        "error": error,
        "xp_earned": xp_earned,
        "coins_earned": challenge.coin_reward if is_success else 0,
        "level_events": events,
        "achievements": [{"name": a.name, "description": a.description} for a in newly_earned],
        "is_boss": challenge.is_boss_challenge,
    })


@bp.route("/challenges/<int:challenge_id>/hint/<int:hint_id>", methods=["POST"])
@login_required
@student_required
def challenge_hint(challenge_id, hint_id):
    hint = Hint.query.filter_by(id=hint_id, challenge_id=challenge_id).first_or_404()
    profile = _profile()
    used_token = False
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    elif not spend_coins(profile, hint.coin_cost, reason=f"Hint for challenge #{challenge_id}"):
        return jsonify({"ok": False, "error": "Not enough coins."})
    db.session.commit()
    return jsonify({
        "ok": True,
        "content": hint.content,
        "coins": profile.coins,
        "used_token": used_token,
        "hint_tokens": profile.hint_tokens,
    })


# ---------------------------------------------------------------------------
# Shop — spend coins on consumables. Prices are set server-side so nothing
# in the client can be tampered with to buy things cheaper.
# ---------------------------------------------------------------------------
SHOP_ITEMS = {
    "life_potion": {
        "name": "Life Potion",
        "icon": "\U0001F9EA",
        "image": "images/items/life_potion.png",
        "price": 120,
        "desc": "Goes into your bag. Use it during a boss fight to fully restore your hearts.",
        "flavor": "Tastes like victory (and cherry syrup).",
    },
    "hint_potion": {
        "name": "Hint Potion",
        "icon": "\U0001F52E",
        "image": "images/items/hint_potion.png",
        "price": 60,
        "desc": "Grants 1 free Hint Token — use it for a challenge hint or a boss fight hint.",
        "flavor": "Whispers the answer... mostly.",
    },
    "exp_potion": {
        "name": "EXP Potion",
        "icon": "\u2728",
        "image": "images/items/exp_potion.png",
        "price": 200,
        "desc": "Instantly grants +50 XP straight to your bar.",
        "flavor": "Bottled experience. Side effects may include leveling up.",
    },
    "double_coins": {
        "name": "Double Coins (24 hours)",
        "icon": "\U0001FA99",
        "image": "",
        "price": 350,
        "desc": "Every coin you earn is doubled for 24 hours. Buying again adds another 24 hours.",
        "flavor": "Twice the shine, twice the jingle.",
    },
    "double_exp": {
        "name": "Double EXP (24 hours)",
        "icon": "\u26A1",
        "image": "",
        "price": 600,
        "desc": "Every XP you earn is doubled for 24 hours. Buying again adds another 24 hours.",
        "flavor": "Level up like the tutorial is on fast-forward.",
    },
}


@bp.route("/shop")
@login_required
@student_required
def shop():
    profile = _profile()
    hero_tier = active_tier(profile)
    vendor_name = "Angel & Elaiza"
    return render_template(
        "student/shop.html", items=SHOP_ITEMS,
        coin_boost_left=boost_seconds_left(profile, "coin"),
        exp_boost_left=boost_seconds_left(profile, "exp"),
        hero_level=profile.level, hero_tier=hero_tier, vendor_name=vendor_name,
    )


@bp.route("/shop/buy/<item_key>", methods=["POST"])
@login_required
@student_required
def shop_buy(item_key):
    item = SHOP_ITEMS.get(item_key)
    if not item:
        return jsonify({"ok": False, "error": "Unknown item."}), 404

    profile = _profile()
    if not spend_coins(profile, item["price"], reason=f"Shop: {item['name']}"):
        return jsonify({"ok": False, "error": "Not enough coins."})

    result_message = ""
    level_events = []
    if item_key == "life_potion":
        profile.life_potions = (profile.life_potions or 0) + 1
        result_message = f"You now have {profile.life_potions} Life Potion(s). Use one in a boss fight."
    elif item_key == "hint_potion":
        profile.hint_tokens = (profile.hint_tokens or 0) + 1
        result_message = f"You now have {profile.hint_tokens} Hint Token(s)."
    elif item_key == "exp_potion":
        level_events = award_xp_and_coins(profile, 50, 0, reason="Shop: EXP Potion", boost=False)
        result_message = "+50 XP absorbed!"
    elif item_key == "double_coins":
        add_boost_hour(profile, "coin")
        result_message = "Double Coins is active! Everything you earn is x2."
    elif item_key == "double_exp":
        add_boost_hour(profile, "exp")
        result_message = "Double EXP is active! Everything you earn is x2."

    db.session.commit()
    return jsonify({
        "ok": True,
        "message": result_message,
        "coins": profile.coins,
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "hint_tokens": profile.hint_tokens,
        "life_potions": profile.life_potions or 0,
        "xp": profile.xp,
        "level": profile.level,
        "level_events": level_events,
        "coin_boost_left": boost_seconds_left(profile, "coin"),
        "exp_boost_left": boost_seconds_left(profile, "exp"),
    })


# ---------------------------------------------------------------------------
# Boss fight — Variable and Datatype Village ("Report Card Printer")
# Unlocks once every mission in the world is finished. HP, hint tokens and
# coins are the student's real profile values; grading happens server-side
# in services/boss_service.py.
# ---------------------------------------------------------------------------
def _vv_boss_world():
    """Returns (world, unlocked) for the Variable and Datatype Village boss."""
    world = World.query.filter_by(slug=boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _vv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _award_boss_step(profile, payload, key, step, total_steps, boss_xp, boss_coins):
    """Pays a small EXP + coin reward the first time a boss-fight step is cleared.

    All steps together pay back as much as the boss's own win reward
    (boss_xp / boss_coins), so every step feels worth it. Each step pays once
    per student; replays and already-cleared steps give nothing."""
    reason = f"Boss step: {key}:{step}"
    if XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is not None:
        return []
    step_xp = max(5, int(round((boss_xp or 0) / total_steps)))
    step_coins = max(2, int(round((boss_coins or 0) / total_steps)))
    events = award_xp_and_coins(profile, step_xp, step_coins, reason=reason)
    payload["step_xp"] = step_xp * boost_multiplier(profile, "exp")
    payload["step_coins"] = step_coins * boost_multiplier(profile, "coin")
    payload["level_events"] = list(payload.get("level_events") or []) + events
    return events


def _vv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/variables-village/boss")
@login_required
@student_required
def boss_fight():
    world, unlocked = _vv_boss_world()
    if not unlocked:
        flash("Finish every mission in Variable and Datatype Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_vv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in boss_service.STEPS],
        state=_vv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/variables-village/boss/run", methods=["POST"])
@login_required
@student_required
def boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _vv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_vv_boss_state(profile)})

    graded = boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == boss_service.TOTAL_STEPS:
            reason = _vv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_vv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/variables-village/boss/hint", methods=["POST"])
@login_required
@student_required
def boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _vv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_vv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_vv_boss_state(profile)})


@bp.route("/worlds/variables-village/boss/heal", methods=["POST"])
@login_required
@student_required
def boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _vv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_vv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_vv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_vv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — String Village ("Employee Profile Generator")
# Same shape as the Variable and Datatype Village boss fight above; grading
# happens server-side in services/string_boss_service.py.
# ---------------------------------------------------------------------------
def _sv_boss_world():
    """Returns (world, unlocked) for the String Village boss."""
    world = World.query.filter_by(slug=string_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _sv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _sv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/string-village/boss")
@login_required
@student_required
def string_boss_fight():
    world, unlocked = _sv_boss_world()
    if not unlocked:
        flash("Finish every mission in String Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_sv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/string_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in string_boss_service.STEPS],
        state=_sv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/string-village/boss/run", methods=["POST"])
@login_required
@student_required
def string_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _sv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= string_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_sv_boss_state(profile)})

    graded = string_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, string_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == string_boss_service.TOTAL_STEPS:
            reason = _sv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_sv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/string-village/boss/hint", methods=["POST"])
@login_required
@student_required
def string_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _sv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = string_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_sv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_sv_boss_state(profile)})


@bp.route("/worlds/string-village/boss/heal", methods=["POST"])
@login_required
@student_required
def string_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _sv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_sv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_sv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_sv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — Numeric and Math Operation Village ("Bill Splitter")
# Same shape as the boss fights above; grading happens server-side in
# services/numeric_boss_service.py.
# ---------------------------------------------------------------------------
def _nv_boss_world():
    """Returns (world, unlocked) for the Numeric and Math Operation Village boss."""
    world = World.query.filter_by(slug=numeric_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _nv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _nv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/numeric-village/boss")
@login_required
@student_required
def numeric_boss_fight():
    world, unlocked = _nv_boss_world()
    if not unlocked:
        flash("Finish every mission in Numeric and Math Operation Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_nv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/numeric_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in numeric_boss_service.STEPS],
        state=_nv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/numeric-village/boss/run", methods=["POST"])
@login_required
@student_required
def numeric_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _nv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= numeric_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_nv_boss_state(profile)})

    graded = numeric_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, numeric_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == numeric_boss_service.TOTAL_STEPS:
            reason = _nv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_nv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/numeric-village/boss/hint", methods=["POST"])
@login_required
@student_required
def numeric_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _nv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = numeric_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_nv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_nv_boss_state(profile)})


@bp.route("/worlds/numeric-village/boss/heal", methods=["POST"])
@login_required
@student_required
def numeric_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _nv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_nv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_nv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_nv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — Boolean and Conditional Village ("The Logic Gateway")
# Same shape as the boss fights above; grading happens server-side in
# services/boolean_boss_service.py.
# ---------------------------------------------------------------------------
def _bv_boss_world():
    """Returns (world, unlocked) for the Boolean and Conditional Village boss."""
    world = World.query.filter_by(slug=boolean_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _bv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _bv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/boolean-village/boss")
@login_required
@student_required
def boolean_boss_fight():
    world, unlocked = _bv_boss_world()
    if not unlocked:
        flash("Finish every mission in Boolean and Conditional Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_bv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/boolean_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in boolean_boss_service.STEPS],
        state=_bv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/boolean-village/boss/run", methods=["POST"])
@login_required
@student_required
def boolean_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _bv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= boolean_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_bv_boss_state(profile)})

    graded = boolean_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, boolean_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == boolean_boss_service.TOTAL_STEPS:
            reason = _bv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_bv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/boolean-village/boss/hint", methods=["POST"])
@login_required
@student_required
def boolean_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _bv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = boolean_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_bv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_bv_boss_state(profile)})


@bp.route("/worlds/boolean-village/boss/heal", methods=["POST"])
@login_required
@student_required
def boolean_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _bv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_bv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_bv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_bv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — Function and Scope Village ("The Logic Gateway")
# Same shape as the boss fights above; grading happens server-side in
# services/function_scope_boss_service.py.
# ---------------------------------------------------------------------------
def _fv_boss_world():
    """Returns (world, unlocked) for the Function and Scope Village boss."""
    world = World.query.filter_by(slug=function_scope_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _fv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _fv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/function-scope-village/boss")
@login_required
@student_required
def function_scope_boss_fight():
    world, unlocked = _fv_boss_world()
    if not unlocked:
        flash("Finish every mission in Function and Scope Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_fv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/function_scope_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in function_scope_boss_service.STEPS],
        state=_fv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/function-scope-village/boss/run", methods=["POST"])
@login_required
@student_required
def function_scope_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _fv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= function_scope_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_fv_boss_state(profile)})

    graded = function_scope_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, function_scope_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == function_scope_boss_service.TOTAL_STEPS:
            reason = _fv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_fv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/function-scope-village/boss/hint", methods=["POST"])
@login_required
@student_required
def function_scope_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _fv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = function_scope_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_fv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_fv_boss_state(profile)})


@bp.route("/worlds/function-scope-village/boss/heal", methods=["POST"])
@login_required
@student_required
def function_scope_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _fv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_fv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_fv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_fv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — Loops and Sequence Village ("The Cogwheel Spire")
# Same shape as the boss fights above; grading happens server-side in
# services/loops_sequence_boss_service.py.
# ---------------------------------------------------------------------------
def _lv_boss_world():
    """Returns (world, unlocked) for the Loops and Sequence Village boss."""
    world = World.query.filter_by(slug=loops_sequence_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _lv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _lv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/loops-sequence-village/boss")
@login_required
@student_required
def loops_sequence_boss_fight():
    world, unlocked = _lv_boss_world()
    if not unlocked:
        flash("Finish every mission in Loops and Sequence Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_lv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/loops_sequence_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in loops_sequence_boss_service.STEPS],
        state=_lv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/loops-sequence-village/boss/run", methods=["POST"])
@login_required
@student_required
def loops_sequence_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _lv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= loops_sequence_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_lv_boss_state(profile)})

    graded = loops_sequence_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, loops_sequence_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == loops_sequence_boss_service.TOTAL_STEPS:
            reason = _lv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_lv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/loops-sequence-village/boss/hint", methods=["POST"])
@login_required
@student_required
def loops_sequence_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _lv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = loops_sequence_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_lv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_lv_boss_state(profile)})


@bp.route("/worlds/loops-sequence-village/boss/heal", methods=["POST"])
@login_required
@student_required
def loops_sequence_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _lv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_lv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_lv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_lv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — Dictionaries and Sets Village ("The Sky Archive")
# Same shape as the boss fights above; grading happens server-side in
# services/dictionaries_sets_boss_service.py.
# ---------------------------------------------------------------------------
def _dv_boss_world():
    """Returns (world, unlocked) for the Dictionaries and Sets Village boss."""
    world = World.query.filter_by(slug=dictionaries_sets_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _dv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _dv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/dictionaries-sets-village/boss")
@login_required
@student_required
def dictionaries_sets_boss_fight():
    world, unlocked = _dv_boss_world()
    if not unlocked:
        flash("Finish every mission in Dictionaries and Sets Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_dv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/dictionaries_sets_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in dictionaries_sets_boss_service.STEPS],
        state=_dv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/dictionaries-sets-village/boss/run", methods=["POST"])
@login_required
@student_required
def dictionaries_sets_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _dv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= dictionaries_sets_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_dv_boss_state(profile)})

    graded = dictionaries_sets_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, dictionaries_sets_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == dictionaries_sets_boss_service.TOTAL_STEPS:
            reason = _dv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_dv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/dictionaries-sets-village/boss/hint", methods=["POST"])
@login_required
@student_required
def dictionaries_sets_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _dv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = dictionaries_sets_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_dv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_dv_boss_state(profile)})


@bp.route("/worlds/dictionaries-sets-village/boss/heal", methods=["POST"])
@login_required
@student_required
def dictionaries_sets_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _dv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_dv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_dv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_dv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — Classes and Object Village ("Tiyangge sa Ulap")
# Same shape as the boss fights above; grading happens server-side in
# services/classes_object_boss_service.py.
# ---------------------------------------------------------------------------
def _cv_boss_world():
    """Returns (world, unlocked) for the Classes and Object Village boss."""
    world = World.query.filter_by(slug=classes_object_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _cv_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _cv_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/classes-object-village/boss")
@login_required
@student_required
def classes_object_boss_fight():
    world, unlocked = _cv_boss_world()
    if not unlocked:
        flash("Finish every mission in Classes and Object Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_cv_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/classes_object_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in classes_object_boss_service.STEPS],
        state=_cv_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/classes-object-village/boss/run", methods=["POST"])
@login_required
@student_required
def classes_object_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _cv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= classes_object_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_cv_boss_state(profile)})

    graded = classes_object_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, classes_object_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == classes_object_boss_service.TOTAL_STEPS:
            reason = _cv_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_cv_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/classes-object-village/boss/hint", methods=["POST"])
@login_required
@student_required
def classes_object_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _cv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = classes_object_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_cv_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_cv_boss_state(profile)})


@bp.route("/worlds/classes-object-village/boss/heal", methods=["POST"])
@login_required
@student_required
def classes_object_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _cv_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_cv_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_cv_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_cv_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss fight — OOP Village ("Arcane Nexus")
# Same shape as the boss fights above; grading happens server-side in
# services/oop_boss_service.py.
# ---------------------------------------------------------------------------
def _ov_boss_world():
    """Returns (world, unlocked) for the OOP Village boss."""
    world = World.query.filter_by(slug=oop_boss_service.WORLD_SLUG, is_published=True).first_or_404()
    missions = _mission_list(world) if world.mission_mode else []
    unlocked = bool(missions) and all(m["mission_complete"] for m in missions)
    return world, unlocked


def _ov_boss_reason(world):
    return f"Boss defeated: {world.boss_name}"


def _ov_boss_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/worlds/oop-village/boss")
@login_required
@student_required
def oop_boss_fight():
    world, unlocked = _ov_boss_world()
    if not unlocked:
        flash("Finish every mission in OOP Village to reach the boss.", "error")
        return redirect(url_for("student.world_detail", slug=world.slug))
    profile = _profile()
    already_defeated = XPTransaction.query.filter_by(
        user_id=current_user.id, reason=_ov_boss_reason(world)
    ).first() is not None
    return render_template(
        "student/oop_boss_fight.html",
        world=world,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in oop_boss_service.STEPS],
        state=_ov_boss_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=already_defeated,
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/worlds/oop-village/boss/run", methods=["POST"])
@login_required
@student_required
def oop_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats the boss and pays out the world's boss rewards — once."""
    world, unlocked = _ov_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= oop_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    code = str(data.get("code", ""))[:5000]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_ov_boss_state(profile)})

    graded = oop_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, world.topic, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, world.id, step, oop_boss_service.TOTAL_STEPS, world.boss_xp_reward, world.boss_coin_reward)
        if step == oop_boss_service.TOTAL_STEPS:
            reason = _ov_boss_reason(world)
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = world.boss_xp_reward if first_win else 0
            payload["boss_coins"] = world.boss_coin_reward if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, world.boss_xp_reward, world.boss_coin_reward, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "BOSS DEFEATED!", f"{world.boss_name} has been defeated!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_ov_boss_state(profile))
    return jsonify(payload)


@bp.route("/worlds/oop-village/boss/hint", methods=["POST"])
@login_required
@student_required
def oop_boss_hint():
    """Hint Potion: spends one Hint Token (or the potion's coin price if the
    student has none) and returns Russel's hint for the current step."""
    world, unlocked = _ov_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = oop_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    used_token = False
    price = SHOP_ITEMS["hint_potion"]["price"]
    if profile.hint_tokens and profile.hint_tokens > 0:
        profile.hint_tokens -= 1
        used_token = True
    else:
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_ov_boss_state(profile)})
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": used_token, **_ov_boss_state(profile)})


@bp.route("/worlds/oop-village/boss/heal", methods=["POST"])
@login_required
@student_required
def oop_boss_heal():
    """Life Potion: Mike the Great fully restores hearts for the shop price."""
    world, unlocked = _ov_boss_world()
    if not unlocked:
        return jsonify({"ok": False, "error": "The boss is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_ov_boss_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_ov_boss_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_ov_boss_state(profile)})


# ---------------------------------------------------------------------------
# Boss-fight progress (current step + code), saved on the account instead of
# only in the browser, so closing the browser / clearing data / switching
# device never sends a student back to step 1.
# The boss scripts keep calling localStorage; static/js-less shim below mirrors
# those keys to the database (see BOSS_PROGRESS_JS).
# ---------------------------------------------------------------------------
import re as _re
from models.boss_progress import BossProgress

_BOSS_KEY_RE = _re.compile(r"^pq_(boss_[a-z]{2}|final)_state_(\d+)$")

BOSS_PROGRESS_JS = r"""
(function () {
  "use strict";
  var SERVER = __DATA__;
  var RE = /^pq_(boss_[a-z]{2}|final)_state_\d+$/;
  var ls; try { ls = window.localStorage; ls.length; } catch (e) { return; }
  var S = Storage.prototype;
  var rawSet = window.__pqRawSet || S.setItem, rawRem = window.__pqRawRem || S.removeItem;
  window.__pqRawSet = rawSet; window.__pqRawRem = rawRem;
  var URL_ = "__URL__";
  var pending = {}, timer = null;
  function send(key, value) {
    try {
      fetch(URL_, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key: key, value: value }), credentials: "same-origin", keepalive: true });
    } catch (e) { /* offline: local copy still works */ }
  }
  function flush() {
    clearTimeout(timer); timer = null;
    Object.keys(pending).forEach(function (k) { send(k, pending[k]); delete pending[k]; });
  }
  function queue(k, v) { pending[k] = v; clearTimeout(timer); timer = setTimeout(flush, 400); }

  // 1) the account's saved progress wins over whatever the browser has
  Object.keys(SERVER).forEach(function (k) { if (RE.test(k)) rawSet.call(ls, k, SERVER[k]); });
  // 2) progress that only exists in this browser (saved before this feature) is uploaded once
  for (var i = 0; i < ls.length; i++) {
    var k = ls.key(i);
    if (RE.test(k) && !(k in SERVER)) send(k, ls.getItem(k));
  }
  // 3) from now on every save / clear is mirrored to the account
  if (!window.__pqBossProgressWrapped) {
    window.__pqBossProgressWrapped = true;
    S.setItem = function (k, v) { rawSet.apply(this, arguments); if (this === ls && RE.test(k)) queue(k, String(v)); };
    S.removeItem = function (k) { rawRem.apply(this, arguments); if (this === ls && RE.test(k)) queue(k, null); };
    window.addEventListener("pagehide", flush);
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") flush(); });
  }
})();
"""


@bp.route("/boss-progress.js")
@login_required
@student_required
def boss_progress_js():
    rows = BossProgress.query.filter_by(user_id=current_user.id).all()
    data = {r.key: r.value for r in rows}
    js = (BOSS_PROGRESS_JS
          .replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
          .replace("__URL__", url_for("student.boss_progress_save")))
    resp = current_app.response_class(js, mimetype="application/javascript")
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/boss-progress", methods=["POST"])
@login_required
@student_required
def boss_progress_save():
    data = request.get_json(silent=True) or {}
    key = str(data.get("key", ""))
    m = _BOSS_KEY_RE.match(key)
    if not m or int(m.group(2)) != current_user.id:
        return jsonify({"ok": False}), 400
    value = data.get("value")
    row = BossProgress.query.filter_by(user_id=current_user.id, key=key).first()
    if value is None:
        if row:
            db.session.delete(row)
    else:
        value = str(value)[:30000]
        if row:
            row.value = value
        else:
            db.session.add(BossProgress(user_id=current_user.id, key=key, value=value))
    db.session.commit()
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# FINAL BATTLE — "The Void Gate" against Fredd the Void-Eater, the Null Archmage.
# One 36-step hands-on project that mixes every village. It is not a village
# itself: it opens on the World Map once OOP Village (the last village, which
# can only be reached after every earlier village and boss) is complete.
# Grading happens server-side in services/final_boss_service.py.
# ---------------------------------------------------------------------------
def _fb_unlocked():
    oop = next((s for s in _world_status_list() if s["world"].slug == oop_boss_service.WORLD_SLUG), None)
    return bool(oop and oop["completed"])


def _fb_defeated():
    return XPTransaction.query.filter_by(
        user_id=current_user.id, reason=final_boss_service.BOSS_REASON
    ).first() is not None


def _fb_status():
    unlocked = _fb_unlocked()
    return {"unlocked": unlocked, "defeated": unlocked and _fb_defeated(),
            "boss_name": final_boss_service.BOSS_NAME}


def _fb_state(profile):
    return {
        "hp": profile.hp,
        "max_hp": profile.max_hp,
        "coins": profile.coins,
        "hint_tokens": profile.hint_tokens or 0,
        "life_potions": profile.life_potions or 0,
    }


@bp.route("/final-battle")
@login_required
@student_required
def final_boss_fight():
    # UI Editor preview is read-only, so let the admin open the page even if
    # the previewed student hasn't unlocked the Final Battle yet.
    if not _fb_unlocked() and not g.get("pq_preview"):
        flash("Finish every village and defeat all nine bosses to reach the Final Battle.", "error")
        return redirect(url_for("student.world_map"))
    profile = _profile()
    return render_template(
        "student/final_boss_fight.html",
        boss_name=final_boss_service.BOSS_NAME,
        steps=[{"blocks": [{"type": t, "text": x} for t, x in st["blocks"]]} for st in final_boss_service.STEPS],
        state=_fb_state(profile),
        hero_level=profile.level,
        hero_title=profile.title,
        hero_tier=active_tier(profile),
        already_defeated=_fb_defeated(),
        life_potion_price=SHOP_ITEMS["life_potion"]["price"],
        hint_potion_price=SHOP_ITEMS["hint_potion"]["price"],
    )


@bp.route("/final-battle/run", methods=["POST"])
@login_required
@student_required
def final_boss_run():
    """Runs + grades the student's code for the step they're on.

    A failed run (crash or unmet step) costs one heart. Clearing the last
    step defeats Fredd and pays out the boss rewards — once."""
    if not _fb_unlocked():
        return jsonify({"ok": False, "error": "The Final Battle is still locked."}), 403

    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    if not 1 <= step <= final_boss_service.TOTAL_STEPS:
        return jsonify({"ok": False, "error": "Bad request."}), 400
    # the project grows with every step, so this fight allows a longer file than the village bosses
    code = str(data.get("code", ""))[:final_boss_service.MAX_CODE_CHARS]

    profile = _profile()
    if profile.hp <= 0:
        return jsonify({"ok": False, "error": "no_hp", **_fb_state(profile)})

    graded = final_boss_service.grade_step(step, code)
    payload = {
        "ok": True,
        "passed": graded["passed"],
        "stdout": graded["stdout"],
        "stderr": graded["stderr"],
        "message": graded["message"],
        "step": step,
        "first_win": False,
        "level_events": [],
        "achievements": [],
    }

    if graded["counted"]:
        record_topic_result(current_user.id, final_boss_service.BOSS_TOPIC, 1 if graded["passed"] else 0, 1)

    if graded["passed"]:
        _award_boss_step(profile, payload, "final", step, final_boss_service.TOTAL_STEPS, final_boss_service.BOSS_XP, final_boss_service.BOSS_COINS)
        if step == final_boss_service.TOTAL_STEPS:
            reason = final_boss_service.BOSS_REASON
            first_win = XPTransaction.query.filter_by(user_id=current_user.id, reason=reason).first() is None
            payload["first_win"] = first_win
            payload["boss_xp"] = final_boss_service.BOSS_XP if first_win else 0
            payload["boss_coins"] = final_boss_service.BOSS_COINS if first_win else 0
            if first_win:
                events = award_xp_and_coins(profile, final_boss_service.BOSS_XP, final_boss_service.BOSS_COINS, reason=reason)
                profile.bosses_defeated += 1
                notify(current_user.id, "FINAL BOSS DEFEATED!",
                       f"{final_boss_service.BOSS_NAME} has been defeated and the Void Gate is sealed!", category="boss")
                _bump_missions("challenge")
                newly_earned = check_and_award_achievements(profile, current_user.id)
                payload["level_events"] = payload["level_events"] + events
                payload["achievements"] = [{"name": a.name, "description": a.description} for a in newly_earned]
            touch_streak(current_user.id)
    elif graded["counted"]:
        profile.hp = max(0, profile.hp - 1)

    db.session.commit()
    payload.update(_fb_state(profile))
    return jsonify(payload)


@bp.route("/final-battle/hint", methods=["POST"])
@login_required
@student_required
def final_boss_hint():
    """Hint Potion: spends one Hint Token and returns Russel's hint for the current step."""
    if not _fb_unlocked():
        return jsonify({"ok": False, "error": "The Final Battle is still locked."}), 403
    data = request.get_json(silent=True) or {}
    try:
        step = int(data.get("step"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Bad request."}), 400
    lines = final_boss_service.hint_for(step)
    if not lines:
        return jsonify({"ok": False, "error": "Bad request."}), 400

    profile = _profile()
    if not (profile.hint_tokens and profile.hint_tokens > 0):
        return jsonify({"ok": False, "error": "You have no Hint Potion. Buy one at the Shop first.",
                        **_fb_state(profile)})
    profile.hint_tokens -= 1
    db.session.commit()
    return jsonify({"ok": True, "lines": lines, "used_token": True, **_fb_state(profile)})


@bp.route("/final-battle/heal", methods=["POST"])
@login_required
@student_required
def final_boss_heal():
    """Life Potion: Mike the Great fully restores hearts."""
    if not _fb_unlocked():
        return jsonify({"ok": False, "error": "The Final Battle is still locked."}), 403
    profile = _profile()
    if profile.hp >= profile.max_hp:
        return jsonify({"ok": False, "error": "Your hearts are already full.", **_fb_state(profile)})
    if not (profile.life_potions and profile.life_potions > 0):
        return jsonify({"ok": False, "error": "You have no Life Potion. Buy one at the Shop first.",
                        **_fb_state(profile)})
    profile.life_potions -= 1
    profile.hp = profile.max_hp
    db.session.commit()
    return jsonify({"ok": True, **_fb_state(profile)})


@bp.route("/leaderboard")
@login_required
@student_required
def leaderboard():
    from models.user import User, StudentProfile
    scope = request.args.get("scope", "global")

    query = StudentProfile.query.join(User).filter(User.role == "student")
    profiles = query.order_by(StudentProfile.total_xp.desc()).limit(50).all()

    ranked = []
    my_rank = None
    for i, p in enumerate(profiles, start=1):
        ranked.append({"rank": i, "user": p.user, "profile": p})
        if p.user_id == current_user.id:
            my_rank = i

    return render_template("student/leaderboard.html", ranked=ranked, my_rank=my_rank, scope=scope)


@bp.route("/profile")
@login_required
@student_required
def profile():
    profile = _profile()
    achievements = StudentAchievement.query.filter_by(user_id=current_user.id).all()
    topic_breakdown = get_topic_breakdown(current_user.id)
    success_rate = 0
    total_attempts = profile.challenges_solved + profile.challenges_failed
    if total_attempts:
        success_rate = round((profile.challenges_solved / total_attempts) * 100, 1)

    return render_template(
        "student/profile.html", profile=profile, achievements=achievements,
        topic_breakdown=topic_breakdown, success_rate=success_rate,
        hero_tier=active_tier(profile), character_gallery=gallery_for_level(profile.level, profile.selected_hero),
        villages=_villages_for_user(current_user),
    )


_USERNAME_RE = re.compile(r"^[a-z0-9_.-]{3,30}$")


def _villages_for_user(user):
    """Active villages, plus the student's current one even if it was deactivated."""
    villages = Village.query.filter_by(is_active=True).order_by(Village.name).all()
    if user.village and user.village not in villages:
        villages.append(user.village)
        villages.sort(key=lambda v: v.name.lower())
    return villages


@bp.route("/profile/edit", methods=["POST"])
@login_required
@student_required
def edit_profile():
    """Change display name, username and village from the Profile page."""
    full_name = request.form.get("full_name", "").strip()
    username = request.form.get("username", "").strip().lower()
    village_id = request.form.get("village_id", type=int)
    villages = _villages_for_user(current_user)

    errors = []
    if not full_name:
        errors.append("Name can't be empty.")
    elif len(full_name) > 120:
        errors.append("Name is too long (max 120 characters).")
    if username != current_user.username:  # only validate when it actually changes
        if not _USERNAME_RE.match(username):
            errors.append("Username must be 3-30 characters: letters, numbers, dot, dash or underscore.")
        elif User.query.filter(User.username == username, User.id != current_user.id).first():
            errors.append("That username is already taken.")
    if villages:
        if not any(v.id == village_id for v in villages):
            errors.append("Please select a valid village.")
    else:
        village_id = current_user.village_id

    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("student.profile") + "#edit-profile")

    moved = village_id != current_user.village_id
    current_user.full_name = full_name
    current_user.username = username
    current_user.village_id = village_id
    try:
        db.session.commit()
        flash("Profile updated." + (" You moved to a new village." if moved else ""), "success")
    except Exception:
        db.session.rollback()
        flash("Could not save your profile. Please try again.", "error")
    return redirect(url_for("student.profile") + "#edit-profile")


@bp.route("/profile/password", methods=["POST"])
@login_required
@student_required
def change_password():
    """Change password from the Profile page (needs the current password)."""
    current = request.form.get("current_password", "")
    new = request.form.get("new_password", "")
    confirm = request.form.get("confirm_password", "")

    if not current_user.check_password(current):
        flash("Current password is incorrect.", "error")
    elif len(new) < 6:
        flash("New password must be at least 6 characters.", "error")
    elif new != confirm:
        flash("New passwords do not match.", "error")
    elif current == new:
        flash("New password must be different from the current one.", "error")
    else:
        current_user.set_password(new)
        try:
            db.session.commit()
            flash("Password changed.", "success")
        except Exception:
            db.session.rollback()
            flash("Could not change your password. Please try again.", "error")
    return redirect(url_for("student.profile") + "#edit-profile")


@bp.route("/profile/hero", methods=["POST"])
@login_required
@student_required
def select_hero():
    """Lets the student wear any hero look they have already unlocked."""
    profile = _profile()
    tier = tier_by_key(request.form.get("hero", ""))
    if not tier or profile.level < tier["min_level"]:
        flash("You haven't unlocked that hero yet.", "error")
        return redirect(url_for("student.profile"))
    profile.selected_hero = tier["key"]
    try:
        db.session.commit()
        flash(f"Now playing as {tier['name']}.", "success")
    except Exception:
        db.session.rollback()
        flash("Could not save your hero. Please try again.", "error")
    return redirect(url_for("student.profile"))


@bp.route("/analytics")
@login_required
@student_required
def analytics():
    topic_breakdown = get_topic_breakdown(current_user.id)
    recommendation = recommend_next_topic(current_user.id)
    recent_submissions = (
        Submission.query.filter_by(user_id=current_user.id)
        .order_by(Submission.submitted_at.desc()).limit(10).all()
    )
    recent_quizzes = (
        QuizAttempt.query.filter_by(user_id=current_user.id)
        .order_by(QuizAttempt.completed_at.desc()).limit(10).all()
    )
    return render_template(
        "student/analytics.html", topic_breakdown=topic_breakdown, recommendation=recommendation,
        recent_submissions=recent_submissions, recent_quizzes=recent_quizzes,
    )


@bp.route("/notifications")
@login_required
@student_required
def notifications():
    items = Notification.query.filter_by(user_id=current_user.id).order_by(
        Notification.created_at.desc()
    ).limit(50).all()
    for n in items:
        n.is_read = True
    db.session.commit()
    return render_template("student/notifications.html", items=items)


@bp.route("/settings", methods=["GET", "POST"])
@login_required
@student_required
def settings():
    if request.method == "POST":
        from services import i18n
        current_user.sound_enabled = request.form.get("sound_enabled") == "on"
        chosen = request.form.get("language", i18n.DEFAULT_LANG)
        current_user.language = chosen if chosen in i18n.LANGUAGES else i18n.DEFAULT_LANG
        db.session.commit()
        flash(i18n.t("settings.saved", current_user.language), "success")
        return redirect(url_for("student.settings"))
    return render_template("student/settings.html")
