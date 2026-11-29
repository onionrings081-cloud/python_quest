"""Boss fight for Variable and Datatype Village — "Report Card Printer".

Everything the fight needs on the server lives here:

  * STEPS  — the step-by-step instructions shown in the left panel
  * HINTS  — what Russel whispers when a Hint Potion is used (only ever
             sent to the browser AFTER the potion has been paid for)
  * grade_step() — runs the student's code in the existing sandbox
             (services.challenge_service) and checks it against the
             requirements of the step they are on, using Python's `ast`
             module so it looks at what the code *does*, not how it is spaced.

The browser never decides whether a step passed — it only asks.
"""
import ast
import re

from services.challenge_service import run_code, SecurityViolation

WORLD_SLUG = "variables-village"
TOTAL_STEPS = 10

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "In this workshop, you will practice Python data types by creating and printing data for a simple report card. As you learned in previous lessons, variables are assigned in this way:"),
            ("code", "greeting = 'Hello World'"),
            ("p", "In the example above, the variable greeting has the value of a string, which is a sequence of characters surrounded by quotes. Create a variable called name and assign it the string Alice. Remember to surround the value with either single or double quotes as shown in the example."),
            ("p", "Important: Python uses indentation (the spaces at the beginning of a line) to organize code. For this workshop, make sure there are no extra spaces at the start of each line of code. Adding extra spaces will cause an IndentationError and prevent your code from running."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "You can print the value of a variable using the print() function."),
            ("code", "greeting = 'Hello World'\nprint(greeting)\n\n# Output: Hello World"),
            ("p", "You will learn more about functions in upcoming lessons. For now, know that a function is a reusable block of code that can be called, or invoked, to run its code, and arguments can be passed to it."),
            ("p", "In the example above, print(greeting) is a function call, and greeting is the argument of the function."),
            ("p", "Refer to the example and print the name variable. Check the output in the terminal."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "You should now see the student name printed in the terminal."),
            ("p", "Python provides a function named type() that you can use to check the type of a value."),
            ("code", "platform = 'freeCodeCamp'\nprint(type(platform))\n\n# Output: <class 'str'>"),
            ("p", "In the example above, the output <class 'str'> means that the variable passed to the type() function is a string."),
            ("p", "Use the type() function with name as its argument and print the output like the example. Check the output in the terminal that shows name is of the type str (string)."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "Next, add the student's enrollment status to the report card data. This can be represented using a boolean value."),
            ("p", "Boolean values represent a yes-or-no condition, and they are often used to make decisions in code. There are only two boolean values: True and False."),
            ("p", "Declare a variable named is_student and assign it the value True."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "The print() function can display more than one value at a time. Separate values with a comma (,) to print them on the same line."),
            ("code", "subject = 'Python'\nprint(subject, type(subject))\n\n# Output: Python <class 'str'>"),
            ("p", "Print both is_student and type(is_student) on the same line using a comma , as shown in the example. Then, check the output in the terminal that shows the value of is_student, and its type as bool (boolean)."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "The student name should follow the same format as the other details."),
            ("p", "Remove the earlier outputs of the name variable. Then, print name and type(name) together on one line separated by a comma like the previous step."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "Now add the student's age to the report card data. For that, you'll use an integer, one of the numeric data types in Python."),
            ("p", "Declare a variable named age and assign it the integer value 20."),
            ("p", "Then, print the value and data type of age together separated by a comma. Check the output in the terminal that shows the value of age, and its type as int (integer)."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "Now, add the student's score."),
            ("p", "Declare a variable named score and assign it the value 80.5."),
            ("p", "Although both age and score are numbers, they may not be the same kind. Python provides a function called isinstance() to check this."),
            ("code", "x = 10\nprint(isinstance(x, int))\n\n# Output: True"),
            ("p", "Use isinstance() to check whether score is an int, and print the result to the terminal as shown in the example above."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "The output is False, which shows that score is not an int."),
            ("p", "Another common kind of number in Python is float, which represents a number with decimals. Replace int with float in the existing isinstance() call to confirm this."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "The output is True, confirming that score is a float."),
            ("p", "To complete the report card, print the score value along with its data type using a single print() statement."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["Easy one, kid. A variable is just a name, an equals sign, and a value.",
        "Type name = 'Alice' — the quotes are what turn Alice into a string."],
    2: ["Now make the terminal talk. Put the variable INSIDE the parentheses of print().",
        "Like this: print(name) — no quotes around name, or you'll print the word instead of the value."],
    3: ["type() goes inside print(), and your variable goes inside type().",
        "print(type(name)) — count those parentheses, kid."],
    4: ["Booleans are capitalised: True, never true.",
        "Write is_student = True — and no quotes! Quotes would make it a string."],
    5: ["Two things in one print(), split by a comma.",
        "print(is_student, type(is_student))"],
    6: ["Clean up first. Delete the two old lines that print name on its own and type(name) on its own.",
        "Then write print(name, type(name)) — same pattern as the last step."],
    7: ["Same pattern as before, just a new variable. Numbers don't get quotes.",
        "age = 20, then print(age, type(age))."],
    8: ["score = 80.5 — a decimal point, no quotes. Then ask Python a question with isinstance().",
        "print(isinstance(score, int)) — and yes, you're SUPPOSED to see False."],
    9: ["Don't add a new line. Just swap one word inside the isinstance() call you already have.",
        "Change int to float: print(isinstance(score, float))"],
    10: ["You know this pattern by now. One last time, kid.",
         "print(score, type(score))"],
}


