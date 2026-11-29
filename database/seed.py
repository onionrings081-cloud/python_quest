"""Seeds Python Quest with a full, realistic curriculum across all 10 worlds
described in the original spec, so the app feels like a complete game the
moment you install it.

Run with:
    python database/seed.py
"""
import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from models import db
from models.user import User, StudentProfile
from models.world import World
from models.lesson import Lesson
from models.quiz import Quiz, QuizQuestion
from models.challenge import Challenge, TestCase, Hint
from models.achievement import Achievement
from models.progress import Mission
import string_village_content
import numeric_village_content
import boolean_village_content
import function_scope_village_content
import loops_sequence_village_content
import dictionaries_sets_village_content
import classes_object_village_content
import oop_village_content


def add_lessons(world, items):
    """items: list of (title, explanation, code_example, expected_output, mini_challenge, xp)
    Returns the created Lesson rows (flushed, so each has an .id) in order,
    so callers can link a Quiz to a specific lesson via add_quiz(lesson=...).
    """
    created = []
    for i, (title, expl, code, out, mini, xp) in enumerate(items):
        lesson = Lesson(world_id=world.id, title=title, explanation=expl, code_example=code,
                         expected_output=out, mini_challenge=mini, order_index=i, xp_reward=xp)
        db.session.add(lesson)
        created.append(lesson)
    db.session.flush()
    return created


def add_quiz(world, title, difficulty, questions, lesson=None):
    """questions: list of dicts with keys: type, prompt, code, options, answer, explanation, xp, coins
    Pass lesson= to tie this quiz to one specific mission/lesson (mission_mode worlds)."""
    quiz = Quiz(world_id=world.id, title=title, difficulty=difficulty,
                lesson_id=lesson.id if lesson else None)
    db.session.add(quiz)
    db.session.flush()
    for i, q in enumerate(questions):
        db.session.add(QuizQuestion(
            quiz_id=quiz.id, question_type=q["type"], prompt=q["prompt"],
            code_snippet=q.get("code", ""),
            options_json=json.dumps(q["options"]) if q.get("options") else None,
            correct_answer=q["answer"], explanation=q.get("explanation", ""),
            xp_reward=q.get("xp", 50), coin_reward=q.get("coins", 10), order_index=i,
        ))
    return quiz


