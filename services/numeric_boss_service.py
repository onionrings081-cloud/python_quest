"""Boss fight for Numeric and Math Operation Village — "Bill Splitter".

Mirrors services/boss_service.py (Variable and Datatype Village) and
services/string_boss_service.py (String Village) in shape and conventions, but
grades the Bill Splitter workshop instead. Steps 3-8 come straight from
MISSIONS/numericandmathboss.docx. That file starts at Step 3 and its code
refers to running_total and num_of_friends without ever creating them, so
Steps 1-2 (create those two variables) were added to make the fight
playable from an empty editor. Step numbers match the docx.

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

WORLD_SLUG = "numeric-village"
TOTAL_STEPS = 8

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "In this workshop, you will practice Python numbers and math operators by building a bill splitter. Every calculation needs a starting point, so you will begin with a variable that keeps track of a total as it grows. Integers are whole numbers with no decimal point:"),
            ("code", "points = 0\nprint(type(points))\n\n# Output: <class 'int'>"),
            ("p", "Create a variable named running_total and assign it the integer 0."),
            ("p", "Important: Python uses indentation (the spaces at the beginning of a line) to organize code. For this workshop, make sure there are no extra spaces at the start of each line of code. Adding extra spaces will cause an IndentationError and prevent your code from running."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "A bill is split between people, so Python also needs to know how many people are sharing it. That is a whole number too."),
            ("p", "Create a variable named num_of_friends and assign it the integer 4."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "Each course has a cost. You need to store these amounts in variables to use them later. Since these amounts include cents, you will use the float type, which is used to represent decimal numbers. Here's an example of a variable with a float value:"),
            ("code", "change = 2.35"),
            ("p", "Create four variables: appetizers set to 37.89, main_courses set to 57.34, desserts set to 39.39, and drinks set to 64.21."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "Now that you have stored the individual costs, you can calculate the total."),
            ("p", "Recall that the += operator adds a value to an existing variable and updates it at the same time. For example:"),
            ("code", "total = 10\ntotal += 2 + 2 + 1\nprint(total)  # total is now 15"),
            ("p", "Use the += operator once to add appetizers, main_courses, desserts, and drinks to running_total."),
            ("p", "Finally, use print() to display the string Total bill so far: followed by a space and the value of running_total."),
            ("p", "Note: You might notice that the output has more decimal digits than expected. As you learned in a previous lesson, this happens because numbers are stored in binary, and many decimal values cannot be represented exactly in this format, which leads to rounding errors."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "The service was excellent, so the group decides to leave a 25% tip. To calculate a percentage in Python, you can multiply the total by the decimal equivalent of the percentage."),
            ("p", "For example, to find 10% of a value, you would multiply it by 0.10 using the * operator:"),
            ("code", "tax = total * 0.10"),
            ("p", "Create a variable named tip and assign it the result of multiplying running_total by 0.25."),
            ("p", "Finally, use print() to display the string Tip amount: followed by a space and the value of your tip variable."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "Now that you have calculated the tip, you need to add it to your running_total to find the final bill amount."),
            ("p", "Use the += operator to add the value of tip to your running_total."),
            ("p", "Finally, use print() to display the string Total with tip: followed by a space and the value of running_total."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "With the tip now included, you have the final amount for the entire group. You have to determine how much each person owes by dividing the total bill by the number of friends."),
            ("p", "In Python, you use the forward slash / to perform division. For example:"),
            ("code", "half = 10 / 2"),
            ("p", "Create a variable named final_bill and assign it the result of dividing running_total by num_of_friends."),
            ("p", "Finally, use the print() function to display the string Bill per person: followed by a space and the value of final_bill."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "The bill is split, but division often results in long decimal numbers. Since money is typically represented with two decimal places, you should round the final result."),
            ("p", "In an earlier lesson, you learned about the round() function which takes two arguments: the number you want to round and the number of decimal places to keep. Here's an example:"),
            ("code", "num = 4.815162342\nround(num, 3)  # 4.815"),
            ("p", "Use the round() function to round final_bill to two decimal places and assign the result to a new variable named each_pays."),
            ("p", "Finally, use print() to display the string Each person pays: followed by a space and your each_pays variable."),
            ("p", "With that, the bill splitter workshop is complete."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["A variable is a name, an equals sign, and a value. A plain whole number needs no quotes, kid.",
        "running_total = 0"],
    2: ["Same pattern as before. New name, new whole number.",
        "num_of_friends = 4"],
    3: ["Four variables, four decimals. A decimal point is what makes a number a float.",
        "appetizers = 37.89, main_courses = 57.34, desserts = 39.39, drinks = 64.21 — one per line."],
    4: ["One += with all four costs joined by + signs. Then print with a label and a comma.",
        "running_total += appetizers + main_courses + desserts + drinks, then print('Total bill so far:', running_total). And yes, the extra decimals are expected."],
    5: ["A percentage is a decimal. 25% is 0.25 — multiply the total by it.",
        "tip = running_total * 0.25, then print('Tip amount:', tip)."],
    6: ["Another +=, but this time the thing you're adding is tip.",
        "running_total += tip, then print('Total with tip:', running_total)."],
    7: ["Forward slash is division. Total on the left, number of friends on the right.",
        "final_bill = running_total / num_of_friends, then print('Bill per person:', final_bill)."],
    8: ["round() takes two things: the number, then how many decimal places to keep.",
        "each_pays = round(final_bill, 2), then print('Each person pays:', each_pays)."],
}


# --------------------------------------------------------------------------
# AST helpers — only top-level statements count, exactly like a beginner script.
# --------------------------------------------------------------------------
def _last_assign(tree, var):
    """Value node of the last plain `var = ...` (AugAssign is handled separately)."""
    value = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            t = node.targets[0]
            if isinstance(t, ast.Name) and t.id == var:
                value = node.value
    return value


def _const_is(node, expected, expected_type):
    return (
        isinstance(node, ast.Constant)
        and type(node.value) is expected_type   # `type() is` so True never passes as int
        and node.value == expected
    )


def _is_name(node, ident):
    return isinstance(node, ast.Name) and node.id == ident


def _flatten_add(node):
    """Flattens a left-associative chain of `a + b + c` into [a, b, c]."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _flatten_add(node.left) + _flatten_add(node.right)
    return [node]


