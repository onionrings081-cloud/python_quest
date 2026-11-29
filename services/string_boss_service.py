"""Boss fight for String Village — "Employee Profile Generator".

Mirrors services/boss_service.py (Variable and Datatype Village) exactly in
shape and conventions, but grades the 18-step Employee Profile Generator
workshop instead of the Report Card Printer. Content comes straight from
MISSIONS/stringboss.docx.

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

WORLD_SLUG = "string-village"
TOTAL_STEPS = 18

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "In this workshop, you will practice Python strings by building an Employee Profile Generator. As you may recall, you can create a string by enclosing text inside either single (') or double (\") quotes."),
            ("code", "greeting = 'Hello'\nprint(greeting)\n\n# Output: Hello"),
            ("p", "Create a variable first_name which stores the string John and a variable last_name which stores the string Doe. Then print first_name and last_name."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "In Python, you can combine strings using the + operator. This is called concatenation."),
            ("code", "greeting = 'Hello' + 'World'\nprint(greeting)\n\n# Output: HelloWorld"),
            ("p", "Create a variable full_name by concatenating first_name and last_name. Then print full_name."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "If you concatenate two strings like 'John' + 'Doe', the result is 'JohnDoe' with no space. To fix this, you need to concatenate a string containing a space (' ') between them."),
            ("p", "Update your full_name variable so it concatenates the first_name variable, a space (' '), and the last_name variable, in that order, using the + operator."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "Next, create a variable address to store the employee's address. Assign it the string 123 Main Street, and finally print address."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "Now, your address seems incomplete. You also want to add the apartment number where the employee lives, so you should modify the variable."),
            ("p", "When you want to add content to the end of an existing string variable, you can use the augmented assignment operator, +=. This is shorter than writing var = var + 'new text'."),
            ("code", "greeting = 'Hello'\ngreeting += ' World'\nprint(greeting)\n\n# Hello World"),
            ("p", "Remember that strings are immutable, therefore this operation does not change the original string. Instead it creates a new string and reassigns it to the variable."),
            ("p", "Use the += operator to add the string , Apartment 4B to your address variable."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "The output in the terminal is getting crowded. Before you continue, it's time to clean it up."),
            ("p", "Remove all the print() statements from your code."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "Now create a variable named employee_age and assign it the integer 28."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "Now, you want to create a string that displays the employee's age."),
            ("p", "Start by creating a variable employee_info and assign it the result of concatenating, using the + operator: the full_name variable, then a string consisting of the characters is preceded and followed by a space (that is, ' is ')."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "Update the employee_info assignment to also concatenate employee_age at the end, using the + operator."),
            ("p", "Once you've done so, you'll see a TypeError in the terminal. In the next step, you'll work on fixing it."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "As you can see, Python raised a TypeError: can only concatenate str (not \"int\") to str. This happens because Python does not allow you to concatenate text (strings) and numbers (integers) directly."),
            ("p", "To fix this, you must convert the number to a string first using the str() function, which returns the string version of a value:"),
            ("code", "my_num = str(42)\nprint(type(my_num))\n\n# <class 'str'>"),
            ("p", "Update your employee_info assignment to convert employee_age to a string using str(employee_age)."),
        ],
    },
    {   # 11
        "blocks": [
            ("p", "Now complete the sentence by updating the employee_info assignment to also concatenate the string  years old at the end, using the + operator. Remember to include a space at the beginning of your string."),
            ("p", "Finally, print employee_info."),
        ],
    },
    {   # 12
        "blocks": [
            ("p", "Now you're going to use the str() function one more time. Just like with age, you must convert any numeric variable to a string before concatenating it with other text."),
            ("p", "Create a variable named experience_years and assign it the integer 5."),
            ("p", "Then, create a variable experience_info. Assign it a string formed by concatenating 'Experience: ', the experience_years variable (converted to a string), and ' years', using the + operator. Print the result to the terminal."),
        ],
    },
    {   # 13
        "blocks": [
            ("p", "Concatenating many strings using + and converting numbers using str() can get messy and hard to read."),
            ("p", "Python 3.6 introduced f-strings to solve this. By adding the letter f before the opening quote, you can put variables and expressions inside replacement fields represented by curly braces {}."),
            ("code", "name = 'John'\nprint(f'Hello {name}')\n\n# Output: Hello John"),
            ("p", "Create a variable employee_card and assign it an f-string that displays Employee: followed by a space and the value of the full_name variable."),
        ],
    },
    {   # 14
        "blocks": [
            ("p", "Currently, employee_card only shows the employee's name. Now you're going to add more information to it."),
            ("p", "Update the employee_card assignment to include the employee's age. The final string should look like this: Employee: [name] | Age: [age] — with [name] replaced with the employee's name, and [age] replaced with the employee's age."),
        ],
    },
    {   # 15
        "blocks": [
            ("p", "Now it's time to add the final details to the card."),
            ("p", "Create a variable named position with the value of the string Data Analyst and a variable named salary with the value of the integer 75000."),
            ("p", "Then, update your employee_card f-string to include the position and salary. It should follow this exact format: Employee: [full_name] | Age: [employee_age] | Position: [position] | Salary: $[salary]."),
            ("p", "Finally, print employee_card to see the result."),
        ],
    },
    {   # 16
        "blocks": [
            ("p", "When working with strings, you'll often need to extract a specific portion of a string. This is called slicing."),
            ("p", "The syntax is string[start:stop], where start is the index where the slice begins (inclusive) and stop is the index where the slice ends (exclusive). For example, if text = 'Python', then text[0:2] gives 'Py'."),
            ("p", "Define employee_code as 'DEV-2026-JD-001'. After that, create a variable department and assign it the slice of employee_code from index 0 to 3. Then print department to the terminal."),
        ],
    },
    {   # 17
        "blocks": [
            ("p", "You can slice from any part of the string, not just the beginning."),
            ("p", "Create a variable year_code and assign it the slice of employee_code from index 4 to 8. This will extract 2026."),
            ("p", "Then create a variable initials and assign it the slice of employee_code from index 9 to 11. This will extract JD."),
            ("p", "Finally, print both variables to the terminal."),
        ],
    },
    {   # 18
        "blocks": [
            ("p", "You can also use negative numbers to slice from the end of a string. -1 refers to the last character, -2 the second-to-last, and so on."),
            ("p", "To get the last three characters of a string, you can use string[-3:]. Note how the stop parameter is omitted after the colon — this means the slicing proceeds up to the string boundary."),
            ("p", "Create a variable named last_three. Use negative indexing to extract the last three characters from employee_code (which represent the ID number). Finally, print last_three to the terminal."),
            ("p", "With that, the Employee Profile Generator is complete."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["Two variables, two strings. Quotes are what make them strings, kid.",
        "first_name = 'John', last_name = 'Doe' — then print(first_name) and print(last_name)."],
    2: ["Just smash them together with +. No space yet — that's the next step's problem.",
        "full_name = first_name + last_name, then print(full_name). Yeah, it'll read JohnDoe. On purpose."],
    3: ["You're missing a space. Put one right in the middle, in quotes.",
        "full_name = first_name + ' ' + last_name — that lone space between the quotes is the whole fix."],
    4: ["Same pattern as always. Name it, quote it, print it.",
        "address = '123 Main Street', then print(address)."],
    5: ["Don't retype the whole address. Add to the end with +=.",
        "address += ', Apartment 4B' — that comma-space goes right at the front of the new text."],
    6: ["Don't touch your variables. Just delete every line that starts with print(.",
        "Every print() statement, gone. Everything else stays exactly as it was."],
    7: ["A plain number, no quotes — that's an integer, not a string.",
        "employee_age = 28"],
    8: ["Three pieces glued with +: the name, then a string that's just a space, 'is', a space.",
        "employee_info = full_name + ' is ' — mind the space before AND after 'is'."],
    9: ["Just tack employee_age onto the end with another +. Yes, it'll break. That's expected.",
        "employee_info = full_name + ' is ' + employee_age — Python will throw a TypeError, and that's fine for now."],
    10: ["Wrap the number in str() so Python can concatenate it.",
         "employee_info = full_name + ' is ' + str(employee_age)"],
    11: ["One more piece at the end: a string with a leading space, then 'years old'.",
         "employee_info = full_name + ' is ' + str(employee_age) + ' years old' — then print(employee_info)."],
    12: ["New variable, new sentence, same recipe as employee_info.",
         "experience_years = 5, then experience_info = 'Experience: ' + str(experience_years) + ' years', then print it."],
    13: ["Put an f right before the opening quote, and drop full_name inside curly braces.",
         "employee_card = f'Employee: {full_name}'"],
    14: ["Add more text and another set of curly braces inside the same f-string.",
         "employee_card = f'Employee: {full_name} | Age: {employee_age}'"],
    15: ["Two new variables first, then stretch the f-string to include both.",
         "position = 'Data Analyst', salary = 75000, then employee_card = f'Employee: {full_name} | Age: {employee_age} | Position: {position} | Salary: ${salary}' — then print it."],
    16: ["Square brackets, start index, colon, stop index.",
         "employee_code = 'DEV-2026-JD-001', then department = employee_code[0:3], then print(department)."],
    17: ["Same slicing pattern, just different start/stop numbers for each variable.",
         "year_code = employee_code[4:8], initials = employee_code[9:11] — print both."],
    18: ["Negative index, empty stop. That grabs everything from there to the end.",
         "last_three = employee_code[-3:] — then print(last_three)."],
}


# --------------------------------------------------------------------------
# AST helpers — only top-level statements count, exactly like a beginner script.
# --------------------------------------------------------------------------
def _last_assign(tree, var):
    """The value of the last plain `var = ...` assignment (AugAssign, i.e.
    `var += ...`, is intentionally ignored here — checked separately with
    a dedicated helper, since it doesn't rebind `var` to a brand-new literal)."""
    value = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            t = node.targets[0]
            if isinstance(t, ast.Name) and t.id == var:
                value = node.value
    return value


def _has_assign(tree, var):
    return _last_assign(tree, var) is not None


def _const_str(node, expected):
    return isinstance(node, ast.Constant) and type(node.value) is str and node.value == expected


def _int_value(node):
    """Returns the int value of a plain int literal OR a negative int literal
    (which Python's ast represents as UnaryOp(USub, Constant(n)), not as a
    negative Constant). Returns None if `node` isn't an int literal at all."""
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        inner = node.operand
        if isinstance(inner, ast.Constant) and type(inner.value) is int:
            return -inner.value
    return None


def _const_int(node, expected):
    return _int_value(node) == expected


def _is_name(node, ident):
    return isinstance(node, ast.Name) and node.id == ident


def _is_str_call(node, ident):
    return (
        isinstance(node, ast.Call) and _is_name(node.func, "str")
        and len(node.args) == 1 and not node.keywords and _is_name(node.args[0], ident)
    )


def _flatten_add(node):
    """Flattens a left-associative chain of `a + b + c` into [a, b, c]."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _flatten_add(node.left) + _flatten_add(node.right)
    return [node]


def _print_calls(tree):
    calls = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _is_name(node.func, "print"):
            calls.append(node)
    return calls


def _any_print(tree, predicate):
    return any(predicate(c.args) for c in _print_calls(tree) if not c.keywords)


def _no_print_statements(tree):
    """True once every print(...) has been removed from top-level code."""
    return len(_print_calls(tree)) == 0


# ---- individual variable / concatenation requirement checks ----
def r_first_name(t):
    v = _last_assign(t, "first_name")
    if v is None:
        return False, "There's no variable called first_name holding a plain string yet."
    if not _const_str(v, "John"):
        return False, "first_name should be the string 'John'."
    return True, ""


def r_last_name(t):
    v = _last_assign(t, "last_name")
    if v is None:
        return False, "There's no variable called last_name holding a plain string yet."
    if not _const_str(v, "Doe"):
        return False, "last_name should be the string 'Doe'."
    return True, ""


def r_p_first_name(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "first_name"))
    return ok, "I can't find a print(first_name) call."


def r_p_last_name(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "last_name"))
    return ok, "I can't find a print(last_name) call."


def _full_name_parts(t):
    v = _last_assign(t, "full_name")
    if v is None:
        return None
    return _flatten_add(v)


def r_full_name_nospace(t):
    parts = _full_name_parts(t)
    if parts is None:
        return False, "There's no variable called full_name yet."
    if not (len(parts) == 2 and _is_name(parts[0], "first_name") and _is_name(parts[1], "last_name")):
        return False, "full_name should be first_name + last_name — nothing else, yet."
    return True, ""


def r_p_full_name(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "full_name"))
    return ok, "I can't find a print(full_name) call."


def r_full_name_space(t):
    parts = _full_name_parts(t)
    if parts is None:
        return False, "There's no variable called full_name yet."
    if not (len(parts) == 3 and _is_name(parts[0], "first_name") and _const_str(parts[1], " ")
            and _is_name(parts[2], "last_name")):
        return False, "full_name should concatenate first_name + ' ' + last_name, in that order."
    return True, ""


def r_address(t):
    v = _last_assign(t, "address")
    if v is None:
        return False, "There's no variable called address holding a plain string yet."
    if not _const_str(v, "123 Main Street"):
        return False, "address should be the string '123 Main Street'."
    return True, ""


def r_p_address(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "address"))
    return ok, "I can't find a print(address) call."


def r_address_apartment(t):
    found = False
    for node in t.body:
        if isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and node.target.id == "address" \
                and isinstance(node.op, ast.Add) and _const_str(node.value, ", Apartment 4B"):
            found = True
    if not found:
        return False, "I can't find address += ', Apartment 4B' — the += operator, with that exact text."
    return True, ""


def r_no_prints(t):
    return _no_print_statements(t), "There are still print() statements in your code — remove all of them."


def r_employee_age(t):
    v = _last_assign(t, "employee_age")
    if v is None:
        return False, "There's no variable called employee_age yet."
    if not _const_int(v, 28):
        return False, "employee_age should be the integer 28 — no quotes."
    return True, ""


def _employee_info_parts(t):
    v = _last_assign(t, "employee_info")
    if v is None:
        return None
    return _flatten_add(v)


def r_employee_info_step8(t):
    parts = _employee_info_parts(t)
    if parts is None:
        return False, "There's no variable called employee_info yet."
    if not (len(parts) == 2 and _is_name(parts[0], "full_name") and _const_str(parts[1], " is ")):
        return False, "employee_info should be full_name + ' is ' (a space, then 'is', then a space)."
    return True, ""


def r_employee_info_step9(t):
    parts = _employee_info_parts(t)
    if parts is None:
        return False, "There's no variable called employee_info yet."
    if not (len(parts) == 3 and _is_name(parts[0], "full_name") and _const_str(parts[1], " is ")
            and _is_name(parts[2], "employee_age")):
        return False, "employee_info should now be full_name + ' is ' + employee_age (yes, this will TypeError)."
    return True, ""


def r_employee_info_step10(t):
    parts = _employee_info_parts(t)
    if parts is None:
        return False, "There's no variable called employee_info yet."
    if not (len(parts) == 3 and _is_name(parts[0], "full_name") and _const_str(parts[1], " is ")
            and _is_str_call(parts[2], "employee_age")):
        return False, "employee_info should be full_name + ' is ' + str(employee_age)."
    return True, ""


def r_employee_info_step11(t):
    parts = _employee_info_parts(t)
    if parts is None:
        return False, "There's no variable called employee_info yet."
    if not (len(parts) == 4 and _is_name(parts[0], "full_name") and _const_str(parts[1], " is ")
            and _is_str_call(parts[2], "employee_age") and _const_str(parts[3], " years old")):
        return False, "employee_info should be full_name + ' is ' + str(employee_age) + ' years old'."
    return True, ""


def r_p_employee_info(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "employee_info"))
    return ok, "I can't find a print(employee_info) call."


def r_experience_years(t):
    v = _last_assign(t, "experience_years")
    if v is None:
        return False, "There's no variable called experience_years yet."
    if not _const_int(v, 5):
        return False, "experience_years should be the integer 5 — no quotes."
    return True, ""


def r_experience_info(t):
    v = _last_assign(t, "experience_info")
    if v is None:
        return False, "There's no variable called experience_info yet."
    parts = _flatten_add(v)
    if not (len(parts) == 3 and _const_str(parts[0], "Experience: ")
            and _is_str_call(parts[1], "experience_years") and _const_str(parts[2], " years")):
        return False, "experience_info should be 'Experience: ' + str(experience_years) + ' years'."
    return True, ""


def r_p_experience_info(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "experience_info"))
    return ok, "I can't find a print(experience_info) call."


def _fstring_values(node):
    """Names/attributes referenced inside an f-string's {} fields, as identifiers, in order."""
    if not isinstance(node, ast.JoinedStr):
        return None
    names = []
    for v in node.values:
        if isinstance(v, ast.FormattedValue):
            if isinstance(v.value, ast.Name):
                names.append(v.value.id)
            else:
                names.append(None)  # something more complex than a bare name
    return names


def _fstring_text(node):
    """Literal (non-field) text pieces of an f-string, concatenated, for a loose text check."""
    if not isinstance(node, ast.JoinedStr):
        return None
    text = ""
    for v in node.values:
        if isinstance(v, ast.Constant):
            text += str(v.value)
        elif isinstance(v, ast.FormattedValue):
            text += "{}"
    return text


def r_employee_card_step13(t):
    v = _last_assign(t, "employee_card")
    if v is None:
        return False, "There's no variable called employee_card yet — and it needs to be an f-string."
    names = _fstring_values(v)
    if names is None:
        return False, "employee_card needs to be an f-string (starts with f before the quote)."
    if names != ["full_name"]:
        return False, "employee_card's f-string should show full_name inside curly braces."
    text = _fstring_text(v)
    if "Employee: {}" not in text.replace(" ", " "):
        return False, "employee_card should read exactly: Employee: {full_name}"
    return True, ""


def r_employee_card_step14(t):
    v = _last_assign(t, "employee_card")
    if v is None:
        return False, "There's no variable called employee_card yet."
    names = _fstring_values(v)
    if names != ["full_name", "employee_age"]:
        return False, "employee_card's f-string should show full_name, then employee_age, each inside its own curly braces."
    text = (_fstring_text(v) or "")
    if "Employee:" not in text or "Age:" not in text or "|" not in text:
        return False, "employee_card should read: Employee: {full_name} | Age: {employee_age}"
    return True, ""


def r_employee_card_step15(t):
    v = _last_assign(t, "employee_card")
    if v is None:
        return False, "There's no variable called employee_card yet."
    names = _fstring_values(v)
    if names != ["full_name", "employee_age", "position", "salary"]:
        return False, ("employee_card's f-string should show, in order: full_name, employee_age, "
                        "position, and salary.")
    text = (_fstring_text(v) or "")
    for piece in ("Employee:", "Age:", "Position:", "Salary: $"):
        if piece not in text:
            return False, "employee_card should follow: Employee: {full_name} | Age: {employee_age} | Position: {position} | Salary: ${salary}"
    return True, ""


def r_position(t):
    v = _last_assign(t, "position")
    if v is None:
        return False, "There's no variable called position yet."
    if not _const_str(v, "Data Analyst"):
        return False, "position should be the string 'Data Analyst'."
    return True, ""


def r_salary(t):
    v = _last_assign(t, "salary")
    if v is None:
        return False, "There's no variable called salary yet."
    if not _const_int(v, 75000):
        return False, "salary should be the integer 75000 — no quotes, no $ sign."
    return True, ""


def r_p_employee_card(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "employee_card"))
    return ok, "I can't find a print(employee_card) call."


