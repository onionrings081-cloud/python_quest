"""Installs the mission upgrades into an EXISTING database (safe to re-run).

1. Backup quiz questions: every mission quiz gets extra questions so the app
   can serve a different random set on each retake.
2. Code-exercise missions: villages with fewer than 5 missions get short
   coding missions up to Mission 5 (and the old exercises are swapped for the
   new super-easy village ones, in place).

Nothing is deleted or changed, and student progress is kept. It runs
automatically on app startup (see app.py) and can also be run by hand:
    python database/mission_upgrades.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def _load_banks():
    from quiz_bank_basics import BANK as b1
    from quiz_bank_logic import BANK as b2
    from quiz_bank_loops import BANK as b3
    from quiz_bank_oop import BANK as b4
    merged = {}
    for b in (b1, b2, b3, b4):
        for slug, missions in b.items():
            merged.setdefault(slug, {}).update(missions)
    return merged


def install_quiz_bank(db):
    from models.world import World
    from models.quiz import Quiz, QuizQuestion

    added = 0
    for slug, missions in _load_banks().items():
        world = World.query.filter_by(slug=slug).first()
        if not world:
            continue
        for number, questions in missions.items():
            lessons = sorted(world.lessons, key=lambda l: l.order_index)
            if number > len(lessons):
                continue
            quiz = Quiz.query.filter_by(lesson_id=lessons[number - 1].id).first()
            if not quiz:
                continue
            existing = {q.prompt + "|" + (q.code_snippet or "") for q in quiz.questions}
            next_order = max([q.order_index or 0 for q in quiz.questions] + [-1]) + 1
            for q in questions:
                key = q["prompt"] + "|" + q["code"]
                if key in existing:
                    continue
                db.session.add(QuizQuestion(
                    quiz_id=quiz.id, question_type=q["type"], prompt=q["prompt"], code_snippet=q["code"],
                    options_json=json.dumps(q["options"]), correct_answer=q["answer"],
                    explanation=q["explanation"], xp_reward=q["xp"], coin_reward=q["coins"],
                    order_index=next_order,
                ))
                next_order += 1
                added += 1
    db.session.flush()
    return added


def install_code_missions(db):
    from models.world import World
    from models.lesson import Lesson
    from models.challenge import Challenge, TestCase, Hint
    from code_missions import CODE_MISSIONS

    added = 0
    for slug, missions in CODE_MISSIONS.items():
        world = World.query.filter_by(slug=slug).first()
        if not world:
            continue
        exercise_lesson_ids = {c.lesson_id for c in world.challenges if c.lesson_id}
        # new missions continue after the village's original read+quiz missions
        start = len([l for l in world.lessons if l.id not in exercise_lesson_ids])
        have = len(exercise_lesson_ids)
        for offset, m in enumerate(missions):
            if offset < have:
                continue  # this slot already has an exercise (replace_code_missions keeps it up to date)
            number = start + offset + 1
            title = f"Mission {number}: {m['title']}"
            lesson = Lesson(world_id=world.id, title=title, explanation=m["explanation"],
                            order_index=number - 1, xp_reward=20)
            db.session.add(lesson)
            db.session.flush()
            ch = Challenge(world_id=world.id, lesson_id=lesson.id, title=m["task_title"],
                           description=m["description"], difficulty="easy", starter_code=m["starter"],
                           xp_reward=60, coin_reward=15, time_limit_seconds=5,
                           is_boss_challenge=False, order_index=100 + number)
            db.session.add(ch)
            db.session.flush()
            for i, (stdin, expected, hidden) in enumerate(m["tests"]):
                db.session.add(TestCase(challenge_id=ch.id, stdin_input=stdin, expected_output=expected,
                                        is_hidden=hidden, order_index=i))
            for i, hint in enumerate(m["hints"]):
                db.session.add(Hint(challenge_id=ch.id, content=hint, coin_cost=10, order_index=i))
            added += 1
    db.session.flush()
    return added


# Titles of every earlier version of the code exercises. replace_code_missions() swaps any
# exercise that still has one of these titles for the current content in code_missions.py.
OLD_EXERCISE_TITLES = {
    # original versions
    "Next Year's Age", "Shout and Slice", "Quotient and Remainder", "Score Booster", "Circle Area",
    "Pass or Fail", "Grade Letter", "Ticket Discount", "Write a Greeter", "Rectangle Area",
    "Tax with Global Scope", "Stock Lookup", "Unique Words", "Build a Dog Class",
    # first rewrite (fill-in-the-blank)
    "Label the Box", "Shout the Name",
}


def replace_code_missions(db):
    """Replaces the old code exercises with the new super-easy, village-themed ones.

    Works IN PLACE (same lesson and challenge rows), so student progress, XP rewards
    and past submissions are kept. Each village's exercises are matched by their
    position (Mission 3, 4, 5...). Only exercises that still carry a known title are touched, and an
    exercise that already has the current content is left alone."""
    from models.world import World
    from models.lesson import Lesson
    from models.challenge import TestCase, Hint, StudentHintUsage
    from code_missions import CODE_MISSIONS

    replaced = 0
    for slug, missions in CODE_MISSIONS.items():
        world = World.query.filter_by(slug=slug).first()
        if not world:
            continue
        existing = [c for c in world.challenges if c.lesson_id]
        existing.sort(key=lambda c: (Lesson.query.get(c.lesson_id).order_index or 0, c.id))
        for ch, m in zip(existing, missions):
            # an earlier version of this exercise (old title, or same title with older content)
            known = ch.title in OLD_EXERCISE_TITLES or ch.title == m["task_title"]
            if not known or (ch.description, ch.starter_code or "") == (m["description"], m["starter"]):
                continue
            lesson = Lesson.query.get(ch.lesson_id)
            ch.title = m["task_title"]
            ch.description = m["description"]
            ch.starter_code = m["starter"]
            if lesson:
                lesson.title = f"Mission {(lesson.order_index or 0) + 1}: {m['title']}"
                lesson.explanation = m["explanation"]

            tests = sorted(ch.test_cases, key=lambda t: t.order_index or 0)
            for i, (stdin, expected, hidden) in enumerate(m["tests"]):
                if i < len(tests):
                    tests[i].stdin_input, tests[i].expected_output = stdin, expected
                    tests[i].is_hidden, tests[i].order_index = hidden, i
                else:
                    db.session.add(TestCase(challenge_id=ch.id, stdin_input=stdin, expected_output=expected,
                                            is_hidden=hidden, order_index=i))
            for extra in tests[len(m["tests"]):]:
                db.session.delete(extra)

            hints = sorted(ch.hints, key=lambda h: h.order_index or 0)
            for i, text in enumerate(m["hints"]):
                if i < len(hints):
                    hints[i].content, hints[i].order_index = text, i
                else:
                    db.session.add(Hint(challenge_id=ch.id, content=text, coin_cost=10, order_index=i))
            for extra in hints[len(m["hints"]):]:
                StudentHintUsage.query.filter_by(hint_id=extra.id).delete()
                db.session.delete(extra)
            replaced += 1
    db.session.flush()
    return replaced


def install_boss_prep(db):
    """Function and Scope Village: adds Mission 6 and 7 (read + quiz) that teach what the
    boss fight uses but the first five missions never covered (maketrans / translate,
    default parameters, early return, functions calling functions)."""
    from function_scope_boss_prep import install
    return install(db)


def install_all(db):
    q = install_quiz_bank(db)
    c = replace_code_missions(db)   # first: swap old exercises in place
    c += install_code_missions(db)  # then: add any slot that is still missing
    c += install_boss_prep(db)      # last: boss-prep missions go after the code exercises
    return q, c


def main():
    sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
    from app import create_app
    from models import db
    app = create_app()
    with app.app_context():
        q, c = install_all(db)
        db.session.commit()
        print(f"Added {q} backup quiz questions and {c} code-exercise missions.")


if __name__ == "__main__":
    main()
