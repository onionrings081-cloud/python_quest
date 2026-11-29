"""Numeric and Math Operation Village — world, missions and quizzes.

Content comes straight from MISSIONS.docx (Missions 1-2 on integers, floats
and augmented assignment). The docx doesn't mark the correct answers, so
they were filled in from the lesson text.

This module is the single source of truth. It is used by:
  * database/seed.py                -> fresh installs (wipes + reseeds everything)
  * database/add_numeric_village.py -> adds it to an EXISTING database without
                                        touching any student progress
"""
import json

SLUG = "numeric-village"

WORLD = dict(
    name="Numeric and Math Operation Village",
    slug=SLUG,
    topic="numeric_operations",
    description="A village built from floating equations and humming calculators — 2 missions on integers, floats, and augmented assignment.",
    boss_name="Glacius, the Equation Serpent",
    boss_description=(
        "A colossal ice serpent wrapped in frozen formulas and drifting constants. It feeds on bad "
        "arithmetic, freezing every miscalculated sum solid. Only clean, correct numeric code can melt it."
    ),
    boss_xp_reward=260,
    boss_coin_reward=110,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """Integers and floats are the primary numeric data types in Python. With them, you can store numeric data and perform mathematical operations. Let's look at what integers and floats are, how to perform arithmetic calculations with them, and at several methods Python provides for working with both.

## Integers

Integers are whole numbers without decimal points, either positive or negative:

```python
my_int_1 = 56
my_int_2 = -4

print(type(my_int_1)) # <class 'int'>
print(type(my_int_2)) # <class 'int'>
```

Here's how to perform an addition operation with integers:

```python
my_int_1 = 56
my_int_2 = 12

sum_ints = my_int_1 + my_int_2
print('Integer Addition:', sum_ints) # Integer Addition: 68
```

Here's how to perform a subtraction with integers:

```python
my_int_1 = 56
my_int_2 = 12

# Subtraction
diff_ints = my_int_1 - my_int_2
print('Integer Subtraction:', diff_ints) # Integer Subtraction: 44
```

Here's how to perform a multiplication operation with integers:

```python
my_int_1 = 12
my_int_2 = 4

# Multiplication
product_ints = my_int_1 * my_int_2
print('Integer Multiplication:', product_ints) # Integer Multiplication: 48
```

And here's how to perform a division operation with integers:

```python
my_int_1 = 56
my_int_2 = 12

# Division
div_ints = my_int_1 / my_int_2
print('Division:', div_ints) # Division: 4.666666666666667
```

## Floats

Floats are positive or negative numbers with decimal points, like 3.14, -0.5, or 0.0.

```python
my_float_1 = -12.0
my_float_2 = 4.9

print(type(my_float_1)) # <class 'float'>
print(type(my_float_2)) # <class 'float'>
```

Here's an addition operation with floats:

```python
my_float_1 = 5.4
my_float_2 = 12.0

float_addition = my_float_1 + my_float_2
print('Float Addition:', float_addition) # Float Addition: 17.4
```

Here's a subtraction operation with floats:

```python
my_float_1 = 5.4
my_float_2 = 12.0

float_subtraction = my_float_2 - my_float_1
print('Float Subtraction:', float_subtraction) # Float Subtraction: 6.6
```

Here's a multiplication operation with floats:

```python
my_float_1 = 5.4
my_float_2 = 12.0

float_multiplication = my_float_2 * my_float_1
print('Float Multiplication:', float_multiplication) # Float Multiplication: 64.80000000000001
```

And here's a division operation with floats:

```python
my_float_1 = 5.4
my_float_2 = 12.0

float_division = my_float_2 / my_float_1
print('Float Division:', float_division) # Float Division: 2.222222222222222
```

## Mixing Integers and Floats

If you add an integer and a float, the result is automatically converted to a float:

```python
my_int = 56
my_float = 5.4

sum_int_and_float = my_int + my_float

print(sum_int_and_float) # 61.4
print(type(sum_int_and_float)) # <class 'float'>
```

This is true for other basic arithmetic operations, too, like subtraction, multiplication, and division. If you mix integers and floats, Python will return a float as the result.

## Modulo, Floor Division, and Exponentiation

You can also perform more complex arithmetic calculations such as getting the remainder of two numbers with the modulo operator, floor division, and exponentiation with both integers and floats.

The modulo operator (`%`) returns the remainder when the value on the left is divided by the value on the right:

```python
my_int_1 = 56
my_int_2 = 12

my_float_1 = 5.4
my_float_2 = 12.0

mod_ints = my_int_1 % my_int_2
mod_floats = my_float_2 % my_float_1

print('Integer Modulo:', mod_ints) # Integer Modulo: 8
print('Float Modulo:', mod_floats) # Float Modulo: 1.1999999999999993
```

Floor division divides two numbers and returns the greatest integer less than or equal to the result. This is done with the double forward slash operator (`//`):

```python
my_int_1 = 56
my_int_2 = 12

my_float_1 = 5.4
my_float_2 = 12.0

floor_div_ints = my_int_1 // my_int_2
floor_div_floats = my_float_2 // my_float_1

print('Integer Floor Division:', floor_div_ints) # Integer Floor Division: 4
print('Float Floor Division:', floor_div_floats) # Float Floor Division: 2.0
```

Exponentiation raises a number to the power of another, and is done with the double asterisk operator (`**`):

```python
my_int_1 = 56
my_int_2 = 12

my_float_1 = 5.4
my_float_2 = 12.0

exp_ints = my_int_1 ** my_int_2
exp_floats = my_float_1 ** my_float_2

print('Integer Exponentiation:', exp_ints) # Integer Exponentiation: 951166013805414055936
print('Float Exponentiation:', exp_floats) # Float Exponentiation: 614787626.1765089
```

## Floating-Point Rounding Errors

Sometimes, you might notice that the result of an operation involving floats has more decimal digits than expected. For example, the sum `0.1 + 0.2` equals `0.30000000000000004` instead of `0.3`.

This happens because numbers are stored in binary format, and some fractions cannot be represented exactly in binary. As a result, they are stored as finite approximations, in the same way the fraction 1/3 cannot be represented with a finite number of digits in decimal and is truncated after a certain number of its infinite digits (0.33333...). This leads to small rounding errors.

## Converting Between Numeric Types

Python also provides built-in functions for converting either numeric data or strings into integers or floats.

The `float()` function returns a floating-point number constructed from the given number:

```python
my_int_1 = 56
my_float_1 = float(my_int_1)

print(my_float_1)  # 56.0
print(type(my_float_1))  # <class 'float'>
```

The `int()` function returns an integer constructed from the given number:

```python
my_float = 12.92563
my_int = int(my_float)

print(my_int)  # 12
print(type(my_int))  # <class 'int'>
```

Also, you can use the same built-in functions to convert a string into either a float or integer:

```python
my_str_int = '45'
my_str_float = '7.8'

converted_int = int(my_str_int)
converted_float = float(my_str_float)

print(converted_int, type(converted_int))  # 45 <class 'int'>
print(converted_float, type(converted_float))  # 7.8 <class 'float'>
```

## Other Useful Methods

Here are some other methods Python provides for working with integers and floats.

`round()`: Rounds a number to the specified number of decimal places. By default this function rounds to the nearest integer, and returns a whole number with no decimal places:

```python
my_int_1 = 4.798
my_int_2 = 4.253

rounded_int_1 = round(my_int_1)
rounded_int_2 = round(my_int_2, 1)

print(rounded_int_1) # 5
print(rounded_int_2) # 4.3
```

`abs()`: returns the absolute value of a number.

```python
num = -15

absolute_value = abs(num)
print(absolute_value) # 15
```

`pow()`: raises a number to the power of another or performs modular exponentiation.

```python
result_1 = pow(2, 3)  # Equivalent to 2 ** 3
print(result_1)  # 8

result_2 = pow(2, 3, 5)  # (2 ** 3) % 5
print(result_2)  # 3
```"""

MISSION_2 = """Augmented assignment applies an operation to a variable and stores the result back in the same variable, all in one step.

The basic syntax of an augmented assignment looks like this:

```python
variable <operator>= value
```

Which is a more efficient way of doing this:

```python
variable = variable <operator> value
```

For example, here's an example of using augmented assignment to add 5 to an existing variable:

```python
my_var = 10
my_var += 5

print(my_var) # 15
```

And here is the same thing, but without augmented assignment:

```python
my_var = 10
my_var = my_var + 5

print(my_var) # 15
```

The advantage of augmented assignment is that it provides a concise and readable way to update a variable value without repeating the variable name. In turn, this reduces redundancy and potential errors that might arise from a typo or something similar.

## The Augmented Assignment Operators

Every operator can use an augmented assignment. We've looked at the addition assignment operator (`+=`), so let's look at others.

The subtraction assignment operator (`-=`) subtracts the right operand from the left variable and stores the difference in the left variable:

```python
count = 14
count -= 3

print(count) # 11
```

The multiplication assignment operator (`*=`) multiplies the left variable by the right operand and stores the product back in the left variable:

```python
product = 65
product *= 7

print(product) # 455
```

The division assignment operator (`/=`) divides the left variable by the right and stores the result back in the left variable:

```python
price = 100
price /= 4

print(price) # 25.0
```

The floor division operator (`//=`) floor-divides the left variable by the right and stores the result back in the left variable:

```python
total_pages = 23
total_pages //= 5

print(total_pages) # 4
```

The modulo assignment operator (`%=`) computes the remainder of the left variable divided by the right and stores it back in the left variable:

```python
bits = 35
bits %= 2

print(bits) # 1
```

The exponentiation assignment operator (`**=`) raises the left variable to the power of the right and stores the result back in the left variable:

```python
power = 2
power **= 3

print(power) # 8
```

## Augmented Assignment With Strings

You can use some augmented assignment operators with strings, too. For example, the addition assignment operator makes it easy to concatenate strings:

```python
greet = 'Hello'
greet += ' World'

print(greet) # Hello World
```

And the multiplication assignment operator can be used to repeat a string:

```python
greet = 'Hello'
greet *= 3

print(greet) # HelloHelloHello
```

Other augmented assignments throw a `TypeError` when you use them with strings:

```python
greet = 'Hello'
greet -= ' World'
print(greet) # TypeError: unsupported operand type(s) for -=: 'str' and 'str'

greet = 'Hello'
greet /= 'World'
print(greet) # TypeError: unsupported operand type(s) for /=: 'str' and 'str'
```"""

# (title, explanation, xp_reward)
LESSONS = [
    ("Mission 1: How Do You Work With Integers and Floating Point Numbers?", MISSION_1, 30),
    ("Mission 2: How Do Augmented Assignments Work?", MISSION_2, 30),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS)
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Integers & Floats", "easy", [
        dict(type="multiple_choice", prompt="What does the double slash (//) operator do in Python?",
             options=["It divides two numbers and returns the greatest integer less than or equal to the result.",
                      "It performs regular division and returns a float.",
                      "It represents a comment in Python.",
                      "It raises a number to the power of another."],
             answer="It divides two numbers and returns the greatest integer less than or equal to the result.",
             explanation="// is floor division — it divides and rounds down to the nearest whole number.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="Which statement correctly describes integers in Python?",
             options=["Integers can only store positive whole numbers.",
                      "Integers are numbers with decimal points.",
                      "Integers are whole numbers without decimal points, either positive or negative.",
                      "Integers automatically convert to floats when performing division."],
             answer="Integers are whole numbers without decimal points, either positive or negative.",
             explanation="Integers can be positive or negative, but they never have a decimal point.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Which method returns the absolute value of a number?",
             options=["abs()", "round()", "sum()", "max()"],
             answer="abs()",
             explanation="abs(-15) returns 15 — the distance of a number from zero, always positive.", xp=40, coins=10),
    ]),
    ("Mission 2 Quiz: Augmented Assignment", "easy", [
        dict(type="multiple_choice", prompt="What is the main advantage of using augmented assignment operators?",
             options=["They automatically convert data types.",
                      "They prevent all possible syntax errors.",
                      "They provide a concise way to update variables without repeating the variable name.",
                      "They make mathematical operations faster."],
             answer="They provide a concise way to update variables without repeating the variable name.",
             explanation="my_var += 5 does the same thing as my_var = my_var + 5, just shorter and less error-prone.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="Which statement is equivalent to count -= 1?",
             options=["count = 1 - count", "count = -1", "count = count - 1", "count == count - 1"],
             answer="count = count - 1",
             explanation="An augmented assignment always expands to variable = variable <operator> value.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="Which augmented assignment operator raises a variable to a power and stores the result back to that variable?",
             options=["^=", "**=", "*=", "^^="],
             answer="**=",
             explanation="power **= 3 is the same as power = power ** 3.", xp=40, coins=10),
    ]),
]


