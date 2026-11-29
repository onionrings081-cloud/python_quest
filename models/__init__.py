from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access Python Quest."
login_manager.login_message_category = "info"

# Import models so they register with SQLAlchemy metadata when this
# package is imported (models/__init__.py is the single source of truth).
from .user import User, StudentProfile, PendingSignup  # noqa: E402,F401
from .world import World  # noqa: E402,F401
from .lesson import Lesson, LessonCompletion  # noqa: E402,F401
from .quiz import Quiz, QuizQuestion, QuizAttempt  # noqa: E402,F401
from .challenge import Challenge, TestCase, Submission, Hint  # noqa: E402,F401
from .achievement import Achievement, StudentAchievement  # noqa: E402,F401
from .daily_quiz import DailyQuizAnswer, CustomDailyQuizQuestion  # noqa: E402,F401
from .progress import (  # noqa: E402,F401
    Mission,
    StudentMission,
    Notification,
    Announcement,
    XPTransaction,
    CoinTransaction,
    TopicPerformance,
    Streak,
    AdminActivityLog,
)
from .ui_layout import UILayout  # noqa: E402,F401
from .boss_progress import BossProgress  # noqa: E402,F401


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
