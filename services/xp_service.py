from datetime import date, datetime, timedelta
from models import db
from models.progress import CoinTransaction, TopicPerformance, Streak, Notification
from services.level_service import apply_xp


# How long one purchase of Double Coins / Double EXP lasts (shop price is set in routes/student.py).
BOOST_HOURS = 24


def boost_multiplier(profile, kind):
    """2 while the shop's Double Coins ("coin") / Double EXP ("exp") boost is active, else 1."""
    until = getattr(profile, "coin_boost_until" if kind == "coin" else "exp_boost_until", None)
    return 2 if until and until > datetime.utcnow() else 1


def boost_seconds_left(profile, kind):
    until = getattr(profile, "coin_boost_until" if kind == "coin" else "exp_boost_until", None)
    if not until:
        return 0
    return max(0, int((until - datetime.utcnow()).total_seconds()))


def add_boost_hour(profile, kind, hours=BOOST_HOURS):
    """Adds time to a boost (stacks on top of any time that is still left)."""
    attr = "coin_boost_until" if kind == "coin" else "exp_boost_until"
    now = datetime.utcnow()
    current = getattr(profile, attr, None)
    start = current if current and current > now else now
    setattr(profile, attr, start + timedelta(hours=hours))


def award_xp_and_coins(profile, xp, coins, reason="", boost=True):
    """boost=False skips the Double Coins/EXP boost (admin level-ups, fixed-amount
    items and the daily login reward are never doubled)."""
    if boost:
        xp = xp * boost_multiplier(profile, "exp") if xp else xp
        coins = coins * boost_multiplier(profile, "coin") if coins else coins
    events = apply_xp(profile, xp, db, reason=reason) if xp else []
    if coins:
        profile.coins += coins
        db.session.add(CoinTransaction(user_id=profile.user_id, amount=coins, reason=reason))
    return events


def spend_coins(profile, amount, reason=""):
    if profile.coins < amount:
        return False
    profile.coins -= amount
    db.session.add(CoinTransaction(user_id=profile.user_id, amount=-amount, reason=reason))
    return True


def record_topic_result(user_id, topic, correct_points, total_points):
    row = TopicPerformance.query.filter_by(user_id=user_id, topic=topic).first()
    if not row:
        row = TopicPerformance(user_id=user_id, topic=topic, correct_points=0, total_points=0)
        db.session.add(row)
    row.correct_points += correct_points
    row.total_points += total_points


def notify(user_id, title, message, category="info"):
    db.session.add(Notification(user_id=user_id, title=title, message=message, category=category))


def touch_streak(user_id):
    """Call once per day a student does any learning activity."""
    streak = Streak.query.filter_by(user_id=user_id).first()
    today = date.today()
    if not streak:
        streak = Streak(user_id=user_id, current_streak=1, longest_streak=1, last_activity_date=today)
        db.session.add(streak)
        return streak

    if streak.last_activity_date == today:
        return streak  # already counted today

    if streak.last_activity_date == today - timedelta(days=1):
        streak.current_streak += 1
    else:
        streak.current_streak = 1

    streak.longest_streak = max(streak.longest_streak, streak.current_streak)
    streak.last_activity_date = today
    return streak