def install(db, order_index=2, shift_others=False):
    """Creates the Numeric and Math Operation Village world + its 2 missions + 2 quizzes.

    order_index   where the village sits on the world map (2 = right after
                  Variable and Datatype Village).
    shift_others  when True, every world already at/after order_index is pushed
                  down by one first (used when adding to an existing database).
                  seed.py numbers its worlds explicitly, so it passes False.

    Returns the new World. The caller is responsible for db.session.commit().
    """
    from models.world import World
    from models.lesson import Lesson
    from models.quiz import Quiz, QuizQuestion

    if shift_others:
        for w in World.query.filter(World.order_index >= order_index).all():
            w.order_index += 1

    world = World(order_index=order_index, **WORLD)
    db.session.add(world)
    db.session.flush()

    lessons = []
    for i, (title, explanation, xp) in enumerate(LESSONS):
        lesson = Lesson(world_id=world.id, title=title, explanation=explanation,
                        order_index=i, xp_reward=xp)
        db.session.add(lesson)
        lessons.append(lesson)
    db.session.flush()

    for lesson, (title, difficulty, questions) in zip(lessons, QUIZZES):
        quiz = Quiz(world_id=world.id, lesson_id=lesson.id, title=title, difficulty=difficulty)
        db.session.add(quiz)
        db.session.flush()
        for i, q in enumerate(questions):
            db.session.add(QuizQuestion(
                quiz_id=quiz.id, question_type=q["type"], prompt=q["prompt"],
                code_snippet=q.get("code", ""),
                options_json=json.dumps(q["options"]),
                correct_answer=q["answer"], explanation=q.get("explanation", ""),
                xp_reward=q.get("xp", 50), coin_reward=q.get("coins", 10), order_index=i,
            ))
    db.session.flush()
    return world
