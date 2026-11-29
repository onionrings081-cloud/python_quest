"""Boss fight for Loops and Sequence Village — "The Cogwheel Spire".

Mirrors services/function_scope_boss_service.py (and the other boss services)
in shape and conventions, but grades the 19-step Pin Extractor workshop.
Content comes straight from loopsandsequencefinalboss.docx: defining a
function, str.split(), looping over lines, enumerate(), len(), str(),
augmented assignment (+=), an if/else guard for short lines, and finally
looping over a list of poems to build a list of pins.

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

WORLD_SLUG = "loops-sequence-village"
TOTAL_STEPS = 19

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "In this workshop you will create a pin extractor, the pin digits are hidden in each line of a poem."),
            ("p", "Start by creating a function called pin_extractor with a parameter poem. An empty function gives an error, so add pass inside the function momentarily to make it valid."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "You will need a variable to hold the secret code while you decode it, so remove pass and create a variable called secret_code inside the function and assign to it an empty string."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "While you work on the function it would be useful to have a function call for debugging purposes, so create a poem variable, outside the function, that contains this poem:"),
            ("code", "Stars and the moon\nshine in the sky\nwhite and bright\nuntil the end of the night"),
            ("p", "You can use a multi-line string for that."),
            ("p", "And then, call the function with the poem variable as argument."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "Now that you have added a function call you can see any error created inside the function in the terminal, and you can always use print to see the value of things."),
            ("p", "There is a digit of the pin hidden in every line, so inside the function use the split method to divide the string in a list of lines. Split the lines on the newline character (\\n), and assign the resulting list to a variable called lines."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "You need to work on each line independently: create a loop over lines that uses line as loop variable. Inside the loop, print line."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "The nth digit of the pin is hidden as the length of the nth word in the nth line."),
            ("p", "To find the length of the nth word, the next step is to separate the line of the poem into a list of words: inside the loop, create a variable words and assign to it the value of line split into words using the split method. Then, add a print call with words as its argument."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "As you learned in a previous lesson, the enumerate function allows you to keep track of the index while looping over an iterable:"),
            ("code", "fruits = ['apple', 'plum', 'bananas']\n\nfor index, item in enumerate(fruits):\n    print(index, item)\n\n# 0 apple\n# 1 plum\n# 2 bananas"),
            ("p", "The nth digit of the secret code comes from the nth word of the nth line, so you need to know what is the number of each line."),
            ("p", "Change the loop so that it iterates on enumerate(lines), and add another loop variable before line named line_index. Also, update the print call to print(line_index, line)."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "In the last line of the loop, update the print call so that it prints the word inside the words list at index line_index."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "The len function gives the length of a string. Update the second print call to print the length of that word."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "The length returned from len is an integer, you need to convert it to a string using the str function to be able to add it to the secret_code string."),
            ("p", "Update the print call to print the length as a string."),
        ],
    },
    {   # 11
        "blocks": [
            ("p", "Now you can concatenate str(len(words[line_index])) to secret_code."),
            ("p", "Remove the print call and use the augmented assignment += for concatenation."),
        ],
    },
    {   # 12
        "blocks": [
            ("p", "Remove the two print calls and add a return statement that returns secret_code on the last line in the function."),
        ],
    },
    {   # 13
        "blocks": [
            ("p", "Pass pin_extractor(poem) to the print function so you can see what the function is returning."),
        ],
    },
    {   # 14
        "blocks": [
            ("p", "Now the function is doing a good job in extracting the code from the poem, but there is an edge case to consider: the line of the poem could be shorter than expected, and that would make the function error out (you can try this removing the word bright from the poem)."),
            ("p", "Put the line secret_code += str(len(words[line_index])) in an if statement that checks that there are enough words in the words list."),
        ],
    },
    {   # 15
        "blocks": [
            ("p", "The third line of the poem is missing a third word, so the pin is shorter than expected."),
            ("p", "Add an else clause that concatenates a '0' to secret_code when there are not enough words, so that all lines of the poem are used to find digits."),
        ],
    },
    {   # 16
        "blocks": [
            ("p", "Now the pin extractor works, but it could be more efficient! It could extract the pin from many poems at the same time!"),
            ("p", "Add two more poems in the global scope, poem2 = 'The grass is green\\nhere and there\\nhoping for rain\\nbefore it turns yellow' and poem3 = 'There\\nonce\\nwas\\na\\ndragon', and for now, comment out the print with the call to pin_extractor."),
        ],
    },
    {   # 17
        "blocks": [
            ("p", "Update the function argument to be poems, then create a for loop around all the current content of the function that iterates over poems and uses poem as loop variable."),
        ],
    },
    {   # 18
        "blocks": [
            ("p", "Before the loop, create a new variable secret_codes that has a starting value of an empty list."),
            ("p", "Then replace the return secret_code line with a line that appends secret_code to the secret_codes list."),
        ],
    },
    {   # 19
        "blocks": [
            ("p", "Finally, return secret_codes, then uncomment the function call and update the argument to be [poem, poem2, poem3]."),
            ("p", "Now your function works with multiple poems at once, and can extract multiple pins! The pin_extractor function is completed."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["def, the name, one parameter, a colon — and pass on the next line, indented.",
        "def pin_extractor(poem):\n    pass"],
    2: ["Delete pass and put a plain empty string in its place.",
        "def pin_extractor(poem):\n    secret_code = ''"],
    3: ["The poem lives outside the function, in triple quotes. Then call the function with it.",
        "poem = '''Stars and the moon\nshine in the sky\nwhite and bright\nuntil the end of the night'''\n\npin_extractor(poem)"],
    4: [".split('\\n') cuts the string wherever there's a new line.",
        "lines = poem.split('\\n')"],
    5: ["A plain for loop over lines, with print(line) inside it.",
        "for line in lines:\n    print(line)"],
    6: ["Split each line again — this time on spaces — and print the list.",
        "words = line.split()\nprint(words)"],
    7: ["enumerate hands you the index first, then the item.",
        "for line_index, line in enumerate(lines):\n    print(line_index, line)\n    words = line.split()\n    print(words)"],
    8: ["The last print now shows one word from the list — the one at line_index.",
        "print(words[line_index])"],
    9: ["Wrap that word in len().", "print(len(words[line_index]))"],
    10: ["Wrap the length in str().", "print(str(len(words[line_index])))"],
    11: ["Swap that print for += on secret_code.",
         "secret_code += str(len(words[line_index]))"],
    12: ["No prints left inside the function, and return goes last — after the loop.",
         "    return secret_code"],
    13: ["Put the call inside print(), outside the function.", "print(pin_extractor(poem))"],
    14: ["Only add the digit if the list is long enough to have that index.",
         "if len(words) > line_index:\n    secret_code += str(len(words[line_index]))"],
    15: ["else runs when the line is too short — add the '0' there.",
         "else:\n    secret_code += '0'"],
    16: ["Two new global strings, and a # in front of the print call.",
         "poem2 = 'The grass is green\\nhere and there\\nhoping for rain\\nbefore it turns yellow'\npoem3 = 'There\\nonce\\nwas\\na\\ndragon'\n\n# print(pin_extractor(poem))"],
    17: ["Rename the parameter to poems, then indent everything under a for loop.",
         "def pin_extractor(poems):\n    for poem in poems:\n        secret_code = ''\n        ..."],
    18: ["Make the empty list before the loop, then append instead of return.",
         "secret_codes = []\nfor poem in poems:\n    ...\n    secret_codes.append(secret_code)"],
    19: ["return goes after the loop, and the call gets a list of all three poems.",
         "    return secret_codes\n\nprint(pin_extractor([poem, poem2, poem3]))"],
}

# --------------------------------------------------------------------------
# The three poems used throughout the workshop
# --------------------------------------------------------------------------
POEM_LINES = ["Stars and the moon", "shine in the sky", "white and bright", "until the end of the night"]
POEM_LINES_SHORT = ["Stars and the moon", "shine in the sky", "white and", "until the end of the night"]  # "bright" removed (steps 14-15)
POEM2_LINES = ["The grass is green", "here and there", "hoping for rain", "before it turns yellow"]
POEM3_LINES = ["There", "once", "was", "a", "dragon"]


# --------------------------------------------------------------------------
# AST helpers
# --------------------------------------------------------------------------
def _last_assign(stmts, var):
    """Value node of the last plain `var = ...` directly inside `stmts`
    (does not look inside nested function/if bodies)."""
    value = None
    for node in stmts:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            t = node.targets[0]
            if isinstance(t, ast.Name) and t.id == var:
                value = node.value
    return value


def _const_is(node, expected, expected_type):
    return (
        node is not None
        and isinstance(node, ast.Constant)
        and type(node.value) is expected_type
        and node.value == expected
    )


def _is_name(node, ident):
    return isinstance(node, ast.Name) and node.id == ident


def _get_func(t, name):
    for node in t.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    return None


def _sets(stmts, var, val, typ):
    v = _last_assign(stmts, var)
    return v is not None and _const_is(v, val, typ)


def _str_lines(node):
    """Lines of a string constant (stripped, blanks dropped) or None."""
    if node is None or not isinstance(node, ast.Constant) or not isinstance(node.value, str):
        return None
    return [ln.strip() for ln in node.value.split("\n") if ln.strip()]


def _poem_is(node, *variants):
    got = _str_lines(node)
    return got is not None and any(got == list(v) for v in variants)


def _is_split_call(node, base, sep):
    """`base.split()` (sep=None) or `base.split(sep)`."""
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "split"
            and _is_name(node.func.value, base)):
        return False
    if sep is None:
        return len(node.args) == 0 or (len(node.args) == 1 and _const_is(node.args[0], " ", str))
    return len(node.args) == 1 and _const_is(node.args[0], sep, str)


def _is_call(node, fname, nargs=None):
    ok = isinstance(node, ast.Call) and _is_name(node.func, fname)
    if ok and nargs is not None:
        ok = len(node.args) == nargs
    return ok


def _word_at_index(n):
    """words[line_index]"""
    return isinstance(n, ast.Subscript) and _is_name(n.value, "words") and _is_name(n.slice, "line_index")


def _len_word(n):
    return _is_call(n, "len", 1) and _word_at_index(n.args[0])


def _str_len_word(n):
    return _is_call(n, "str", 1) and _len_word(n.args[0])


def _print_calls(stmts):
    """Every print(...) call anywhere inside `stmts` (nested bodies included)."""
    calls = []
    for stmt in stmts:
        for node in ast.walk(stmt):
            if isinstance(node, ast.Call) and _is_name(node.func, "print") and not node.keywords:
                calls.append(node)
    return calls


def _has_print(stmts, pred):
    for call in _print_calls(stmts):
        if pred(call.args):
            return True
    return False


def _aug_concat(node, value_pred):
    return (isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add)
            and _is_name(node.target, "secret_code") and value_pred(node.value))


def _find_for(stmts):
    for node in stmts:
        if isinstance(node, ast.For):
            return node
    return None


def _top_call(t):
    """How pin_extractor is called at the top level: ('bare'|'print', call_node) or (None, None)."""
    for node in t.body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        c = node.value
        if _is_name(c.func, "pin_extractor"):
            return "bare", c
        if _is_name(c.func, "print") and not c.keywords and len(c.args) == 1 and _is_call(c.args[0], "pin_extractor"):
            return "print", c.args[0]
    return None, None


# --------------------------------------------------------------------------
# The single-poem body of pin_extractor (levels 2-15). From step 17 on the
# same body lives inside `for poem in poems:` — _core() is reused for both.
# --------------------------------------------------------------------------
def _core(stmts, level, tail=None):
    """Check the statements that make up the extractor for ONE poem.

    level  — how far into the workshop we are (2..15)
    tail   — what must close the body: None, "return" (return secret_code)
             or "append" (secret_codes.append(secret_code))
    """
    if any(isinstance(n, ast.Pass) for n in stmts):
        return False, "Remove pass — the function has real code in it now."
    if not _sets(stmts, "secret_code", "", str):
        return False, "Create secret_code = '' (an empty string) inside the function."
    if level < 4:
        return True, ""

    v = _last_assign(stmts, "lines")
    if v is None or not _is_split_call(v, "poem", "\n"):
        return False, "Inside the function, lines should be poem.split('\\n') — split on the newline character."
    if level < 5:
        return True, ""

    loop = _find_for(stmts)
    if loop is None:
        return False, "Create a for loop over lines inside the function."

    if level < 7:
        if not (_is_name(loop.target, "line") and _is_name(loop.iter, "lines")):
            return False, "Loop over lines using line as the loop variable: for line in lines:"
    else:
        tgt = loop.target
        if not (isinstance(tgt, ast.Tuple) and [e.id for e in tgt.elts if isinstance(e, ast.Name)] == ["line_index", "line"]):
            return False, "The loop needs two loop variables, line_index first and line second."
        if not (_is_call(loop.iter, "enumerate", 1) and _is_name(loop.iter.args[0], "lines")):
            return False, "Loop over enumerate(lines) so you know each line's number."
    body = loop.body

    if level == 5:
        if not _has_print(body, lambda a: len(a) == 1 and _is_name(a[0], "line")):
            return False, "Inside the loop, print(line)."
        return True, ""

    v = _last_assign(body, "words")
    if v is None or not _is_split_call(v, "line", None):
        return False, "Inside the loop, words should be line.split() — the line split into words."

    if level == 6:
        if not _has_print(body, lambda a: len(a) == 1 and _is_name(a[0], "words")):
            return False, "Add print(words) inside the loop."
        return True, ""

    if level == 7:
        if not _has_print(body, lambda a: len(a) == 2 and _is_name(a[0], "line_index") and _is_name(a[1], "line")):
            return False, "Update the print call to print(line_index, line)."
        if not _has_print(body, lambda a: len(a) == 1 and _is_name(a[0], "words")):
            return False, "print(words) should still be in the loop."
        return True, ""

    if level in (8, 9, 10):
        if not _has_print(body, lambda a: len(a) == 2 and _is_name(a[0], "line_index") and _is_name(a[1], "line")):
            return False, "print(line_index, line) should still be in the loop."
        if level == 8:
            if not _has_print(body, lambda a: len(a) == 1 and _word_at_index(a[0])):
                return False, "Update the last print call to print(words[line_index])."
        elif level == 9:
            if not _has_print(body, lambda a: len(a) == 1 and _len_word(a[0])):
                return False, "Update the print call to print(len(words[line_index]))."
        else:
            if not _has_print(body, lambda a: len(a) == 1 and _str_len_word(a[0])):
                return False, "Update the print call to print(str(len(words[line_index])))."
        return True, ""

    # ---- level 11 and up: the digit is concatenated onto secret_code ----
    if level < 14:
        if not any(_aug_concat(n, _str_len_word) for n in body):
            return False, "Inside the loop, use secret_code += str(len(words[line_index])) to concatenate the digit."
        if _has_print(body, lambda a: len(a) == 1 and _str_len_word(a[0])):
            return False, "Remove the print call — the digit goes into secret_code now."
    else:
        guard = next((n for n in body if isinstance(n, ast.If)), None)
        if guard is None:
            return False, "Put secret_code += str(len(words[line_index])) inside an if statement in the loop."
        names = {n.id for n in ast.walk(guard.test) if isinstance(n, ast.Name)}
        uses_len_words = any(_is_call(n, "len", 1) and _is_name(n.args[0], "words") for n in ast.walk(guard.test))
        if not (uses_len_words and "line_index" in names):
            return False, "The if should check that words has enough items for line_index — compare len(words) with line_index."
        if not any(_aug_concat(n, _str_len_word) for n in guard.body):
            return False, "secret_code += str(len(words[line_index])) should be inside the if."
        if level >= 15:
            if not any(_aug_concat(n, lambda v: _const_is(v, "0", str)) for n in guard.orelse):
                return False, "Add an else clause that does secret_code += '0' when there aren't enough words."

    if tail == "return":
        if any(isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and _is_name(n.value.func, "print")
               for n in stmts) or _print_calls(stmts):
            return False, "Remove the print calls inside the function."
        last = stmts[-1] if stmts else None
        if not (isinstance(last, ast.Return) and _is_name(last.value, "secret_code")):
            return False, "The last line of the function should be return secret_code."
    elif tail == "append":
        if _print_calls(stmts):
            return False, "Remove the print calls inside the function."
        last = stmts[-1] if stmts else None
        ok = (isinstance(last, ast.Expr) and isinstance(last.value, ast.Call)
              and isinstance(last.value.func, ast.Attribute) and last.value.func.attr == "append"
              and _is_name(last.value.func.value, "secret_codes")
              and len(last.value.args) == 1 and _is_name(last.value.args[0], "secret_code"))
        if not ok:
            return False, "Replace return secret_code with secret_codes.append(secret_code)."
        if any(isinstance(n, ast.Return) for s in stmts for n in ast.walk(s)):
            return False, "Remove the return secret_code line — the loop appends now."
    return True, ""


def _single_fn(t, level, tail=None):
    fn = _get_func(t, "pin_extractor")
    if fn is None:
        return None, False, "Create a function called pin_extractor at the top level."
    if [a.arg for a in fn.args.args] != ["poem"]:
        return None, False, "pin_extractor should take exactly one parameter, called poem."
    ok, msg = _core(fn.body, level, tail)
    return fn, ok, msg


def _multi_fn(t, tail, need_list=False, need_return=False):
    fn = _get_func(t, "pin_extractor")
    if fn is None:
        return None, False, "The pin_extractor function should still exist."
    if [a.arg for a in fn.args.args] != ["poems"]:
        return None, False, "Change the parameter of pin_extractor to poems."
    outer = next((n for n in fn.body if isinstance(n, ast.For)
                  and _is_name(n.iter, "poems") and _is_name(n.target, "poem")), None)
    if outer is None:
        return None, False, "Create a for loop around the content of the function: for poem in poems:"
    if any(isinstance(n, ast.Pass) for n in fn.body):
        return None, False, "Remove pass."
    ok, msg = _core(outer.body, 15, tail)
    if not ok:
        return None, False, msg
    if need_list:
        idx_loop = fn.body.index(outer)
        before = fn.body[:idx_loop]
        if not any(isinstance(n, ast.Assign) and len(n.targets) == 1 and _is_name(n.targets[0], "secret_codes")
                   and isinstance(n.value, ast.List) and not n.value.elts for n in before):
            return None, False, "Before the loop, create secret_codes = [] (an empty list)."
    if need_return:
        last = fn.body[-1]
        if not (last is not outer and isinstance(last, ast.Return) and _is_name(last.value, "secret_codes")):
            return None, False, "After the loop, return secret_codes."
    return fn, True, ""


# --------------------------------------------------------------------------
# Top-level (global scope) checks
# --------------------------------------------------------------------------
def _top_poem(t):
    v = _last_assign(t.body, "poem")
    if v is None:
        return False, "Create a poem variable outside the function, with the poem inside a multi-line string."
    if not _poem_is(v, POEM_LINES, POEM_LINES_SHORT):
        return False, "poem should contain the poem: Stars and the moon / shine in the sky / white and bright / until the end of the night — one line per line."
    return True, ""


def _top_poem_extras(t):
    ok, msg = _top_poem(t)
    if not ok:
        return False, msg
    if not _poem_is(_last_assign(t.body, "poem2"), POEM2_LINES):
        return False, "poem2 should be 'The grass is green\\nhere and there\\nhoping for rain\\nbefore it turns yellow'."
    if not _poem_is(_last_assign(t.body, "poem3"), POEM3_LINES):
        return False, "poem3 should be 'There\\nonce\\nwas\\na\\ndragon'."
    return True, ""


def _call_arg_poem(call):
    return len(call.args) == 1 and _is_name(call.args[0], "poem")


# --------------------------------------------------------------------------
# One requirement function per step
# --------------------------------------------------------------------------
def r1(t):
    fn = _get_func(t, "pin_extractor")
    if fn is None:
        return False, "Create a function called pin_extractor."
    if [a.arg for a in fn.args.args] != ["poem"]:
        return False, "pin_extractor should take exactly one parameter, called poem."
    if not any(isinstance(n, ast.Pass) for n in fn.body):
        return False, "Add pass inside the function so it isn't empty."
    return True, ""


def r2(t):
    _, ok, msg = _single_fn(t, 2)
    return ok, msg


def _step_call(t, level, kind):
    """Steps 3-15: poem at top level + the call to pin_extractor."""
    ok, msg = _top_poem(t)
    if not ok:
        return False, msg
    k, call = _top_call(t)
    if k is None:
        if kind == "print":
            return False, "Pass pin_extractor(poem) to print() at the top level."
        return False, "Call pin_extractor with poem as argument, outside the function."
    if not _call_arg_poem(call):
        return False, "Call the function with the poem variable as its only argument: pin_extractor(poem)."
    if kind == "print" and k != "print":
        return False, "Pass pin_extractor(poem) to the print function so you can see what it returns."
    return True, ""


def _make_single(level, kind, tail=None):
    def check(t):
        _, ok, msg = _single_fn(t, level, tail)
        if not ok:
            return False, msg
        return _step_call(t, level, kind)
    return check


r3 = _make_single(3, "any")
r4 = _make_single(4, "any")
r5 = _make_single(5, "any")
r6 = _make_single(6, "any")
r7 = _make_single(7, "any")
r8 = _make_single(8, "any")
r9 = _make_single(9, "any")
r10 = _make_single(10, "any")
r11 = _make_single(11, "any")
r12 = _make_single(12, "any", "return")
r13 = _make_single(13, "print", "return")
r14 = _make_single(14, "print", "return")
r15 = _make_single(15, "print", "return")


def r16(t):
    _, ok, msg = _single_fn(t, 15, "return")
    if not ok:
        return False, msg
    ok, msg = _top_poem_extras(t)
    if not ok:
        return False, msg
    k, _ = _top_call(t)
    if k is not None:
        return False, "Comment out the print with the call to pin_extractor for now (put a # at the start of the line)."
    return True, ""


def _multi_top(t):
    ok, msg = _top_poem_extras(t)
    if not ok:
        return False, msg
    return True, ""


def r17(t):
    _, ok, msg = _multi_fn(t, "return")
    if not ok:
        return False, msg
    ok, msg = _multi_top(t)
    if not ok:
        return False, msg
    if _top_call(t)[0] is not None:
        return False, "Keep the call to pin_extractor commented out until the last step."
    return True, ""


def r18(t):
    _, ok, msg = _multi_fn(t, "append", need_list=True)
    if not ok:
        return False, msg
    ok, msg = _multi_top(t)
    if not ok:
        return False, msg
    if _top_call(t)[0] is not None:
        return False, "Keep the call to pin_extractor commented out until the last step."
    return True, ""


def r19(t):
    _, ok, msg = _multi_fn(t, "append", need_list=True, need_return=True)
    if not ok:
        return False, msg
    ok, msg = _multi_top(t)
    if not ok:
        return False, msg
    k, call = _top_call(t)
    if k != "print":
        return False, "Uncomment the function call: print(pin_extractor([poem, poem2, poem3]))."
    arg_ok = (len(call.args) == 1 and isinstance(call.args[0], ast.List)
              and [e.id for e in call.args[0].elts if isinstance(e, ast.Name)] == ["poem", "poem2", "poem3"]
              and len(call.args[0].elts) == 3)
    if not arg_ok:
        return False, "Update the argument to be the list [poem, poem2, poem3]."
    return True, ""


STEP_REQUIREMENTS = {
    1: [r1], 2: [r2], 3: [r3], 4: [r4], 5: [r5], 6: [r6], 7: [r7], 8: [r8], 9: [r9],
    10: [r10], 11: [r11], 12: [r12], 13: [r13], 14: [r14], 15: [r15], 16: [r16],
    17: [r17], 18: [r18], 19: [r19],
}

# --------------------------------------------------------------------------
# Lines that must appear in the real terminal output for the step to count.
# A tuple means "any one of these" (the student may or may not have removed
# the word 'bright' to try the edge case in step 14).
# --------------------------------------------------------------------------
EXPECTED_LINES = {
    1: [],
    2: [],
    3: [],
    4: [],
    5: ["Stars and the moon", "shine in the sky", "white and bright", "until the end of the night"],
    6: ["['Stars', 'and', 'the', 'moon']"],
    7: ["0 Stars and the moon", "1 shine in the sky"],
    8: ["Stars", "in", "bright", "of"],
    9: ["5", "2", "6", "2"],
    10: ["5", "2", "6", "2"],
    11: [],
    12: [],
    13: ["5262"],
    14: [("5262", "522")],
    15: [("5262", "5202")],
    16: [],
    17: [],
    18: [],
    19: [("['5262', '3346', '50000']", "['5202', '3346', '50000']")],
}

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line that don't line up. Check exactly which lines belong inside the function and inside the loop.",
    "SyntaxError": "Python couldn't read that line. Check your colons, quotes, parentheses and commas.",
    "NameError": "Python doesn't know one of those names. Check the spelling — and whether the variable is defined before you use it.",
    "TypeError": "Something was combined the wrong way — remember that len() gives an integer, and you can only add a string to a string.",
    "IndexError": "A list index is out of range — a line has fewer words than you asked for. Step 14 shows how to guard against that.",
    "AttributeError": "Python doesn't recognise that method — check the spelling of split or append.",
}


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `pin_extractor.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "pin_extractor.py"', stderr or "")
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
    for expected in EXPECTED_LINES[step]:
        options = expected if isinstance(expected, tuple) else (expected,)
        if not any(opt in lines for opt in options):
            result["message"] = "The terminal output isn't what this step expects yet — run it and compare."
            return result

    result.update(passed=True, message=f"Step {step} cleared!", prints_expected=bool(EXPECTED_LINES[step]))
    return result
