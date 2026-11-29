"""String Village — world, missions and quizzes.

Content comes straight from MISSIONS.docx (Missions 1-4 on strings). The docx
doesn't mark the correct answers, so they were filled in from the lesson text.

This module is the single source of truth. It is used by:
  * database/seed.py               -> fresh installs (wipes + reseeds everything)
  * database/add_string_village.py -> adds it to an EXISTING database without
                                       touching any student progress
"""
import json

SLUG = "string-village"

WORLD = dict(
    name="String Village",
    slug=SLUG,
    topic="strings",
    description="A village woven from living thread — 4 missions on strings, concatenation, slicing, and string methods.",
    boss_name="The String Splicer",
    boss_description=(
        "A machine-plated centipede of tangled cables that cuts, slices, and stitches the village's "
        "words into nonsense. Only clean string code can stop it."
    ),
    boss_xp_reward=350,
    boss_coin_reward=140,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """A string is a sequence of characters surrounded by either single or double quotation marks. Python treats both forms as strings, so you can use either one. Here are some examples:

```python
my_str_1 = 'Hello'
my_str_2 = "World"
```

If you need a multi-line string, you can use triple double quotes or single quotes:

```python
my_str_3 = \"\"\"Multiline
string\"\"\"

my_str_4 = '''Another
multiline
string'''
```

If your string contains either single or double quotation marks, then you have two options:

- Use the opposite kind of quotes. That is, if your string contains single quotes, use double quotes to wrap the string, and vice versa:

```python
msg = "It's a sunny day"
quote = 'She said, "Hello World!"'
```

- Escape the single or double quotation mark in the string with a backslash (`\\`). With this method, you can use either single or double quotation marks to wrap the string itself:

```python
msg = 'It\\'s a sunny day'
quote = "She said, \\"Hello!\\""
```

Sometimes, you may need to check if a string contains one or more characters. For that, Python provides the `in` operator, which returns a boolean that specifies whether the character or characters exist in the string or not.

Here are some examples:

```python
my_str = 'Hello world'

print('Hello' in my_str)  # True
print('hey' in my_str)    # False
print('hi' in my_str)     # False
print('e' in my_str)      # True
print('f' in my_str)      # False
```

Now, let's look at how you can get the length of a string and work with the individual characters in a string, a process called indexing. To get the length of a string, you can use the built-in `len()` function. Here's an example:

```python
my_str = 'Hello world'
print(len(my_str))  # 11
```

Each character in a string has a position called an index. The index is zero-based, meaning that the index of the first character of a string is `0`, the index of the second character is `1`, and so on. To access a character by its index, you use square brackets (`[]`) with the index of the character you want to access inside. Here are some examples:

```python
my_str = "Hello world"

print(my_str[0])  # H
print(my_str[6])  # w
```

Negative indexing is also allowed, so you can get the last character of any string with `-1`, the second-to-last character with `-2`, and so on:

```python
my_str = 'Hello world'

print(my_str[-1])  # d
print(my_str[-2])  # l
```

In Python, values can be mutable or immutable. A mutable value can be changed after it is created, while an immutable value cannot.

You can point a variable at a new value, which is called reassignment, but you can't change an immutable value itself by adding, removing, or replacing any of its elements.

Strings are immutable in Python. This means that you can reassign a different string to a variable:

```python
greeting = 'hi'
greeting = 'hello'
print(greeting)  # hello
```

But direct modification of a string isn't allowed:

```python
greeting = 'hi'
greeting[0] = 'H'  # TypeError: 'str' object does not support item assignment
```

Integers, floats, and booleans are also immutable. You will learn about other immutable types in later lessons."""

MISSION_2 = """When working with strings, combining different pieces of text together is a common operation you'll often find yourself dealing with.

## Concatenating Strings

In Python, you can combine multiple strings together with the plus (`+`) operator. This process is called string concatenation. Here's how to concatenate two strings with the plus operator:

```python
my_str_1 = 'Hello'
my_str_2 = "World"

str_plus_str = my_str_1 + ' ' + my_str_2
print(str_plus_str)  # Hello World
```

## Repeating Strings

You can also repeat a string by multiplying it with an integer using the `*` operator. The string is repeated the specified number of times:

```python
sound = 'ha'
repeated_sound = sound * 3
print(repeated_sound)  # hahaha
```

## Concatenating Strings with Numbers

Concatenation only works with strings. If you try to concatenate a string with a number, you'll get a `TypeError`:

```python
name = 'John Doe'
age = 26

name_and_age = name + age
print(name_and_age)  # TypeError: can only concatenate str (not "int") to str
```

This happens because Python does not automatically convert other data types like integers into strings when you concatenate them. Python requires all elements to be strings before it can concatenate them. To fix that, you can convert the number into a string with the built-in `str()` function, which returns the string representation of the given value without modifying the original value:

```python
name = 'John Doe'
age = 26

name_and_age = name + str(age)
print(name_and_age)  # John Doe26
```

You can also use the augmented assignment operator for concatenation. This is represented by a plus and equals sign (`+=`), and performs both concatenation and assignment in one step. Here's it in action:

```python
name = 'John Doe'
age = 26

name_and_age = name  # Start with the name
name_and_age += str(age)  # Append the age as string

print(name_and_age)  # John Doe26
```

## String Interpolation

The process of inserting variables and expressions into a string is called string interpolation. Python has a category of string called f-strings (short for formatted string literals), which allows you to handle interpolation with a compact and readable syntax.

F-strings start with `f` (either lowercase or uppercase) before the quotes, and allow you to embed variables or expressions inside replacement fields indicated by curly braces (`{}`). Here's an example:

```python
name = 'John Doe'
age = 26

name_and_age = f'My name is {name} and I am {age} years old'
print(name_and_age)  # My name is John Doe and I am 26 years old

num1 = 5
num2 = 10

print(f'The sum of {num1} and {num2} is {num1 + num2}')  # The sum of 5 and 10 is 15
```

Note how you don't need to convert non-string types with the `str()` function. In the example above, the value of the `age`, `num1`, and `num2` variables is converted under the hood into a string during the interpolation process."""

MISSION_3 = """In a previous lesson, you learned how each character in a string can be identified by its index (starting from zero), and accessed using the bracket notation:

```python
my_str = "Hello world"

print(my_str[0])   # H
print(my_str[6])   # w
print(my_str[-1])  # d
```

String slicing lets you extract a portion of a string or work with only a specific part of it. Here's the basic syntax:

```python
string[start:stop]
```

If you want to extract characters from a certain index to another, you just separate the start and stop indices with a colon:

```python
my_str = 'Hello world'
print(my_str[1:4])  # ell
```

Note that the stop index is non-inclusive, so `[1:4]` just extracted the characters from index `1`, and up to, but not including, the character at index `4`.

You can also omit the start and stop indices, and Python will default to `0` or the end of the string, respectively. For example, here's what happens if you omit the start index:

```python
my_str = 'Hello world'
print(my_str[:7])  # Hello w
```

This extracts everything from index `0` up to (but not including), the character at index `7`. And here's what happens if you omit the stop index:

```python
my_str = 'Hello world'
print(my_str[8:])  # rld
```

This extracts everything from the character at index `8` until the end of the string.

Note that slicing a string does not modify the original string:

```python
my_str = 'Hello world'
print(my_str[8:])  # rld
print(my_str)      # Hello world
```

You can also omit both the start and stop indices, which will extract the whole string:

```python
my_str = 'Hello world'
print(my_str[:])  # Hello world
```

Apart from the start and stop indices, there's also an optional step parameter, which is used to specify the increment between each index in the slice. Here's the syntax for that:

```python
string[start:stop:step]
```

In the example below, the slicing starts at index `0`, stops before `11`, and extracts every second character:

```python
my_str = 'Hello world'
print(my_str[0:11:2])  # Hlowrd
```

A helpful trick you can do with the step parameter is to reverse a string by setting step to `-1`, and leaving start and stop blank:

```python
my_str = 'Hello world'
print(my_str[::-1])  # dlrow olleH
```"""

MISSION_4 = """A method is a function that you call on a value. To call a string method, write the string or its variable name followed by a dot and the method call. You will learn more about methods when you study classes and objects. Here are some common string methods:

`upper()`: Returns a new string with all characters converted to uppercase.

```python
my_str = 'hello world'
uppercase_my_str = my_str.upper()
print(uppercase_my_str)  # HELLO WORLD
```

`lower()`: Returns a new string with all characters converted to lowercase.

```python
my_str = 'Hello World'
lowercase_my_str = my_str.lower()
print(lowercase_my_str)  # hello world
```

`strip()`: Returns a new string with the specified leading and trailing characters removed. If no argument is passed it removes leading and trailing whitespace.

```python
my_str = '  hello world  '
trimmed_my_str = my_str.strip()
print(trimmed_my_str)  # "hello world"
```

`replace(old, new)`: Returns a new string with all occurrences of `old` replaced by `new`.

```python
my_str = 'hello world'
replaced_my_str = my_str.replace('hello', 'hi')
print(replaced_my_str)  # hi world
```

`split(separator)`: Splits a string on a specified separator into a list of strings. A list groups values between square brackets. If no separator is specified, `split()` splits on whitespace.

```python
my_str = 'hello world'
split_words = my_str.split()
print(split_words)  # ['hello', 'world']
```

`join()`: Joins the strings in a collection into a single string with a separator.

```python
my_list = ['hello', 'world']
joined_my_str = ' '.join(my_list)
print(joined_my_str)  # hello world
```

`startswith(prefix)`: Returns a boolean indicating if a string starts with the specified prefix.

```python
my_str = 'hello world'
starts_with_hello = my_str.startswith('hello')
print(starts_with_hello)  # True
```

`endswith(suffix)`: Returns a boolean indicating if a string ends with the specified suffix.

```python
my_str = 'hello world'
ends_with_world = my_str.endswith('world')
print(ends_with_world)  # True
```

`find(substring)`: Returns the index of the first occurrence of substring, or `-1` if it doesn't find one.

```python
my_str = 'hello world'
world_index = my_str.find('world')
print(world_index)  # 6
```

`count(substring)`: Returns the number of times a substring appears in a string.

```python
my_str = 'hello world'
o_count = my_str.count('o')
print(o_count)  # 2
```

`capitalize()`: Returns a new string with the first character capitalized and the other characters lowercased.

```python
my_str = 'hello world'
capitalized_my_str = my_str.capitalize()
print(capitalized_my_str)  # Hello world
```

`isupper()`: Returns `True` if all letters in the string are uppercase and `False` if not.

```python
my_str = 'hello world'
is_all_upper = my_str.isupper()
print(is_all_upper)  # False
```

`islower()`: Returns `True` if all letters in the string are lowercase and `False` if not.

```python
my_str = 'hello world'
is_all_lower = my_str.islower()
print(is_all_lower)  # True
```

`title()`: Returns a new string with the first letter of each word capitalized.

```python
my_str = 'hello world'
title_case_my_str = my_str.title()
print(title_case_my_str)  # Hello World
```"""

# (title, explanation, xp_reward)
LESSONS = [
    ("Mission 1: What Are Strings and What Is String Immutability?", MISSION_1, 30),
    ("Mission 2: What Are String Concatenation and String Interpolation?", MISSION_2, 30),
    ("Mission 3: What Is String Slicing and How Does It Work?", MISSION_3, 35),
    ("Mission 4: What Are Some Common String Methods?", MISSION_4, 35),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS)
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Strings & Immutability", "easy", [
        dict(type="multiple_choice", prompt="How do you get the length of a string s?",
             options=["len(s)", "s.length", "A string does not have a length.", "s.len()"],
             answer="len(s)",
             explanation="len() is Python's built-in function for counting the characters in a string.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="How do you define a multiline string in Python?",
             options=["Using parentheses () around the string.",
                      "Using triple double quotes \"\"\" or triple single quotes '''.",
                      "Using a backslash \\ at the end of each line.",
                      "Using square brackets [] to enclose the string."],
             answer="Using triple double quotes \"\"\" or triple single quotes '''.",
             explanation="Triple quotes (either kind) let a string span several lines.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="What does it mean that a string is immutable?",
             options=["A variable cannot be reassigned to a different string.",
                      "Variable reassignment directly modifies the original string.",
                      "A string cannot be directly modified by changing its individual characters.",
                      "String characters can be directly modified only under specific conditions."],
             answer="A string cannot be directly modified by changing its individual characters.",
             explanation="greeting[0] = 'H' raises a TypeError. You can still reassign the variable to a brand-new string.", xp=40, coins=10),
    ]),
    ("Mission 2 Quiz: Concatenation & Interpolation", "easy", [
        dict(type="multiple_choice", prompt="What operator can you use to concatenate strings in Python?",
             options=["By using the + operator.", "By using the * operator for joining strings.",
                      "By using the & operator to merge strings.", "By using the % operator to combine strings."],
             answer="By using the + operator.",
             explanation="+ joins strings together. The * operator repeats a string instead.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="What does the str() function do?",
             options=["It concatenates two strings together.",
                      "It returns a string version of the given value.",
                      "It extracts numeric characters from an alphanumeric sequence.",
                      "It replaces the provided characters within a string."],
             answer="It returns a string version of the given value.",
             explanation="str(26) gives '26', which lets you concatenate a number with other strings.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="What is string interpolation?",
             options=["The process of parsing a string to extract specific portions.",
                      "The process of splitting a string into substrings.",
                      "The process of inserting variables and expressions into a string.",
                      "The process of joining two or more strings together."],
             answer="The process of inserting variables and expressions into a string.",
             explanation="f-strings are Python's compact way to interpolate values with {curly braces}.", xp=40, coins=10),
    ]),
    ("Mission 3 Quiz: String Slicing", "medium", [
        dict(type="multiple_choice", prompt="How do you extract a specific portion of a string in Python?",
             options=["Using parentheses with start and end positions.",
                      "Using curly braces with start and stop positions.",
                      "Using square brackets with start and stop positions.",
                      "Using angle brackets with start and stop positions."],
             answer="Using square brackets with start and stop positions.",
             explanation="Slicing uses square brackets: string[start:stop].", xp=50, coins=10),
        dict(type="multiple_choice", prompt="What is the outcome of 'Hello'[2:]?",
             options=["llo", "lo", "el", "l"],
             answer="llo",
             explanation="[2:] starts at index 2 (the first 'l') and runs to the end of the string.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="What is the purpose of the optional step parameter in string slicing?",
             options=["It specifies if the sliced string should be changed in place or not.",
                      "It specifies the increment between each character to extract.",
                      "It ensures that all characters are extracted.",
                      "It specifies a maximum number of repeated characters to extract."],
             answer="It specifies the increment between each character to extract.",
             explanation="[0:11:2] takes every second character, and [::-1] walks backwards to reverse the string.", xp=40, coins=10),
    ]),
    ("Mission 4 Quiz: Common String Methods", "medium", [
        dict(type="multiple_choice", prompt="Which methods check if all letters in a string are uppercase and if all letters are lowercase?",
             options=["upper() and lower()", "isupper() and islower()",
                      "toupper() and tolower()", "uppercase() and lowercase()"],
             answer="isupper() and islower()",
             explanation="isupper() and islower() return True/False. upper() and lower() convert the string instead.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="How can you replace all occurrences of one or more parts of a string with another string?",
             options=["Using the change() method with two arguments.",
                      "Using the replace() method with old and new text.",
                      "Using the modify() function with replacement rules.",
                      "Using the update() method with a mapping dictionary."],
             answer="Using the replace() method with old and new text.",
             explanation="'hello world'.replace('hello', 'hi') returns 'hi world'.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="What does the upper() method do?",
             options=["Converts all characters to lowercase.",
                      "Capitalizes only the first letter.",
                      "Converts all characters to uppercase.",
                      "Removes all whitespace."],
             answer="Converts all characters to uppercase.",
             explanation="upper() returns a new string with every character in uppercase.", xp=60, coins=15),
    ]),
]


def install(db, order_index=2, shift_others=False):
    """Creates the String Village world + its 4 missions + 4 quizzes.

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
