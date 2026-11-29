"""Daily Quiz logic: which 5 questions a student gets today, and grading.

* 5 questions a day, picked at random from the big pool in
  daily_quiz_bank.py — 2 easy, 2 medium, 1 hard, in that order.
* Questions the student has never seen are always preferred, so they go
  through the whole pool before anything repeats. Once a difficulty tier runs
  dry, the questions seen LONGEST ago come back first.
* The pick is saved (models.daily_quiz.DailyQuizAnswer) the first time the
  dashboard opens that day, so a refresh can't re-roll the quiz.
* The correct answer is never sent to the browser until that question has been
  answered, and every answer is graded (and paid out) once, server-side.
* Each CORRECT answer pays XP + coins by difficulty. Wrong answers cost nothing.
"""
import json
import random
from datetime import date, datetime, time, timedelta

from sqlalchemy.exc import IntegrityError

from models import db
from models.daily_quiz import DailyQuizAnswer, CustomDailyQuizQuestion
from services.daily_quiz_bank import BANK, BANK_BY_ID, DIFFICULTY, SLOT_PLAN
from services.level_service import xp_required_for_level
from services.xp_service import award_xp_and_coins


# ---------------------------------------------------------------------------
# Merging in admin-added questions (see models/daily_quiz.py:CustomDailyQuizQuestion)
# ---------------------------------------------------------------------------
def _custom_entry(row):
    return {
        "id": row.bank_id,
        "diff": row.diff,
        "question": row.question,
        "code": row.code,
        "correct": row.correct,
        "wrong": json.loads(row.wrong_json),
        "why": row.why,
        "check": False,
        "topic": row.topic,
        "topic_label": row.topic_label,
    }


def _full_bank():
    """The built-in bank plus every active admin-added question. Queried
    fresh each time so a question added in the admin panel is picked up by
    the very next daily quiz without a restart."""
    custom = CustomDailyQuizQuestion.query.filter_by(is_active=True).all()
    if not custom:
        return BANK, BANK_BY_ID
    extra = [_custom_entry(row) for row in custom]
    bank = BANK + extra
    bank_by_id = dict(BANK_BY_ID)
    bank_by_id.update({e["id"]: e for e in extra})
    return bank, bank_by_id


# ---------------------------------------------------------------------------
# Building today's quiz
# ---------------------------------------------------------------------------
def _rows_for(user_id, day):
    return (
        DailyQuizAnswer.query
        .filter_by(user_id=user_id, quiz_date=day)
        .order_by(DailyQuizAnswer.slot)
        .all()
    )


def _last_seen_map(user_id, before_day):
    rows = (
        db.session.query(DailyQuizAnswer.question_key, db.func.max(DailyQuizAnswer.quiz_date))
        .filter(DailyQuizAnswer.user_id == user_id, DailyQuizAnswer.quiz_date < before_day)
        .group_by(DailyQuizAnswer.question_key)
        .all()
    )
    return {key: seen_on for key, seen_on in rows}


def _pick_for_slots(user_id, day, slots):
    """Returns {slot: bank_entry} for the requested slot numbers."""
    bank, _ = _full_bank()
    last_seen = _last_seen_map(user_id, day)
    taken_today = {r.question_key for r in _rows_for(user_id, day)}
    rng = random.Random()
    picks = {}
    for slot in slots:
        diff = SLOT_PLAN[slot - 1]
        pool = [q for q in bank if q["diff"] == diff and q["id"] not in taken_today]
        fresh = [q for q in pool if q["id"] not in last_seen]
        if fresh:
            choice = rng.choice(fresh)
        else:
            oldest = min(last_seen[q["id"]] for q in pool)
            choice = rng.choice([q for q in pool if last_seen[q["id"]] == oldest])
        taken_today.add(choice["id"])
        picks[slot] = choice
    return picks


def get_or_create_today(user_id, day=None):
    day = day or date.today()
    rows = _rows_for(user_id, day)
    have = {r.slot for r in rows}
    missing = [s for s in range(1, len(SLOT_PLAN) + 1) if s not in have]
    if not missing:
        return rows

    rng = random.Random()
    for slot, q in _pick_for_slots(user_id, day, missing).items():
        options = [q["correct"]] + list(q["wrong"])
        rng.shuffle(options)
        db.session.add(DailyQuizAnswer(
            user_id=user_id, quiz_date=day, slot=slot,
            question_key=q["id"], options_json=json.dumps(options),
        ))
    try:
        db.session.commit()
    except IntegrityError:
        # two tabs opened the dashboard at the same instant — the other one won
        db.session.rollback()
    return _rows_for(user_id, day)