def r_employee_code(t):
    v = _last_assign(t, "employee_code")
    if v is None:
        return False, "There's no variable called employee_code yet."
    if not _const_str(v, "DEV-2026-JD-001"):
        return False, "employee_code should be the string 'DEV-2026-JD-001'."
    return True, ""


def _is_slice(node, ident, lower, upper, lower_none=False, upper_none=False):
    if not (isinstance(node, ast.Subscript) and _is_name(node.value, ident) and isinstance(node.slice, ast.Slice)):
        return False
    s = node.slice
    if lower_none:
        if s.lower is not None:
            return False
    else:
        if not (s.lower is not None and _const_int(s.lower, lower)):
            return False
    if upper_none:
        if s.upper is not None:
            return False
    else:
        if not (s.upper is not None and _const_int(s.upper, upper)):
            return False
    return True


def r_department(t):
    v = _last_assign(t, "department")
    if v is None:
        return False, "There's no variable called department yet."
    if not _is_slice(v, "employee_code", 0, 3):
        return False, "department should be employee_code[0:3]."
    return True, ""


def r_p_department(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "department"))
    return ok, "I can't find a print(department) call."


def r_year_code(t):
    v = _last_assign(t, "year_code")
    if v is None:
        return False, "There's no variable called year_code yet."
    if not _is_slice(v, "employee_code", 4, 8):
        return False, "year_code should be employee_code[4:8]."
    return True, ""


