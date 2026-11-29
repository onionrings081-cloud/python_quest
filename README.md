# 🐍 Python Quest

**An RPG-style Python programming learning and coding-challenge platform.**

Learn Python → Complete Challenges → Earn XP → Level Up → Unlock Worlds → Defeat Bosses → Master Python.

Built with **Flask, SQLAlchemy, Flask-Login, and Jinja2**. Ships with SQLite by default (zero setup) and can be pointed at **MySQL/XAMPP** with one environment variable.

---

## ✨ Features

- **Role-based auth** (Student / Admin) with hashed passwords, session protection, and route-level authorization decorators.
- **Player progression**: XP, coin economy, HP, streaks, and 10 named levels (Python Rookie → Python Master).
- **Python World Map**: sequential worlds (Variable and Datatype Village → Condition Castle → Loop Dungeon → List Mountain → Function Tower), each unlocking after the previous is completed.
- **Lessons** with explanations, code examples, expected output, and a "mark complete" flow that awards real XP.
- **Quiz engine**: multiple choice, true/false, identification, and code-output questions, graded server-side, with XP/coins and HP loss on wrong answers.
- **Coding challenges with a real, sandboxed Python execution engine** — no faking. Submissions run in an isolated subprocess with:
  - A static denylist scan (blocks `os`, `sys`, `subprocess`, `socket`, `open`, `eval`, `exec`, `__import__`, etc.) *before* anything executes
  - A dedicated OS process (never the Flask process, never `shell=True`)
  - Hard wall-clock timeout per run
  - POSIX resource limits (CPU time, memory, file count, no forking) via `resource.setrlimit`
  - A scrubbed environment and a disposable temp working directory
- **Test-case engine** — visible + hidden test cases per challenge, `X / Y tests passed` reporting.
- **Hint system** — hints cost coins, configurable per-hint by the admin.
- **Boss battles** — special high-value challenges per world (e.g. "Defeat the Loop Monster").
- **Daily missions** that reset each day and track per-student progress.
- **Achievements** — real, condition-based (checked against actual DB state, not hardcoded).
- **Leaderboard** ranked by total XP.
- **Student profile** with coding stats, quiz stats, and achievement badges.
- **Progress analytics** — per-topic mastery percentages computed from real quiz/challenge history.
- **Recommendation engine** — suggests the next topic to practice based on the student's actual weakest topic.
- **Admin dashboard** — real aggregate stats (total/active students, challenges completed, average score), topic performance across all students, world completion rates, top students.
- **Admin content management** — full CRUD for Worlds, Lessons, Quizzes (+ questions), Coding Challenges (+ test cases + hints).
- **Student management** — search, view profile/progress, activate/deactivate, reset password (never shows plaintext passwords).
- **Announcements** — admin broadcasts create a notification for every student.
- **Printable student reports**.
- **Dark / Light theme system**, synced across the whole app and persisted to the user's account + a cookie.
- **Responsive layout** with a collapsible sidebar on mobile.
- **Friendly error pages** for 400/401/403/404/500 — no raw tracebacks shown to users.

---

## 🛠 Technology Stack

- **Backend**: Python, Flask, Flask-SQLAlchemy, Flask-Login, Werkzeug
- **Database**: SQLite by default; MySQL (via XAMPP) supported through `DATABASE_URL`
- **Frontend**: HTML5, CSS3 (hand-written, no framework), vanilla JavaScript, Jinja2 templates

---

## 📁 Project Structure