# ---------------------------------------------------------------------------
# What the browser gets to see
# ---------------------------------------------------------------------------
def _slot_view(row):
    _, bank_by_id = _full_bank()
    q = bank_by_id.get(row.question_key)
    if q is None:  # question was removed from the bank after being assigned
        return None
    options = json.loads(row.options_json)
    reward = DIFFICULTY[q["diff"]]
    answered = row.answered_at is not None
    view = {
        "slot": row.slot,
        "id": q["id"],
        "topic": q["topic"],
        "topicLabel": q["topic_label"],
        "diff": q["diff"],
        "diffLabel": reward["label"],
        "xp": reward["xp"],
        "coins": reward["coins"],
        "question": q["question"],
        "code": q["code"],
        "options": options,
        "answered": answered,
        "chosen": None,
        "correct": None,
        "correctIndex": None,
        "why": None,
        "xpEarned": 0,
        "coinsEarned": 0,
    }
    if answered:  # only now is it safe to reveal the answer
        view.update({
            "chosen": row.chosen_index,
            "correct": bool(row.is_correct),
            "correctIndex": options.index(q["correct"]),
            "why": q["why"],
            "xpEarned": row.xp_earned or 0,
            "coinsEarned": row.coins_earned or 0,
        })
    return view


def _summary(slots):
    answered = [s for s in slots if s["answered"]]
    return {
        "total": len(slots),
        "answered": len(answered),
        "correct": sum(1 for s in answered if s["correct"]),
        "xpTotal": sum(s["xpEarned"] for s in answered),
        "coinsTotal": sum(s["coinsEarned"] for s in answered),
        "maxXp": sum(s["xp"] for s in slots),
        "maxCoins": sum(s["coins"] for s in slots),
        "complete": len(slots) > 0 and len(answered) == len(slots),
    }


def seconds_until_midnight():
    now = datetime.now()
    midnight = datetime.combine(now.date() + timedelta(days=1), time.min)
    return max(1, int((midnight - now).total_seconds()))


def build_daily_quiz(user_id):
    """Everything the dashboard widget needs, as plain JSON-able data."""
    today = date.today()
    slots = [v for v in (_slot_view(r) for r in get_or_create_today(user_id, today)) if v]
    data = _summary(slots)
    data.update({
        "date": today.isoformat(),
        "dateLabel": today.strftime("%a, %b ") + str(today.day),
        "secondsLeft": seconds_until_midnight(),
        "slots": slots,
    })
    return data


def profile_snapshot(profile):
    return {
        "level": profile.level,
        "title": profile.title,
        "xp": profile.xp,
        "xpNeeded": xp_required_for_level(profile.level),
        "coins": profile.coins,
        "hp": profile.hp,
        "maxHp": profile.max_hp,
    }


# ---------------------------------------------------------------------------
# Answering
# ---------------------------------------------------------------------------
def submit_answer(profile, user_id, slot, choice):
    """Grades one answer. Returns (http_status, json_payload)."""
    today = date.today()
    row = DailyQuizAnswer.query.filter_by(user_id=user_id, quiz_date=today, slot=slot).first()
    if row is None:
        return 404, {"ok": False, "stale": True,
                     "error": "That question isn't part of today's quiz. Refresh the page."}

    _, bank_by_id = _full_bank()
    q = bank_by_id.get(row.question_key)
    if q is None:
        return 410, {"ok": False, "error": "That question was retired. Refresh the page."}

    options = json.loads(row.options_json)
    if not 0 <= choice < len(options):
        return 400, {"ok": False, "error": "Pick one of the answers shown."}

    if row.answered_at is not None:
        return 409, {"ok": False, "already": True, "error": "You already answered this one."}

    is_correct = options[choice] == q["correct"]
    reward = DIFFICULTY[q["diff"]]
    xp = reward["xp"] if is_correct else 0
    coins = reward["coins"] if is_correct else 0

    # Claim the row atomically: if a double-click sends two requests, only the
    # first one flips answered_at from NULL and gets paid.
    claimed = (
        DailyQuizAnswer.query
        .filter_by(id=row.id, answered_at=None)
        .update({
            "chosen_index": choice,
            "is_correct": is_correct,
            "xp_earned": xp,
            "coins_earned": coins,
            "answered_at": datetime.utcnow(),
        }, synchronize_session=False)
    )
    if not claimed:
        db.session.rollback()
        return 409, {"ok": False, "already": True, "error": "You already answered this one."}

    level_events = []
    if is_correct:
        level_events = award_xp_and_coins(
            profile, xp, coins, reason=f"Daily Quiz: {q['topic_label']} ({q['id']})"
        )
    db.session.commit()

    slots = [v for v in (_slot_view(r) for r in _rows_for(user_id, today)) if v]
    return 200, {
        "ok": True,
        "slot": slot,
        "correct": is_correct,
        "chosen": choice,
        "correctIndex": options.index(q["correct"]),
        "why": q["why"],
        "xpEarned": xp,
        "coinsEarned": coins,
        "levelEvents": level_events,
        "profile": profile_snapshot(profile),
        "summary": _summary(slots),
    }
