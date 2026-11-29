import os
from dotenv import load_dotenv

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))


def _sqlite_path():
    """Path of the SQLite file. On Vercel the project folder is read-only, so the
    bundled database is copied once into /tmp (writable) and used from there.
    NOTE: /tmp is per-server-instance and is wiped on cold starts, so anything
    new saved on Vercel can disappear. Fine for a demo; use a hosted DB
    (DATABASE_URL) for real data. Locally this returns the normal path."""
    path = os.path.join(basedir, "database", "python_quest.db")
    if os.environ.get("VERCEL"):
        import shutil
        tmp = "/tmp/python_quest.db"
        if not os.path.exists(tmp):
            shutil.copyfile(path, tmp)
        return tmp
    return path


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    # Default: zero-setup local SQLite file (already seeded with all 10
    # worlds, lessons, quizzes, and challenges — no install needed, the
    # World Map has content the moment you run the app).
    #
    # Prefer MySQL via XAMPP instead? Make sure Apache + MySQL are running
    # in the XAMPP Control Panel and a `python_quest` database exists (see
    # database/schema.sql, then run `python database/seed.py`), then set
    # this in your .env file:
    #   DATABASE_URL=mysql+pymysql://root:@localhost:3306/python_quest
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{_sqlite_path()}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # SQLite only: wait up to 30s for a write lock instead of failing at once, so
    # several students saving progress at the same moment don't lose a save.
    if SQLALCHEMY_DATABASE_URI.startswith("sqlite"):
        SQLALCHEMY_ENGINE_OPTIONS = {"connect_args": {"timeout": 30}}
    else:
        # Remote MySQL (TiDB Cloud etc.) used from serverless: keep the pool tiny,
        # and drop dead connections instead of failing on them.
        SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280,
                                     "pool_size": 2, "max_overflow": 2}
        # TiDB Cloud / most hosted MySQL require TLS. Set DB_SSL=1 to turn it on.
        if os.environ.get("DB_SSL", "0") == "1":
            import certifi
            SQLALCHEMY_ENGINE_OPTIONS["connect_args"] = {"ssl": {"ca": certifi.where()}}

    # XP required to go from level N to N+1 = LEVEL_BASE_XP * N ** LEVEL_XP_EXPONENT
    # (was 48 * N^1.5; now 40 * N^1.4, a balanced ~1.7x faster overall)
    LEVEL_BASE_XP = 40
    LEVEL_XP_EXPONENT = 1.4
    # Extra XP (as a fraction of the quiz XP) for a perfect quiz score
    QUIZ_PERFECT_BONUS = 0.25

    # Coding-challenge sandbox limits
    CODE_EXEC_TIMEOUT_SECONDS = 5
    CODE_EXEC_MAX_OUTPUT_CHARS = 4000

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # ---- Gmail 2-step verification (sign up only) -------------------------
    # The app logs in to Gmail's SMTP server with a Gmail address + an
    # "App Password" (NOT the normal Gmail password) and emails the 6-digit
    # code from there. Put both values in your .env file.
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587  # STARTTLS
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_APP_PASSWORD = os.environ.get("MAIL_APP_PASSWORD", "").replace(" ", "")
    MAIL_SENDER_NAME = "Python Quest"

    # Only accept @gmail.com addresses at sign up. Set to False to allow any email.
    REQUIRE_GMAIL_ONLY = True
    VERIFICATION_CODE_EXPIRY_MINUTES = 10
    VERIFICATION_MAX_ATTEMPTS = 5
    VERIFICATION_RESEND_SECONDS = 60
