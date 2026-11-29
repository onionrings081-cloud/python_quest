"""Boss-prep missions for Function and Scope Village.

WHY THIS EXISTS: the boss fight ("The Logic Gateway", a 25-step Caesar cipher
workshop) uses things the village's missions never taught:
  * str.maketrans() and .translate()
  * default parameter values  (def caesar(text, shift, encrypt=True))
  * `return` inside an `if` to stop a function early (input validation)
  * one function calling another (encrypt()/decrypt() wrapping caesar())
  * changing a parameter inside the function (shift = -shift)
(Slicing, .upper(), isinstance(), not / or / comparisons come from earlier villages.)

So instead of changing the boss, two short read + quiz missions are added at the END
of the village, right before the boss:  Mission 6 and Mission 7.

install(db) is additive and safe to run on every start: it only adds a mission whose
title is not in the village yet, never touches existing lessons / progress.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from _qb import C, Q, TF, OUT  # noqa: E402

SLUG = "function-scope-village"

MISSION_6 = """The boss of this village, Namespace, hides its secrets behind a **Caesar cipher** — a code that shifts every letter along the alphabet. Python has two string tools made for exactly this job. Before the boss fight, learn them here.

## Warm-Up: Slicing a String

You already know that `word[start:stop]` cuts a piece out of a string. You can leave one side empty:

```python
alphabet = 'abcdef'
print(alphabet[2:])   # cdef  (from index 2 to the end)
print(alphabet[:2])   # ab    (from the start up to, not including, index 2)
```

Join the two pieces with `+` and you get the alphabet rotated by 2 places:

```python
shift = 2
shifted = alphabet[shift:] + alphabet[:shift]
print(shifted)   # cdefab
```

## str.maketrans(): Build a Translation Table

`str.maketrans()` takes two strings of the **same length**. It builds a translation table that says "replace the 1st character of the first string with the 1st character of the second, the 2nd with the 2nd, and so on":

```python
table = str.maketrans('abc', 'xyz')
```

You don't have to read the table. Just keep it in a variable and hand it to `translate()`.

## translate(): Use the Table

`translate()` is called on a string. It returns a **new** string where every character found in the table is replaced:

```python
table = str.maketrans('abc', 'xyz')
print('a cab'.translate(table))   # x zxy
```

Characters that are not in the table (like the space) stay the same. The original string is never changed, because strings are immutable.

## Putting It Together

A Caesar cipher is just: rotate the alphabet, build a table from the plain alphabet and the rotated one, then translate.

```python
alphabet = 'abcdefghijklmnopqrstuvwxyz'
shift = 3
shifted = alphabet[shift:] + alphabet[:shift]
table = str.maketrans(alphabet, shifted)
print('hello'.translate(table))   # khoor
```

## Uppercase Letters

The table above only knows lowercase letters, so `'Hello'` would keep its capital `H`. Fix it by adding the uppercase version of each string with `.upper()`:

```python
table = str.maketrans(alphabet + alphabet.upper(), shifted + shifted.upper())
print('Hello'.translate(table))   # Khoor
```
"""

MISSION_7 = """Last prep before the boss. Your functions are about to get smarter: they can have **default values**, they can **stop early** when something is wrong, and they can **call other functions**.

## Default Parameter Values

You can give a parameter a default value with `=`. If the caller leaves that argument out, Python uses the default:

```python
def greet(name='Polly'):
    return 'Hello ' + name

print(greet())         # Hello Polly
print(greet('Kolade')) # Hello Kolade
```

Parameters with a default go **after** the ones without one: `def greet(greeting, name='Polly')`.

## Stopping Early with return

You learned that `return` exits the function immediately. That means you can put `return` inside an `if` to stop early when the input is bad. The rest of the function never runs:

```python
def half(n):
    if n < 0:
        return 'Number must be positive.'
    return n / 2

print(half(10))   # 5.0
print(half(-4))   # Number must be positive.
```

Checking the input first like this is called **validation**. You can combine checks with the operators you already know:

```python
def set_volume(level):
    if not isinstance(level, int):
        return 'Volume must be an integer.'
    if level < 0 or level > 10:
        return 'Volume must be between 0 and 10.'
    return 'Volume set to ' + str(level)

print(set_volume(7))      # Volume set to 7
print(set_volume(15))     # Volume must be between 0 and 10.
print(set_volume('loud')) # Volume must be an integer.
```

## Changing a Parameter Inside the Function

A parameter is a local variable, so you can give it a new value inside the function. This is useful for flipping a number to negative with a minus sign:

```python
def move(steps, forward=True):
    if not forward:
        steps = -steps
    return steps

print(move(5))         # 5
print(move(5, False))  # -5
```

## Functions Calling Functions

A function can call another function and return what it gives back. This lets you build one flexible function and then make small, friendly versions of it:

```python
def move(steps, forward=True):
    if not forward:
        steps = -steps
    return steps

def go_forward(steps):
    return move(steps)

def go_back(steps):
    return move(steps, False)

print(go_forward(3))  # 3
print(go_back(3))     # -3
```

