"""Random practice problems for the Practice page.

Powers the "Random Problem" button: hands the student ONE random problem at
a time (picked by difficulty), and checks whatever they wrote in the
compiler against that problem's tests.

How checking works: each problem is a small program that reads from stdin
(input()) and prints to stdout (print()). The student's code is run once per
test case in the same sandbox the challenges use (challenge_service.run_code,
static denylist + separate process + timeout + resource limits), then the
output is compared with the expected output using the same forgiving
comparison the challenges use, plus extra leniency so a correct idea is never
failed on style (see _answers_match): the prompt text in input("...") is
ignored, upper/lowercase and punctuation don't matter, and for number answers
a label around the number is fine. Any code structure is accepted.

The first two tests of every problem are "samples" (shown to the student,
with expected output). The remaining tests are hidden so that hard-coding
the sample answers does not pass.

Nothing here is saved to the database and no XP is awarded -- the Practice
page is a free space.
"""
import re
import random

from services.challenge_service import run_code, static_scan, _outputs_match, SecurityViolation
from services.practice_problems_data import PROBLEMS

DIFFICULTY_ORDER = ["super_easy", "easy", "mid", "hard"]
DIFFICULTY_LABELS = {
    "super_easy": "Super Easy",
    "easy": "Easy",
    "mid": "Mid",
    "hard": "Hard",
}

# input("Enter a number: ") prints its prompt to stdout, which would end up
# mixed into the program's output and fail an otherwise correct answer. This
# tiny preamble (added AFTER the student's code passed the security scan)
# makes input() ignore the prompt text, so students can word their prompts
# however they like.
_PREAMBLE = "_pq_input = input\ndef input(prompt=''):\n    return _pq_input()\n"

_NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def _norm(text):
    """Forgiving form of an output: lowercase, punctuation ignored (except
    digits' decimal point and minus), spaces collapsed, blank lines dropped."""
    lines = []
    for ln in text.replace("\r\n", "\n").lower().split("\n"):
        ln = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", ln)       # dots that aren't decimal points
        ln = re.sub(r"[^\w\s.\-]", " ", ln)                  # commas, !, ?, :, brackets...
        ln = re.sub(r"(?<![\w])-(?!\d)", " ", ln)            # a lone dash that isn't a minus sign
        ln = " ".join(ln.split())
        if ln:
            lines.append(ln)
    return lines


def _is_number(tok):
    try:
        float(tok)
        return True
    except ValueError:
        return False


def _answers_match(actual, expected):
    """Lenient check: the student only needs to get the MAIN POINT right.

      1. the challenges' own forgiving comparison (spacing, 13 == 13.0), or
      2. same words/numbers ignoring upper/lowercase, punctuation and extra
         spaces ("hello, angel!" == "Hello Angel"), or
      3. when the expected answer is only numbers, the numbers the student
         printed are the same numbers, even if they added a label around
         them ("Sum: 7", "[1, 2, 3]", "The answer is 16").
    """
    if _outputs_match(actual, expected):
        return True
    if _norm(actual) == _norm(expected):
        return True
    exp_tokens = " ".join(expected.split()).split()
    if exp_tokens and all(_is_number(t) for t in exp_tokens):
        got = _NUM_RE.findall(actual)
        if len(got) == len(exp_tokens):
            return all(abs(float(g) - float(e)) <= 1e-6 * max(1.0, abs(float(e))) for g, e in zip(got, exp_tokens))
    return False


_BY_ID = {p["id"]: p for p in PROBLEMS}
_BY_DIFFICULTY = {d: [p for p in PROBLEMS if p["difficulty"] == d] for d in DIFFICULTY_ORDER}


def counts():
    """How many problems exist per difficulty (shown on the page)."""
    return {d: len(_BY_DIFFICULTY[d]) for d in DIFFICULTY_ORDER}


def _public(p):
    """Only what the student is allowed to see -- never the hidden tests."""
    return {
        "id": p["id"],
        "difficulty": p["difficulty"],
        "difficulty_label": DIFFICULTY_LABELS[p["difficulty"]],
        "title": p["title"],
        "task": p["task"],
        "input_desc": p["input_desc"],
        "output_desc": p["output_desc"],
        "hint": p["hint"],
        "samples": p["samples"],
        "total_tests": len(p["tests"]),
    }


def pick_random(difficulty="any", exclude=None):
    """Returns ONE random problem. `exclude` is a set of problem ids the
    student has already been given this visit, so pressing the button
    again doesn't repeat a problem until the whole pool was used up."""
    exclude = set(exclude or [])
    if difficulty in _BY_DIFFICULTY:
        pool = _BY_DIFFICULTY[difficulty]
    else:
        pool = PROBLEMS
    fresh = [p for p in pool if p["id"] not in exclude]
    reset = False
    if not fresh:
        # Seen everything in this pool: start the cycle again.
        fresh = pool
        reset = True
    problem = random.choice(fresh)
    return _public(problem), reset


def check(problem_id, code):
    """Runs `code` against every test of the problem and reports back.

    Returns a dict:
      ok          -- False only when the request itself was bad (unknown
                     problem, empty code, restricted operation)
      error       -- message for the student when ok is False
      all_passed  -- True when every test passed
      passed/total
      tests       -- one entry per test: {n, passed, hidden, input?, expected?,
                     actual?, error?}. Details of a test are only revealed
                     for the sample (non-hidden) tests; for hidden tests the
                     student only learns pass/fail, plus the Python error
                     line if their program crashed.
    """
    p = _BY_ID.get(problem_id)
    if not p:
        return {"ok": False, "error": "That problem doesn't exist anymore. Press Random Problem to get a new one."}
    if not (code or "").strip():
        return {"ok": False, "error": "Write your solution in the compiler first."}
    try:
        static_scan(code)
    except SecurityViolation as e:
        return {"ok": False, "error": str(e)}

    tests_out, passed = [], 0
    for n, t in enumerate(p["tests"], start=1):
        entry = {"n": n, "hidden": t["hidden"], "passed": False}
        outcome = run_code(_PREAMBLE + code, stdin_data=t["stdin"])
        actual = None
        if outcome["timed_out"]:
            entry["error"] = "Timed out. Your program took too long (infinite loop or too slow)."
        elif outcome["error"]:
            entry["error"] = outcome["error"]
        elif outcome.get("returncode") not in (0, None):
            lines = (outcome["stderr"] or "").strip().splitlines()
            entry["error"] = lines[-1] if lines else "Your program stopped with an error."
        else:
            actual = (outcome["stdout"] or "").strip()
            entry["passed"] = _answers_match(actual, t["expected"])

        if entry["passed"]:
            passed += 1
        elif not t["hidden"]:
            entry["input"] = t["stdin"].rstrip("\n")
            entry["expected"] = t["expected"]
            if actual is not None:
                entry["actual"] = actual
        tests_out.append(entry)

    return {
        "ok": True,
        "all_passed": passed == len(p["tests"]),
        "passed": passed,
        "total": len(p["tests"]),
        "tests": tests_out,
    }
