"""Boolean and Conditional Village — world, missions and quizzes.

Content comes straight from MISSIONS.docx (Missions 1-2 on comparison
operators, if/elif/else, truthy/falsy values, and the and/or/not operators).
The docx doesn't mark the correct answers, so they were filled in from the
lesson text itself.

This module is the single source of truth. It is used by:
  * database/seed.py                 -> fresh installs (wipes + reseeds everything)
  * database/add_boolean_village.py  -> adds it to an EXISTING database without
                                         touching any student progress
"""
import json

SLUG = "boolean-village"

WORLD = dict(
    name="Boolean and Conditional Village",
    slug=SLUG,
    topic="boolean_conditionals",
    description="A lava-scarred isle wired with logic gates and glowing True/False signals — 2 missions on comparison operators, if/elif/else, and the and/or/not operators.",
    boss_name="Spoiler, Wraith of the Ticket Booth",
    boss_description=(
        "A spectral usher haunting the village cinema's box office, wrapped in torn ticket stubs and unspooled "
        "film. It has scrambled every booking rule — turning away honest customers and waving through anyone "
        "it pleases — feeding on every contradiction it creates. Only an airtight booking script can shut it down."
    ),
    boss_xp_reward=280,
    boss_coin_reward=120,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """Conditional statements, or conditionals, let you control the flow of your program based on whether certain conditions are true or false.

But before we get into all that, let's go over the basic building blocks of conditional statements, starting with comparison operators.

## Comparison Operators

Comparison operators are operators that let you compare two or more values, and return a boolean value. In a previous lesson, you learned that booleans are one of the data types in Python, and can only be `True` or `False`.

Here's a table with the comparison operators in Python:

- `==` — **Equal**: checks if two values are equal
- `!=` — **Not equal**: checks if two values are not equal
- `>` — **Greater than**: checks if the value on the left is greater than the value on the right
- `<` — **Less than**: checks if the value on the left is less than the value on the right
- `>=` — **Greater than or equal**: checks if the value on the left is greater than or equal to the value on the right
- `<=` — **Less than or equal**: checks if the value on the left is less than or equal to the value on the right

Here are some of those expressions that evaluate to `True` or `False`:

```python
print(3 > 4)  # False
print(3 < 4)  # True
print(3 == 4) # False
print(4 == 4) # True
print(3 != 4) # True
print(3 >= 4) # False
print(3 <= 4) # True
```

These operators can be used in conditionals to compare values and run certain code based on whether the conditional evaluates to `True` or `False`.

## The if Statement

In Python, the most basic conditional is the `if` statement. Here's the basic syntax:

```python
if condition:
    pass  # Code to execute if condition is True
```

`if` statements start with the `if` keyword. `condition` is an expression that evaluates to `True` or `False`, followed by a colon (`:`). The body of the `if` statement constitutes a code block, which is a group of statements that belong together. Spaces at the beginning of a line are called indentation. In Python, indentation determines which statements belong to a code block.

In the example above, the body of the `if` statement contains a `pass` statement. When a `pass` statement is executed, nothing happens. This is a special keyword that can be used as a placeholder for future code, and it is useful when empty code blocks are not allowed.

The code within the body of the `if` statement runs only when the condition evaluates to `True`. For example:

```python
age = 18

if age >= 18:
    print('You are an adult')  # You are an adult
```

The four spaces before `print('You are an adult')` indent that line and place it inside the `if` block.

The following code would raise an `IndentationError`, which is Python's way to signal that indentation is required at a certain point of the code:

```python
age = 18

if age >= 18: print('You are an adult')
# IndentationError: expected an indented block after 'if' statement on line 3
```

Though you can use any number of spaces (as long as you are consistent) to determine each level of indentation, the Python style guide recommends using four spaces. Blocks are also found in loops and functions, which you'll learn about in future lessons.

Going back to our example, if `age` is anything less than 18, nothing is printed in the terminal:

```python
age = 12

if age >= 18:
    print('You are an adult')
# Nothing shows up in the terminal
```

## The else Clause

But what if you also want to print something if age is less than 18? That's where the `else` clause comes in. The `else` clause runs when the `if` condition is false. Here's the syntax for an if...else statement:

```python
if condition:
    pass  # Code to execute if condition is True
else:
    pass  # Code to execute if condition is False
```

For example:

```python
age = 12

if age >= 18:
    print('You are an adult')
else:
    print('You are not an adult yet')  # You are not an adult yet
```

Note that you cannot place any statements between the `if` block and the `else` clause. The following code would raise a `SyntaxError`:

```python
age = 12

if age >= 18:
    print('You are an adult')
print('Almost there!')
else:  # SyntaxError: invalid syntax
    print('You are not an adult yet')
```

## The elif Clause

There might be situations in which you want to account for multiple conditions. To do that, Python lets you extend your `if` statement with the `elif` (else if) keyword. Here's the syntax:

```python
if condition1:
    pass  # Code to execute if condition1 is True
elif condition2:
    pass  # Code to execute if condition1 is False and condition2 is True
else:
    pass  # Code to execute if all conditions are False
```

For example:

```python
age = 12

if age >= 18:
    print('You are an adult')
elif age >= 13:
    print('You are a teenager')
else:
    print('You are a child')  # You are a child
```

Note that you can use as many `elif` clauses as you want:

```python
age = 2

if age >= 65:
    print('You are a senior citizen')
elif age >= 30:
    print('You are an adult in your prime')
elif age >= 18:
    print('You are a young adult')
elif age >= 13:
    print('You are a teenager')
elif age >= 3:
    print('You are a young child')
else:
    print('You are a toddler or an infant')  # You are a toddler or an infant
```

Now that you understand how comparison operators and conditional statements work in Python, you can start writing programs that make decisions based on logic and input. Whether you're comparing values or branching through multiple conditions, these tools are the foundation to writing flexible, responsive code."""

MISSION_2 = """In the previous lesson, you learned how to use comparison operators and conditional statements to control the flow of your programs. While those are very powerful, you will often run into situations where you need to compare multiple values at once. This can lead to nested conditional statements, for example:

```python
is_citizen = True
age = 25

if is_citizen:
    if age >= 18:
        print('You are eligible to vote')  # You are eligible to vote
else:
    print('You are not eligible to vote')
```

The above example will first check if `is_citizen` is `True`. If so, it will then go to the nested `if` statement and check if `age` is greater than or equal to 18. Since `age` is greater than or equal to 18, the message printed to the terminal will be `You are eligible to vote`. If `is_citizen` were `False`, then the message printed to the terminal would have been `You are not eligible to vote`.

If you are working with more complex conditional statements, then you can use Python's `and`, `or`, and `not` operators. But before we dive into those operators, let's take a look at what truthy and falsy values are.

## Truthy and Falsy Values

In Python, every value has an inherent boolean value, or a built-in sense of whether it should be treated as `True` or `False` in a logical context. Many values are considered truthy, that is, they evaluate to `True` in a logical context. Others are falsy, meaning they evaluate to `False`.

Here are a few falsy values:

- `False`
- Integer `0`
- Float `0.0`
- Empty strings `""`

Other values, like non-zero numbers and non-empty strings, are truthy.

If you want to check whether a value is truthy or falsy, you can use the built-in `bool()` function. It explicitly converts a value to its boolean equivalent and returns `True` for truthy values and `False` for falsy values. Here are a few examples:

```python
print(bool(False))  # False
print(bool(0))      # False
print(bool(''))     # False

print(bool(True))   # True
print(bool(1))      # True
print(bool('Hello'))# True
```

## Boolean Operators

Now that you understand truthy and falsy values, we can take a look at Boolean operators, which are also known as logical operators. These are special operators that allow you to combine multiple expressions to create more complex decision-making logic in your code. There are three Boolean operators in Python: `and`, `or`, and `not`.

### The and Operator

The `and` operator takes two operands and returns the first operand if it is falsy, otherwise, it returns the second operand. Both operands must be truthy for an expression to result in a truthy value.

```python
is_citizen = True
age = 25

print(is_citizen and age)  # 25
```

In the above example, the number 25 is printed to the terminal because the `and` operator will evaluate the second operand if the first operand is `True`. The `and` operator is known as a short-circuit operator. Short-circuiting means Python checks values from left to right and stops as soon as it determines the final result.

You'll often use `and` within `if` statements to check if multiple conditions are met. Here's how you can refactor the earlier example to use the `and` operator instead of nested `if` statements:

```python
is_citizen = True
age = 25

if is_citizen and age >= 18:
    print('You are eligible to vote')  # You are eligible to vote
else:
    print('You are not eligible to vote')
```

In the example above, `is_citizen` is `True`, and `age >= 18` evaluates to `True`. Since both operands of the `and` operator are truthy, the condition `is_citizen and age >= 18` evaluates to `True`, and the print call in the `if` block is executed.

### The or Operator

Now let's take a look at the `or` operator. This operator returns the first operand if it is truthy, otherwise, it returns the second operand. An `or` expression results in a truthy value if at least one operand is truthy. The `or` operator is also known as a short-circuit operator.

```python
age = 19
is_employed = False

print(age or is_employed)  # 19
```

The following code will print the number 19 because the first operand `age` is truthy. If you need to check if one or more expressions is `True`, then you can use the `or` operator in a conditional like this:

```python
age = 19
is_student = True

if age < 18 or is_student:
    print('You are eligible for a student discount')  # You are eligible for a student discount
else:
    print('You are not eligible for a student discount')
```

In this case, `age < 18` is `False`, but `is_student` is `True`. Since at least one condition is true, the entire `or` expression evaluates to `True`, and the discount message in the `if` block is printed.

### The not Operator

The last operator we will look at is the `not` operator, which takes a single operand and inverts its boolean value. It converts truthy values to `False` and falsy values to `True`. Unlike the previous operators we looked at, `not` always returns `True` or `False`.

```python
print(not '')      # True, because empty string is falsy
print(not 'Hello') # False, because non-empty string is truthy
print(not 0)        # True, because 0 is falsy
print(not 1)        # False, because 1 is truthy
print(not False)    # True, because False is falsy
print(not True)      # False, because True is truthy
```

It is common to use the `not` operator in conditionals to check if something is not `True` or `False`, like this:

```python
is_admin = False

if not is_admin:
    print('Access denied for non-administrators.')  # Access denied for non-administrators.
else:
    print('Welcome, Administrator!')
```

Since `is_admin` is `False`, then `not is_admin` is saying `not False`, which is `True`. So the message `Access denied for non-administrators.` will be printed.

Now that you understand truthy and falsy values, the `and`, `or`, and `not` operators, and how short-circuiting works, you can write more flexible and readable conditional logic."""

# (title, explanation, xp_reward)
LESSONS = [
    ("Mission 1: How Do Conditional Statements and Comparison Operators Work?", MISSION_1, 30),
    ("Mission 2: What Are Truthy and Falsy Values, and How Do Boolean Operators and Short-Circuiting Work?", MISSION_2, 30),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS)
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Comparison Operators & Conditionals", "easy", [
        dict(type="multiple_choice", prompt="What do comparison operators do?",
             options=["Perform mathematical calculations with boolean values",
                      "Convert strings to boolean values.",
                      "Compare two values and return a boolean value.",
                      "Create loops and iterations."],
             answer="Compare two values and return a boolean value.",
             explanation="Comparison operators like ==, !=, >, < compare two values and always return True or False.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What will be the result for the following code?\n\nage = 12\n\nif age >= 18:\n    print('You are an adult')\nelif age >= 13:\n    print('You are a teenager')\nelse:\n    print('You are a child')",
             code="age = 12\n\nif age >= 18:\n    print('You are an adult')\nelif age >= 13:\n    print('You are a teenager')\nelse:\n    print('You are a child')",
             options=["You are an adult will be printed to the terminal.",
                      "You are a teenager will be printed to the terminal.",
                      "You are a child will be printed to the terminal.",
                      "An error will be printed to the terminal."],
             answer="You are a child will be printed to the terminal.",
             explanation="12 is not >= 18 and not >= 13, so both the if and elif are False — the else branch runs.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="What will the expression 3 >= 4 evaluate to?",
             options=["True", "SyntaxError", "None", "False"],
             answer="False",
             explanation="3 is not greater than or equal to 4, so the comparison evaluates to False.", xp=40, coins=10),
    ]),
    ("Mission 2 Quiz: Truthy/Falsy & Boolean Operators", "easy", [
        dict(type="multiple_choice",
             prompt="What will the following code output?\n\nage = 20\nhas_ticket = True\n\nif age >= 18 and has_ticket:\n    print(\"You can watch the movie.\")\nelse:\n    print(\"You can't watch the movie.\")",
             code="age = 20\nhas_ticket = True\n\nif age >= 18 and has_ticket:\n    print(\"You can watch the movie.\")\nelse:\n    print(\"You can't watch the movie.\")",
             options=["You can watch the movie.", "SyntaxError", "TypeError", "You can't watch the movie."],
             answer="You can watch the movie.",
             explanation="age >= 18 is True and has_ticket is True, so the and expression is True and the if branch runs.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="Which of the following is NOT considered a falsy value in Python?",
             options=['""', "0.0", '"False"', "0"],
             answer='"False"',
             explanation="The string \"False\" is a non-empty string, which is truthy — only the actual boolean False, 0, 0.0 and \"\" are falsy.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="What happens when Python evaluates the expression x or y?",
             options=["It returns x only if both x and y evaluate to True",
                      "It returns x if it evaluates to True, and skips evaluating y",
                      "It always evaluates both x and y regardless of their values",
                      "It returns False if either x or y is False"],
             answer="It returns x if it evaluates to True, and skips evaluating y",
             explanation="or is a short-circuit operator — if the first operand is truthy, Python returns it immediately without checking the second.", xp=40, coins=10),
    ]),
]


def install(db, order_index=4, shift_others=False):
    """Creates the Boolean and Conditional Village world + its 2 missions + 2 quizzes.

    order_index   where the village sits on the world map (4 = right after
                  Numeric and Math Operation Village).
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
