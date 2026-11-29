from datetime import datetime
from . import db


class Challenge(db.Model):
    __tablename__ = "coding_challenges"

    id = db.Column(db.Integer, primary_key=True)
    world_id = db.Column(db.Integer, db.ForeignKey("worlds.id"), nullable=False)
    # Set only for a mission's code exercise (mission_mode worlds): the exercise
    # belongs to that mission/lesson and replaces the quiz for it.
    lesson_id = db.Column(db.Integer, db.ForeignKey("lessons.id"), nullable=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), default="easy")  # easy | medium | hard | boss
    starter_code = db.Column(db.Text, default="")
    xp_reward = db.Column(db.Integer, default=50)
    coin_reward = db.Column(db.Integer, default=10)
    time_limit_seconds = db.Column(db.Integer, default=5)
    is_boss_challenge = db.Column(db.Boolean, default=False)
    order_index = db.Column(db.Integer, default=0)
    is_published = db.Column(db.Boolean, default=True)

    test_cases = db.relationship("TestCase", backref="challenge", cascade="all, delete-orphan")
    hints = db.relationship(
        "Hint", backref="challenge", cascade="all, delete-orphan", order_by="Hint.order_index"
    )
    submissions = db.relationship("Submission", backref="challenge", cascade="all, delete-orphan")

    @staticmethod
    def xp_for_difficulty(difficulty):
        return {"easy": 50, "medium": 100, "hard": 200, "boss": 500}.get(difficulty, 50)


class TestCase(db.Model):
    __tablename__ = "test_cases"

    id = db.Column(db.Integer, primary_key=True)
    challenge_id = db.Column(db.Integer, db.ForeignKey("coding_challenges.id"), nullable=False)
    stdin_input = db.Column(db.Text, default="")
    expected_output = db.Column(db.Text, nullable=False)
    is_hidden = db.Column(db.Boolean, default=False)
    order_index = db.Column(db.Integer, default=0)


class Hint(db.Model):
    __tablename__ = "hints"

    id = db.Column(db.Integer, primary_key=True)
    challenge_id = db.Column(db.Integer, db.ForeignKey("coding_challenges.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    coin_cost = db.Column(db.Integer, default=10)
    order_index = db.Column(db.Integer, default=0)


class Submission(db.Model):
    __tablename__ = "coding_submissions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    challenge_id = db.Column(db.Integer, db.ForeignKey("coding_challenges.id"), nullable=False)
    code = db.Column(db.Text, nullable=False)
    passed_count = db.Column(db.Integer, default=0)
    total_count = db.Column(db.Integer, default=0)
    is_success = db.Column(db.Boolean, default=False)
    xp_earned = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)


class StudentHintUsage(db.Model):
    __tablename__ = "student_hint_usage"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    hint_id = db.Column(db.Integer, db.ForeignKey("hints.id"), nullable=False)
    used_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint("user_id", "hint_id", name="uq_user_hint"),)
