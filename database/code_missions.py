"""Code-exercise missions.

Villages that had fewer than 5 missions get extra missions (up to Mission 5)
that are SHORT coding exercises instead of read + quiz. Each one is a
Lesson (a small brief with an example) plus a Challenge linked to it through
Challenge.lesson_id. The mission is complete when the lesson is read AND the
exercise passes every test case.

COVERAGE RULE: an exercise only uses what that village's own missions taught.
The compiler starts empty and the student types a few lines. Only the Function and
Scope Village uses input(), because that is the village that teaches it; every other
exercise works on values written in the code, so the expected output is always the same.

CODE_MISSIONS[world_slug] -> list of missions in order (they are appended after
the village's existing missions). `solution` is only used by the self-test.

mission_upgrades.replace_code_missions() copies this content into an EXISTING
database (in place, so student progress is kept).
"""


def M(title, brief, example, task_title, description, tests, hints, solution):
    return dict(
        title=title,
        explanation=f"{brief}\n\n## Example\n\n```python\n{example}\n```\n\n"
                    f"## Your Task\n\n{description}\n\nIt is a very short program and you type all of it yourself. "
                    f"Open the Code Exercise after you mark this mission as read.",
        task_title=task_title, description=description, starter="",
        tests=tests, hints=hints, solution=solution,
    )


def same(expected):
    """Programs without input() print the same thing every time: one visible + one hidden test."""
    return [("", expected, False), ("", expected, True)]