def _aug_add_values(tree, var):
    """Value nodes of every top-level `var += <value>`, in source order."""
    out = []
    for node in tree.body:
        if (isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name)
                and node.target.id == var and isinstance(node.op, ast.Add)):
            out.append(node.value)
    return out


def _print_calls(tree):
    """Every top-level print(...) statement (positional-only, no sep=/end=)."""
    calls = []
    for node in tree.body:
        if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                and _is_name(node.value.func, "print") and not node.value.keywords):
            calls.append(node.value)
    return calls


def _print_shows(tree, label, var):
    """True if some print() mentions the `label` text AND reads the variable `var`
    (so a hard-coded number can't sneak through)."""
    for call in _print_calls(tree):
        names, texts = set(), []
        for arg in call.args:
            for sub in ast.walk(arg):
                if isinstance(sub, ast.Name):
                    names.add(sub.id)
                elif isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    texts.append(sub.value)
        if var in names and label in "".join(texts):
            return True
    return False


# ---- requirement checks: each returns (ok: bool, message_if_not_ok: str) ----
def r_running_total(t):
    v = _last_assign(t, "running_total")
    if v is None:
        return False, "There's no variable called running_total yet."
    if not _const_is(v, 0, int):
        return False, ("running_total should be set to the integer 0 once, at the start — "
                       "no quotes, no decimal point. After that, change it with += instead of =.")
    return True, ""


def r_num_of_friends(t):
    v = _last_assign(t, "num_of_friends")
    if v is None:
        return False, "There's no variable called num_of_friends yet."
    if not _const_is(v, 4, int):
        return False, "num_of_friends should be the integer 4 — no quotes and no decimal point."
    return True, ""


