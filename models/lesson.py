from datetime import datetime
from . import db


class Lesson(db.Model):
    __tablename__ = "lessons"

    id = db.Column(db.Integer, primary_key=True)
    world_id = db.Column(db.Integer, db.ForeignKey("worlds.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    explanation = db.Column(db.Text, nullable=False)
    code_example = db.Column(db.Text)
    expected_output = db.Column(db.Text)
    mini_challenge = db.Column(db.Text)
    order_index = db.Column(db.Integer, default=0)
    xp_reward = db.Column(db.Integer, default=30)
    is_published = db.Column(db.Boolean, default=True)

    completions = db.relationship("LessonCompletion", backref="lesson", cascade="all, delete-orphan")


class LessonCompletion(db.Model):
    __tablename__ = "lesson_completions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey("lessons.id"), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson"),)