```
python_quest/
├── app.py                  # App factory + entrypoint
├── config.py                # Configuration (reads .env)
├── requirements.txt
├── .env.example
├── database/
│   ├── seed.py               # Creates tables + realistic sample data (works on MySQL or SQLite)
│   └── schema.sql            # Plain MySQL DDL — import in phpMyAdmin if you prefer manual setup
├── models/                   # SQLAlchemy models (one concern per file)
│   ├── user.py                 # User, StudentProfile
│   ├── world.py                # World
│   ├── lesson.py               # Lesson, LessonCompletion
│   ├── quiz.py                  # Quiz, QuizQuestion, QuizAttempt
│   ├── challenge.py            # Challenge, TestCase, Hint, Submission
│   ├── achievement.py          # Achievement, StudentAchievement
│   └── progress.py             # Missions, Notifications, Announcements, XP/Coin ledgers, Streaks, TopicPerformance
├── routes/                   # Flask blueprints
│   ├── main.py                  # Landing page, theme toggle
│   ├── auth.py                   # Register / Login / Logout
│   ├── student.py               # All student-facing routes
│   └── admin.py                  # All admin routes
├── services/                 # Business logic, kept out of routes
│   ├── level_service.py         # XP → Level math
│   ├── xp_service.py             # XP/coin awarding, topic tracking, streaks
│   ├── challenge_service.py     # Sandboxed code execution engine
│   ├── recommendation_service.py# Data-driven "what to study next"
│   └── achievement_service.py   # Achievement condition checking
├── templates/                # Jinja2 templates (base shell + landing/auth/student/admin/errors)
└── static/
    ├── css/style.css            # Full dark/light theme system
    └── js/main.js                # Theme toggle + toast handling
```

---

## 🚀 Installation & Setup

### 1. Clone / unzip the project and enter the folder
```bash
cd python_quest
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```
Open `.env` and set a real `SECRET_KEY`. You can generate one with:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Set up MySQL via XAMPP (default database)

1. Open the **XAMPP Control Panel** and start **Apache** and **MySQL**.
2. Create the database — either way works:
   - **Easiest:** skip this step entirely. `python database/seed.py` (next step) will create the `python_quest` database and all tables automatically via SQLAlchemy.
   - **Manual:** open phpMyAdmin (`http://localhost/phpmyadmin`) → Import → select `database/schema.sql` from this project. This creates the database and empty tables without sample data.
3. By default the app connects as `root` with no password on port `3306` — XAMPP's out-of-the-box MySQL settings. If your setup differs (e.g. you set a root password, or MySQL runs on a different port), edit `.env`:
   ```
   DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/python_quest
   ```
4. Seed and run:
   ```bash
   python database/seed.py     # creates tables (if needed) + realistic sample data
   python app.py                 # starts the dev server on http://localhost:5000
   ```

This was tested end-to-end against a real MySQL server using this exact connection string — login, lesson completion, coding-challenge submission (through the sandboxed executor), and admin dashboard queries all read/write real rows in MySQL, with no SQLite fallback involved.

### Don't have XAMPP installed right now?
The app also works with zero setup using a local SQLite file — useful for quickly trying it out before installing XAMPP. In `.env`, set:
```
DATABASE_URL=sqlite:///database/python_quest.db
```
Then run the same `python database/seed.py` / `python app.py` commands. No code changes are needed to switch back and forth — this is handled entirely through SQLAlchemy's database-agnostic engine.

### 6. Open the app
Visit **http://localhost:5000**

---

## 🔑 Default Development Credentials

> ⚠️ **These are for local development/demo only. Change them (or delete these accounts) before any real deployment.**

| Role    | Username | Password     |
|---------|----------|--------------|
| Admin   | `admin`  | `Admin@123`  |
| Student | `alex`   | `Student@123`|

You can also register your own student account from the landing page ("Start Your Quest").

---

## 🎮 How to Create Student Accounts

Students self-register at `/auth/register` with full name, username, email, and password. Passwords are hashed with Werkzeug's `generate_password_hash` — plaintext passwords are never stored or displayed, including to admins.

---

## 🔒 Security Notes