def _course(var, amount):
    def check(t):
        v = _last_assign(t, var)
        if v is None:
            return False, f"There's no variable called {var} yet."
        if not _const_is(v, amount, float):
            return False, f"{var} should be the decimal number {amount} — no quotes."
        return True, ""
    return check


r_appetizers = _course("appetizers", 37.89)
r_main_courses = _course("main_courses", 57.34)
r_desserts = _course("desserts", 39.39)
r_drinks = _course("drinks", 64.21)

_FOUR = {"appetizers", "main_courses", "desserts", "drinks"}


def r_sum_aug(t):
    """First += on running_total must add all four course costs together."""
    vals = _aug_add_values(t, "running_total")
    if not vals:
        return False, ("I can't find running_total += ... — use the += operator, once, "
                       "to add appetizers, main_courses, desserts and drinks.")
    parts = _flatten_add(vals[0])
    names = [p.id for p in parts if isinstance(p, ast.Name)]
    if len(parts) != 4 or len(names) != 4 or set(names) != _FOUR:
        return False, "running_total += should add all four: appetizers, main_courses, desserts and drinks (joined with +)."
    return True, ""


def r_one_aug(t):
    """Steps 4-5: the += operator has been used exactly once so far."""
    if len(_aug_add_values(t, "running_total")) != 1:
        return False, "Use the += operator once to add all four costs — one line, not four."
    return True, ""


def r_tip_aug(t):
    """Step 6 onwards: a second += adds tip to running_total."""
    vals = _aug_add_values(t, "running_total")
    if len(vals) < 2:
        return False, "I can't find running_total += tip — use the += operator to add tip to running_total."
    if len(vals) > 2 or not _is_name(vals[1], "tip"):
        return False, "You should have exactly two += lines on running_total: first the four costs, then tip."
    return True, ""


def r_tip(t):
    v = _last_assign(t, "tip")
    if v is None:
        return False, "There's no variable called tip yet."
    ok = (
        isinstance(v, ast.BinOp) and isinstance(v.op, ast.Mult)
        and ((_is_name(v.left, "running_total") and _const_is(v.right, 0.25, float))
             or (_const_is(v.left, 0.25, float) and _is_name(v.right, "running_total")))
    )
    if not ok:
        return False, "tip should be running_total * 0.25 — multiply the total by 0.25."
    return True, ""


def r_final_bill(t):
    v = _last_assign(t, "final_bill")
    if v is None:
        return False, "There's no variable called final_bill yet."
    ok = (isinstance(v, ast.BinOp) and isinstance(v.op, ast.Div)
          and _is_name(v.left, "running_total") and _is_name(v.right, "num_of_friends"))
    if not ok:
        return False, "final_bill should be running_total / num_of_friends — divide the total by the number of friends."
    return True, ""


def r_each_pays(t):
    v = _last_assign(t, "each_pays")
    if v is None:
        return False, "There's no variable called each_pays yet."
    ok = False
    if isinstance(v, ast.Call) and _is_name(v.func, "round"):
        if len(v.args) == 2 and not v.keywords:
            ok = _is_name(v.args[0], "final_bill") and _const_is(v.args[1], 2, int)
        elif len(v.args) == 1 and len(v.keywords) == 1 and v.keywords[0].arg == "ndigits":
            ok = _is_name(v.args[0], "final_bill") and _const_is(v.keywords[0].value, 2, int)
    if not ok:
        return False, "each_pays should be round(final_bill, 2) — the number, then 2 decimal places."
    return True, ""


def _printer(label, var, shown_as):
    def check(t):
        ok = _print_shows(t, label, var)
        return ok, f"I can't find a print() that shows the text {label} followed by {shown_as}."
    return check


r_p_total = _printer("Total bill so far:", "running_total", "the value of running_total")
r_p_tip = _printer("Tip amount:", "tip", "the value of tip")
r_p_total_tip = _printer("Total with tip:", "running_total", "the value of running_total")
r_p_final_bill = _printer("Bill per person:", "final_bill", "the value of final_bill")
r_p_each_pays = _printer("Each person pays:", "each_pays", "the value of each_pays")