CODE_MISSIONS = {
    # ---- Variable and Datatype Village: naming, print(), data types, type() -------------------
    "variables-village": [
        M("Code Exercise: Meet the Hero",
          "The Village Elder says a variable is a labeled box. You pick the label (the name), use `=` to put a value "
          "inside, show it with `print()`, and ask Python what kind of value it is with `type()`.",
          "apples = 5\nprint(apples)\nprint(type(apples))   # <class 'int'>",
          "Meet the Hero",
          "Make a variable called hero that holds the text 'Zara' and a variable called coins that holds the number 100. "
          "Print hero and coins on one line, then print the type of coins. "
          "Expected output: Zara 100 and then <class 'int'>",
          same("Zara 100\n<class 'int'>"),
          ["Text goes inside quotes, a number does not: hero = 'Zara' and coins = 100.",
           "print(hero, coins) prints both on one line. print(type(coins)) shows what kind of value coins is."],
          "hero = 'Zara'\ncoins = 100\nprint(hero, coins)\nprint(type(coins))"),
    ],

    # ---- String Village: slicing and string methods ------------------------------------------
    "string-village": [
        M("Code Exercise: Word Tricks",
          "The Scribe writes in strings (text). `.upper()` is a string method that turns every letter into a CAPITAL. "
          "Slicing with `[start:stop]` cuts out a piece of the text, and the stop number is NOT included.",
          "word = 'garden'\nprint(word.upper())   # GARDEN\nprint(word[1:4])     # ard",
          "Word Tricks",
          "Make a variable called word that holds the text 'python'. Print the word in ALL CAPITALS on the first line, "
          "then print only its first three letters on the second line. Expected output: PYTHON and then pyt",
          same("PYTHON\npyt"),
          ["A string method ends with (). The one that makes CAPITALS is upper, written after a dot: word.upper()",
           "Slicing is word[start:stop] and the stop is NOT included. The first three letters are word[0:3]"],
          "word = 'python'\nprint(word.upper())\nprint(word[0:3])"),
    ],

    # ---- Numeric and Math Operation Village: integers, floats, // % and += *= -----------------
    "numeric-village": [
        M("Code Exercise: Crates and Leftovers",
          "The Merchant packs apples into crates. `//` tells you how many FULL crates you can make "
          "and `%` tells you how many apples are left over.",
          "print(17 // 5)   # 3 full crates\nprint(17 % 5)    # 2 left over",
          "Crates and Leftovers",
          "Each crate holds 5 apples and the Merchant has 17 apples. On the first line print the number of full crates. "
          "On the second line print the apples left over. Expected output: 3 and then 2",
          same("3\n2"),
          ["Use // for the full crates and % for the leftovers. Both are used with 17 and 5.",
           "print(17 // 5) then print(17 % 5)"],
          "print(17 // 5)\nprint(17 % 5)"),
        M("Code Exercise: Coin Doubler",
          "The Merchant's coins keep changing. `+=` adds to a variable and `*=` multiplies it, "
          "so you never have to write the variable name twice.",
          "coins = 4\ncoins += 6    # now 10\ncoins *= 3    # now 30\nprint(coins)",
          "Coin Doubler",
          "Make a variable coins that starts at 5. Add 10 more coins with +=, then double everything with *=, "
          "and print the coins. Expected output: 30",
          same("30"),
          ["Start with coins = 5, then use two lines: one with +=, one with *=.",
           "coins += 10 then coins *= 2 then print(coins)"],
          "coins = 5\ncoins += 10\ncoins *= 2\nprint(coins)"),
        M("Code Exercise: Decimal Prices",
          "Prices have decimals, and in Python a number with a decimal point is a float. "
          "You can do math with floats just like with whole numbers, and `/` always gives a float.",
          "price = 1.5\nprint(price + 1)   # 2.5\nprint(9 / 2)       # 4.5",
          "Decimal Prices",
          "One apple costs 2.5. Make a variable price that holds 2.5, then print the price of two apples (price times 2). "
          "On the second line print 7 divided by 2. Expected output: 5.0 and then 3.5",
          same("5.0\n3.5"),
          ["A float is a number with a decimal point, like price = 2.5. Multiply with the star: *",
           "print(price * 2) then print(7 / 2)"],
          "price = 2.5\nprint(price * 2)\nprint(7 / 2)"),
    ],

    # ---- Boolean and Conditional Village: comparisons, if/elif/else, and/or/not ---------------
    "boolean-village": [
        M("Code Exercise: Open the Gate",
          "An `if` statement makes a decision. A comparison such as `>=` (greater than or equal to) "
          "is True or False, and the `if` runs only when it is True.",
          "temp = 30\nif temp >= 25:\n    print('Hot')\nelse:\n    print('Cool')",
          "Open the Gate",
          "The gate guard only lets in people aged 18 or older. Make a variable age that holds 20. "
          "Print Enter if the age is 18 or more, otherwise print Stay out. Expected output: Enter",
          same("Enter"),
          ["Use if, else and the comparison >=. Do not forget the colons and the indentation.",
           "if age >= 18: then an indented print('Enter'), then else: and an indented print('Stay out')"],
          "age = 20\nif age >= 18:\n    print('Enter')\nelse:\n    print('Stay out')"),
        M("Code Exercise: Traffic Light",
          "`elif` means 'else if'. Python checks the conditions from top to bottom and runs only "
          "the first one that is True. `==` checks if two things are equal.",
          "n = 5\nif n == 1:\n    print('one')\nelif n == 5:\n    print('five')\nelse:\n    print('other')",
          "Traffic Light",
          "Make a variable light that holds the text 'yellow'. Print Go if the light is green, Slow down if it is "
          "yellow and Stop for anything else. Expected output: Slow down",
          same("Slow down"),
          ["Use if, then elif, then else. Use == to compare the light with text.",
           "if light == 'green': ... elif light == 'yellow': ... else: ... Each one has an indented print."],
          "light = 'yellow'\nif light == 'green':\n    print('Go')\nelif light == 'yellow':\n    print('Slow down')\nelse:\n    print('Stop')"),
        M("Code Exercise: Two Keys",
          "`and` is True only when BOTH sides are True. `or` is True when at least ONE side is True. "
          "`not` flips True to False.",
          "sunny = True\nwarm = True\nif sunny and warm:\n    print('Beach day')",
          "Two Keys",
          "The vault opens only when the player has the key AND the map. Make has_key hold True and has_map hold False. "
          "Print Open if the player has both, otherwise print Locked. Expected output: Locked",
          same("Locked"),
          ["True and False are written with a capital first letter and no quotes.",
           "if has_key and has_map: print Open, else print Locked."],
          "has_key = True\nhas_map = False\nif has_key and has_map:\n    print('Open')\nelse:\n    print('Locked')"),
    ],

    # ---- Function and Scope Village: def, parameters, return, global (and input()) ------------
    "function-scope-village": [
        M("Code Exercise: The Greeter",
          "A function is a reusable recipe. `def` creates it, the name in the brackets is a parameter "
          "(a box that receives a value), and `return` sends an answer back.",
          "def double(n):\n    return n * 2\n\nprint(double(4))   # 8",
          "The Greeter",
          "Write a function called say_hi with one parameter, name, that returns Hi, and the name. "
          "Read a name with input() and print what say_hi gives back. Example for Zara: Hi, Zara",
          [("Zara", "Hi, Zara", False), ("Kai", "Hi, Kai", False), ("Mia", "Hi, Mia", True)],
          ["Start with def say_hi(name): and indent the return line under it.",
           "return 'Hi, ' + name and the last line is print(say_hi(input()))"],
          "def say_hi(name):\n    return 'Hi, ' + name\n\nprint(say_hi(input()))"),
        M("Code Exercise: Add Two Numbers",
          "A function can have more than one parameter. Separate them with commas, "
          "then give one value for each when you call the function.",
          "def multiply(a, b):\n    return a * b\n\nprint(multiply(2, 3))   # 6",
          "Add Two Numbers",
          "Write a function called add with two parameters, a and b, that returns their sum. "
          "Read two numbers with int(input()) and print add of them. Example for 3 and 4: 7",
          [("3\n4", "7", False), ("10\n5", "15", False), ("0\n9", "9", True)],
          ["def add(a, b): then an indented return line.",
           "return a + b, then read x and y with int(input()) and print(add(x, y))"],
          "def add(a, b):\n    return a + b\n\nx = int(input())\ny = int(input())\nprint(add(x, y))"),
        M("Code Exercise: Bonus Points",
          "A variable made outside every function is global, so any function can read it. "
          "A variable made inside a function is local and stays inside it.",
          "rate = 2   # global\n\ndef scale(n):\n    return n * rate   # reads the global\n\nprint(scale(5))   # 10",
          "Bonus Points",
          "Make a global variable bonus that is 5. Write a function add_bonus(score) that returns the score plus "
          "bonus. Read a score with int(input()) and print add_bonus of it. Example for 10: 15",
          [("10", "15", False), ("0", "5", False), ("20", "25", True)],
          ["Put bonus = 5 at the top, outside the function. The function can still read it.",
           "def add_bonus(score): return score + bonus, then print(add_bonus(int(input())))"],
          "bonus = 5\n\ndef add_bonus(score):\n    return score + bonus\n\nprint(add_bonus(int(input())))"),
    ],

    # ---- Dictionaries and Sets Village: key -> value, and unique values ----------------------
    "dictionaries-sets-village": [
        M("Code Exercise: Price Lookup",
          "A dictionary stores pairs: a key and its value. Put the key in square brackets "
          "to get its value, like looking up a word in a real dictionary.",
          "ages = {'Ana': 20, 'Bo': 15}\nprint(ages['Ana'])   # 20",
          "Price Lookup",
          "Make a dictionary called prices with apple 10, banana 5 and mango 20. "
          "Print the price of the mango. Expected output: 20",
          same("20"),
          ["A dictionary looks like {'apple': 10, 'banana': 5, 'mango': 20}. Each pair is key: value.",
           "Use the key in square brackets: prices['mango']"],
          "prices = {'apple': 10, 'banana': 5, 'mango': 20}\nprint(prices['mango'])"),
        M("Code Exercise: Count the Different Words",
          "A set keeps only unique values and throws away duplicates. "
          "`set()` turns a list into a set and `len()` counts what is inside.",
          "print(len(set(['a', 'a', 'b'])))   # 2",
          "Count the Different Words",
          "Start with words = ['red', 'blue', 'red', 'green', 'blue']. Turn the list into a set to remove the "
          "duplicates, then print how many different words there are. Expected output: 3",
          same("3"),
          ["A set keeps each value only once. set(words) makes a set out of the list.",
           "unique = set(words) then print(len(unique))"],
          "words = ['red', 'blue', 'red', 'green', 'blue']\nunique = set(words)\nprint(len(unique))"),
    ],

    # ---- Classes and Object Village: one blueprint, many objects -----------------------------
    "classes-object-village": [
        M("Code Exercise: Make a Dog",
          "A class is a blueprint and an object is a real thing built from it. "
          "You build an object by writing the class name followed by brackets, like `Cat('Tom')`.",
          "class Cat:\n    def __init__(self, name):\n        self.name = name\n\n    def purr(self):\n        return self.name + ' purrs'\n\ncat = Cat('Tom')\nprint(cat.purr())",
          "Make a Dog",
          "Write a class Dog with __init__(self, name) that saves the name, and a method bark(self) that returns "
          "the name followed by ' says Woof!'. Make a Dog called 'Rex' and print its bark. "
          "Expected output: Rex says Woof!",
          same("Rex says Woof!"),
          ["Start with class Dog: and put two functions inside it. Use self.name to save and read the name.",
           "dog = Dog('Rex') builds the object, then print(dog.bark())"],
          "class Dog:\n    def __init__(self, name):\n        self.name = name\n\n    def bark(self):\n        return self.name + ' says Woof!'\n\ndog = Dog('Rex')\nprint(dog.bark())"),
    ],
}
