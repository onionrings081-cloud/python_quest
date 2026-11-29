from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from . import db


class Village(db.Model):
    """A section/village that students belong to (chosen at sign up).

    Admins manage these under Admin > Student Management > Manage Villages
    so large groups of students stay organized. Kept in this file so it is
    always loaded together with User (no extra import needed in
    models/__init__.py).
    """
    __tablename__ = "villages"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Village {self.name}>"


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # student | admin
    is_active_account = db.Column(db.Boolean, default=True)
    theme_preference = db.Column(db.String(10), default="dark")  # dark | light
    sound_enabled = db.Column(db.Boolean, default=True)
    language = db.Column(db.String(5), default="en")  # en | tl | zh
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Which village/section the student belongs to (NULL = Unassigned)
    village_id = db.Column(db.Integer, db.ForeignKey("villages.id"), nullable=True, index=True)

    village = db.relationship("Village", backref="members")
    profile = db.relationship(
        "StudentProfile", backref="user", uselist=False, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == "admin"

    # Flask-Login uses is_active internally; we rename our own field to
    # avoid clashing with UserMixin's default `is_active` property.
    @property
    def is_active(self):
        return self.is_active_account

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


LEVEL_TITLES = {
    1: "Python Rookie",
    2: "Code Beginner",
    3: "Logic Explorer",
    4: "Loop Warrior",
    5: "List Master",
    6: "Function Apprentice",
    7: "Debug Hunter",
    8: "Python Apprentice",
    9: "Code Knight",
    10: "Python Master",
}


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)

    level = db.Column(db.Integer, default=1)
    xp = db.Column(db.Integer, default=0)  # total lifetime XP earned within current level
    total_xp = db.Column(db.Integer, default=0)  # lifetime XP ever earned
    coins = db.Column(db.Integer, default=100)
    hp = db.Column(db.Integer, default=5)
    max_hp = db.Column(db.Integer, default=5)
    hint_tokens = db.Column(db.Integer, default=0)
    life_potions = db.Column(db.Integer, default=0)
    # Daily login reward: last claimed day of the 7-day cycle (0 = none yet)
    # and the calendar date it was claimed on (one claim per day).
    login_day = db.Column(db.Integer, default=0)
    last_login_claim = db.Column(db.Date, nullable=True)
    # Shop boosts: Double Coins / Double EXP stay active until these UTC times.
    coin_boost_until = db.Column(db.DateTime, nullable=True)
    exp_boost_until = db.Column(db.DateTime, nullable=True)
    # Comma-separated keys of intro cutscenes this account has already seen
    # (e.g. "worldmap,vv"). Server-side so a fresh account always gets the
    # cutscenes even if the browser has old localStorage flags from a
    # previous test account (localStorage is still used too, as a fast
    # first check, but this column is the source of truth).
    seen_intros = db.Column(db.String(200), default="")
    avatar = db.Column(db.String(50), default="wizard")
    # Which hero look (CHARACTER_TIERS key, e.g. "tier3") the student chose to
    # wear. NULL = automatic: use the hero that matches their current level.
    selected_hero = db.Column(db.String(20), nullable=True)
    current_world_id = db.Column(db.Integer, db.ForeignKey("worlds.id"), nullable=True)

    # ---- First-time onboarding (cinematic intro + Mike the Great tutorial) ----
    # Authoritative, per-account state. The column defaults say "already done"
    # on purpose: every account that exists before this feature (and any account
    # created outside the sign-up flow, e.g. seed/demo data) is treated as
    # onboarded. Only auth.verify() flips a brand-new account to "not done".
    has_completed_intro = db.Column(db.Boolean, default=True)
    has_completed_tutorial = db.Column(db.Boolean, default=True)
    has_completed_onboarding = db.Column(db.Boolean, default=True)
    display_nickname = db.Column(db.String(30), nullable=True)  # NEVER used for login
    onboarding_completed_at = db.Column(db.DateTime, nullable=True)
    # Where a not-yet-finished account resumes: intro | tutorial | tour | profile | complete | done
    onboarding_stage = db.Column(db.String(12), default="done")
    onboarding_step = db.Column(db.Integer, default=0)  # step inside the tutorial/tour stage

    challenges_solved = db.Column(db.Integer, default=0)
    challenges_failed = db.Column(db.Integer, default=0)
    quizzes_completed = db.Column(db.Integer, default=0)
    bosses_defeated = db.Column(db.Integer, default=0)

    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def title(self):
        return LEVEL_TITLES.get(self.level, "Python Grandmaster")

    def __repr__(self):
        return f"<StudentProfile user={self.user_id} lvl={self.level} xp={self.xp}>"


class PendingSignup(db.Model):
    """A sign up that has been submitted but not yet verified by email code.

    The real User row is only created after the correct code is entered, so
    nobody can register with an email address they don't own. The code is
    stored hashed and lives on the server (not in the browser cookie), so it
    can't be read or brute-forced offline.
    """
    __tablename__ = "pending_signups"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(64), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    village_id = db.Column(db.Integer, nullable=True)  # village picked at sign up
    code_hash = db.Column(db.String(64), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    attempts = db.Column(db.Integer, default=0)
    last_sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)