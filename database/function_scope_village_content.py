"""Function and Scope Village — world, missions and quizzes.

Content comes straight from MISSIONS.docx (Missions 1-2 on how functions work
— def, parameters, arguments, return, None — and how local/global scope
works). The docx doesn't mark the correct answers, so they were filled in
from the lesson text itself, the same way boolean_village_content.py did.

This module is the single source of truth. It is used by:
  * database/seed.py                          -> fresh installs (wipes + reseeds everything)
  * database/add_function_scope_village.py    -> adds it to an EXISTING database without
                                                  touching any student progress
"""
import json

SLUG = "function-scope-village"

WORLD = dict(
    name="Function and Scope Village",
    slug=SLUG,
    topic="functions_scope",
    description="A sandstone village of scrolls, telescopes, and a namespace market stall, built around a great domed hall of AND/OR logic — 2 missions on defining functions, parameters, arguments, return values, and local/global scope.",
    boss_name="Namespace, the Scope Serpent",
    boss_description=(
        "A colossal serpent-idol grown from tangled call stacks, its four stone arms scattered with runaway "
        "dice that never stop rolling. Every function it touches forgets what it's supposed to return, and "
        "every variable it passes near forgets which scope it belongs to — locals leak out, globals get "
        "shadowed, names collide. Only clean parameters, a real return statement, and a firm grip on local "
        "versus global scope can shut it down."
    ),
    boss_xp_reward=300,
    boss_coin_reward=130,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """Functions are reusable pieces of code that run when you call them. Python provides built-in functions, including `print()`, which you used in previous lessons.

## The input() Function

Another helpful built-in function is `input()`, which lets you prompt the user for input:

```python
name = input('What is your name?') # User types "Kolade" and presses Enter

print('Hello', name) # Output: Hello Kolade
```

## The int() Function

On the other hand, `int()` converts a number, boolean, and a numeric string into an integer:

```python
print(int(3.14)) # 3
print(int('42')) # 42
print(int(True)) # 1
print(int(False)) # 0
```

## Writing Your Own Functions

You can also write your own custom functions. To do that, you use the `def` keyword, followed by the name you want to give your function, a pair of parentheses, and a colon. Then on a new line, you write the code your function should run. The code the function runs is also referred to as the function's body.

Here's an example of a custom function named `hello` that prints the string `Hello World` to the terminal:

```python
def hello():
    print('Hello World')
```

To run the function, you need to call it with its name followed by a pair of parentheses:

```python
hello() # Hello World
```

Notice the indentation before `print('Hello World')`. As you may recall from previous lessons, Python relies on indentation to determine which groups of statements belong together. These groups of statements are called code blocks.

## Parameters and Arguments

Here's another simple function that prints the sum of two numbers to the terminal:

```python
def calculate_sum(a, b):
    print(a + b)
```

You can see that our function, `calculate_sum`, has `a` and `b` in its parentheses, separated by a comma. Those are called **parameters**. Think of parameters as placeholder variables that act as "slots" for the values you pass into functions when you call them.

To use the parameters, you have to pass in "arguments." **Arguments** are the values you pass to a function when you call it.

Here's how to call the `calculate_sum` function to sum together the numbers 3 and 1:

```python
calculate_sum(3, 1) # 4
```

If you call the function without the correct number of arguments, you'll get a `TypeError`:

```python
calculate_sum()  # TypeError: calculate_sum() missing 2 required positional arguments: 'a' and 'b'
```

## The return Keyword

Functions also use a special `return` keyword to exit the function and return a value. If you don't explicitly use `return`, Python will return `None` by default.

`None` is a special value that represents the absence of a value. It is the only value of the `NoneType` data type. `None` is immutable and falsy, which means it cannot be changed and evaluates to `False` in a boolean context.

Here's an example:

```python
def calculate_sum(a, b):
    print(a + b)

my_sum = calculate_sum(3, 1) # 4
print(my_sum) # None
```

You can see that the `calculate_sum` function prints the sum of `a` and `b`, but it doesn't return anything explicitly. So when we assign its result to `my_sum`, the value is actually `None`. To fix that, you can use the `return` keyword to send back the result:

```python
def calculate_sum(a, b):
    return a + b

my_sum = calculate_sum(3, 1)
print(my_sum) # 4
```

Now, `calculate_sum` returns the sum of `a` and `b`, which gets stored in `my_sum`."""

MISSION_2 = """Scope determines where you can use a variable in your code.

Python has additional scope rules. For now, focus on local and global scope.

## Global Scope

A variable created outside a function has **global** scope. You can use it both inside and outside functions.

## Local Scope

A variable created inside a function has **local** scope. You can only use it inside that function. Function parameters are local variables too.

## Local vs. Global in Action

Here is an example of local and global scope:

```python
tax_rate = 0.1

def calculate_tax(price):
    tax = price * tax_rate
    return tax

print(calculate_tax(50)) # 5.0
print(tax_rate) # 0.1
print(tax) # NameError: name 'tax' is not defined
```

The `tax_rate` variable is global because it is created outside the function. The `calculate_tax` function can read it, and the second `print()` call can read it too.

The `price` parameter and the `tax` variable are local to `calculate_tax`. They are available while that function runs, but not outside it. The last `print()` call raises a `NameError` because `tax` is not defined in the global scope."""

# (title, explanation, xp_reward)
LESSONS = [
    ("Mission 1: How Do Functions Work in Python?", MISSION_1, 30),
    ("Mission 2: What Is Scope in Python and How Does It Work?", MISSION_2, 30),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS)
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Functions, Parameters & Return Values", "easy", [
        dict(type="multiple_choice", prompt="What is the default return value of a function in Python?",
             options=["0", "None", '"" (empty string)', "False"],
             answer="None",
             explanation="If you don't explicitly use the return keyword, Python returns None by default.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="What is the term for a placeholder variable in a function?",
             options=["Parameter", "Argument", "Return value", "Decorator"],
             answer="Parameter",
             explanation="Parameters are placeholder variables in a function's definition — the actual values you pass in when calling it are called arguments.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="What keyword is used to define a custom function in Python?",
             options=["function", "def", "func", "define"],
             answer="def",
             explanation="The def keyword, followed by a name, parentheses, and a colon, starts a custom function definition.", xp=50, coins=10),
    ]),
    ("Mission 2 Quiz: Local & Global Scope", "easy", [
        dict(type="multiple_choice", prompt="Where can you use a local variable?",
             options=["Only inside the function where it was created.", "Anywhere in the file.",
                      "Only before the function is called.", "Only outside the function where it was created."],
             answer="Only inside the function where it was created.",
             explanation="A variable created inside a function has local scope — it only exists while that function runs and can't be read outside it.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which variable in the following code has global scope?\n\ndiscount = 0.2\n\ndef apply_discount(price):\n    amount = price * discount\n    return price - amount",
             code="discount = 0.2\n\ndef apply_discount(price):\n    amount = price * discount\n    return price - amount",
             options=["price", "amount", "discount", "All three variables have global scope."],
             answer="discount",
             explanation="discount is created outside the function, so it's global. price and amount only exist locally, inside apply_discount.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="What happens when the last line of this code runs?\n\ndef greet():\n    message = 'Hello!'\n    print(message)\n\ngreet()\nprint(message)",
             code="def greet():\n    message = 'Hello!'\n    print(message)\n\ngreet()\nprint(message)",
             options=["It prints Hello! a second time.", "It prints an empty string.",
                      "It raises a NameError.", "It changes message into a global variable."],
             answer="It raises a NameError.",
             explanation="message is local to greet() — it doesn't exist in the global scope, so the final print(message) raises a NameError.", xp=50, coins=10),
    ]),
]


def install(db, order_index=5, shift_others=False):
    """Creates the Function and Scope Village world + its 2 missions + 2 quizzes.

    order_index   where the village sits on the world map (5 = right after
                  Boolean and Conditional Village).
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