# --------------------------------------------------------------------------
# AST helpers — only top-level statements count, exactly like a beginner script.
# --------------------------------------------------------------------------
def _last_assign(tree, var):
    value = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            t = node.targets[0]
            if isinstance(t, ast.Name) and t.id == var:
                value = node.value
    return value


def _has_assign(tree, var):
    return _last_assign(tree, var) is not None


def _const_is(node, expected, expected_type):
    return (
        isinstance(node, ast.Constant)
        and type(node.value) is expected_type   # `type() is` so True never passes as int
        and node.value == expected
    )


def _is_name(node, ident):
    return isinstance(node, ast.Name) and node.id == ident


def _is_type_of(node, ident):
    return (
        isinstance(node, ast.Call) and _is_name(node.func, "type")
        and len(node.args) == 1 and not node.keywords and _is_name(node.args[0], ident)
    )


def _is_isinstance_of(node, ident, typename):
    return (
        isinstance(node, ast.Call) and _is_name(node.func, "isinstance")
        and len(node.args) == 2 and not node.keywords
        and _is_name(node.args[0], ident) and _is_name(node.args[1], typename)
    )


def _print_calls(tree):
    """Argument lists of every top-level print(...) statement."""
    calls = []
    for node in tree.body:
        if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                and _is_name(node.value.func, "print") and not node.value.keywords):
            calls.append(node.value.args)
    return calls


def _print_matches(tree, predicate):
    return any(predicate(args) for args in _print_calls(tree))


# ---- requirement checks: each returns (ok: bool, message_if_not_ok: str) ----
def r_name(t):
    v = _last_assign(t, "name")
    if v is None:
        return False, "There's no variable called name in your code yet."
    if not _const_is(v, "Alice", str):
        return False, "name should hold the string Alice — check the spelling, the capital A, and the quotes."
    return True, ""


def r_p_name(t):
    ok = _print_matches(t, lambda a: len(a) == 1 and _is_name(a[0], "name"))
    return ok, "I can't find a print() call that prints the name variable."


def r_p_type_name(t):
    ok = _print_matches(t, lambda a: len(a) == 1 and _is_type_of(a[0], "name"))
    return ok, "I can't find a print() call that prints the type of name."


def r_is_student(t):
    v = _last_assign(t, "is_student")
    if v is None:
        return False, "There's no variable called is_student yet."
    if not _const_is(v, True, bool):
        return False, "is_student should be the boolean True — capital T, and no quotes."
    return True, ""


def r_p_is_student(t):
    ok = _print_matches(
        t, lambda a: len(a) == 2 and _is_name(a[0], "is_student") and _is_type_of(a[1], "is_student"))
    return ok, "I can't find one print() that shows is_student and type(is_student) on the same line, separated by a comma."


def r_p_name_combo(t):
    ok = _print_matches(
        t, lambda a: len(a) == 2 and _is_name(a[0], "name") and _is_type_of(a[1], "name"))
    return ok, "I can't find one print() that shows name and type(name) on the same line, separated by a comma."


def r_no_old_name_prints(t):
    old = _print_matches(
        t, lambda a: len(a) == 1 and (_is_name(a[0], "name") or _is_type_of(a[0], "name")))
    return (not old), "The earlier outputs of the name variable are still in your code — remove them."


def r_age(t):
    v = _last_assign(t, "age")
    if v is None:
        return False, "There's no variable called age yet."
    if not _const_is(v, 20, int):
        return False, "age should be the integer 20 — no quotes and no decimal point."
    return True, ""


def r_p_age(t):
    ok = _print_matches(
        t, lambda a: len(a) == 2 and _is_name(a[0], "age") and _is_type_of(a[1], "age"))
    return ok, "I can't find one print() that shows age and type(age) on the same line, separated by a comma."


def r_score(t):
    v = _last_assign(t, "score")
    if v is None:
        return False, "There's no variable called score yet."
    if not _const_is(v, 80.5, float):
        return False, "score should be the decimal number 80.5."
    return True, ""


def r_p_isinst_int(t):
    ok = _print_matches(t, lambda a: len(a) == 1 and _is_isinstance_of(a[0], "score", "int"))
    return ok, "I can't find a print() that checks whether score is an int."


