"""Tiny helpers for writing the extra (backup) quiz questions compactly.

Every quiz keeps its original questions and gets extra ones from the
quiz_bank_*.py files. At quiz time the app picks a random sample from the
whole pool, so each retake shows different questions in a different order.
"""
import random


def C(*lines):
    """Joins code lines:  C('x = 1', 'print(x)')  ->  'x = 1\\nprint(x)'"""
    return "\n".join(lines)


def Q(prompt, answer, wrong, why, code="", xp=40):
    """Multiple-choice question. `answer` is the correct option text."""
    options = [answer] + list(wrong)
    random.Random(prompt + answer).shuffle(options)  # stable order in the DB
    return dict(type="multiple_choice", prompt=prompt, code=code, options=options,
                answer=answer, explanation=why, xp=xp, coins=10)


def TF(prompt, is_true, why, code="", xp=30):
    """True/False question."""
    return dict(type="true_false", prompt=prompt, code=code, options=["True", "False"],
                answer="True" if is_true else "False", explanation=why, xp=xp, coins=10)


def OUT(code, answer, wrong, why, xp=40):
    """'What does this code print?' question."""
    return Q("What does this code print?", answer, wrong, why, code=code, xp=xp)
