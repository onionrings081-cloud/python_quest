"""Fingerprints of the CURRENT (fill-in-the-blank) code exercises before the extra-scaffolding pass.

mission_upgrades.refresh_code_missions() uses these so only an exercise that is still exactly
this version gets upgraded; anything an admin edited is never overwritten.
"""

V2 = {
    "Next Year's Age": (
        'The name and age are already read for you. Make a variable `next_year` that is `age + 1`, then print: `<n> will be <next_year> next year`. Replace each `___` with your answer.',
        "name = input()\nage = int(input())\nnext_year = ___   # age plus 1\nprint(name, 'will be', ___, 'next year')\n",
    ),
    'Shout and Slice': (
        'Read a word. On the first line print it in UPPERCASE. On the second line print its first three characters. Replace each `___` with your answer.',
        'word = input()\nprint(word.___())   # shout it: UPPERCASE\nprint(word[___])    # the first three characters\n',
    ),
    'Quotient and Remainder': (
        'Two whole numbers `a` and `b` are already read for you. Print the quotient on the first line and the remainder on the second line. Replace each `___` with an operator.',
        'a = int(input())\nb = int(input())\nprint(a ___ b)   # quotient\nprint(a ___ b)   # remainder\n',
    ),
    'Score Booster': (
        'A starting `score` is already read and the first boost is done. Now multiply it by 2, then subtract 3. Print the final score.',
        'score = int(input())\nscore += 10\n# next: multiply score by 2\n# then: subtract 3 from score\nprint(score)\n',
    ),
    'Circle Area': (
        'The radius is already read as a float. Finish `area = 3.14 * radius ** 2`, then the print line shows it rounded to 2 decimals.',
        'radius = float(input())\narea = 3.14 * radius ___ 2   # radius to the power of 2\nprint(round(area, 2))\n',
    ),
    'Pass or Fail': (
        'A `score` is already read. Finish the condition so it prints `Passed` when the score is 75 or higher, otherwise `Failed`.',
        "score = int(input())\nif ___:   # score is 75 or higher\n    print('Passed')\nelse:\n    print('Failed')\n",
    ),
    'Grade Letter': (
        'A `score` is already read and the check for `A` (90 or more) is written. Add an `elif` that prints `B` for 80 or more, and an `else` that prints `C` for anything lower.',
        "score = int(input())\nif score >= 90:\n    print('A')\n# add the elif for B (80 or more)\n# add the else for C\n",
    ),
    'Ticket Discount': (
        '`age` and `is_student` (True or False) are already read. Finish the condition: print `Discount` if the age is under 12 or the person is a student, otherwise `Regular`.',
        "age = int(input())\nis_student = input() == 'yes'\nif ___:   # under 12, or a student\n    print('Discount')\nelse:\n    print('Regular')\n",
    ),
    'Write a Greeter': (
        'Finish the function `greet(name)` so it returns the text `Hello, <n>!`. The last line already calls it.',
        'def greet(name):\n    # return the text: Hello, <name>!\n    return ___\n\nprint(greet(input()))\n',
    ),
    'Rectangle Area': (
        'Finish the function `area(width, height)` so it returns the width multiplied by the height.',
        'def area(width, height):\n    # return the width times the height\n    return ___\n\nw = int(input())\nh = int(input())\nprint(area(w, h))\n',
    ),
    'Tax with Global Scope': (
        '`tax_rate` is a global variable. Finish `add_tax(price)` so it returns the price plus the tax. The tax is the price times `tax_rate`.',
        'tax_rate = 0.1\n\ndef add_tax(price):\n    # return the price plus the tax\n    return ___\n\nprint(add_tax(int(input())))\n',
    ),
    'Stock Lookup': (
        'The `stock` dictionary is ready and a `fruit` name is read. Print its stock count, or `Out of stock` if the fruit is not in the dictionary.',
        "stock = {'apple': 5, 'banana': 0, 'mango': 12}\nfruit = input()\nprint(stock.get(fruit, ___))   # what to show when the fruit is missing\n",
    ),
    'Unique Words': (
        'A list `words` is already made from the input. Turn it into a set to remove duplicates, then print how many unique words there are.',
        'words = input().split()\nunique = ___(words)   # turn the list into a set\nprint(len(unique))\n',
    ),
    'Build a Dog Class': (
        'Finish the `Dog` class: `__init__` stores the name, and `bark()` returns `<n> says Woof!`.',
        "class Dog:\n    def __init__(self, name):\n        # save the name on the object\n        ___\n\n    def bark(self):\n        # return the name followed by ' says Woof!'\n        return ___\n\ndog = Dog(input())\nprint(dog.bark())\n",
    ),
}
