from datetime import datetime
from . import db


class Quiz(db.Model):
    __tablename__ = "quizzes"

    id = db.Column(db.Integer, primary_key=True)
    world_id = db.Column(db.Integer, db.ForeignKey("worlds.id"), nullable=False)
    # Set only for worlds using mission_mode: this quiz belongs to one
    # specific mission/lesson, so it can be locked until that lesson is read.
    lesson_id = db.Column(db.Integer, db.ForeignKey("lessons.id"), nullable=True)
    title = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(20), default="easy")  # easy | medium | hard
    is_published = db.Column(db.Boolean, default=True)

    lesson = db.relationship("Lesson")
    questions = db.relationship(
        "QuizQuestion", backref="quiz", cascade="all, delete-orphan", order_by="QuizQuestion.order_index"
    )


class QuizQuestion(db.Model):
    __tablename__ = "quiz_questions"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    question_type = db.Column(db.String(30), default="multiple_choice")
    prompt = db.Column(db.Text, nullable=False)
    code_snippet = db.Column(db.Text)
    options_json = db.Column(db.Text)  # JSON encoded list of options
    correct_answer = db.Column(db.String(255), nullable=False)
    explanation = db.Column(db.Text)
    xp_reward = db.Column(db.Integer, default=50)
    coin_reward = db.Column(db.Integer, default=10)
    order_index = db.Column(db.Integer, default=0)


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    score_percent = db.Column(db.Float, default=0)
    correct_count = db.Column(db.Integer, default=0)
    total_count = db.Column(db.Integer, default=0)
    xp_earned = db.Column(db.Integer, default=0)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    quiz = db.relationship("Quiz")