def r_initials(t):
    v = _last_assign(t, "initials")
    if v is None:
        return False, "There's no variable called initials yet."
    if not _is_slice(v, "employee_code", 9, 11):
        return False, "initials should be employee_code[9:11]."
    return True, ""


def r_p_year_and_initials(t):
    ok = (_any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "year_code"))
          and _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "initials")))
    return ok, "I can't find both print(year_code) and print(initials)."


def r_last_three(t):
    v = _last_assign(t, "last_three")
    if v is None:
        return False, "There's no variable called last_three yet."
    if isinstance(v, ast.Subscript) and _is_name(v.value, "employee_code") and isinstance(v.slice, ast.Slice):
        s = v.slice
        if s.lower is not None and _const_int(s.lower, -3) and s.upper is None:
            return True, ""
    return False, "last_three should be employee_code[-3:] — negative start, no stop."


def r_p_last_three(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "last_three"))
    return ok, "I can't find a print(last_three) call."


# What each step needs, in the order the student should have done it.
STEP_REQUIREMENTS = {
    1:  [r_first_name, r_last_name, r_p_first_name, r_p_last_name],
    2:  [r_first_name, r_last_name, r_full_name_nospace, r_p_full_name],
    3:  [r_first_name, r_last_name, r_full_name_space],
    4:  [r_first_name, r_last_name, r_full_name_space, r_address, r_p_address],
    5:  [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment],
    6:  [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment, r_no_prints],
    7:  [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment, r_no_prints,
         r_employee_age],
    8:  [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment, r_no_prints,
         r_employee_age, r_employee_info_step8],
    9:  [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment, r_no_prints,
         r_employee_age, r_employee_info_step9],
    10: [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment, r_no_prints,
         r_employee_age, r_employee_info_step10],
    11: [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment,
         r_employee_age, r_employee_info_step11, r_p_employee_info],
    12: [r_first_name, r_last_name, r_full_name_space, r_address, r_address_apartment,
         r_employee_age, r_employee_info_step11, r_p_employee_info,
         r_experience_years, r_experience_info, r_p_experience_info],
    13: [r_first_name, r_last_name, r_full_name_space, r_employee_age, r_experience_years,
         r_employee_card_step13],
    14: [r_first_name, r_last_name, r_full_name_space, r_employee_age, r_experience_years,
         r_employee_card_step14],
    15: [r_first_name, r_last_name, r_full_name_space, r_employee_age, r_experience_years,
         r_position, r_salary, r_employee_card_step15, r_p_employee_card],
    16: [r_position, r_salary, r_employee_card_step15,
         r_employee_code, r_department, r_p_department],
    17: [r_employee_code, r_department, r_year_code, r_initials, r_p_year_and_initials],
    18: [r_employee_code, r_year_code, r_initials, r_last_three, r_p_last_three],
}