def r_p_isinst_float(t):
    ok = _print_matches(t, lambda a: len(a) == 1 and _is_isinstance_of(a[0], "score", "float"))
    return ok, "I can't find a print() that checks whether score is a float."


def r_no_isinst_int(t):
    old = _print_matches(t, lambda a: len(a) == 1 and _is_isinstance_of(a[0], "score", "int"))
    return (not old), "The old isinstance() check for int is still there — replace int with float."


def r_p_score(t):
    ok = _print_matches(
        t, lambda a: len(a) == 2 and _is_name(a[0], "score") and _is_type_of(a[1], "score"))
    return ok, "I can't find one print() that shows score and type(score) on the same line, separated by a comma."


# What each step needs, in the order the student should have done it.
STEP_REQUIREMENTS = {
    1:  [r_name],
    2:  [r_name, r_p_name],
    3:  [r_name, r_p_name, r_p_type_name],
    4:  [r_name, r_is_student],
    5:  [r_name, r_is_student, r_p_is_student],
    6:  [r_name, r_is_student, r_p_is_student, r_no_old_name_prints, r_p_name_combo],
    7:  [r_name, r_is_student, r_p_is_student, r_p_name_combo, r_age, r_p_age],
    8:  [r_name, r_is_student, r_p_is_student, r_p_name_combo, r_age, r_p_age, r_score, r_p_isinst_int],
    9:  [r_name, r_is_student, r_p_is_student, r_p_name_combo, r_age, r_p_age, r_score,
         r_no_isinst_int, r_p_isinst_float],
    10: [r_name, r_is_student, r_p_is_student, r_p_name_combo, r_age, r_p_age, r_score,
         r_no_isinst_int, r_p_isinst_float, r_p_score],
}

# Lines that must appear in the real terminal output for the step to count.
EXPECTED_LINES = {
    1: [],
    2: ["Alice"],
    3: ["Alice", "<class 'str'>"],
    4: [],
    5: ["True <class 'bool'>"],
    6: ["True <class 'bool'>", "Alice <class 'str'>"],
    7: ["Alice <class 'str'>", "20 <class 'int'>"],
    8: ["20 <class 'int'>", "False"],
    9: ["20 <class 'int'>", "True"],
    10: ["Alice <class 'str'>", "True <class 'bool'>", "20 <class 'int'>", "True", "80.5 <class 'float'>"],
}

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line. Remove them — every line must start at the very left.",
    "SyntaxError": "Python couldn't read that line. Check your quotes, parentheses and equals signs.",
    "NameError": "Python doesn't know one of those names. Check the spelling — and quotes around text.",
    "TypeError": "Something was used the wrong way — check what you're passing to print() or type().",
}


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `report_card.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "report_card.py"', stderr or "")
    return text.strip()


def _error_tip(stderr):
    last = (stderr or "").strip().splitlines()[-1:] or [""]
    kind = last[0].split(":")[0].strip()
    return _ERROR_TIPS.get(kind, "Your code crashed. Read the last line of the error in the terminal.")


def grade_step(step, code):
    """Grade `code` for `step`.

    Returns a dict:
      passed   bool   — did the step clear?
      counted  bool   — should a failure cost a heart? (False for sandbox-rule blocks)
      stdout / stderr — what to show in the terminal
      message  str    — one short line explaining the result
    """
    result = {"passed": False, "counted": True, "stdout": "", "stderr": "", "message": "", "prints_expected": True}

    if step not in STEP_REQUIREMENTS:
        result.update(counted=False, message="Unknown step.")
        return result

    try:
        outcome = run_code(code or "")
    except SecurityViolation as e:
        result.update(counted=False, stderr=str(e), message="That code isn't allowed in the sandbox.")
        return result

    if outcome["timed_out"] or outcome["error"]:
        result.update(stderr=outcome["error"] or "Timed out.", message="Your code took too long to run.")
        return result

    stdout = outcome["stdout"].rstrip("\n")
    stderr = _clean_stderr(outcome["stderr"])
    result["stdout"], result["stderr"] = stdout, stderr

    if stderr:
        result["message"] = _error_tip(stderr)
        return result

    try:
        tree = ast.parse(code)
    except SyntaxError:  # can't happen after a clean run, but never trust it
        result["message"] = "Python couldn't read your code."
        return result

    for check in STEP_REQUIREMENTS[step]:
        ok, message = check(tree)
        if not ok:
            result["message"] = message
            return result

    lines = [ln.strip() for ln in stdout.splitlines()]
    for expected in EXPECTED_LINES[step]:
        if expected not in lines:
            result["message"] = "The terminal output isn't what this step expects yet — run it and compare."
            return result

    result.update(passed=True, message=f"Step {step} cleared!", prints_expected=bool(EXPECTED_LINES[step]))
    return result
