from datetime import datetime, date
from . import db


class CustomDailyQuizQuestion(db.Model):
    """Daily Quiz questions added by an admin through the admin panel.

    These sit alongside the built-in pool in services/daily_quiz_bank.py.
    services/daily_quiz_service.py merges the two at runtime so an added
    question shows up in the normal 5-a-day rotation right away, using the
    same id/topic scheme as the built-in bank (see that file's docstring),
    but prefixed with "ADM" + this row's id so it can never collide with a
    built-in id.
    """
    __tablename__ = "custom_daily_quiz_questions"

    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(30), nullable=False)          # e.g. "loops"
    topic_label = db.Column(db.String(50), nullable=False)    # e.g. "Loops"
    diff = db.Column(db.String(10), nullable=False)           # easy|medium|hard
    question = db.Column(db.Text, nullable=False)
    code = db.Column(db.Text)
    correct = db.Column(db.String(255), nullable=False)
    wrong_json = db.Column(db.Text, nullable=False)           # JSON list of 3 wrong answers
    why = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def bank_id(self):
        return f"ADM{self.id:03d}"


class DailyQuizAnswer(db.Model):
    """One row per student, per day, per question slot (1..5).

    The row is created the first time the student opens the dashboard that
    day — it pins WHICH question they got and in WHAT option order, so
    refreshing the page never re-rolls the quiz. It is filled in when they
    answer. The questions themselves live in services/daily_quiz_bank.py.
    """
    __tablename__ = "daily_quiz_answers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quiz_date = db.Column(db.Date, nullable=False, default=date.today)
    slot = db.Column(db.Integer, nullable=False)              # 1..5
    question_key = db.Column(db.String(20), nullable=False)   # e.g. "LOP07"
    options_json = db.Column(db.Text, nullable=False)         # shuffled option texts

    chosen_index = db.Column(db.Integer)                      # NULL until answered
    is_correct = db.Column(db.Boolean)
    xp_earned = db.Column(db.Integer, default=0)
    coins_earned = db.Column(db.Integer, default=0)
    answered_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("user_id", "quiz_date", "slot", name="uq_dq_user_date_slot"),
        db.UniqueConstraint("user_id", "quiz_date", "question_key", name="uq_dq_user_date_question"),
        db.Index("ix_dq_user_date", "user_id", "quiz_date"),
    )