- Passwords are hashed (never stored in plain text).
- Sessions are managed via Flask-Login with HTTP-only, `SameSite=Lax` cookies.
- Route-level decorators (`@student_required`, `@admin_required`) enforce role separation — students cannot reach `/admin/*`, and vice versa.
- All database access goes through SQLAlchemy's ORM (parameterized queries), which prevents SQL injection.
- Coding-challenge submissions never run in the Flask process. See `services/challenge_service.py` for the full sandboxing model (static denylist scan, isolated subprocess, timeout, POSIX resource limits, scrubbed environment, disposable temp directory).
- Secrets (`SECRET_KEY`, `DATABASE_URL`) are read from environment variables via `.env` — never hardcoded, never committed.
- Errors are caught by Flask error handlers and shown as friendly pages; raw tracebacks are never shown to end users (they're only logged server-side).

---

## 🧪 Testing the Core Flows

**Student:** Register → Login → Dashboard → Open World → Read Lesson → Complete Lesson (earns XP) → Take Quiz (earns XP/coins) → Solve Coding Challenge → Pass Test Cases → Earn Coins → Unlock Achievement → Level Up → Defeat a Boss (Loop Dungeon → "Defeat the Loop Monster") → Appear on Leaderboard.

**Admin:** Login → Dashboard (real aggregate stats) → View Students → View a Student's Progress → Create a Lesson/Quiz/Challenge → Add Test Cases → Publish → View Topic Analytics → Generate a Student Report.

All of the above were manually exercised against the bundled SQLite database while building this project (login, lesson completion, quiz grading, sandboxed code execution — including a rejected `import os` submission and a correctly-timed-out infinite loop — achievement unlocking, and the full admin CRUD surface all round-trip against the real database with no hardcoded/faked values).

---

## 🩹 Troubleshooting

- **`ModuleNotFoundError`** → make sure your virtual environment is activated and `pip install -r requirements.txt` completed successfully.
- **MySQL connection errors** → confirm XAMPP's MySQL service is running, the `python_quest` database exists, and `DATABASE_URL` in `.env` matches your MySQL username/password/port.
- **"Address already in use"** → another process is using port 5000. Set `PORT=5001` in `.env` or stop the other process.
- **Coding challenges always time out** → very slow machines may need a higher `CODE_EXEC_TIMEOUT_SECONDS` in `config.py`.
- **Styles look unstyled** → make sure you're running the app through Flask (`python app.py`), not opening the HTML files directly — the CSS/JS are served from `/static`.

---

## 📚 What's in the Seed Data

Running `python database/seed.py` gives you the **full 10-world curriculum** described in the original spec, fully playable end-to-end:

| # | World | Lessons | Quiz | Challenges | Boss |
|---|-------|---------|------|------------|------|
| 1 | Variable and Datatype Village | 5 | 4 Q | 4 | The Syntax Sprite |
| 2 | Input Forest | 4 | 3 Q | 4 | Echo Phantom |
| 3 | Condition Castle | 5 | 3 Q | 4 | The Paradox Knight |
| 4 | Loop Dungeon | 4 | 4 Q | 4 | The Loop Monster |
| 5 | List Mountain | 4 | 3 Q | 4 | The Index Golem |
| 6 | Function Tower | 4 | 3 Q | 4 | The Recursion Wraith |
| 7 | Dictionary Desert | 3 | 3 Q | 3 | The Key Keeper |
| 8 | OOP Kingdom | 4 | 3 Q | 3 | The Inheritance Overlord |
| 9 | Debugging Lab | 4 | 3 Q | 4 | The Glitch Phantom |
| 10 | Final Python Boss | 1 | 4 Q | 2 | **THE FINAL PYTHON BOSS** |

That's **38 lessons, 10 quizzes (33 questions), 36 coding challenges (73 test cases, including hidden ones), and 10 boss battles** — every challenge's expected output was verified against a real reference solution run through the actual sandboxed executor (including on a real MySQL backend), so nothing here is a placeholder.

Worlds unlock sequentially: you must complete every lesson in a world before the next one unlocks. The admin panel lets you add unlimited additional worlds, lessons, quizzes, and challenges on top of this through the UI at any time.

Enjoy the quest! 🐍⚔️