# Lines that must appear in the real terminal output for the step to count.
EXPECTED_LINES = {
    1: ["John", "Doe"],
    2: ["JohnDoe"],
    3: [],
    4: ["123 Main Street"],
    5: [],
    6: [],
    7: [],
    8: [],
    9: [],
    10: [],
    11: ["John Doe is 28 years old"],
    12: ["Experience: 5 years"],
    13: [],
    14: [],
    15: ["Employee: John Doe | Age: 28 | Position: Data Analyst | Salary: $75000"],
    16: ["DEV"],
    17: ["2026", "JD"],
    18: ["001"],
}

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line. Remove them — every line must start at the very left.",
    "SyntaxError": "Python couldn't read that line. Check your quotes, parentheses and equals signs.",
    "NameError": "Python doesn't know one of those names. Check the spelling — and quotes around text.",
    "TypeError": "Something was concatenated the wrong way — check what's being added to what.",
}

# Steps where a TypeError is the *expected*, correct outcome (the lesson is
# deliberately walking the student into it before fixing it next step).
_EXPECTED_ERROR_STEPS = {9}


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `employee_card.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "employee_card.py"', stderr or "")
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

    # Step 9 deliberately produces a TypeError — that's the correct outcome,
    # so a str + int TypeError there passes the AST checks instead of failing.
    if outcome["error"] or stderr:
        if not (step in _EXPECTED_ERROR_STEPS and "TypeError" in stderr):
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
        if expected not in lines:
            result["message"] = "The terminal output isn't what this step expects yet — run it and compare."
            return result

    result.update(passed=True, message=f"Step {step} cleared!", prints_expected=bool(EXPECTED_LINES[step]))
    return result
