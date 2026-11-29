"""Boss fight for Boolean and Conditional Village — "The Ticket Booth".

Mirrors services/string_boss_service.py (String Village) and
services/numeric_boss_service.py (Numeric and Math Operation Village) in
shape and conventions, but grades the 21-step Movie Ticket Booking
Calculator workshop instead. Content comes straight from
MISSIONS/boleanandconditionalboss.docx: comparison operators, if/elif/else,
truthy/falsy values, and the and/or/not operators, combined to decide who
may book a movie ticket and how much it costs.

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

WORLD_SLUG = "boolean-village"
TOTAL_STEPS = 21

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "In this workshop, you will practice booleans and conditional statements by building a movie ticket booking calculator."),
            ("p", "Begin by declaring variables that store information about the user and the movie show."),
            ("p", "Create a variable named base_price to store the base price of the movie ticket and set its value to 15. Create another variable named age to store the user's age and set its value to 21."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "Now you need to store some string values about the movie ticket."),
            ("p", "Create a variable named seat_type to store the type of seat the user has selected and set its value to the string Gold. Create another variable named show_time to store the show time of the movie and set its value to the string Evening."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "As you learned in previous lessons, in Python, an if statement can be used to run code depending on if a condition is true."),
            ("p", "An if statement consists of the if keyword, followed by a condition and a colon. The code to run when the condition is true, which must be indented, is called the body of the if statement."),
            ("code", "if condition:\n    pass  # code to execute if condition is True"),
            ("p", "In this step, you will check if the user is eligible to book a movie ticket based on their age."),
            ("p", "Create an if statement to check if age is greater than 17. Inside the body of the if statement, print User is eligible to book a ticket. This will print the message only when the user's age is greater than 17."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "Now you will check whether the user is allowed to book an evening show based on their age."),
            ("p", "Create an if statement to check if age is greater than or equal to 21. Inside the body of the if statement, print User is eligible for Evening shows."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "In the previous step, you checked a condition using an if statement. The else clause is used to handle the case when the condition is false. Here's the syntax of an if...else statement:"),
            ("code", "if condition:\n    pass  # code to execute if condition is True\nelse:\n    pass  # code to execute if condition is False"),
            ("p", "Now, add an else clause to your if statement and print User is not eligible for Evening shows inside the else body. This will print only when the condition in the if statement is false."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "Some information can only be true or false. As you have learned in previous lessons, this can be represented using boolean values."),
            ("p", "Create a variable named is_member to indicate whether the user is a member and set its value to True."),
            ("p", "Below the is_member variable create another variable named is_weekend to indicate whether the movie show is on a weekend and set its value to False. Do not surround the value with quotes."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "The user qualifies for a membership discount if they are a member."),
            ("p", "Create a variable named discount and set its value to 0. This will store the discount the user gets on the movie ticket."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "In Python, if conditions don't have to compare values explicitly to True or False. Instead, they rely on the truthiness of values. Truthy values evaluate to True in a boolean context, such as the condition of an if statement. These include non-zero numbers, non-empty strings, and the boolean value True."),
            ("code", "if value:\n    print('value is truthy')"),
            ("p", "Create an if statement to check if is_member is truthy. Inside the body of the if statement, update the discount value to 3 and print User qualifies for membership discount to the terminal."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "You should also handle the case when the user does not qualify for a membership discount."),
            ("p", "Add an else clause to your if statement and print User does not qualify for membership discount inside the else body."),
            ("p", "You can print a message followed by a variable like this:"),
            ("code", "print('Total:', total)"),
            ("p", "You also want to display the updated value of discount. Below the if...else statement, use the print() call to display a message that shows Discount: followed by the updated value of discount. Then, check the output in the terminal."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "In Python, the and operator is used to check if multiple conditions are true. Here's how you can use it to combine two conditions in an if statement:"),
            ("code", "if condition1 and condition2:\n    pass  # code to execute if all conditions are True"),
            ("p", "The membership discount should only apply to members if their age is greater than or equal to 21."),
            ("p", "Update the condition of the if is_member: line by using the and operator to combine the existing condition with another condition checking if age is greater than or equal to 21."),
        ],
    },
    {   # 11
        "blocks": [
            ("p", "Now change the value of the is_member variable to False as the user is not a member."),
            ("p", "After that, you will see that the discount value now remains 0, because both conditions must be satisfied for the discount to apply."),
        ],
    },
    {   # 12
        "blocks": [
            ("p", "Now create a variable named extra_charges and set it to 0. This will represent extra charges to apply to the movie ticket on weekends."),
            ("p", "Then, create an if statement to check if is_weekend is truthy. Inside the body of the if statement, update the extra_charges value to 2 and print Extra charges will be applied in the terminal."),
        ],
    },
    {   # 13
        "blocks": [
            ("p", "Now, add an else clause to your if statement and print No extra charges will be applied inside the else body. This will print the message only when the extra charges condition is false."),
            ("p", "Then, below the else clause, use the print() call to display a message that shows Extra charges: followed by the updated value of extra_charges and check the output in the terminal."),
        ],
    },
    {   # 14
        "blocks": [
            ("p", "In Python, the or operator is used to check whether at least one of two conditions is true. Here's how you can use it in an if statement:"),
            ("code", "if condition1 or condition2:\n    pass  # code to execute if any condition is True"),
            ("p", "Extra charges should also apply if the show is in the evening. Update the condition of the if is_weekend: line by using the or operator to combine the existing condition with a second condition checking if show_time is equal to the string Evening."),
        ],
    },
    {   # 15
        "blocks": [
            ("p", "Now you will check if the user satisfies the conditions to book a movie ticket. Users with age 21 or above can always book tickets without any restrictions."),
            ("p", "Create an if statement to check if age is greater than or equal to 21. Inside the body of the if statement, print Ticket booking condition satisfied to the terminal."),
            ("p", "Then, add an else clause to your if statement and print Ticket booking failed due to restrictions inside the else body."),
        ],
    },
    {   # 16
        "blocks": [
            ("p", "Users between 18 and 21 can book tickets, but only when the show_time is not Evening."),
            ("p", "Update the condition of the if age >= 21: line. Use the and operator to build an expression checking if age is greater than or equal to 18 and show_time is not Evening. Then use the or operator to combine that expression with the existing condition. Do not create new variables."),
        ],
    },
    {   # 17
        "blocks": [
            ("p", "There is one more exception to the booking rules. Users who are at least 18 years old but younger than 21 can book evening shows if they are members."),
            ("p", "When multiple logical operators are used in an if statement, and has a higher precedence than or. This means conditions joined with and are grouped together, as if they were wrapped in parentheses. You can use parentheses () to change how conditions are grouped."),
            ("code", "if condition1 and (condition2 or condition3):\n    pass  # code to execute if conditions evaluate to True\nelse:\n    pass  # code to execute if conditions evaluate to False"),
            ("p", "Update the condition of the if age >= 21 or age >= 18 and show_time != 'Evening': line to add another condition using the or operator to check if is_member is truthy. Use parentheses () to group the show_time != 'Evening' and is_member conditions together as shown in the above example."),
        ],
    },
    {   # 18
        "blocks": [
            ("p", "In Python, an if statement can also be placed inside the body of another if statement. This is called a nested if statement."),
            ("p", "A nested if statement allows you to check an additional condition only after the first condition has already been satisfied. The inner if statement will run only if the outer if condition is true."),
            ("code", "if condition1:\n    pass  # code to execute if condition1 is True\n    if condition2:\n        pass  # code to execute if both conditions are True"),
            ("p", "Now you will calculate service charges based on the type of seat the user has selected."),
            ("p", "Inside the body of the last if statement, below the print('Ticket booking condition satisfied') line, create a variable named service_charges and set it to 0. Make sure to indent your code by four spaces to keep it inside the outer if statement body."),
            ("p", "Then, create a nested if statement to check if seat_type is equal to Premium. Inside the body of the nested if statement, update the service_charges value to 5."),
        ],
    },
    {   # 19
        "blocks": [
            ("p", "Still inside the body of the outer if statement, add an else clause to the nested if seat_type == 'Premium': statement and update the service_charges value to 1 inside the else body. Make sure to keep the else indented by four spaces to stay inside the outer if statement body."),
        ],
    },
    {   # 20
        "blocks": [
            ("p", "The if...elif...else statement is used to check multiple conditions in order."),
            ("code", "if condition1:\n    pass  # code to execute if condition1 is True\nelif condition2:\n    pass  # code to execute if condition1 is False and condition2 is True\nelse:\n    pass  # code to execute if all conditions are False"),
            ("p", "Still inside the body of the outer if statement, add an elif clause between the if seat_type == 'Premium': and else: lines and check if seat_type is equal to Gold. Inside the body of the elif clause, update the value of service_charges to 3."),
            ("p", "Below the nested if...elif...else statement, use the print() call to display a message that shows Service charges: followed by the updated value of service_charges. Then, check the output in the terminal."),
        ],
    },
    {   # 21
        "blocks": [
            ("p", "In this final step, you will calculate the final price of the movie ticket using the values calculated in the previous steps."),
            ("p", "The final ticket price is calculated by adding the extra charges and service charges to the base price, and then subtracting the discount."),
            ("p", "Inside the body of the last if statement, below the print('Service charges:', service_charges) line, calculate the final price of the ticket and store it in a variable named final_price."),
            ("p", "Finally, print a message that shows Final price of ticket: followed by the value of final_price."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["Two plain assignments — a number for the price, a number for the age.",
        "base_price = 15\nage = 21"],
    2: ["Two more assignments, this time strings — remember the quotes.",
        "seat_type = 'Gold'\nshow_time = 'Evening'"],
    3: ["An if, a condition, a colon, then one indented print() line.",
        "if age > 17:\n    print('User is eligible to book a ticket')"],
    4: ["Same shape as the last if, new condition, new message.",
        "if age >= 21:\n    print('User is eligible for Evening shows')"],
    5: ["Add else: right under the if body, same indentation as if.",
        "if age >= 21:\n    print('User is eligible for Evening shows')\nelse:\n    print('User is not eligible for Evening shows')"],
    6: ["Two booleans, no quotes at all.",
        "is_member = True\nis_weekend = False"],
    7: ["Just a number, waiting to be updated later.",
        "discount = 0"],
    8: ["Checking is_member on its own uses truthiness — no == True needed.",
        "if is_member:\n    discount = 3\n    print('User qualifies for membership discount')"],
    9: ["else goes right after the if body; the print('Discount:', discount) line goes after the whole if/else, not inside it.",
        "else:\n    print('User does not qualify for membership discount')\nprint('Discount:', discount)"],
    10: ["Slide `and age >= 21` onto the end of the existing is_member condition.",
         "if is_member and age >= 21:"],
    11: ["Just flip the value — the if statement itself doesn't change.",
         "is_member = False"],
    12: ["A fresh 0, then a fresh if — same pattern as discount and is_member.",
         "extra_charges = 0\nif is_weekend:\n    extra_charges = 2\n    print('Extra charges will be applied')"],
    13: ["else prints the 'no charges' message; the Extra charges: print sits below the whole if/else.",
         "else:\n    print('No extra charges will be applied')\nprint('Extra charges:', extra_charges)"],
    14: ["Add `or show_time == 'Evening'` after is_weekend in that if's condition.",
         "if is_weekend or show_time == 'Evening':"],
    15: ["A brand new if/else, separate from the ones above it.",
         "if age >= 21:\n    print('Ticket booking condition satisfied')\nelse:\n    print('Ticket booking failed due to restrictions')"],
    16: ["Keep age >= 21, add `or age >= 18 and show_time != 'Evening'` right after it.",
         "if age >= 21 or age >= 18 and show_time != 'Evening':"],
    17: ["Wrap the last two pieces in parentheses and add `or is_member` inside them.",
         "if age >= 21 or age >= 18 and (show_time != 'Evening' or is_member):"],
    18: ["Four spaces, a 0, then a nested if — all still inside the outer if.",
         "    service_charges = 0\n    if seat_type == 'Premium':\n        service_charges = 5"],
    19: ["The else lines up with the nested if, both still indented once past the outer if.",
         "    else:\n        service_charges = 1"],
    20: ["elif slides between the nested if and its else; the print comes after all three.",
         "    elif seat_type == 'Gold':\n        service_charges = 3\n    print('Service charges:', service_charges)"],
    21: ["Add them up, then subtract the discount, then print it.",
         "    final_price = base_price + extra_charges + service_charges - discount\n    print('Final price of ticket:', final_price)"],
}


# --------------------------------------------------------------------------
# AST helpers — only top-level statements count, exactly like a beginner script.
# --------------------------------------------------------------------------
def _last_assign(stmts, var):
    """Value node of the last plain `var = ...` directly inside `stmts`
    (does not look inside nested if/elif/else bodies)."""
    value = None
    for node in stmts:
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


def _is_compare(node, left_name, op_cls, right_val, right_type):
    return (
        isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], op_cls)
        and _is_name(node.left, left_name) and len(node.comparators) == 1
        and _const_is(node.comparators[0], right_val, right_type)
    )


def _is_and2(node, left_pred, right_pred):
    return (
        isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And) and len(node.values) == 2
        and left_pred(node.values[0]) and right_pred(node.values[1])
    )


def _is_or2(node, left_pred, right_pred):
    return (
        isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or) and len(node.values) == 2
        and left_pred(node.values[0]) and right_pred(node.values[1])
    )


def _print_calls(stmts):
    """Every print(...) statement directly inside `stmts` (positional-only, no sep=/end=)."""
    calls = []
    for node in stmts:
        if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                and _is_name(node.value.func, "print") and not node.value.keywords):
            calls.append(node.value)
    return calls


def _body_prints_exact(stmts, text):
    for call in _print_calls(stmts):
        if len(call.args) == 1 and _const_is(call.args[0], text, str):
            return True
    return False


def _print_kv_in(stmts, label, value_pred):
    for call in _print_calls(stmts):
        if len(call.args) == 2 and _const_is(call.args[0], label, str) and value_pred(call.args[1]):
            return True
    return False


def _top_ifs(t):
    """Every top-level if statement, in source order (nested elif/else chains
    stay attached to their own if and are NOT counted again here)."""
    return [n for n in t.body if isinstance(n, ast.If)]


def _if_chain(node):
    """Walks an `if` node down its elif chain.

    Returns (branches, final_else) where branches is a list of (test, body)
    pairs (one per if/elif) and final_else is the statement list of the
    trailing else (empty list if there is none).
    """
    branches = []
    cur = node
    while True:
        branches.append((cur.test, cur.body))
        if len(cur.orelse) == 1 and isinstance(cur.orelse[0], ast.If):
            cur = cur.orelse[0]
            continue
        return branches, cur.orelse


def _find_nested_if(stmts):
    for node in stmts:
        if isinstance(node, ast.If):
            return node
    return None


def _sets(stmts, var, val, typ):
    v = _last_assign(stmts, var)
    return v is not None and _const_is(v, val, typ)


# ---- condition predicates, reused across several checks ----
def _p_age_gt17(n): return _is_compare(n, "age", ast.Gt, 17, int)
def _p_age_ge21(n): return _is_compare(n, "age", ast.GtE, 21, int)
def _p_age_ge18(n): return _is_compare(n, "age", ast.GtE, 18, int)
def _p_show_ne_evening(n): return _is_compare(n, "show_time", ast.NotEq, "Evening", str)
def _p_show_eq_evening(n): return _is_compare(n, "show_time", ast.Eq, "Evening", str)
def _p_is_member(n): return _is_name(n, "is_member")
def _p_is_weekend(n): return _is_name(n, "is_weekend")


# ---- generic if / if-else checker ----
def _check_if(t, idx, test_pred, if_text, msg_cond, msg_if, *,
              else_text=None, msg_else=None, need_no_else=False, msg_no_else=None,
              extra_if_check=None, msg_extra=None):
    ifs = _top_ifs(t)
    if len(ifs) <= idx:
        return False, "I can't find that if statement yet — check the step instructions above."
    branches, final_else = _if_chain(ifs[idx])
    if len(branches) != 1:
        return False, "This if statement should have exactly one condition here — no elif yet."
    test, body = branches[0]
    if not test_pred(test):
        return False, msg_cond
    if not _body_prints_exact(body, if_text):
        return False, msg_if
    if extra_if_check and not extra_if_check(body):
        return False, msg_extra
    if need_no_else:
        if final_else:
            return False, msg_no_else
    elif else_text is not None:
        if not final_else or not _body_prints_exact(final_else, else_text):
            return False, msg_else
    return True, ""


# ---- simple variable checks ----
def _assign_check(varname, val, typ, msg):
    def check(t):
        v = _last_assign(t.body, varname)
        if v is None:
            return False, f"There's no variable called {varname} yet."
        if not _const_is(v, val, typ):
            return False, msg
        return True, ""
    return check


r_base_price = _assign_check("base_price", 15, int, "base_price should be the integer 15 — no quotes, no decimal point.")
r_age = _assign_check("age", 21, int, "age should be the integer 21 — no quotes, no decimal point.")
r_seat_type = _assign_check("seat_type", "Gold", str, "seat_type should be the string 'Gold' — check the capital G and the quotes.")
r_show_time = _assign_check("show_time", "Evening", str, "show_time should be the string 'Evening' — check the capital E and the quotes.")
r_is_member_true = _assign_check("is_member", True, bool, "is_member should be the boolean True — no quotes.")
r_is_member_false = _assign_check("is_member", False, bool, "is_member should now be the boolean False — no quotes.")
r_is_weekend = _assign_check("is_weekend", False, bool, "is_weekend should be the boolean False — no quotes.")
r_discount_init = _assign_check("discount", 0, int, "discount should be the integer 0.")
r_extra_charges_init = _assign_check("extra_charges", 0, int, "extra_charges should be the integer 0.")


def r_print_discount(t):
    if _print_kv_in(t.body, "Discount:", lambda a: _is_name(a, "discount")):
        return True, ""
    return False, "I can't find print('Discount:', discount) below the if/else, at the top level."


def r_print_extracharges(t):
    if _print_kv_in(t.body, "Extra charges:", lambda a: _is_name(a, "extra_charges")):
        return True, ""
    return False, "I can't find print('Extra charges:', extra_charges) below the if/else, at the top level."


# ---- step 3: the eligibility check (no else) ----
def r_if17(t):
    return _check_if(
        t, 0, _p_age_gt17, "User is eligible to book a ticket",
        "The if condition should be age > 17.",
        "The if branch should print the exact text User is eligible to book a ticket.",
        need_no_else=True, msg_no_else="This step doesn't need an else yet — just the if.",
    )


# ---- steps 4-5: the evening-show check ----
def r_if_evening_2(t):
    return _check_if(
        t, 1, _p_age_ge21, "User is eligible for Evening shows",
        "The if condition should be age >= 21.",
        "The if branch should print the exact text User is eligible for Evening shows.",
        need_no_else=True, msg_no_else="Hold off on the else — that's the next step.",
    )


def r_if_evening_3(t):
    return _check_if(
        t, 1, _p_age_ge21, "User is eligible for Evening shows",
        "The if condition should still be age >= 21.",
        "The if branch should still print User is eligible for Evening shows.",
        else_text="User is not eligible for Evening shows",
        msg_else="The else branch should print the exact text User is not eligible for Evening shows.",
    )


# ---- steps 8-11: the membership discount check ----
def r_if_member_2(t):
    return _check_if(
        t, 2, _p_is_member, "User qualifies for membership discount",
        "The if condition should just be is_member, checked for truthiness (no == True needed).",
        "The if branch should print the exact text User qualifies for membership discount.",
        need_no_else=True, msg_no_else="Hold off on the else — that's the next step.",
        extra_if_check=lambda b: _sets(b, "discount", 3, int),
        msg_extra="Inside the if branch, update discount to 3.",
    )


def r_if_member_3(t):
    return _check_if(
        t, 2, _p_is_member, "User qualifies for membership discount",
        "The if condition should still just be is_member.",
        "The if branch should still print User qualifies for membership discount.",
        extra_if_check=lambda b: _sets(b, "discount", 3, int),
        msg_extra="The if branch should still update discount to 3.",
        else_text="User does not qualify for membership discount",
        msg_else="The else branch should print the exact text User does not qualify for membership discount.",
    )


def r_if_member_4(t):
    return _check_if(
        t, 2, lambda n: _is_and2(n, _p_is_member, _p_age_ge21), "User qualifies for membership discount",
        "The condition should combine is_member and age >= 21 using the and operator.",
        "The if branch should still print User qualifies for membership discount.",
        extra_if_check=lambda b: _sets(b, "discount", 3, int),
        msg_extra="The if branch should still update discount to 3.",
        else_text="User does not qualify for membership discount",
        msg_else="The else branch should still print User does not qualify for membership discount.",
    )


# ---- steps 12-14: the weekend / evening extra-charges check ----
def r_if_weekend_2(t):
    return _check_if(
        t, 3, _p_is_weekend, "Extra charges will be applied",
        "The if condition should just be is_weekend.",
        "The if branch should print the exact text Extra charges will be applied.",
        need_no_else=True, msg_no_else="Hold off on the else — that's the next step.",
        extra_if_check=lambda b: _sets(b, "extra_charges", 2, int),
        msg_extra="Inside the if branch, update extra_charges to 2.",
    )


def r_if_weekend_3(t):
    return _check_if(
        t, 3, _p_is_weekend, "Extra charges will be applied",
        "The if condition should still just be is_weekend.",
        "The if branch should still print Extra charges will be applied.",
        extra_if_check=lambda b: _sets(b, "extra_charges", 2, int),
        msg_extra="The if branch should still update extra_charges to 2.",
        else_text="No extra charges will be applied",
        msg_else="The else branch should print the exact text No extra charges will be applied.",
    )


def r_if_weekend_4(t):
    return _check_if(
        t, 3, lambda n: _is_or2(n, _p_is_weekend, _p_show_eq_evening), "Extra charges will be applied",
        "The condition should combine is_weekend and show_time == 'Evening' using the or operator.",
        "The if branch should still print Extra charges will be applied.",
        extra_if_check=lambda b: _sets(b, "extra_charges", 2, int),
        msg_extra="The if branch should still update extra_charges to 2.",
        else_text="No extra charges will be applied",
        msg_else="The else branch should still print No extra charges will be applied.",
    )


# ---- steps 15-17: the ticket-booking eligibility check ----
def r_if_booking_1(t):
    return _check_if(
        t, 4, _p_age_ge21, "Ticket booking condition satisfied",
        "The if condition should be age >= 21.",
        "The if branch should print the exact text Ticket booking condition satisfied.",
        else_text="Ticket booking failed due to restrictions",
        msg_else="The else branch should print the exact text Ticket booking failed due to restrictions.",
    )


def _pred_booking_2(n):
    return _is_or2(n, _p_age_ge21, lambda n2: _is_and2(n2, _p_age_ge18, _p_show_ne_evening))


def r_if_booking_2(t):
    return _check_if(
        t, 4, _pred_booking_2, "Ticket booking condition satisfied",
        "The condition should be age >= 21 or age >= 18 and show_time != 'Evening'.",
        "The if branch should still print Ticket booking condition satisfied.",
        else_text="Ticket booking failed due to restrictions",
        msg_else="The else branch should still print Ticket booking failed due to restrictions.",
    )


def _pred_booking_3(n):
    return _is_or2(
        n, _p_age_ge21,
        lambda n2: _is_and2(n2, _p_age_ge18, lambda n3: _is_or2(n3, _p_show_ne_evening, _p_is_member)),
    )


def r_if_booking_3(t):
    return _check_if(
        t, 4, _pred_booking_3, "Ticket booking condition satisfied",
        "The condition should be age >= 21 or age >= 18 and (show_time != 'Evening' or is_member) "
        "— use parentheses to group the last two conditions.",
        "The if branch should still print Ticket booking condition satisfied.",
        else_text="Ticket booking failed due to restrictions",
        msg_else="The else branch should still print Ticket booking failed due to restrictions.",
    )


def _booking_body(t):
    """The statement list inside the (true) branch of the booking if statement."""
    ifs = _top_ifs(t)
    if len(ifs) < 5:
        return None
    branches, _ = _if_chain(ifs[4])
    return branches[0][1]


# ---- steps 18-20: nested if/elif/else for service charges ----
def r_step18(t):
    body = _booking_body(t)
    if body is None:
        return False, "I can't find the ticket-booking if statement yet."
    if not _sets(body, "service_charges", 0, int):
        return False, "Inside the if branch (indented once), create service_charges and set it to 0."
    nested = _find_nested_if(body)
    if nested is None:
        return False, "Add a nested if statement checking seat_type == 'Premium', indented inside the outer if."
    if not _is_compare(nested.test, "seat_type", ast.Eq, "Premium", str):
        return False, "The nested if condition should be seat_type == 'Premium'."
    nbranches, _ = _if_chain(nested)
    if len(nbranches) != 1:
        return False, "The nested if should only have one branch for now — no elif yet."
    _, nbody = nbranches[0]
    if not _sets(nbody, "service_charges", 5, int):
        return False, "Inside the nested if branch, set service_charges to 5."
    return True, ""


def r_step19(t):
    body = _booking_body(t)
    if body is None:
        return False, "I can't find the ticket-booking if statement yet."
    nested = _find_nested_if(body)
    if nested is None:
        return False, "I can't find the nested seat_type == 'Premium' if statement anymore."
    nbranches, nelse = _if_chain(nested)
    if len(nbranches) != 1:
        return False, "Add the else beneath the nested if — no elif yet, just if/else."
    if not nelse:
        return False, "Add an else clause to the nested if, indented to match the nested if."
    if not _sets(nelse, "service_charges", 1, int):
        return False, "Inside the nested else, set service_charges to 1."
    return True, ""


def r_step20(t):
    body = _booking_body(t)
    if body is None:
        return False, "I can't find the ticket-booking if statement yet."
    nested = _find_nested_if(body)
    if nested is None:
        return False, "I can't find the nested seat_type if statement anymore."
    nbranches, nelse = _if_chain(nested)
    if len(nbranches) != 2:
        return False, "Insert exactly one elif between the nested if and its else, checking seat_type == 'Gold'."
    (test1, body1), (test2, body2) = nbranches
    if not _is_compare(test1, "seat_type", ast.Eq, "Premium", str):
        return False, "The nested if condition should still be seat_type == 'Premium'."
    if not _sets(body1, "service_charges", 5, int):
        return False, "The nested if branch should still set service_charges to 5."
    if not _is_compare(test2, "seat_type", ast.Eq, "Gold", str):
        return False, "The elif condition should be seat_type == 'Gold'."
    if not _sets(body2, "service_charges", 3, int):
        return False, "The elif branch should set service_charges to 3."
    if not nelse or not _sets(nelse, "service_charges", 1, int):
        return False, "The else branch should still set service_charges to 1."
    if not _print_kv_in(body, "Service charges:", lambda a: _is_name(a, "service_charges")):
        return False, "Below the nested if/elif/else (still inside the outer if), print('Service charges:', service_charges)."
    return True, ""


def r_final_price(t):
    body = _booking_body(t)
    if body is None:
        return False, "I can't find the ticket-booking if statement yet."
    v = _last_assign(body, "final_price")
    if v is None:
        return False, "Inside the if branch, create a variable named final_price."
    if not (isinstance(v, ast.BinOp) and isinstance(v.op, ast.Sub) and _is_name(v.right, "discount")):
        return False, "final_price should end with `- discount` — subtract discount last."
    names = sorted(n.id for n in ast.walk(v.left) if isinstance(n, ast.Name))
    if names != sorted(["base_price", "extra_charges", "service_charges"]):
        return False, "final_price should add base_price, extra_charges and service_charges together, then subtract discount."
    return True, ""


def r_print_final_price(t):
    body = _booking_body(t)
    if body is None:
        return False, "I can't find the ticket-booking if statement yet."
    if not _print_kv_in(body, "Final price of ticket:", lambda a: _is_name(a, "final_price")):
        return False, "Below your final_price line (still inside the if), print('Final price of ticket:', final_price)."
    return True, ""


# --------------------------------------------------------------------------
# What each step needs. Every step keeps everything earlier steps asked for,
# except where a later step explicitly replaces an earlier condition/branch
# (the evening check gaining its else, is_member flipping to False, the
# booking condition growing an `or` and then parentheses, and so on).
# --------------------------------------------------------------------------
_S1 = [r_base_price, r_age]
_S2 = _S1 + [r_seat_type, r_show_time]
_S3 = _S2 + [r_if17]
_S4 = _S3 + [r_if_evening_2]
_S5 = _S3 + [r_if_evening_3]
_S6 = _S5 + [r_is_member_true, r_is_weekend]
_S7 = _S6 + [r_discount_init]
_S9 = _S7 + [r_if_member_3, r_print_discount]
_S11 = _S5 + [r_is_member_false, r_is_weekend, r_discount_init, r_if_member_4, r_print_discount]
_S14 = _S11 + [r_extra_charges_init, r_if_weekend_4, r_print_extracharges]
_S17 = _S14 + [r_if_booking_3]

STEP_REQUIREMENTS = {
    1: _S1,
    2: _S2,
    3: _S3,
    4: _S4,
    5: _S5,
    6: _S6,
    7: _S7,
    8: _S7 + [r_if_member_2],
    9: _S9,
    10: _S7 + [r_if_member_4, r_print_discount],
    11: _S11,
    12: _S11 + [r_extra_charges_init, r_if_weekend_2],
    13: _S11 + [r_extra_charges_init, r_if_weekend_3, r_print_extracharges],
    14: _S14,
    15: _S14 + [r_if_booking_1],
    16: _S14 + [r_if_booking_2],
    17: _S17,
    18: _S17 + [r_step18],
    19: _S17 + [r_step19],
    20: _S17 + [r_step20],
    21: _S17 + [r_step20, r_final_price, r_print_final_price],
}

# Lines that must appear in the real terminal output for the step to count.
_ELIGIBLE = "User is eligible to book a ticket"
_EVENING_OK = "User is eligible for Evening shows"
_MEMBER_OK = "User qualifies for membership discount"
_MEMBER_DISCOUNT_3 = "Discount: 3"
_MEMBER_NO = "User does not qualify for membership discount"
_MEMBER_DISCOUNT_0 = "Discount: 0"
_WEEKEND_NO = "No extra charges will be applied"
_WEEKEND_CHARGE_0 = "Extra charges: 0"
_WEEKEND_YES = "Extra charges will be applied"
_WEEKEND_CHARGE_2 = "Extra charges: 2"
_BOOKING_OK = "Ticket booking condition satisfied"
_SERVICE_3 = "Service charges: 3"
_FINAL_20 = "Final price of ticket: 20"

_L5 = [_ELIGIBLE, _EVENING_OK]
_L11 = _L5 + [_MEMBER_NO, _MEMBER_DISCOUNT_0]
_L14 = _L11 + [_WEEKEND_YES, _WEEKEND_CHARGE_2]
_L15 = _L14 + [_BOOKING_OK]
_L20 = _L15 + [_SERVICE_3]

EXPECTED_LINES = {
    1: [],
    2: [],
    3: [_ELIGIBLE],
    4: _L5,
    5: _L5,
    6: _L5,
    7: _L5,
    8: _L5 + [_MEMBER_OK],
    9: _L5 + [_MEMBER_OK, _MEMBER_DISCOUNT_3],
    10: _L5 + [_MEMBER_OK, _MEMBER_DISCOUNT_3],
    11: _L11,
    12: _L11,
    13: _L11 + [_WEEKEND_NO, _WEEKEND_CHARGE_0],
    14: _L14,
    15: _L15,
    16: _L15,
    17: _L15,
    18: _L15,
    19: _L15,
    20: _L20,
    21: _L20 + [_FINAL_20],
}

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line that don't line up. Check exactly which lines belong inside an if/elif/else body.",
    "SyntaxError": "Python couldn't read that line. Check your colons, quotes, parentheses and operators.",
    "NameError": "Python doesn't know one of those names. Check the spelling — and quotes around text.",
    "TypeError": "Something was compared or combined the wrong way — check what's on each side of the operator.",
}


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `ticket_booth.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "ticket_booth.py"', stderr or "")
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
        if expected not in lines:
            result["message"] = "The terminal output isn't what this step expects yet — run it and compare."
            return result

    result.update(passed=True, message=f"Step {step} cleared!", prints_expected=bool(EXPECTED_LINES[step]))
    return result