The two small functions pass their arguments into `move()` **in order**: first `steps`, then the optional `forward` value.
"""

LESSONS = [
    ("Boss Prep: Translating Text with maketrans() and translate()", MISSION_6, 30),
    ("Boss Prep: Default Values, Early Return & Functions Calling Functions", MISSION_7, 30),
]

QUIZZES = [
    ("Mission 6 Quiz: maketrans() & translate()", "easy", [
        OUT(C("alphabet = 'abcdef'", "print(alphabet[2:])"), "cdef", ["ab", "abcdef", "cde"],
            "alphabet[2:] starts at index 2 and goes to the end, so it gives cdef."),
        OUT(C("alphabet = 'abcdef'", "print(alphabet[:2])"), "ab", ["cdef", "abc", "bc"],
            "alphabet[:2] starts at the beginning and stops before index 2, so it gives ab."),
        Q("What does str.maketrans('abc', 'xyz') build?", "A translation table that maps a to x, b to y and c to z",
          ["A new string with the letters swapped", "A list of the letters a, b and c", "An error, because the strings are different"],
          "maketrans builds a table that pairs the characters of the two strings by position."),
        Q("What must be true about the two strings you give to str.maketrans()?", "They must have the same length",
          ["They must both be lowercase", "They must both be numbers", "The second one must be longer"],
          "Each character is matched with the one in the same position, so the strings need the same length."),
        OUT(C("table = str.maketrans('abc', 'xyz')", "print('cab'.translate(table))"), "zxy", ["cab", "xyz", "abc"],
            "c becomes z, a becomes x and b becomes y, so cab turns into zxy."),
        OUT(C("table = str.maketrans('a', 'o')", "print('banana'.translate(table))"), "bonono", ["banana", "bonana", "ooooo"],
            "Every a is replaced by o. The letters b and n are not in the table, so they stay the same."),
        Q("What does translate() return?", "A new string with the characters replaced",
          ["Nothing, it changes the original string", "The translation table", "A list of the replaced characters"],
          "Strings can't be changed in place, so translate() gives back a new string."),
        Q("Which expression builds a table that also converts uppercase letters?", "str.maketrans(alphabet + alphabet.upper(), shifted + shifted.upper())",
          ["str.maketrans(alphabet.upper(), shifted)", "str.maketrans(alphabet, shifted.upper())", "str.maketrans(alphabet + shifted)"],
          "Add the uppercase version of both strings so each lowercase and uppercase letter has a match."),
    ]),
    ("Mission 7 Quiz: Default Values, Early Return & Helper Functions", "easy", [
        OUT(C("def greet(name='Polly'):", "    return 'Hello ' + name", "print(greet())"), "Hello Polly",
            ["Hello", "Hello name", "TypeError"],
            "No argument was given, so Python uses the default value 'Polly'."),
        OUT(C("def greet(name='Polly'):", "    return 'Hello ' + name", "print(greet('Zara'))"), "Hello Zara",
            ["Hello Polly", "Hello", "Hello name"],
            "A value you pass in replaces the default."),
        Q("How do you give a parameter a default value?", "Write = and the value after the parameter name in def",
          ["Write the value in the function body", "Use the default keyword", "Wrap the parameter in brackets"],
          "Like this: def greet(name='Polly'). The default is part of the def line."),
        OUT(C("def check(n):", "    if n < 0:", "        return 'bad'", "    return 'ok'", "print(check(-1))"), "bad",
            ["ok", "None", "bad ok"],
            "n is below 0, so the first return runs and the function stops right there."),
        OUT(C("def check(n):", "    if n < 0:", "        return 'bad'", "    return 'ok'", "print(check(5))"), "ok",
            ["bad", "None", "5"],
            "The if is False, so Python skips it and reaches the last return."),
        Q("Which condition is True only when level is NOT between 0 and 10?", "level < 0 or level > 10",
          ["level < 0 and level > 10", "not level < 0 or 10", "level > 0 or level < 10"],
          "A number outside the range is below 0 OR above 10. No number can be both, so and never works."),
        OUT(C("def move(steps, forward=True):", "    if not forward:", "        steps = -steps", "    return steps", "print(move(5, False))"),
            "-5", ["5", "False", "None"],
            "forward is False, so not forward is True and steps becomes -5."),
        OUT(C("def move(steps, forward=True):", "    if not forward:", "        steps = -steps", "    return steps",
              "def go_back(steps):", "    return move(steps, False)", "print(go_back(3))"),
            "-3", ["3", "False", "None"],
            "go_back calls move with forward set to False, so move flips 3 into -3 and go_back returns it."),
    ]),
]


def install(db):
    """Adds the two boss-prep missions (lesson + quiz) to Function and Scope Village.

    Skips any mission whose title already exists. Returns how many were added.
    Caller commits."""
    from models.world import World
    from models.lesson import Lesson
    from models.quiz import Quiz, QuizQuestion

    world = World.query.filter_by(slug=SLUG).first()
    if not world:
        return 0
    have = {l.title.split(": ", 1)[-1] for l in world.lessons}
    added = 0
    for (title, explanation, xp), (quiz_title, difficulty, questions) in zip(LESSONS, QUIZZES):
        if title in have:
            continue
        number = max([l.order_index or 0 for l in world.lessons] + [-1]) + 2  # 1-based, next free slot
        lesson = Lesson(world_id=world.id, title=f"Mission {number}: {title}", explanation=explanation,
                        order_index=number - 1, xp_reward=xp)
        db.session.add(lesson)
        db.session.flush()
        db.session.refresh(world)
        quiz = Quiz(world_id=world.id, lesson_id=lesson.id, title=quiz_title.replace("Mission 6", f"Mission {number}").replace("Mission 7", f"Mission {number}"),
                    difficulty=difficulty)
        db.session.add(quiz)
        db.session.flush()
        for i, q in enumerate(questions):
            db.session.add(QuizQuestion(
                quiz_id=quiz.id, question_type=q["type"], prompt=q["prompt"],
                code_snippet=q.get("code", ""), options_json=json.dumps(q["options"]),
                correct_answer=q["answer"], explanation=q.get("explanation", ""),
                xp_reward=q.get("xp", 40), coin_reward=q.get("coins", 10), order_index=i,
            ))
        db.session.flush()
        added += 1
    return added
