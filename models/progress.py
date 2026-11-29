from datetime import datetime, date
from . import db


class Mission(db.Model):
    __tablename__ = "missions"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    mission_type = db.Column(db.String(30), default="daily")  # daily
    target_count = db.Column(db.Integer, default=1)
    action_type = db.Column(db.String(30), default="lesson")  # lesson|challenge|quiz|quiz_score
    xp_reward = db.Column(db.Integer, default=50)
    is_active = db.Column(db.Boolean, default=True)


class StudentMission(db.Model):
    __tablename__ = "student_missions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    mission_id = db.Column(db.Integer, db.ForeignKey("missions.id"), nullable=False)
    progress_count = db.Column(db.Integer, default=0)
    is_completed = db.Column(db.Boolean, default=False)
    mission_date = db.Column(db.Date, default=date.today)

    mission = db.relationship("Mission")

    __table_args__ = (
        db.UniqueConstraint("user_id", "mission_id", "mission_date", name="uq_user_mission_date"),
    )


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text)
    category = db.Column(db.String(30), default="info")
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Announcement(db.Model):
    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))


class XPTransaction(db.Model):
    __tablename__ = "xp_transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(150))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class CoinTransaction(db.Model):
    __tablename__ = "coin_transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)  # positive = earn, negative = spend
    reason = db.Column(db.String(150))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class TopicPerformance(db.Model):
    """Tracks per-topic mastery percent, used by the recommendation engine."""
    __tablename__ = "topic_performance"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    topic = db.Column(db.String(50), nullable=False)
    correct_points = db.Column(db.Float, default=0)
    total_points = db.Column(db.Float, default=0)

    __table_args__ = (db.UniqueConstraint("user_id", "topic", name="uq_user_topic"),)

    @property
    def percent(self):
        if self.total_points == 0:
            return 0
        return round((self.correct_points / self.total_points) * 100, 1)


class Streak(db.Model):
    __tablename__ = "streaks"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    current_streak = db.Column(db.Integer, default=0)
    longest_streak = db.Column(db.Integer, default=0)
    last_activity_date = db.Column(db.Date)


class AdminActivityLog(db.Model):
    """Audit trail of admin actions that changed something a student sees or
    owns — student accounts/progress, worlds, lessons, quizzes, daily-quiz
    questions, challenges, and announcements. Populated only by real admin
    actions (see services/admin_activity_service.py) — never seeded/faked —
    so it's always an accurate record of what actually changed in the
    student portal, and by whom.
    """
    __tablename__ = "admin_activity_log"

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    admin_name = db.Column(db.String(120), nullable=False)  # snapshot: survives admin account deletion
    action = db.Column(db.String(200), nullable=False)  # human-readable summary, e.g. "Reset password"
    target_type = db.Column(db.String(30))  # student | world | lesson | quiz | daily_quiz | challenge | announcement
    target_name = db.Column(db.String(200))
    detail = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
