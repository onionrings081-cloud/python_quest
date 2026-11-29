from models import db
from models.achievement import Achievement, StudentAchievement
from models.lesson import LessonCompletion
from models.challenge import Submission, Challenge
from models.quiz import QuizAttempt
from models.world import World
from services.xp_service import notify


def _boss_defeated_for_topic(uid, topic):
    return (
        Submission.query.join(Challenge)
        .join(World)
        .filter(
            Submission.user_id == uid,
            Submission.is_success.is_(True),
            Challenge.is_boss_challenge.is_(True),
            World.topic == topic,
        )
        .count()
        >= 1
    )


def _debug_challenges_solved(uid):
    return (
        Submission.query.join(Challenge)
        .join(World)
        .filter(Submission.user_id == uid, Submission.is_success.is_(True), World.topic == "debugging")
        .count()
    )


# code -> condition function(profile, user_id) -> bool
CONDITIONS = {
    "first_steps": lambda profile, uid: LessonCompletion.query.filter_by(user_id=uid).count() >= 1,
    "code_warrior": lambda profile, uid: Submission.query.filter_by(user_id=uid, is_success=True).count() >= 10,
    "loop_slayer": lambda profile, uid: _boss_defeated_for_topic(uid, "loops"),
    "bug_hunter": lambda profile, uid: _debug_challenges_solved(uid) >= 10,
    "python_master": lambda profile, uid: profile.level >= 10,
    "perfect_score": lambda profile, uid: QuizAttempt.query.filter_by(
        user_id=uid, score_percent=100
    ).count() >= 1,
    "speed_coder": lambda profile, uid: Submission.query.filter_by(user_id=uid, is_success=True).count() >= 1,
}


def check_and_award_achievements(profile, user_id):
    """Checks all achievement conditions and awards any newly earned ones.

    Returns the list of newly-earned Achievement objects.
    """
    already = {
        row.achievement_id
        for row in StudentAchievement.query.filter_by(user_id=user_id).all()
    }
    newly_earned = []

    for achievement in Achievement.query.all():
        if achievement.id in already:
            continue
        condition = CONDITIONS.get(achievement.code)
        if condition and condition(profile, user_id):
            db.session.add(StudentAchievement(user_id=user_id, achievement_id=achievement.id))
            profile.coins += achievement.coin_reward or 0
            notify(
                user_id,
                "Achievement Unlocked!",
                f"{achievement.name} — {achievement.description}",
                category="achievement",
            )
            newly_earned.append(achievement)

    return newly_earned
