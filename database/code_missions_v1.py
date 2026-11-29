"""Fingerprints of the ORIGINAL code-exercise missions (before the easier rewrite).

mission_upgrades.refresh_code_missions() only rewrites an exercise whose description AND
starter code still match these, so anything an admin edited is never overwritten.
"""

V1 = {
    "Next Year's Age": (
        'The first two lines already read a name and an age. Create a variable `next_year` equal to `age + 1`, then print: `<name> will be <next_year> next year` (use commas inside print()).',
        'name = input()\nage = int(input())\n# create next_year, then print the sentence\n',
    ),
    'Shout and Slice': (
        'Read a word. On the first line print it in UPPERCASE. On the second line print its first three characters.',
        'word = input()\n# 1. print the word in uppercase\n# 2. print the first three characters\n',
    ),
    'Quotient and Remainder': (
        'Two whole numbers `a` and `b` are already read for you. Print `a // b` on the first line and `a % b` on the second line.',
        'a = int(input())\nb = int(input())\n# print the quotient, then the remainder\n',
    ),
    'Score Booster': (
        'A starting `score` is already read. Using augmented assignment: add 10, then multiply by 2, then subtract 3. Print the final score.',
        'score = int(input())\n# add 10, multiply by 2, subtract 3\nprint(score)\n',
    ),
    'Circle Area': (
        'The radius is already read as a float. Compute `area = 3.14 * radius ** 2` and print it rounded to 2 decimal places.',
        'radius = float(input())\n# compute the area with 3.14 and print it rounded to 2 decimals\n',
    ),
    'Pass or Fail': (
        'A `score` is already read. If it is 75 or higher print `Passed`, otherwise print `Failed`.',
        'score = int(input())\n# print Passed or Failed\n',
    ),
    'Grade Letter': (
        'A `score` is already read. Print `A` for 90 or more, `B` for 80 or more, `C` for 70 or more, and `F` for anything lower.',
        'score = int(input())\n# print the grade letter\n',
    ),
    'Ticket Discount': (
        '`age` and `is_student` (True or False) are already read. Print `Discount` if the age is under 12, or over 60, or the person is a student. Otherwise print `Regular`.',
        "age = int(input())\nis_student = input() == 'yes'\n# print Discount or Regular\n",
    ),
    'Write a Greeter': (
        'Finish the function `greet(name)` so it returns the text `Hello, <name>!`. The last line already calls it.',
        'def greet(name):\n    # return the greeting text\n    pass\n\nprint(greet(input()))\n',
    ),
    'Rectangle Area': (
        'Finish the function `area(width, height)` so it returns the width multiplied by the height.',
        'def area(width, height):\n    # return the area\n    pass\n\nw = int(input())\nh = int(input())\nprint(area(w, h))\n',
    ),
    'Tax with Global Scope': (
        '`tax_rate` is a global variable. Finish `add_tax(price)` so it returns the price plus the tax: `price + price * tax_rate`.',
        'tax_rate = 0.1\n\ndef add_tax(price):\n    # use the global tax_rate\n    pass\n\nprint(add_tax(int(input())))\n',
    ),
    'Stock Lookup': (
        'The `stock` dictionary is ready and a `fruit` name is read. Print its stock count, or `Out of stock` if the fruit is not in the dictionary.',
        "stock = {'apple': 5, 'banana': 0, 'mango': 12}\nfruit = input()\n# print the stock count or Out of stock\n",
    ),
    'Unique Words': (
        'A list `words` is already made from the input. Use a set to remove duplicates and print how many unique words there are.',
        'words = input().split()\n# print the number of unique words\n',
    ),
    'Build a Dog Class': (
        'Finish the `Dog` class: `__init__(self, name)` stores the name, and a `bark()` method returns `<name> says Woof!`.',
        'class Dog:\n    # add __init__ and bark\n    pass\n\ndog = Dog(input())\nprint(dog.bark())\n',
    ),
}