def add_challenge(world, title, description, difficulty, starter_code, test_cases,
                   hints=None, coin_reward=20, is_boss=False, time_limit=5, order_index=0):
    """test_cases: list of (stdin, expected, is_hidden). hints: list of (content, coin_cost)."""
    xp = Challenge.xp_for_difficulty(difficulty)
    challenge = Challenge(
        world_id=world.id, title=title, description=description, difficulty=difficulty,
        starter_code=starter_code, xp_reward=xp, coin_reward=coin_reward,
        time_limit_seconds=time_limit, is_boss_challenge=is_boss, order_index=order_index,
    )
    db.session.add(challenge)
    db.session.flush()
    for i, (stdin, expected, hidden) in enumerate(test_cases):
        db.session.add(TestCase(challenge_id=challenge.id, stdin_input=stdin, expected_output=expected,
                                 is_hidden=hidden, order_index=i))
    for i, (content, cost) in enumerate(hints or []):
        db.session.add(Hint(challenge_id=challenge.id, content=content, coin_cost=cost, order_index=i))
    return challenge


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ================= Users =================
        admin = User(full_name="Quest Master", username="admin", email="admin@pythonquest.dev", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)

        demo = User(full_name="Alex Rivera", username="alex", email="alex@pythonquest.dev", role="student")
        demo.set_password("Student@123")
        db.session.add(demo)
        db.session.flush()
        db.session.add(StudentProfile(user_id=demo.id, level=3, xp=120, total_xp=520, coins=340))

        # ================= Worlds (all 10, in order) =================
        w1 = World(name="Variable and Datatype Village", slug="variables-village", topic="variables", order_index=1,
                    description="Where every Python adventure begins — 5 missions on variables, printing, and data types.",
                    boss_name="The Syntax Sprite",
                    boss_description="A mischievous sprite that scrambles your variable names. Defeat it with clean, correct code.",
                    boss_xp_reward=300, boss_coin_reward=120,
                    mission_mode=True)
        w2 = World(name="Input Forest", slug="input-forest", topic="input", order_index=9,
                    description="A misty forest where programs learn to listen — master reading user input.",
                    boss_name="Echo Phantom",
                    boss_description="A phantom that repeats everything back wrong unless you parse input correctly.",
                    boss_xp_reward=320, boss_coin_reward=130)
        w3 = World(name="Condition Castle", slug="condition-castle", topic="conditions", order_index=10,
                    description="Defend the castle gates using if/elif/else logic.",
                    boss_name="The Paradox Knight",
                    boss_description="A knight who only falls to flawless conditional logic.",
                    boss_xp_reward=350, boss_coin_reward=140)
        w4 = World(name="Loop Dungeon", slug="loop-dungeon", topic="loops", order_index=11,
                    description="Descend into an endless dungeon and master for/while loops.",
                    boss_name="The Loop Monster",
                    boss_description="Defeat the Loop Monster by solving three Python programming challenges.",
                    boss_xp_reward=500, boss_coin_reward=200)
        w5 = World(name="List Mountain", slug="list-mountain", topic="lists", order_index=12,
                    description="Climb to the summit by mastering Python lists.",
                    boss_name="The Index Golem",
                    boss_description="A towering golem made of misplaced list indices.",
                    boss_xp_reward=450, boss_coin_reward=180)
        w6 = World(name="Function Tower", slug="function-tower", topic="functions", order_index=13,
                    description="Ascend the tower by learning to write reusable functions.",
                    boss_name="The Recursion Wraith",
                    boss_description="A wraith that only fades when called with the right arguments.",
                    boss_xp_reward=500, boss_coin_reward=200)
        w7 = World(name="Dictionary Desert", slug="dictionary-desert", topic="dictionaries", order_index=14,
                    description="Cross the dunes of key-value pairs and master Python dictionaries.",
                    boss_name="The Key Keeper",
                    boss_description="A guardian who only opens the gate for those who know the right keys.",
                    boss_xp_reward=520, boss_coin_reward=210)
        w8 = World(name="OOP Kingdom", slug="oop-kingdom", topic="oop", order_index=15,
                    description="Enter the kingdom of classes, objects, and inheritance.",
                    boss_name="The Inheritance Overlord",
                    boss_description="A shapeshifting overlord defeated only through proper class design.",
                    boss_xp_reward=550, boss_coin_reward=220)
        w9 = World(name="Debugging Lab", slug="debugging-lab", topic="debugging", order_index=16,
                    description="A chaotic lab full of broken code — sharpen your bug-hunting instincts.",
                    boss_name="The Glitch Phantom",
                    boss_description="A shifting glitch made of every bug you've ever fixed.",
                    boss_xp_reward=550, boss_coin_reward=220)
        w10 = World(name="Final Python Boss", slug="final-python-boss", topic="mastery", order_index=17,
                     description="Every concept you've learned, combined into one final trial.",
                     boss_name="THE FINAL PYTHON BOSS",
                     boss_description="The ultimate test of everything you've mastered on your quest.",
                     boss_xp_reward=1000, boss_coin_reward=400)

        for w in [w1, w2, w3, w4, w5, w6, w7, w8, w9, w10]:
            db.session.add(w)
        db.session.flush()

        # Numeric and Math Operation Village (order 2, right beside Variable and Datatype
        # Village): 2 missions + 2 quizzes
        numeric_village_content.install(db, order_index=3)
        db.session.flush()

        # String Village (order 3): 4 missions + 4 quizzes
        string_village_content.install(db, order_index=2)
        db.session.flush()

        # Boolean and Conditional Village (order 4, right after Numeric and
        # Math Operation Village): 2 missions + 2 quizzes
        boolean_village_content.install(db, order_index=4)
        db.session.flush()

        # Function and Scope Village (order 5, right after Boolean and
        # Conditional Village): 2 missions + 2 quizzes
        function_scope_village_content.install(db, order_index=5)
        db.session.flush()

        # Loops and Sequence Village (order 6, right after Function and
        # Scope Village): 9 missions + 9 quizzes
        loops_sequence_village_content.install(db, order_index=6)
        db.session.flush()

        # Dictionaries and Sets Village (order 7, right after Loops and
        # Sequence Village): 3 missions + 3 quizzes
        dictionaries_sets_village_content.install(db, order_index=7)
        db.session.flush()

        # Classes and Object Village (order 8, right after Dictionaries and
        # Sets Village): 4 missions + 4 quizzes
        classes_object_village_content.install(db, order_index=8)
        db.session.flush()

        # OOP Village (order 9, right after Classes and Object Village):
        # 5 missions + 5 quizzes
        oop_village_content.install(db, order_index=9)
        db.session.flush()

        # ================= Lessons =================
        # Variable and Datatype Village is a mission_mode world: 4 missions, each a
        # Markdown reading (rendered via services/markdown_lite) followed by
        # that mission's own quiz. Content comes straight from MISSIONS.docx.
        mission1_explanation = """In Python, variables are like labeled boxes for storing and referencing data of different types. To create a variable, write its name on the left, followed by the assignment (`=`) operator and the value you want to store on the right. Here's an example of how to create `name` and `age` variables:

```python
name = 'John Doe'
age = 25
```

In the example above, the variable `name` holds the value `'John Doe'`. This value is a **string**, which is a series of characters used to represent text. Strings are written with single or double quotes, for example `'Hello'` or `"Hello"`.

## Naming Rules

When naming variables in Python, there are some important rules you should keep in mind:

- Variable names can only start with a letter or an underscore (`_`), not a number.
- Variable names can only contain alphanumeric characters (a-z, A-Z, 0-9) and underscores (`_`).
- Variable names are case-sensitive: `age`, `Age`, and `AGE` are all considered unique.
- Variable names cannot be one of Python's reserved keywords such as `if`, `class`, or `def`.

If you break any of those rules, your Python program will raise a `SyntaxError`:

```python
5variable_name = 5
# SyntaxError: invalid syntax
```

## Naming Conventions

First, variable names should be in lowercase, with words separated by an underscore. This is called **snake_case**:

```python
my_variable_name = 'freeCodeCamp'
```

Next, use descriptive names for variables. For example, if you want to save a user's age, `user_age` is better than `age` or an abbreviation like `ua`:

```python
user_age = 30
```

This way, you can easily communicate the purpose of a variable to other team members (or to your future self) in a large codebase.

Another convention is to avoid using single-letter variable names — they communicate no purpose or meaning:

```python
x = 56  # What do you mean by x?
```

## Comments

The pound symbol (`#`) and the text that follows it form a comment. Comments let you add notes and explanations to your code, and Python ignores everything after the `#` symbol on that line:

```python
# This is a single-line comment
```

Multi-line comments can be created by using consecutive single-line comments:

```python
# This is a
# multi-line
# comment
```

However, you shouldn't use comments to explain what your variable names mean. Instead, the names you choose for your variables should be descriptive and follow the naming rules above to prevent syntax errors."""

        mission2_explanation = """The terminal is the area where you can see text output from a program. Python includes `print()` as a built-in function, which means you can use it without defining it yourself. The `print()` function sends text and other values to the terminal.

A common first program displays `Hello world!` in the terminal. To do that, you just need to put the string `Hello world!` in between the opening and closing parentheses you use to call the print function:

```python
print('Hello world!')
# Hello world!
```

You will learn more about strings and functions in Python in future lessons. For now, just consider strings as a sequence of characters surrounded by either single (`'`) or double (`"`) quotation marks.

In the `print('Hello world!')` example, the string `'Hello world!'` is an **argument** passed to the print function. You can also use the print function to show multiple values, or arguments, at once by separating them with commas:

```python
print('My favorite colors are', 'blue', 'green', 'red')
# Output: My favorite colors are blue green red
```

Python automatically adds a space between each item when you separate them with commas. This is helpful when you want to print several pieces of information together."""

        mission3_explanation = """Before working with Python variables, it's important to understand data types. A data type describes the kind of value a variable holds, for example, a number or a piece of text. Programming languages use data types so they know how to store and work with different kinds of information.

Python is a **dynamically typed** language. This means you do not specify a variable's data type when you create it — Python determines the type from the value assigned to the variable:

```python
name = 'John Doe'  # Python knows this is a string
age = 25            # Python knows this is an integer
```

A variable can later be assigned a value of a different type:

```python
age = 25
age = 'Twenty-five'
# After the second assignment, age contains a string instead of an integer.
```

## Four Data Types to Know

For now, focus on four data types that you will use throughout this module:

- **Integer**: A whole number without decimals, for example, `10` or `-5`.
```python
my_integer_var = 10
print('Integer:', my_integer_var)  # Integer: 10
```
- **Float**: A number with a decimal point, like `4.41` or `-0.4`.
```python
my_float_var = 4.50
print('Float:', my_float_var)  # Float: 4.5
```
- **String**: A sequence of characters enclosed in single or double quotation marks like `'Hello world!'`.
```python
my_string_var = 'hello'
print('String:', my_string_var)  # String: hello
```
- **Boolean**: A true or false type, written as `True` or `False`.
```python
my_boolean_var = True
print('Boolean:', my_boolean_var)  # Boolean: True
```

Python has other data types too — you'll learn each one when you first need it."""

        mission4_explanation = """In the prior mission, you learned about common data types in Python including the string, integer, and float types. As you build out your programs, you will need to learn how to view the type of a variable.

Here is an example variable:

```python
developer = 'Devin'
```

To see what type `developer` is, you can use the `type()` function like this:

```python
print(type(developer))  # <class 'str'>
```

The output of `<class 'str'>` means that `developer` is a string type. If you fail to provide any arguments to the `type()` function, you will get a `TypeError`.

Here are the data types you have learned so far, along with what `type()` prints for each one:

```python
my_integer_var = 10
print(type(my_integer_var))   # <class 'int'>

my_float_var = 4.50
print(type(my_float_var))     # <class 'float'>

my_string_var = 'hello'
print(type(my_string_var))    # <class 'str'>

my_boolean_var = True
print(type(my_boolean_var))   # <class 'bool'>
```

## Checking Types with isinstance()

There will be times when you need to verify that a particular variable is a specific type before performing operations on it. This is where the `isinstance()` function comes in handy.

Here is an example variable with a string assigned to it:

```python
account_balance = '12'
account_balance / 2
# TypeError: unsupported operand type(s) for /: 'str' and 'int'
```

To see if `account_balance` is an integer, you can check using `isinstance()`:

```python
account_balance = '12'
isinstance(account_balance, int)  # False
```

The built-in `isinstance()` function lets you check if a variable matches a specific data type. It takes a value and the type you want to check it against, then returns a boolean. `isinstance()` also lets you check for multiple types at once:

```python
account_balance = 12
isinstance(account_balance, (int, float))  # True
```

In this example, `account_balance` is an integer so `isinstance()` returns `True`. If `account_balance` were `12.0`, `isinstance()` would still return `True` because you are checking for integers or floats.

In future workshops and labs, you will use `type()` and `isinstance()` to make sure your variables contain the correct data types before performing operations on them."""

        mission1, mission2, mission3, mission4 = add_lessons(w1, [
            ("Mission 1: How Do You Declare Variables and What Are Naming Conventions to Name Variables?",
             mission1_explanation, None, None, None, 30),
            ("Mission 2: How Does the Print Function Work?",
             mission2_explanation, None, None, None, 30),
            ("Mission 3: What Are Common Data Types in Python?",
             mission3_explanation, None, None, None, 30),
            ("Mission 4: How Do the type() and isinstance() Functions Work?",
             mission4_explanation, None, None, None, 35),
        ])

        add_lessons(w2, [
            ("Reading User Input", "The input() function pauses your program and waits for the user to type something, returning it as a string.", "name = input()\nprint('Hi ' + name)", "Hi (whatever you typed)", "Ask the user for their favorite color and greet them with it.", 30),
            ("Type Casting Input", "input() always returns a string, even for numbers. Use int() or float() to convert it before doing math.", "age = int(input())\nprint(age + 1)", "(age + 1)", "Read a float and print it multiplied by 2.", 30),
            ("Multiple Inputs on One Line", "You can read several values from one line using .split(), which breaks a string into a list of words.", "a, b = input().split()\nprint(a, b)", "(echoes back the two words)", "Read two numbers on one line and print their sum.", 35),
            ("f-Strings for Output", "f-strings let you embed variables directly inside a string using curly braces, making output easy to format.", "name = 'Sam'\nscore = 90\nprint(f'{name} scored {score}!')", "Sam scored 90!", "Use an f-string to print 'Level X reached!' for a variable X.", 30),
        ])

        add_lessons(w3, [
            ("If Statements", "An 'if' statement runs a block of code only when a condition is True.", "age = 20\nif age >= 18:\n    print('Adult')", "Adult", "Write an if statement that checks if a number is positive.", 30),
            ("If / Else", "'else' runs when the 'if' condition is False, giving you two possible paths.", "n = 4\nif n % 2 == 0:\n    print('Even')\nelse:\n    print('Odd')", "Even", "Check if a number is even or odd.", 30),
            ("Elif Chains", "'elif' lets you check multiple conditions in sequence.", "score = 75\nif score >= 90:\n    print('A')\nelif score >= 70:\n    print('B')\nelse:\n    print('C')", "B", "Grade a score using if/elif/else.", 35),
            ("Comparison Operators", "Python's comparison operators (==, !=, <, >, <=, >=) always evaluate to True or False.", "print(5 == 5, 5 != 3, 5 > 10)", "True True False", "Compare two variables and print the result.", 25),
            ("Logical Operators", "'and', 'or', and 'not' let you combine multiple conditions into one.", "age = 25\nhas_id = True\nif age >= 18 and has_id:\n    print('Entry allowed')", "Entry allowed", "Check if a number is between 1 and 100 using 'and'.", 35),
        ])

        add_lessons(w4, [
            ("For Loops", "A 'for' loop repeats code once per item in a sequence, like range(1, 11).", "for i in range(1, 4):\n    print(i)", "1\n2\n3", "Print numbers 1 to 10 using a for loop.", 35),
            ("While Loops", "A 'while' loop repeats as long as its condition stays True.", "n = 3\nwhile n > 0:\n    print(n)\n    n -= 1", "3\n2\n1", "Count down from 5 to 1 with a while loop.", 35),
            ("Loop Control", "'break' exits a loop early; 'continue' skips to the next iteration.", "for i in range(5):\n    if i == 3:\n        break\n    print(i)", "0\n1\n2", "Use 'continue' to skip printing even numbers.", 35),
            ("Nested Loops", "A loop inside another loop lets you work with grids, tables, and combinations.", "for i in range(2):\n    for j in range(2):\n        print(i, j)", "0 0\n0 1\n1 0\n1 1", "Print a 3x3 grid of stars using nested loops.", 40),
        ])

        add_lessons(w5, [
            ("Creating Lists", "A list stores multiple values in order, created with square brackets.", "nums = [1, 2, 3]\nprint(nums)", "[1, 2, 3]", "Create a list of your 3 favorite foods.", 30),
            ("List Indexing", "Access list items using their index, starting at 0. Negative indices count from the end.", "nums = [10, 20, 30]\nprint(nums[0], nums[-1])", "10 30", "Print the middle item of a 3-item list.", 30),
            ("List Methods", "Lists have built-in methods like append(), remove(), and sort() to modify them.", "nums = [3, 1, 2]\nnums.append(4)\nnums.sort()\nprint(nums)", "[1, 2, 3, 4]", "Append a value to a list and print the result.", 35),
            ("Looping Through Lists", "You can use a for loop to visit every item in a list, one at a time.", "fruits = ['apple', 'pear']\nfor f in fruits:\n    print(f)", "apple\npear", "Loop through a list of numbers and print each one doubled.", 35),
        ])

        add_lessons(w6, [
            ("Defining Functions", "Functions let you package reusable logic with 'def'.", "def greet(name):\n    return f'Hello, {name}!'\nprint(greet('Sam'))", "Hello, Sam!", "Write a function that doubles a number.", 35),
            ("Parameters and Return Values", "Functions can accept input via parameters and send output back via 'return'.", "def add(a, b):\n    return a + b\nprint(add(2, 3))", "5", "Write a function subtract(a, b) that returns a - b.", 35),
            ("Default Arguments", "A parameter can have a default value, used when the caller doesn't provide one.", "def greet(name='friend'):\n    return f'Hi, {name}!'\nprint(greet())", "Hi, friend!", "Write a function power(base, exp=2) that returns base to the exp.", 40),
            ("Function Scope", "Variables created inside a function only exist inside that function (local scope).", "def f():\n    x = 5\n    return x\nprint(f())", "5", "Explain in a comment why printing x outside f() would fail.", 30),
        ])

        add_lessons(w7, [
            ("What is a Dictionary?", "A dictionary stores data as key-value pairs, created with curly braces.", "student = {'name': 'Ana', 'age': 16}\nprint(student)", "{'name': 'Ana', 'age': 16}", "Create a dictionary describing your favorite game.", 35),
            ("Accessing and Updating Values", "Access a value with its key using square brackets, and update it the same way.", "student = {'name': 'Ana'}\nstudent['age'] = 16\nprint(student['age'])", "16", "Add a new key to a dictionary and print its value.", 35),
            ("Looping Through a Dictionary", "Use .items() to loop through both keys and values at once.", "d = {'a': 1, 'b': 2}\nfor k, v in d.items():\n    print(k, v)", "a 1\nb 2", "Loop through a dictionary and print 'key: value' for each pair.", 40),
        ])

        add_lessons(w8, [
            ("Classes and Objects", "A class is a blueprint for creating objects that bundle data and behavior together.", "class Dog:\n    pass\nmy_dog = Dog()\nprint(type(my_dog))", "<class '__main__.Dog'>", "Create an empty class called Car and instantiate it.", 40),
            ("The __init__ Constructor", "__init__ runs automatically when an object is created, letting you set up initial attributes.", "class Dog:\n    def __init__(self, name):\n        self.name = name\nd = Dog('Rex')\nprint(d.name)", "Rex", "Add an 'age' attribute to a class using __init__.", 40),
            ("Methods", "Methods are functions defined inside a class that operate on an object's data.", "class Dog:\n    def __init__(self, name):\n        self.name = name\n    def bark(self):\n        return f'{self.name} says Woof!'\nprint(Dog('Rex').bark())", "Rex says Woof!", "Add a method that returns the dog's name in uppercase.", 40),
            ("Inheritance", "A class can inherit attributes and methods from another class using parentheses.", "class Animal:\n    def speak(self):\n        return 'Some sound'\nclass Dog(Animal):\n    def speak(self):\n        return 'Woof'\nprint(Dog().speak())", "Woof", "Create a Cat class that inherits from Animal and overrides speak().", 45),
        ])

        add_lessons(w9, [
            ("Syntax Errors", "A syntax error means Python can't understand your code's structure — often a missing colon, bracket, or quote.", "# Missing colon example:\n# if True\n#     print('oops')", "(fix by adding a colon after True)", "Find and fix a missing colon in a for loop.", 35),
            ("Logic Errors", "Logic errors run without crashing but produce the wrong result — the code 'works' but does the wrong thing.", "# Bug: uses + instead of *\ndef area(w, h):\n    return w + h  # should be w * h", "(should multiply, not add)", "Fix a function that calculates area incorrectly.", 35),
            ("Runtime Errors", "Runtime errors (exceptions) happen while the program is running, like dividing by zero or a missing list index.", "nums = [1, 2, 3]\n# nums[5] would raise IndexError", "IndexError: list index out of range", "Explain what causes a ZeroDivisionError.", 35),
            ("Common Beginner Mistakes", "Common bugs include mismatched indentation, using '=' instead of '==', and off-by-one errors in loops.", "x = 5\nif x == 5:  # not x = 5\n    print('Correct!')", "Correct!", "Spot the bug: 'if x = 5:' and explain the fix.", 30),
        ])

        add_lessons(w10, [
            ("Your Final Trial", "You've learned variables, input, conditions, loops, lists, functions, dictionaries, OOP, and debugging. The Final Python Boss combines all of it into one challenge worthy of a true Python Master.", "# Review everything you've learned before you enter...", "(no single output — this is a reflection lesson)", "Review your weakest topic in Analytics before facing the boss.", 50),
        ])

        db.session.flush()

        # ================= Quizzes =================
        # One quiz per mission for Variable and Datatype Village — questions straight
        # from MISSIONS.docx (correct answers filled in from the lesson text).
        add_quiz(w1, "Mission 1 Quiz: Variables & Naming", "easy", [
            dict(type="multiple_choice", prompt="Which of the following is the correct way to declare a variable in Python?",
                 options=["25 = age", "age 25", "= age 25", "age = 25"], answer="age = 25",
                 explanation="The variable name goes on the left of '=', and the value goes on the right.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="Which of these is not a rule for naming variables?",
                 options=["Variable names must start with a letter or an underscore.",
                          "Variable names are case-insensitive.",
                          "Variable names cannot use Python reserved keywords.",
                          "Variable names can contain letters, numbers, and underscores."],
                 answer="Variable names are case-insensitive.",
                 explanation="The opposite is true — variable names in Python ARE case-sensitive (age, Age, and AGE are different).", xp=50, coins=10),
            dict(type="multiple_choice", prompt="Why should you avoid using single-letter variable names?",
                 options=["They do not communicate the purpose of the variable.",
                          "Python does not allow single-letter variable names.",
                          "They increase the risk of syntax errors.",
                          "They use more memory than longer variable names."],
                 answer="They do not communicate the purpose of the variable.",
                 explanation="Single-letter names are legal in Python, but they don't tell you (or teammates) what the variable is for.", xp=40, coins=10),
        ], lesson=mission1)

        add_quiz(w1, "Mission 2 Quiz: The print() Function", "easy", [
            dict(type="multiple_choice", prompt="Why does the following code print all the values on the same line with spaces?\nprint('My favorite colors are', 'blue', 'green', 'red')",
                 options=["Because separating values with commas in print() adds spaces between them.",
                          "Because strings are automatically joined together with no separator.",
                          "Because each call to print() adds a space by default.",
                          "Because Python automatically converts all strings to uppercase in output."],
                 answer="Because separating values with commas in print() adds spaces between them.",
                 explanation="print() inserts a single space between each comma-separated argument by default.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="What would the output of the following code be?\nprint('Hello', 'world!')",
                 options=["Hello world!", "Helloworld!", "Hello, world!", "Hello\\nworld!"],
                 answer="Hello world!", explanation="Commas between arguments print as a single space, not a comma.", xp=40, coins=10),
            dict(type="multiple_choice", prompt="What is the purpose of the quotation marks around Hello world! in the following code?\nprint('Hello world!')",
                 options=["They define a string to be printed by the print() function.",
                          "They are used to call a function named Hello world!.",
                          "They are required only if the string contains spaces.",
                          "They let Python know to print a variable named Hello world!."],
                 answer="They define a string to be printed by the print() function.",
                 explanation="Quotes mark the text as a string literal, not a variable name or a spaces-only requirement.", xp=40, coins=10),
        ], lesson=mission2)

        add_quiz(w1, "Mission 3 Quiz: Data Types", "easy", [
            dict(type="multiple_choice", prompt="What does it mean that Python is dynamically typed?",
                 options=["You must manually specify the data type of every variable.",
                          "Python does not support different data types.",
                          "Python automatically determines the data type based on the assigned value.",
                          "Variables in Python cannot change their data type after assignment."],
                 answer="Python automatically determines the data type based on the assigned value.",
                 explanation="You never declare a type — Python infers it from whatever value you assign.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="What is the difference between the integer and float data types?",
                 options=["Integers can store both positive and negative numbers, while floats can only store positive numbers.",
                          "Integers are whole numbers without decimals, while floats are numbers with decimal points.",
                          "Floats take up less memory than integers in Python.",
                          "Integers can only store numbers up to 1000, while floats have no limit."],
                 answer="Integers are whole numbers without decimals, while floats are numbers with decimal points.",
                 explanation="10 is an int; 4.5 is a float — the decimal point is the key difference.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="Which of the following is a True or False type in Python?",
                 options=["Boolean", "Integer", "Float", "String"],
                 answer="Boolean", explanation="Booleans are written as True or False in Python.", xp=40, coins=10),
        ], lesson=mission3)

        add_quiz(w1, "Mission 4 Quiz: type() and isinstance()", "medium", [
            dict(type="multiple_choice", prompt="What will be the output for the following code?\ndeveloper = 'Devin'\nprint(type(developer))",
                 options=["<class 'int'>", "<class 'str'>", "<class 'float'>", "<class 'bool'>"],
                 answer="<class 'str'>", explanation="'Devin' is text, so type() reports it as a str.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="Which of the following functions is used to check if a variable is a specific type?",
                 options=["isinstance()", "istype()", "isclass()", "isinstantiate()"],
                 answer="isinstance()", explanation="isinstance(value, type) returns True or False.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="What will be returned in this use of the isinstance() function?\naccount_balance = 12\nisinstance(account_balance, (int, float))",
                 options=["False", "True", "Int", "12"],
                 answer="True", explanation="12 is an int, and int is one of the types being checked for.", xp=60, coins=15),
        ], lesson=mission4)

        add_quiz(w2, "Input Forest Quiz", "easy", [
            dict(type="true_false", prompt="input() always returns a string, even if the user types a number.",
                 answer="True", explanation="You must cast it with int() or float() to use it as a number.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="What converts a string to an integer?",
                 options=["str()", "int()", "input()", "float()"], answer="int()",
                 explanation="int() converts a string like '5' into the number 5.", xp=50, coins=10),
            dict(type="code_output", prompt="What does this print if the user enters '3 4'?\na, b = input().split()\nprint(a, b)",
                 options=["3 4", "'3 4'", "7", "Error"], answer="3 4",
                 explanation="split() breaks the input into two strings, '3' and '4'.", xp=50, coins=10),
        ])

        add_quiz(w3, "Condition Castle Quiz", "medium", [
            dict(type="code_output", prompt="What is the output?\nx = 7\nif x % 2 == 0:\n    print('Even')\nelse:\n    print('Odd')",
                 options=["Even", "Odd", "7", "Error"], answer="Odd", explanation="7 % 2 is 1, which is not 0, so it's odd.", xp=60, coins=15),
            dict(type="true_false", prompt="'and' requires both conditions to be True for the whole expression to be True.",
                 answer="True", explanation="That's the definition of logical 'and'.", xp=50, coins=10),
            dict(type="identification", prompt="What keyword checks an additional condition after an 'if' fails?",
                 answer="elif", explanation="'elif' stands for 'else if'.", xp=50, coins=10),
        ])

        add_quiz(w4, "Loop Dungeon Quiz", "medium", [
            dict(type="code_output", prompt="What is the output?\nfor i in range(3):\n    print(i)",
                 options=["0 1 2", "1 2 3", "0 1 2 3", "Error"], answer="0 1 2", explanation="range(3) produces 0, 1, 2.", xp=60, coins=15),
            dict(type="identification", prompt="What's wrong with this code?\nfor i in range(10)\n    print(i)",
                 answer="missing colon", explanation="The for statement is missing a colon at the end.", xp=60, coins=15),
            dict(type="true_false", prompt="'break' immediately exits the nearest enclosing loop.",
                 answer="True", explanation="break stops the loop entirely, unlike continue.", xp=50, coins=10),
            dict(type="multiple_choice", prompt="How many times does this loop run?\nn = 0\nwhile n < 4:\n    n += 1",
                 options=["3", "4", "5", "Infinite"], answer="4", explanation="n goes 0→1→2→3→4, stopping when n < 4 is False.", xp=60, coins=15),
        ])

        add_quiz(w5, "List Mountain Quiz", "medium", [
            dict(type="code_output", prompt="What is the output?\nnums = [10, 20, 30]\nprint(nums[1])",
                 options=["10", "20", "30", "Error"], answer="20", explanation="Index 1 is the second item, which is 20.", xp=60, coins=15),
            dict(type="true_false", prompt="List indices start at 0 in Python.", answer="True",
                 explanation="The first item is always at index 0.", xp=50, coins=10),
            dict(type="identification", prompt="What method adds an item to the end of a list?",
                 answer="append", explanation="list.append(item) adds to the end.", xp=50, coins=10),
        ])

        add_quiz(w6, "Function Tower Quiz", "medium", [
            dict(type="code_output", prompt="What is the output?\ndef add(a, b):\n    return a + b\nprint(add(2, 3))",
                 options=["5", "23", "Error", "None"], answer="5", explanation="add(2, 3) returns 2 + 3 = 5.", xp=60, coins=15),
            dict(type="true_false", prompt="A function without a 'return' statement returns None.", answer="True",
                 explanation="Python functions return None by default.", xp=50, coins=10),
            dict(type="identification", prompt="What keyword defines a function in Python?",
                 answer="def", explanation="Functions are defined with the 'def' keyword.", xp=40, coins=10),
        ])

        add_quiz(w7, "Dictionary Desert Quiz", "medium", [
            dict(type="code_output", prompt="What is the output?\nd = {'a': 1}\nd['b'] = 2\nprint(d)",
                 options=["{'a': 1}", "{'a': 1, 'b': 2}", "{'b': 2}", "Error"], answer="{'a': 1, 'b': 2}",
                 explanation="Assigning to a new key adds it to the dictionary.", xp=60, coins=15),
            dict(type="true_false", prompt="Dictionary keys must be unique.", answer="True",
                 explanation="Each key can only appear once; a repeated key overwrites the old value.", xp=50, coins=10),
            dict(type="identification", prompt="What method returns key-value pairs together while looping?",
                 answer="items", explanation="dictionary.items() gives you both key and value.", xp=50, coins=10),
        ])

        add_quiz(w8, "OOP Kingdom Quiz", "hard", [
            dict(type="identification", prompt="What special method runs automatically when an object is created?",
                 answer="__init__", explanation="__init__ is the constructor method.", xp=70, coins=20),
            dict(type="true_false", prompt="A subclass can override a method it inherits from its parent class.",
                 answer="True", explanation="This is called method overriding.", xp=60, coins=15),
            dict(type="identification", prompt="What keyword refers to the current instance inside a class method?",
                 answer="self", explanation="'self' represents the specific object the method was called on.", xp=60, coins=15),
        ])

        add_quiz(w9, "Debugging Lab Quiz", "hard", [
            dict(type="find_the_error", prompt="What's wrong with this code?\nif x = 5:\n    print('yes')",
                 answer="should use ==", explanation="'=' assigns a value; '==' compares values. Use '==' in conditions.", xp=70, coins=20),
            dict(type="identification", prompt="What type of error happens when code is syntactically valid but produces the wrong result?",
                 answer="logic error", explanation="Logic errors don't crash the program — they just produce wrong output.", xp=60, coins=15),
            dict(type="true_false", prompt="An IndexError happens when you access a list position that doesn't exist.",
                 answer="True", explanation="Accessing an out-of-range index raises an IndexError at runtime.", xp=50, coins=10),
        ])

        add_quiz(w10, "Final Python Exam", "hard", [
            dict(type="code_output", prompt="What is the output?\ndef square(n):\n    return n * n\nprint(square(4))",
                 options=["8", "16", "4", "Error"], answer="16", explanation="4 * 4 = 16.", xp=80, coins=20),
            dict(type="code_output", prompt="What is the output?\nnums = [1, 2, 3]\ntotal = 0\nfor n in nums:\n    total += n\nprint(total)",
                 options=["6", "123", "3", "0"], answer="6", explanation="1 + 2 + 3 = 6.", xp=80, coins=20),
            dict(type="true_false", prompt="A class method's first parameter is conventionally named 'self'.",
                 answer="True", explanation="This gives the method access to the instance's data.", xp=70, coins=15),
            dict(type="identification", prompt="What function converts user input text into a whole number?",
                 answer="int", explanation="int(input()) is the standard pattern.", xp=70, coins=15),
        ])

        db.session.flush()

        # ================= Coding Challenges =================

        # --- Variable and Datatype Village ---
        # Hands-on coding challenges (incl. the boss fight) are paused for
        # now — Variable and Datatype Village is focused on the 4-mission reading+quiz
        # flow first. Uncomment / re-add these once hands-on work resumes.
        #
        # add_challenge(w1, "Print Hello, Python!", "Write a program that prints exactly: Hello, Python!",
        #               "easy", "# Write your code below\n",
        #               [("", "Hello, Python!", False)],
        #               hints=[("Use the print() function.", 5)], order_index=0)
        #
        # add_challenge(w1, "Add Two Numbers", "Read two integers from input (one per line) and print their sum.",
        #               "easy", "a = int(input())\nb = int(input())\n# print the sum below\n",
        #               [("2\n3", "5", False), ("10\n15", "25", False), ("-4\n9", "5", True)],
        #               hints=[("Use int(input()) to read a number.", 10), ("print(a + b) does the trick.", 20)], order_index=1)
        #
        # add_challenge(w1, "Debug a Broken Program", "Fix the broken program so it prints 'Ready to code!' (it currently has a syntax error).",
        #               "easy", "print('Ready to code!'",
        #               [("", "Ready to code!", False)], order_index=2)
        #
        # add_challenge(w1, "Defeat the Syntax Sprite", "THE SYNTAX SPRITE: Read a name and an age (two lines), then print exactly: '<name> is <age> years old.'",
        #               "boss", "name = input()\nage = input()\n",
        #               [("Maya\n16", "Maya is 16 years old.", False), ("Leo\n9", "Leo is 9 years old.", False)],
        #               hints=[("Use an f-string: f'{name} is {age} years old.'", 20)],
        #               coin_reward=120, is_boss=True, order_index=3)

        # --- Input Forest ---
        add_challenge(w2, "Greet the User", "Read a name and print 'Hello, <name>!'",
                      "easy", "name = input()\n",
                      [("Zara", "Hello, Zara!", False), ("Kai", "Hello, Kai!", False)], order_index=0)

        add_challenge(w2, "Double the Number", "Read an integer and print double its value.",
                      "easy", "n = int(input())\n",
                      [("4", "8", False), ("10", "20", False), ("-3", "-6", True)], order_index=1)

        add_challenge(w2, "Sum Two Floats", "Read two space-separated floats on one line and print their sum.",
                      "medium", "a, b = map(float, input().split())\n",
                      [("2.5 3.5", "6.0", False), ("1.1 2.2", "3.3000000000000003", True)],
                      hints=[("float() converts text to a decimal number.", 15)], order_index=2)

        add_challenge(w2, "Defeat the Echo Phantom", "ECHO PHANTOM: Read three space-separated words and print them in reverse order, space-separated.",
                      "boss", "words = input().split()\n",
                      [("red green blue", "blue green red", False), ("a b c", "c b a", False)],
                      hints=[("Lists support slicing with [::-1] to reverse them.", 25)],
                      coin_reward=130, is_boss=True, order_index=3)

        # --- Condition Castle ---
        add_challenge(w3, "Positive, Negative, or Zero", "Read an integer and print 'Positive', 'Negative', or 'Zero'.",
                      "easy", "n = int(input())\n",
                      [("5", "Positive", False), ("-3", "Negative", False), ("0", "Zero", False)], order_index=0)

        add_challenge(w3, "Grade Calculator", "Read a score (0-100) and print 'A' (90+), 'B' (70-89), or 'C' (below 70).",
                      "medium", "score = int(input())\n",
                      [("95", "A", False), ("75", "B", False), ("40", "C", False), ("70", "B", True)],
                      hints=[("Check the highest threshold first with if/elif.", 15)], order_index=1)

        add_challenge(w3, "Leap Year Checker", "Read a year and print 'Leap Year' if divisible by 4 (and not by 100 unless also by 400), else 'Not a Leap Year'.",
                      "medium", "year = int(input())\n",
                      [("2024", "Leap Year", False), ("2023", "Not a Leap Year", False), ("2000", "Leap Year", True)],
                      hints=[("A year is a leap year if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0.", 20)], order_index=2)

        add_challenge(w3, "Defeat the Paradox Knight",
                      "THE PARADOX KNIGHT: Read three integers representing side lengths. Print 'Valid Triangle' if they can form a triangle (each side less than the sum of the other two), else 'Invalid Triangle'.",
                      "boss", "a, b, c = map(int, input().split())\n",
                      [("3 4 5", "Valid Triangle", False), ("1 1 10", "Invalid Triangle", False), ("5 5 5", "Valid Triangle", True)],
                      hints=[("Check a < b + c and b < a + c and c < a + b.", 25)],
                      coin_reward=140, is_boss=True, order_index=3)

        # --- Loop Dungeon ---
        add_challenge(w4, "Print Numbers 1 to 10", "Print the numbers 1 through 10, each on its own line.",
                      "easy", "# use a for loop\n",
                      [("", "\n".join(str(i) for i in range(1, 11)), False)], order_index=0)

        add_challenge(w4, "Sum of a List", "Read integers on one line separated by spaces and print their sum.",
                      "medium", "nums = list(map(int, input().split()))\n",
                      [("1 2 3 4 5", "15", False), ("10 20 30", "60", False)], order_index=1)

        add_challenge(w4, "Loop Boss: Warm-up", "Print all even numbers from 1 to 20, one per line.",
                      "easy", "",
                      [("", "\n".join(str(i) for i in range(2, 21, 2)), False)], order_index=2)

        add_challenge(w4, "Defeat the Loop Monster",
                      "THE LOOP MONSTER: Read an integer N and print the sum of all numbers from 1 to N using a loop (no formulas!).",
                      "boss", "n = int(input())\n",
                      [("5", "15", False), ("10", "55", False), ("100", "5050", True)],
                      hints=[("Use a running total variable that starts at 0.", 30)],
                      coin_reward=200, is_boss=True, order_index=3)

        # --- List Mountain ---
        add_challenge(w5, "Find the Largest Value", "Read space-separated integers and print the largest.",
                      "medium", "nums = list(map(int, input().split()))\n",
                      [("3 7 2 9 4", "9", False), ("-5 -1 -9", "-1", False)], order_index=0)

        add_challenge(w5, "Reverse a List", "Read space-separated integers and print them reversed, space-separated.",
                      "easy", "nums = input().split()\n",
                      [("1 2 3", "3 2 1", False), ("5 10 15 20", "20 15 10 5", False)],
                      hints=[("Slicing with [::-1] reverses a list.", 10)], order_index=1)

        add_challenge(w5, "Count Occurrences", "Read a target number, then a list of numbers. Print how many times the target appears.",
                      "medium", "target = int(input())\nnums = list(map(int, input().split()))\n",
                      [("3\n1 3 3 5 3", "3", False), ("7\n1 2 3", "0", False)],
                      hints=[("list.count(value) does this directly.", 15)], order_index=2)

        add_challenge(w5, "Defeat the Index Golem",
                      "THE INDEX GOLEM: Read a list of integers, then print the first and last item separated by a space.",
                      "boss", "nums = list(map(int, input().split()))\n",
                      [("4 8 15 16 23", "4 23", False), ("9 2 7", "9 7", False)],
                      hints=[("Use nums[0] and nums[-1].", 20)],
                      coin_reward=180, is_boss=True, order_index=3)

        # --- Function Tower ---
        add_challenge(w6, "Larger of Two Numbers", "Write a function larger(a, b) and call it on input to print the larger value.",
                      "medium", "def larger(a, b):\n    pass\n\na, b = map(int, input().split())\n",
                      [("3 8", "8", False), ("12 5", "12", False)], order_index=0)

        add_challenge(w6, "Is Prime Function", "Write a function is_prime(n) that returns True if n is prime, then print the result for the given input.",
                      "medium", "def is_prime(n):\n    pass\n\nn = int(input())\n",
                      [("7", "True", False), ("8", "False", False), ("2", "True", True)],
                      hints=[("A number is prime if no number from 2 to n-1 divides it evenly.", 20)], order_index=1)

        add_challenge(w6, "Factorial Function", "Write a function factorial(n) that returns n! (n * (n-1) * ... * 1), then print it for the given input.",
                      "hard", "def factorial(n):\n    pass\n\nn = int(input())\n",
                      [("5", "120", False), ("0", "1", False), ("6", "720", True)],
                      hints=[("factorial(0) is 1 by definition — handle it as a base case.", 25)], order_index=2)

        add_challenge(w6, "Defeat the Recursion Wraith",
                      "THE RECURSION WRAITH: Write a recursive function fib(n) that returns the nth Fibonacci number (fib(0)=0, fib(1)=1), then print it.",
                      "boss", "def fib(n):\n    pass\n\nn = int(input())\n",
                      [("0", "0", False), ("1", "1", False), ("10", "55", True)],
                      hints=[("fib(n) = fib(n-1) + fib(n-2) for n > 1.", 30)],
                      coin_reward=200, is_boss=True, order_index=3)

        # --- Dictionary Desert ---
        add_challenge(w7, "Word Count", "Read space-separated words and print how many words there are.",
                      "easy", "words = input().split()\n",
                      [("the quick brown fox", "4", False)], order_index=0)

        add_challenge(w7, "Student Grade Lookup", "Read a name, then look it up in a fixed dictionary {'Ana': 90, 'Leo': 85, 'Maya': 95} and print the grade, or 'Not Found'.",
                      "medium", "grades = {'Ana': 90, 'Leo': 85, 'Maya': 95}\nname = input()\n",
                      [("Ana", "90", False), ("Leo", "85", False), ("Sam", "Not Found", False)],
                      hints=[("Use grades.get(name, 'Not Found').", 15)], order_index=1)

        add_challenge(w7, "Defeat the Key Keeper",
                      "THE KEY KEEPER: Read pairs of 'key value' lines until input ends is too complex for this demo — instead, read two words as key and value and print a dictionary containing just that pair.",
                      "boss", "key, value = input().split()\n",
                      [("gold 100", "{'gold': '100'}", False), ("hp 50", "{'hp': '50'}", False)],
                      hints=[("Build the dict with {key: value} then print it.", 20)],
                      coin_reward=210, is_boss=True, order_index=2)

        # --- OOP Kingdom ---
        add_challenge(w8, "Create a Simple Class", "Define a class Dog with an __init__(self, name) and a method bark() that returns '<name> says Woof!'. Read a name, create the Dog, and print bark().",
                      "medium", "class Dog:\n    pass\n\nname = input()\n",
                      [("Rex", "Rex says Woof!", False), ("Bella", "Bella says Woof!", False)],
                      hints=[("Store self.name = name in __init__, then use it in bark().", 20)], order_index=0)

        add_challenge(w8, "Bank Account Class", "Define class BankAccount with __init__(self, balance) and deposit(self, amount) that adds to balance. Read a starting balance and a deposit amount, then print the new balance.",
                      "hard", "class BankAccount:\n    pass\n\nstart = int(input())\namount = int(input())\n",
                      [("100\n50", "150", False), ("0\n25", "25", False)],
                      hints=[("deposit() should do self.balance += amount.", 25)], order_index=1)

        add_challenge(w8, "Defeat the Inheritance Overlord",
                      "THE INHERITANCE OVERLORD: Create class Animal with method speak() returning 'Some sound', and class Cat(Animal) that overrides speak() to return 'Meow'. Print Cat().speak().",
                      "boss", "class Animal:\n    def speak(self):\n        return 'Some sound'\n\n# define Cat below\n",
                      [("", "Meow", False)],
                      hints=[("class Cat(Animal): then override speak() to return 'Meow'.", 25)],
                      coin_reward=220, is_boss=True, order_index=2)

        # --- Debugging Lab ---
        add_challenge(w9, "Fix the Missing Colon", "This program has a syntax error. Fix it so it prints 1 through 3.",
                      "easy", "for i in range(1, 4)\n    print(i)",
                      [("", "1\n2\n3", False)], order_index=0)

        add_challenge(w9, "Fix the Off-by-One Loop", "This program should print 1 to 5 but stops at 4. Fix the range so it prints 1 through 5.",
                      "easy", "for i in range(1, 5):\n    print(i)",
                      [("", "1\n2\n3\n4\n5", False)], order_index=1)

        add_challenge(w9, "Fix the Type Error", "This program crashes because it adds a string and an int. Fix it so it prints 15.",
                      "medium", "a = '10'\nb = 5\nprint(a + b)",
                      [("", "15", False)],
                      hints=[("Convert a to an int first with int(a).", 15)], order_index=2)

        add_challenge(w9, "Defeat the Glitch Phantom",
                      "THE GLITCH PHANTOM: This program has THREE bugs (a missing colon, wrong comparison operator, and wrong variable name). Fix all three so it prints 'Balanced' when x equals 10.",
                      "boss", "x = 10\nif x = 10\n    result = 'Balanced'\nprint(resualt)",
                      [("", "Balanced", False)],
                      hints=[("Bug 1: '=' should be '=='.", 15), ("Bug 2: the if line is missing a colon.", 15), ("Bug 3: 'resualt' is misspelled — it should match the variable you set.", 15)],
                      coin_reward=220, is_boss=True, order_index=3)

        # --- Final Python Boss ---
        add_challenge(w10, "Warm-up: FizzBuzz", "Read an integer N. For each number 1 to N, print 'Fizz' if divisible by 3, 'Buzz' if divisible by 5, 'FizzBuzz' if both, otherwise the number.",
                      "hard", "n = int(input())\n",
                      [("5", "1\n2\nFizz\n4\nBuzz", False), ("3", "1\n2\nFizz", False)],
                      hints=[("Check divisible by 15 first (both 3 and 5), then 3, then 5.", 25)], order_index=0)

        add_challenge(w10, "THE FINAL PYTHON BOSS",
                      "THE FINAL PYTHON BOSS: Read a list of space-separated words. Using a function, a loop, and a dictionary, print each unique word and how many times it appears, one per line, in the format 'word: count', in the order each word first appears.",
                      "boss", "def word_counts(words):\n    pass\n\nwords = input().split()\n",
                      [("the cat sat on the mat the cat ran", "the: 3\ncat: 2\nsat: 1\non: 1\nmat: 1\nran: 1", False)],
                      hints=[("Build a dictionary, looping through words and incrementing counts.", 30),
                             ("Use dict.get(word, 0) + 1 to safely increment a count that might not exist yet.", 30)],
                      coin_reward=400, is_boss=True, order_index=1)

        db.session.flush()

        # ================= Achievements =================
        achievements = [
            ("first_steps", "First Steps", "Complete your first lesson.", 20),
            ("code_warrior", "Code Warrior", "Complete 10 coding challenges.", 50),
            ("bug_hunter", "Bug Hunter", "Successfully solve 10 debugging challenges.", 60),
            ("loop_slayer", "Loop Slayer", "Complete the Loop Boss.", 100),
            ("python_master", "Python Master", "Reach Level 10.", 200),
            ("perfect_score", "Perfect Score", "Get 100% on a quiz.", 30),
            ("speed_coder", "Speed Coder", "Solve your first coding challenge.", 20),
        ]
        for code, name, desc, coins in achievements:
            db.session.add(Achievement(code=code, name=name, description=desc, coin_reward=coins))

        # ================= Daily Missions =================
        missions = [
            ("Complete 1 Lesson", "Finish any lesson today.", 1, "lesson", 50),
            ("Solve 2 Coding Challenges", "Successfully pass 2 coding challenges.", 2, "challenge", 100),
            ("Score 80%+ on a Quiz", "Get at least 80% on any quiz.", 1, "quiz_score", 75),
            ("Complete Today's Challenge", "Solve at least 1 coding challenge.", 1, "challenge", 150),
        ]
        for title, desc, target, action, xp in missions:
            db.session.add(Mission(title=title, description=desc, mission_type="daily",
                                    target_count=target, action_type=action, xp_reward=xp))

        db.session.commit()

        world_count = World.query.count()
        lesson_count = Lesson.query.count()
        quiz_count = Quiz.query.count()
        question_count = QuizQuestion.query.count()
        challenge_count = Challenge.query.count()
        testcase_count = TestCase.query.count()
        boss_count = Challenge.query.filter_by(is_boss_challenge=True).count()
        achievement_count = Achievement.query.count()

        print("✅ Python Quest database seeded successfully!")
        print(f"   Worlds: {world_count} | Lessons: {lesson_count} | Quizzes: {quiz_count} ({question_count} questions)")
        print(f"   Challenges: {challenge_count} ({testcase_count} test cases, {boss_count} boss battles) | Achievements: {achievement_count}")
        print("   Admin login:   admin / Admin@123")
        print("   Demo student:  alex  / Student@123")


if __name__ == "__main__":
    seed()