_BASE = [r_running_total, r_num_of_friends]
_COURSES = [r_appetizers, r_main_courses, r_desserts, r_drinks]

# What each step needs. Every step keeps everything the earlier steps asked for.
STEP_REQUIREMENTS = {
    1: [r_running_total],
    2: _BASE,
    3: _BASE + _COURSES,
    4: _BASE + _COURSES + [r_sum_aug, r_one_aug, r_p_total],
    5: _BASE + _COURSES + [r_sum_aug, r_one_aug, r_p_total, r_tip, r_p_tip],
    6: _BASE + _COURSES + [r_sum_aug, r_p_total, r_tip, r_p_tip, r_tip_aug, r_p_total_tip],
    7: _BASE + _COURSES + [r_sum_aug, r_p_total, r_tip, r_p_tip, r_tip_aug, r_p_total_tip,
                           r_final_bill, r_p_final_bill],
    8: _BASE + _COURSES + [r_sum_aug, r_p_total, r_tip, r_p_tip, r_tip_aug, r_p_total_tip,
                           r_final_bill, r_p_final_bill, r_each_pays, r_p_each_pays],
}

# Lines that must appear in the real terminal output for the step to count:
# (label, expected number). The number is compared with a tiny tolerance so
# the float noise in 198.82999999999998 never matters, but the line must be
# exactly "<label> <number>" — label, one space, value.
_TOTAL = ("Total bill so far:", 198.83)
_TIP = ("Tip amount:", 49.7075)
_TOTAL_TIP = ("Total with tip:", 248.5375)
_FINAL = ("Bill per person:", 62.134375)
_EACH = ("Each person pays:", 62.13)

EXPECTED_VALUES = {
    1: [],
    2: [],
    3: [],
    4: [_TOTAL],
    5: [_TOTAL, _TIP],
    6: [_TOTAL, _TIP, _TOTAL_TIP],
    7: [_TOTAL, _TIP, _TOTAL_TIP, _FINAL],
    8: [_TOTAL, _TIP, _TOTAL_TIP, _FINAL, _EACH],
}

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line. Remove them — every line must start at the very left.",
    "SyntaxError": "Python couldn't read that line. Check your quotes, parentheses and operators.",
    "NameError": "Python doesn't know one of those names. Check the spelling, and make sure it was created on an earlier line.",
    "TypeError": "Something was used the wrong way — check what you're adding, multiplying or passing to print().",
    "ZeroDivisionError": "Something was divided by zero — check that num_of_friends is 4.",
}


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `bill_splitter.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "bill_splitter.py"', stderr or "")
    return text.strip()


def _error_tip(stderr):
    last = (stderr or "").strip().splitlines()[-1:] or [""]
    kind = last[0].split(":")[0].strip()
    return _ERROR_TIPS.get(kind, "Your code crashed. Read the last line of the error in the terminal.")


def _line_has_value(lines, label, expected):
    pattern = re.compile(re.escape(label) + r" (-?\d+(?:\.\d+)?)")
    for ln in lines:
        m = pattern.fullmatch(ln)
        if m and abs(float(m.group(1)) - expected) < 1e-6:
            return True
    return False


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

    if outcome["timed_out"]:
        result.update(stderr=outcome["error"] or "Timed out.", message="Your code took too long to run.")
        return result

    stdout = outcome["stdout"].rstrip("\n")
    stderr = _clean_stderr(outcome["stderr"])
    result["stdout"], result["stderr"] = stdout, stderr

    if outcome["error"] or stderr:
        result["message"] = _error_tip(stderr or outcome["error"] or "")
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
    for label, expected in EXPECTED_VALUES[step]:
        if not _line_has_value(lines, label, expected):
            result["message"] = (f"The terminal should show a line that starts with {label} "
                                 "followed by a space and the right number — run it and compare.")
            return result

    result.update(passed=True, message=f"Step {step} cleared!", prints_expected=bool(EXPECTED_VALUES[step]))
    return result
