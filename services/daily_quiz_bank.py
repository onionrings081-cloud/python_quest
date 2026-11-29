"""Question pool for the dashboard Daily Quiz.

Every student gets 5 questions a day, drawn at random from this pool
(2 easy, 2 medium, 1 hard — see daily_quiz_service.py). The pool is big on
purpose: at 5 a day it takes weeks before a student sees a repeat.

HOW TO ADD QUESTIONS
--------------------
Append a ``_q(...)`` line to the end of the right topic list — never insert
in the middle or delete, because a question's id is its position in the list
(e.g. "LOP07") and past answers are stored against that id.

    _q(difficulty, question, correct_answer, [wrong1, wrong2, wrong3],
       explanation, code=None, check=False)

* difficulty  "easy" | "medium" | "hard"  (decides the XP/coin reward)
* correct_answer is written FIRST here; the order is shuffled per student.
* code        optional snippet shown under the question.
* check=True  means the answer is what the snippet prints (or the name of the
              exception it raises). ``python -m services.daily_quiz_bank``
              runs every checked snippet and fails loudly if a listed answer
              is wrong, so run it after adding questions.
"""

# ---------------------------------------------------------------------------
# Rewards — paid out for each CORRECT answer. Wrong answers cost nothing.
# ---------------------------------------------------------------------------
DIFFICULTY = {
    "easy":   {"label": "Easy",   "xp": 35, "coins": 18},
    "medium": {"label": "Medium", "xp": 70, "coins": 32},
    "hard":   {"label": "Hard",   "xp": 130, "coins": 55},
}

QUESTIONS_PER_DAY = 5
# Slot 1..5 -> difficulty. The quiz ramps up: warm-up, warm-up, real, real, boss.
SLOT_PLAN = ["easy", "easy", "medium", "medium", "hard"]


def _q(diff, question, correct, wrong, why, code=None, check=False):
    return {
        "diff": diff,
        "question": question,
        "code": code,
        "correct": correct,
        "wrong": list(wrong),
        "why": why,
        "check": check,
    }


# ===========================================================================
# VARIABLES  (Variables Village)
# ===========================================================================
VARIABLES = [
    _q("easy", "Which line correctly creates a variable called age with the value 25?",
       "age = 25", ["25 = age", "age 25", "int age = 25"],
       "The name goes on the left, then =, then the value. Python needs no type keyword."),
    _q("easy", "Which of these is a valid variable name?",
       "player_score", ["2nd_place", "my-score", "class"],
       "Names can use letters, digits and underscores, but can't start with a digit, contain hyphens, or be a reserved word like class."),
    _q("easy", "What data type is the value 3.14?",
       "float", ["int", "str", "bool"],
       "Numbers with a decimal point are floats. Whole numbers are ints."),
    _q("easy", "What does this print?",
       "<class 'str'>", ["<class 'int'>", "<class 'float'>", "<class 'number'>"],
       "Anything inside quotes is a string, even if it looks like a number.",
       code='print(type("42"))', check=True),
    _q("easy", "Python is case-sensitive. What happens when this code runs?",
       "NameError", ["10", "None", "SyntaxError"],
       "score and Score are two different names. Score was never created, so Python raises a NameError.",
       code="score = 10\nprint(Score)", check=True),
    _q("easy", "Which value is a boolean?",
       "True", ['"True"', "1.0", "true"],
       'Booleans are the capitalised keywords True and False. "True" in quotes is a string, and lowercase true is not defined.'),
    _q("easy", "What does this print?",
       "7", ["5", "2", "52"],
       "x starts at 5, then x + 2 is stored back into x, so x is 7.",
       code="x = 5\nx = x + 2\nprint(x)", check=True),
    _q("medium", "What does this print?",
       "2.0", ["2", "8", "0.5"],
       "The / operator always gives a float, even when the division is exact.",
       code="a = 4\nb = 2\nprint(a / b)", check=True),
    _q("medium", "What does this print?",
       "3 1", ["3.5 1", "4 1", "3 0"],
       "// is floor division (7 // 2 = 3) and % is the remainder (7 % 2 = 1).",
       code="print(7 // 2, 7 % 2)", check=True),
    _q("medium", "What does this print?",
       "55", ["10", "TypeError", "5 5"],
       "Using + on two strings joins them together. It doesn't add them as numbers.",
       code='print("5" + "5")', check=True),
    _q("medium", "What does this print?",
       "AdaAdaAda", ["Ada3", "Ada Ada Ada", "TypeError"],
       "Multiplying a string by a whole number repeats it.",
       code='name = "Ada"\nprint(name * 3)', check=True),
    _q("medium", "Which statement assigns 1 to a and 2 to b in a single line?",
       "a, b = 1, 2", ["a = 1, b = 2", "a & b = 1, 2", "[a b] = 1 2"],
       "Python lets you unpack values into several names at once: a, b = 1, 2."),
    _q("medium", "What does this print?",
       "10", ["20", "30", "0"],
       "y took a copy of x's value (10) at that moment. Changing x afterwards doesn't change y.",
       code="x = 10\ny = x\nx = 20\nprint(y)", check=True),
    _q("medium", "What does this print?",
       "3333", ["12", "TypeError", "7"],
       'A string times an int repeats the string: "3" * 4 is "3333".',
       code='x = "3"\ny = 4\nprint(x * y)', check=True),
    _q("hard", "What does this print?",
       "False", ["True", "0.3", "Error"],
       "Floats are stored in binary, so 0.1 + 0.2 is really 0.30000000000000004, which isn't equal to 0.3.",
       code="print(0.1 + 0.2 == 0.3)", check=True),
    _q("hard", "What does this print?",
       "True", ["False", "TypeError", "None"],
       "bool is a subclass of int in Python: True behaves like 1 and False like 0.",
       code="print(isinstance(True, int))", check=True),
    _q("hard", "What does this print?",
       "False True False True",
       ["False False False False", "True True False True", "False True True True"],
       'Empty things ("" and 0) are falsy. A string with a space and a list with an item are truthy, even [0].',
       code='print(bool(""), bool(" "), bool(0), bool([0]))', check=True),
]

# ===========================================================================
# INPUT  (Input Forest)
# ===========================================================================
INPUT = [
    _q("easy", "What data type does input() always return?",
       "str", ["int", "float", "It depends on what you type"],
       "input() always gives you text, even if the user types digits. Convert it with int() or float() if you need a number."),
    _q("easy", "Which line asks the user for their name and stores it in name?",
       'name = input("Name: ")', ['name = print("Name: ")', "input(name)", 'name.input("Name: ")'],
       "input() shows the prompt, waits for the user, and returns what they typed, so you assign that to a variable."),
    _q("easy", 'Which function turns the text "12" into the whole number 12?',
       "int()", ["str()", "text()", "num()"],
       "int() converts text (or a float) into an integer."),
    _q("easy", "What does this print?",
       "Hi Mia!", ["Hi {name}!", "Hi name!", 'f"Hi Mia!"'],
       "Inside an f-string, {name} is replaced with the value of the variable name.",
       code='name = "Mia"\nprint(f"Hi {name}!")', check=True),
    _q("easy", "Which string is an f-string?",
       'f"Score: {points}"', ['s"Score: {points}"', '$"Score: {points}"', 'x"Score: {points}"'],
       "Put an f right before the opening quote and Python fills in anything inside { }."),
    _q("easy", "What does this print?",
       "Age: 20", ["Age:20", "Age: , 20", '"Age:" 20'],
       "print() puts a space between the things you give it by default.",
       code='print("Age:", 20)', check=True),
    _q("easy", "What does this print?",
       "a-b", ["a b", "a-b-", "ab"],
       "sep changes what goes between the values. Here it's a hyphen instead of a space.",
       code='print("a", "b", sep="-")', check=True),
    _q("medium", "input() gave you the text \"5\". What does this print?",
       "55", ["10", "5 5", "TypeError"],
       "Since input() returns a string, + joins the text instead of adding numbers.",
       code='n = "5"   # what input() hands back\nprint(n + n)', check=True),
    _q("medium", "Which line reads a whole number from the user and adds 1 to it?",
       "num = int(input()) + 1", ["num = input() + 1", "num = int(input + 1)", "num = input(int) + 1"],
       "Wrap input() in int() first, then add. Adding 1 to a string would be a TypeError."),
    _q("medium", "What does this print?",
       "4.5", ["4", "3.51", "TypeError"],
       'float("3.5") turns the text into the number 3.5, so adding 1 gives 4.5.',
       code='x = float("3.5")\nprint(x + 1)', check=True),
    _q("medium", "A player types hello when the program runs int(input()). What happens?",
       "ValueError", ["TypeError", "It returns 0", "It returns None"],
       "int() can't turn \"hello\" into a number, so it raises a ValueError.",
       code='value = "hello"   # what the user typed\nint(value)', check=True),
    _q("medium", "What does this print?",
       "7", ["34", "3 4", "TypeError"],
       'split() breaks "3 4" into ["3", "4"]. int() converts each piece, then they are added.',
       code='a, b = "3 4".split()\nprint(int(a) + int(b))', check=True),
    _q("medium", "What does this print?",
       "Go!Now", ["Go! Now", "Go Now!", "Go!\nNow"],
       'end="!" replaces the usual new line, so the next print continues on the same line.',
       code='print("Go", end="!")\nprint("Now")', check=True),
    _q("medium", "What does this print?",
       "4.50", ["4.5", "4.50f", "4.500"],
       ":.2f formats a number with exactly two decimal places.",
       code='price = 4.5\nprint(f"{price:.2f}")', check=True),
    _q("hard", "What does this print?",
       "5 aa", ["2 + 3 a * 2", "23 aa", "5 a*2"],
       "f-strings evaluate whole expressions inside { }: 2 + 3 is 5 and 'a' * 2 is 'aa'.",
       code="print(f\"{2 + 3} {'a' * 2}\")", check=True),
    _q("hard", "What does this print?",
       "21 777", ["21 21", "777 21", "TypeError"],
       'int("7") * 3 is 21, but the string "7" * 3 repeats the text three times: 777.',
       code='a = "7"\nb = 3\nprint(int(a) * b, a * b)', check=True),
    _q("hard", "What does this print?",
       "3 -3", ["4 -4", "3 -4", "4 -3"],
       "int() chops off the decimal part (it truncates toward zero), it doesn't round.",
       code="print(int(3.9), int(-3.9))", check=True),
]

# ===========================================================================
# CONDITIONS  (Condition Castle)
# ===========================================================================
CONDITIONS = [
    _q("easy", "Which operator checks whether two values are EQUAL?",
       "==", ["=", "=>", "!="],
       "A single = assigns a value. Two == compare two values."),
    _q("easy", "Which keyword handles the \"otherwise\" case when an if condition is False?",
       "else", ["then", "otherwise", "elseif"],
       "if / elif / else is the full chain. else runs when nothing above it matched."),
    _q("easy", "What must come at the end of the line of an if statement?",
       "A colon (:)", ["A semicolon (;)", "A period (.)", "Curly braces { }"],
       "The colon tells Python an indented block is about to start."),
    _q("easy", "What does this print?",
       "big", ["small", "big small", "Nothing is printed"],
       "7 > 5 is True, so the if block runs and the else block is skipped.",
       code='x = 7\nif x > 5:\n    print("big")\nelse:\n    print("small")', check=True),
    _q("easy", "Which operator means \"not equal to\"?",
       "!=", ["<>", "=!", "not="],
       "!= is True when the two values are different."),
    _q("easy", "What does this print?",
       "True", ["False", "5", "None"],
       "and needs both sides to be True. 5 > 3 is True and 2 > 1 is True.",
       code="print(5 > 3 and 2 > 1)", check=True),
    _q("easy", "What does this print?",
       "True", ["False", "3", "Error"],
       "Python compares the values, so the int 3 and the float 3.0 are equal.",
       code="print(3 == 3.0)", check=True),
    _q("medium", "What does this print?",
       "B", ["A", "C", "A\nB"],
       "Python checks top to bottom and stops at the first match. 85 fails >= 90 but passes >= 80.",
       code='score = 85\nif score >= 90:\n    print("A")\nelif score >= 80:\n    print("B")\nelse:\n    print("C")', check=True),
    _q("medium", "Which condition checks that x is between 1 and 10, including both ends?",
       "1 <= x <= 10", ["1 < x < 10", "x in (1, 10)", "x >= 1 or x <= 10"],
       "Python lets you chain comparisons. < would leave out 1 and 10, and or would be True for every number."),
    _q("medium", "What does this print?",
       "no", ["yes", "Error", "Nothing is printed"],
       "0 counts as False in a condition, so the else block runs.",
       code='x = 0\nif x:\n    print("yes")\nelse:\n    print("no")', check=True),
    _q("medium", "What does this print?",
       "True", ["False", "Error", "None"],
       'Strings are compared alphabetically, and "a" comes before "b".',
       code='print("a" < "b")', check=True),
    _q("medium", "What does this print?",
       "A\nB", ["A", "B", "Nothing is printed"],
       "These are two separate if statements, so Python checks both. An elif would have stopped after the first match.",
       code='n = 10\nif n > 5:\n    print("A")\nif n > 8:\n    print("B")', check=True),
    _q("medium", "What does this print?",
       "odd", ["even", "True", "Error"],
       "This one-line if/else picks a value: 5 % 2 is 1, not 0, so it gives \"odd\".",
       code='x = 5\nprint("even" if x % 2 == 0 else "odd")', check=True),
    _q("medium", "What does this print?",
       "True", ["False", "None", "Error"],
       "and is evaluated before or, so it reads True or (False and False), which is True.",
       code="print(True or False and False)", check=True),
    _q("hard", "What does this print?",
       "True False", ["True True", "False False", "False True"],
       "1 < 2 < 3 chains to (1 < 2) and (2 < 3). 3 > 2 > 2 fails because 2 > 2 is False.",
       code="print(1 < 2 < 3, 3 > 2 > 2)", check=True),
    _q("hard", "What does this print?",
       "True", ["False", "None", "Error"],
       'Any non-empty string is truthy, even the text "False".',
       code='print(bool("False"))', check=True),
    _q("hard", "What does this print?",
       "False", ["True", "Error", "None"],
       'Comparison uses character codes, and every capital letter comes before lowercase, so "apple" is bigger than "Apple".',
       code='print("apple" < "Apple")', check=True),
]

# ===========================================================================
# LOOPS  (Loop Dungeon)
# ===========================================================================
LOOPS = [
    _q("easy", "What does this print?",
       "0\n1\n2", ["1\n2\n3", "0\n1\n2\n3", "3"],
       "range(3) counts 0, 1, 2 and stops before 3.",
       code="for i in range(3):\n    print(i)", check=True),
    _q("easy", "Which loop is the go-to when you know exactly how many times to repeat?",
       "for", ["while", "if", "def"],
       "for with range() repeats a set number of times. while is better for \"keep going until something changes\"."),
    _q("easy", "What numbers does range(5) produce?",
       "0, 1, 2, 3, 4", ["1, 2, 3, 4, 5", "0, 1, 2, 3, 4, 5", "1, 2, 3, 4"],
       "range(n) starts at 0 and stops just before n."),
    _q("easy", "What does this print?",
       "H\ni", ["Hi", "i\nH", "H"],
       "A for loop over a string visits one character at a time.",
       code='for ch in "Hi":\n    print(ch)', check=True),
    _q("easy", "Which keyword stops a loop immediately?",
       "break", ["stop", "exit", "continue"],
       "break jumps out of the loop. continue only skips to the next round."),
    _q("easy", "What does this print?",
       "3", ["2", "0", "4"],
       "i goes 0, 1, 2, 3. When it reaches 3 the condition i < 3 fails and the loop ends.",
       code="i = 0\nwhile i < 3:\n    i += 1\nprint(i)", check=True),
    _q("easy", "What does this print?",
       "6", ["3", "123", "0"],
       "total collects 1, then 2, then 3 as the loop runs: 1 + 2 + 3 = 6.",
       code="total = 0\nfor n in [1, 2, 3]:\n    total += n\nprint(total)", check=True),
    _q("medium", "What does this print?",
       "1\n3\n5", ["1\n2\n3\n4\n5", "1\n3", "2\n4"],
       "range(1, 6, 2) starts at 1, stops before 6 and steps by 2.",
       code="for i in range(1, 6, 2):\n    print(i)", check=True),
    _q("medium", "What does this print?",
       "0\n1\n3\n4", ["0\n1", "0\n1\n2\n3\n4", "2"],
       "continue skips the rest of that round, so 2 is never printed. The loop keeps going afterwards.",
       code="for i in range(5):\n    if i == 2:\n        continue\n    print(i)", check=True),
    _q("medium", "What does this print?",
       "3", ["2", "9", "10"],
       "The loop breaks when i is 3, and i still holds 3 after the loop.",
       code="for i in range(10):\n    if i == 3:\n        break\nprint(i)", check=True),
    _q("medium", "How do you stop a `while True:` loop from running forever?",
       "Use break when some condition is met", ["Python stops it automatically after 100 rounds", "Use continue", "Indent the body more"],
       "while True never becomes False on its own, so you need a break inside it."),
    _q("medium", "What does this print?",
       "6", ["5", "3", "2"],
       "The inner loop runs 2 times for each of the 3 outer rounds: 3 x 2 = 6.",
       code="count = 0\nfor i in range(3):\n    for j in range(2):\n        count += 1\nprint(count)", check=True),
    _q("medium", "What does this print?",
       "3 2 1", ["0 1 2", "1 2 3", "3 2 1 0"],
       "range(3, 0, -1) counts down from 3 and stops before 0.",
       code='for i in range(3, 0, -1):\n    print(i, end=" ")', check=True),
    _q("medium", "What does this print?",
       "-1", ["0", "1", "-2"],
       "n goes 5, 3, 1, -1. Only then is n > 0 False and the loop stops.",
       code="n = 5\nwhile n > 0:\n    n -= 2\nprint(n)", check=True),
    _q("hard", "What does this print?",
       "2", ["3", "NameError", "None"],
       "The loop variable survives after the loop and keeps its last value, which is 2.",
       code="for i in range(3):\n    pass\nprint(i)", check=True),
    _q("hard", "What does this print?",
       "done", ["Nothing is printed", "Error", "0"],
       "A for loop's else block runs when the loop finishes without hitting break.",
       code='for i in range(3):\n    if i == 5:\n        break\nelse:\n    print("done")', check=True),
    _q("hard", "What does this print?",
       "[10, 7, 4, 1]", ["[10, 7, 4]", "[10, 7, 4, 1, -2]", "[7, 4, 1]"],
       "Counting down by 3 from 10, the next value would be -2, which is below the stop of 0, so 1 is the last.",
       code="print(list(range(10, 0, -3)))", check=True),
]

# ===========================================================================
# LISTS  (List Mountain)
# ===========================================================================
LISTS = [
    _q("easy", "What does this print?",
       "apple", ["banana", "cherry", "IndexError"],
       "List positions start at 0, so index 0 is the first item.",
       code='fruits = ["apple", "banana", "cherry"]\nprint(fruits[0])', check=True),
    _q("easy", "What does this print?",
       "30", ["10", "20", "-1"],
       "Index -1 means the last item in the list.",
       code="nums = [10, 20, 30]\nprint(nums[-1])", check=True),
    _q("easy", "What does this print?",
       "3", ["2", "4", "15"],
       "len() counts how many items are in the list.",
       code="print(len([4, 8, 15]))", check=True),
    _q("easy", "Which method adds an item to the END of a list?",
       "append()", ["add()", "push()", "attach()"],
       "list.append(x) puts x at the end."),
    _q("easy", "What does this print?",
       "[1, 2, 3]", ["[3, 1, 2]", "[1, 2]", "[1, 2, [3]]"],
       "append() adds the new item to the end of the same list.",
       code="nums = [1, 2]\nnums.append(3)\nprint(nums)", check=True),
    _q("easy", "Which brackets create a list?",
       "[ ]", ["( )", "{ }", "< >"],
       "Lists use square brackets. Parentheses make tuples and curly braces make dicts or sets."),
    _q("easy", "What does this print?",
       "True", ["False", "3", "2"],
       "in checks whether a value is somewhere in the list.",
       code="print(3 in [1, 2, 3])", check=True),
    _q("medium", "What does this print?",
       "[3, 5, 8]", ["[8, 5, 3]", "[5, 3, 8]", "None"],
       "sort() puts the list in ascending order and changes the list itself.",
       code="nums = [5, 3, 8]\nnums.sort()\nprint(nums)", check=True),
    _q("medium", "What does this print?",
       "['b', 'c']", ["['a', 'b', 'c']", "['b', 'c', 'd']", "['a', 'b']"],
       "A slice [1:3] starts at index 1 and stops before index 3.",
       code='letters = ["a", "b", "c", "d"]\nprint(letters[1:3])', check=True),
    _q("medium", "What does this print?",
       "[1, 2]", ["[2, 3]", "[1, 3]", "[3]"],
       "pop() with no argument removes the last item.",
       code="nums = [1, 2, 3]\nnums.pop()\nprint(nums)", check=True),
    _q("medium", "What does this print?",
       "[1, 9, 2, 3]", ["[9, 1, 2, 3]", "[1, 2, 9, 3]", "[1, 9, 3]"],
       "insert(1, 9) puts 9 at index 1 and pushes everything after it to the right.",
       code="nums = [1, 2, 3]\nnums.insert(1, 9)\nprint(nums)", check=True),
    _q("medium", "What does this print?",
       "2", ["3", "1", "5"],
       "The outer list holds 2 items: the list [1, 2] and the list [3].",
       code="print(len([[1, 2], [3]]))", check=True),
    _q("medium", "What does this print?",
       "[1, 3, 4] [4, 1, 3]", ["[1, 3, 4] [1, 3, 4]", "[4, 1, 3] [1, 3, 4]", "None [1, 3, 4]"],
       "sorted() gives back a new sorted list and leaves the original alone.",
       code="nums = [4, 1, 3]\nprint(sorted(nums), nums)", check=True),
    _q("medium", "What happens when this code runs?",
       "IndexError", ["None", "0", "It prints []"],
       "The list has indexes 0 to 2, so index 5 is out of range.",
       code="nums = [1, 2, 3]\nprint(nums[5])", check=True),
    _q("hard", "What does this print?",
       "[1, 2, 3]", ["[1, 2]", "[3]", "[1, 2, [3]]"],
       "b = a doesn't copy the list. Both names point at the same list, so changing it through b changes a too.",
       code="a = [1, 2]\nb = a\nb.append(3)\nprint(a)", check=True),
    _q("hard", "What does this print?",
       "[3, 2, 1]", ["[1, 2, 3]", "[3]", "[2, 1]"],
       "A step of -1 walks the list backwards, so [::-1] reverses it.",
       code="print([1, 2, 3][::-1])", check=True),
    _q("hard", "What does this print?",
       "[4, 16]", ["[1, 9]", "[2, 4]", "[1, 4, 9, 16]"],
       "The comprehension keeps only the even numbers (2 and 4) and squares them.",
       code="nums = [1, 2, 3, 4]\nprint([n * n for n in nums if n % 2 == 0])", check=True),
]

# ===========================================================================
# FUNCTIONS  (Function Tower)
# ===========================================================================
FUNCTIONS = [
    _q("easy", "Which keyword defines a function?",
       "def", ["func", "function", "define"],
       "Functions start with def, then the name, parentheses and a colon."),
    _q("easy", "What does the return keyword do?",
       "Sends a value back to the caller and ends the function",
       ["Prints a value on the screen", "Repeats the function", "Deletes the function"],
       "return hands a result back to whoever called the function, and the function stops right there."),
    _q("easy", "What does this print?",
       "Hi", ["Nothing", "greet", "Error"],
       "Defining a function does nothing by itself. Calling greet() runs it.",
       code='def greet():\n    print("Hi")\ngreet()', check=True),
    _q("easy", "What does this print?",
       "5", ["23", "a + b", "None"],
       "add(2, 3) returns 2 + 3, and print shows that returned value.",
       code="def add(a, b):\n    return a + b\nprint(add(2, 3))", check=True),
    _q("easy", "What are the values you pass INTO a function call called?",
       "Arguments", ["Returns", "Loops", "Modules"],
       "You pass arguments when you call a function, and they fill in the function's parameters."),
    _q("easy", "What does this print?",
       "16", ["8", "44", "None"],
       "square(4) returns 4 * 4.",
       code="def square(n):\n    return n * n\nprint(square(4))", check=True),
    _q("medium", "What does this print?",
       "Hi friend", ["Hi name", "Hi", "Error"],
       "When no argument is given, the default value \"friend\" is used.",
       code='def hello(name="friend"):\n    print("Hi", name)\nhello()', check=True),
    _q("medium", "What does this print?",
       "8", ["9", "6", "TypeError"],
       "With keyword arguments the order doesn't matter: base is 2 and exp is 3, so 2 ** 3 = 8.",
       code="def power(base, exp):\n    return base ** exp\nprint(power(exp=3, base=2))", check=True),
    _q("medium", "What does this print?",
       "10\n5", ["10\n10", "5\n5", "5\n10"],
       "The x inside show() is a separate local variable. The global x stays 5.",
       code="x = 5\ndef show():\n    x = 10\n    print(x)\nshow()\nprint(x)", check=True),
    _q("medium", "What does this print?",
       "1", ["1\nafter", "after", "None"],
       "return ends the function immediately, so the print after it never runs.",
       code='def f():\n    return 1\n    print("after")\nprint(f())', check=True),
    _q("medium", "What does this print?",
       "6", ["123", "(1, 2, 3)", "TypeError"],
       "*nums collects all the arguments into a tuple, and sum() adds them up.",
       code="def total(*nums):\n    return sum(nums)\nprint(total(1, 2, 3))", check=True),
    _q("medium", "What does this print?",
       "6 12", ["6 6", "3 12", "5 7"],
       "f(3) uses the default b=2 (3 * 2 = 6). f(3, 4) overrides it (3 * 4 = 12).",
       code="def f(a, b=2):\n    return a * b\nprint(f(3), f(3, 4))", check=True),
    _q("medium", "What does this print?",
       "5", ["6", "None", "Error"],
       "Inside f, n is just a local copy of the number. Changing it doesn't touch x outside.",
       code="def f(n):\n    n = n + 1\nx = 5\nf(x)\nprint(x)", check=True),
    _q("hard", "What does this print?",
       "24", ["10", "12", "16"],
       "fact(4) = 4 * 3 * 2 * 1 = 24. Each call multiplies n by the factorial of n - 1.",
       code="def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)\nprint(fact(4))", check=True),
    _q("hard", "What does this print?",
       "x\nNone", ["x", "None", "x\nx"],
       "f() prints x itself, but it has no return, so it hands back None. Then print(None) shows None.",
       code='def f():\n    print("x")\nprint(f())', check=True),
    _q("hard", "What error does this code raise?",
       "UnboundLocalError", ["NameError", "TypeError", "None, count becomes 1"],
       "Assigning to count inside the function makes it a local variable, so count += 1 tries to read a local that has no value yet.",
       code="count = 0\ndef inc():\n    count += 1\ninc()", check=True),
]

# ===========================================================================
# DICTIONARIES  (Dictionary Desert)
# ===========================================================================
DICTIONARIES = [
    _q("easy", "Which brackets create a dictionary?",
       "{ }", ["[ ]", "( )", "< >"],
       "Dictionaries are written with curly braces: {\"key\": value}."),
    _q("easy", "What does this print?",
       "Rex", ["name", "3", "KeyError"],
       "pet[\"name\"] looks up the value stored under the key \"name\".",
       code='pet = {"name": "Rex", "age": 3}\nprint(pet["name"])', check=True),
    _q("easy", "How does a dictionary store its data?",
       "As key: value pairs", ["Only as numbered positions", "In rows and columns", "As one long string"],
       "Each item is a key with a value attached, and you use the key to find the value."),
    _q("easy", "What does this print?",
       "{'a': 1, 'b': 2}", ["{'a': 1}", "{'b': 2}", "{'a': 1, 'b': 1}"],
       "Assigning to a new key adds a new pair to the dictionary.",
       code='d = {"a": 1}\nd["b"] = 2\nprint(d)', check=True),
    _q("easy", "What does this print?",
       "3", ["2", "6", "1"],
       "len() on a dictionary counts the key-value pairs.",
       code='print(len({"x": 1, "y": 2, "z": 3}))', check=True),
    _q("easy", "What does this print?",
       "True", ["False", "1", "KeyError"],
       "The in operator checks the keys of a dictionary.",
       code='print("a" in {"a": 1, "b": 2})', check=True),
    _q("easy", "Which of these can NOT be used as a dictionary key?",
       "A list", ["A string", "An integer", "A tuple"],
       "Keys must be immutable. Lists can change, so Python doesn't allow them as keys."),
    _q("medium", "What does this print?",
       "0", ["None", "KeyError", "c"],
       "get() returns the second argument as a fallback when the key isn't there, instead of crashing.",
       code='d = {"a": 1, "b": 2}\nprint(d.get("c", 0))', check=True),
    _q("medium", "What happens when this code runs?",
       "KeyError", ["None", "0", "IndexError"],
       "Looking up a key that doesn't exist with [ ] raises a KeyError.",
       code='d = {"a": 1}\nprint(d["z"])', check=True),
    _q("medium", "What does this print?",
       "a\nb", ["1\n2", "a 1\nb 2", "('a', 1)"],
       "Looping over a dictionary gives you its keys.",
       code='d = {"a": 1, "b": 2}\nfor k in d:\n    print(k)', check=True),
    _q("medium", "What does this print?",
       "a 1\nb 2", ["a\nb", "1 a\n2 b", "('a', 1)\n('b', 2)"],
       ".items() gives key and value together, so you can unpack them as k, v.",
       code='d = {"a": 1, "b": 2}\nfor k, v in d.items():\n    print(k, v)', check=True),
    _q("medium", "What does this print?",
       "{'a': 99, 'b': 2}", ["{'a': 1, 'b': 2}", "{'a': 1, 'b': 2, 'a': 99}", "{'a': 99}"],
       "Assigning to an existing key replaces its value.",
       code='d = {"a": 1, "b": 2}\nd["a"] = 99\nprint(d)', check=True),
    _q("medium", "What does this print?",
       "{'b': 2}", ["{'a': 1}", "{}", "{'a': None, 'b': 2}"],
       "del removes the key and its value from the dictionary.",
       code='d = {"a": 1, "b": 2}\ndel d["a"]\nprint(d)', check=True),
    _q("medium", "What does this print?",
       "[1, 2]", ["['x', 'y']", "[('x', 1), ('y', 2)]", "{1, 2}"],
       ".values() gives just the values. Wrapping it in list() turns it into a list.",
       code='print(list({"x": 1, "y": 2}.values()))', check=True),
    _q("hard", "What does this print?",
       "{'a': 2}", ["{'a': 1}", "{'a': 1, 'a': 2}", "SyntaxError"],
       "Keys are unique. When a key is repeated, the last value wins.",
       code='d = {"a": 1, "a": 2}\nprint(d)', check=True),
    _q("hard", "What does this print?",
       "{'a': 2, 'b': 1}", ["{'a': 1, 'b': 1}", "{'a': 2}", "{'a': 1, 'a': 1, 'b': 1}"],
       "This is the classic counting pattern: get(ch, 0) + 1 starts at 0 for a new letter and adds 1 each time.",
       code='counts = {}\nfor ch in "aab":\n    counts[ch] = counts.get(ch, 0) + 1\nprint(counts)', check=True),
    _q("hard", "What does this print?",
       "1 {}", ["a {}", "{} 1", "1 {'a': 1}"],
       "pop(key) removes that pair and returns its value. The dictionary is then empty.",
       code='d = {"a": 1}\nprint(d.pop("a"), d)', check=True),
]

# ===========================================================================
# OOP  (OOP Kingdom)
# ===========================================================================
OOP = [
    _q("easy", "Which keyword creates a class?",
       "class", ["object", "def", "new"],
       "class Name: starts a new class definition."),
    _q("easy", "What is an object?",
       "An instance created from a class",
       ["A function that returns a value", "A file that holds classes", "A loop variable"],
       "A class is the blueprint. Each object is one thing built from that blueprint."),
    _q("easy", "Which method runs automatically when you create a new object?",
       "__init__", ["__start__", "__main__", "__str__"],
       "__init__ is the constructor. Python calls it for you when you write ClassName()."),
    _q("easy", "What does self refer to inside a method?",
       "The object the method is being called on",
       ["The class itself", "The parent class", "A global variable"],
       "self is the specific object. That's how a method reads and changes that object's own data."),
    _q("easy", "What does this print?",
       "Woof", ["bark", "Nothing", "TypeError"],
       "Dog() makes an object, and d.bark() runs the method on it.",
       code='class Dog:\n    def bark(self):\n        print("Woof")\nd = Dog()\nd.bark()', check=True),
    _q("easy", "What does this print?",
       "Tom", ["name", "Cat", "self"],
       "__init__ stores the name on the object as self.name, and c.name reads it back.",
       code='class Cat:\n    def __init__(self, name):\n        self.name = name\nc = Cat("Tom")\nprint(c.name)', check=True),
    _q("easy", "How do you create an object from a class named Car?",
       "car = Car()", ["car = new Car()", "car = Car", "car = class Car()"],
       "Call the class like a function. Without the parentheses you only get the class itself."),
    _q("medium", "What does this print?",
       "2", ["0", "1", "self.n"],
       "Each add() call raises the object's own n by 1, and it was called twice.",
       code="class Counter:\n    def __init__(self):\n        self.n = 0\n    def add(self):\n        self.n += 1\nc = Counter()\nc.add()\nc.add()\nprint(c.n)", check=True),
    _q("medium", "What does this print?",
       "...", ["Dog", "Nothing", "AttributeError"],
       "Dog inherits speak() from Animal, so Dog().speak() works even though Dog doesn't define it.",
       code='class Animal:\n    def speak(self):\n        return "..."\nclass Dog(Animal):\n    pass\nprint(Dog().speak())', check=True),
    _q("medium", "What does this print?",
       "B", ["A", "AB", "Error"],
       "A child class can override a parent's method. Python uses the child's version first.",
       code='class A:\n    def hi(self):\n        return "A"\nclass B(A):\n    def hi(self):\n        return "B"\nprint(B().hi())', check=True),
    _q("medium", "What does super().__init__() do?",
       "Runs the parent class's constructor",
       ["Deletes the parent class", "Creates a second object", "Restarts the program"],
       "It lets the child class reuse the setup code from its parent before adding its own."),
    _q("medium", "What does this print?",
       "3", ["1", "2", "12"],
       "Every object keeps its own x: 1 for a and 2 for b, so a.x + b.x is 3.",
       code="class P:\n    def __init__(self, x):\n        self.x = x\na = P(1)\nb = P(2)\nprint(a.x + b.x)", check=True),
    _q("medium", "What does this print?",
       "Hero!", ["<Hero object>", "__str__", "Hero"],
       "print() calls the object's __str__ method, so you decide how the object looks as text.",
       code='class Hero:\n    def __str__(self):\n        return "Hero!"\nprint(Hero())', check=True),
    _q("medium", "What happens when this code runs?",
       "TypeError", ["It prints hi", "NameError", "AttributeError"],
       "Python passes the object as the first argument automatically, but hi() has no self parameter to receive it.",
       code='class T:\n    def hi():\n        print("hi")\nT().hi()', check=True),
    _q("medium", "What does this print?",
       "Bot", ["type", "class", "object"],
       "type(obj).__name__ gives the name of the class the object was made from.",
       code="class Bot:\n    pass\nprint(type(Bot()).__name__)", check=True),
    _q("hard", "What does this print?",
       "True", ["False", "B", "Error"],
       "isinstance() is True for the object's own class and for every parent class above it.",
       code="class A:\n    pass\nclass B(A):\n    pass\nprint(isinstance(B(), A))", check=True),
    _q("hard", "What does this print?",
       "3", ["0", "1", "Error"],
       "count belongs to the class, so every object shares it. Each new C() adds 1 to the same counter.",
       code="class C:\n    count = 0\n    def __init__(self):\n        C.count += 1\nC()\nC()\nC()\nprint(C.count)", check=True),
    _q("hard", "What does this print?",
       "[1]\n[]", ["[1]\n[1]", "[]\n[]", "[]\n[1]"],
       "Each object gets its own list because __init__ builds a fresh one every time.",
       code="class Bag:\n    def __init__(self):\n        self.items = []\na = Bag()\nb = Bag()\na.items.append(1)\nprint(a.items)\nprint(b.items)", check=True),
]

# ===========================================================================
# DEBUGGING  (Debugging Lab)
# ===========================================================================
DEBUGGING = [
    _q("easy", "What happens when you forget the colon after an if condition?",
       "SyntaxError", ["NameError", "TypeError", "ValueError"],
       "A missing colon breaks Python's grammar, so it reports a SyntaxError before running anything.",
       code="x = 6\nif x > 5\n    print(x)", check=True),
    _q("easy", "Your code runs without crashing but gives the wrong answer. What kind of bug is it?",
       "A logic error", ["A syntax error", "A runtime error", "A name error"],
       "Logic errors don't raise any message. The program does exactly what you wrote, just not what you meant."),
    _q("easy", "Which error means you used a variable that doesn't exist yet?",
       "NameError", ["KeyError", "IndexError", "ImportError"],
       "NameError means Python has never heard of that name. Check the spelling and that it's defined first."),
    _q("easy", "What happens when this code runs?",
       "TypeError", ["15", "105", "ValueError"],
       "You can't add a string and a number with +. Convert one of them first.",
       code='print("10" + 5)', check=True),
    _q("easy", "What does the last line of a traceback tell you?",
       "The type of error and a short message", ["How long the program ran", "Which line to delete", "Nothing useful"],
       "Read a traceback from the bottom up: the last line names the error, and the lines above show where it happened."),
    _q("easy", "What happens when this code runs?",
       "ZeroDivisionError", ["ValueError", "0", "Infinity"],
       "Python refuses to divide by zero and raises a ZeroDivisionError.",
       code="print(10 / 0)", check=True),
    _q("easy", "Which simple trick shows you what a variable holds while your code runs?",
       "Adding print() statements", ["Deleting the variable", "Renaming the file", "Adding blank lines"],
       "Printing the value at different points is the quickest way to see where things go wrong."),
    _q("medium", "What happens when this code runs?",
       "ValueError", ["TypeError", "3", "3.5"],
       "int() only accepts text that looks like a whole number. \"3.5\" has a decimal point, so it fails with a ValueError.",
       code='print(int("3.5"))', check=True),
    _q("medium", "This loop should print 1 to 5 but stops at 4. What is the fix?",
       "Change it to range(1, 6)", ["Change it to range(0, 5)", "Change print to input", "Add a colon"],
       "range() stops just before its second number, so to include 5 the stop has to be 6.",
       code="for i in range(1, 5):\n    print(i)"),
    _q("medium", "This loop never ends. Why?",
       "n is never changed, so the condition stays True",
       ["print can't be used in loops", "3 is not a valid number", "while needs an else"],
       "Nothing inside the loop changes n, so n < 3 is always True. Add n += 1 to fix it.",
       code="n = 0\nwhile n < 3:\n    print(n)"),
    _q("medium", "What happens when this code runs?",
       "TypeError", ["1", "NameError", "None"],
       "add() needs two arguments and only got one, so Python raises a TypeError.",
       code="def add(a, b):\n    return a + b\nprint(add(1))", check=True),
    _q("medium", "Which statement lets you handle an error instead of crashing?",
       "try / except", ["if / else", "for / in", "def / return"],
       "Put risky code in try, and the except block runs if something goes wrong."),
    _q("medium", "What does this print?",
       "oops", ["0", "The program crashes", "ZeroDivisionError"],
       "The division raises ZeroDivisionError, and the matching except block catches it.",
       code='try:\n    print(10 / 0)\nexcept ZeroDivisionError:\n    print("oops")', check=True),
    _q("medium", "What does this print?",
       "no", ["yes", "TypeError", "Nothing is printed"],
       'The text "5" and the number 5 are different types, so == says they are not equal.',
       code='x = "5"\nif x == 5:\n    print("yes")\nelse:\n    print("no")', check=True),
    _q("hard", "What does this print?",
       "A\nC", ["A\nB\nC", "A", "B\nC"],
       "Nothing failed, so except is skipped. The finally block always runs.",
       code='try:\n    print("A")\nexcept Exception:\n    print("B")\nfinally:\n    print("C")', check=True),
    _q("hard", "What happens when this code runs?",
       "TypeError", ["['a', 'b']", "[1, 2]", "NameError"],
       "Naming a variable list hides Python's built-in list(), so list(\"ab\") tries to call your list of numbers.",
       code='list = [1, 2]\nprint(list("ab"))', check=True),
    _q("hard", "What does this print?",
       "[1, 2]", ["[2]", "[1]", "[]"],
       "The default list is created once and shared by every call, so the second call sees the first call's item.",
       code="def add(x, box=[]):\n    box.append(x)\n    return box\nadd(1)\nprint(add(2))", check=True),
]

# ===========================================================================
# MASTERY  (Final Python Boss — a bit of everything)
# ===========================================================================
MASTERY = [
    _q("easy", "Which of these is NOT a Python data type?",
       "char", ["int", "str", "float"],
       "Python has no separate char type. A single letter is just a string of length 1."),
    _q("easy", "What does this print?",
       "8", ["6", "5", "9"],
       "** is the power operator, so 2 ** 3 means 2 x 2 x 2.",
       code="print(2 ** 3)", check=True),
    _q("easy", "What does this print?",
       "P", ["y", "Python", "0"],
       "Index 0 is the first character of the string.",
       code='print("Python"[0])', check=True),
    _q("easy", "What does this print?",
       "5", ["4", "6", "quest"],
       "len() counts the characters in the string.",
       code='print(len("quest"))', check=True),
    _q("easy", "What does this print?",
       "1", ["3", "0", "3.33"],
       "% gives the remainder. 10 divided by 3 is 3 with 1 left over.",
       code="print(10 % 3)", check=True),
    _q("easy", "What does this print?",
       "HI", ["hi", "Hi", "Error"],
       ".upper() returns the text in capital letters.",
       code='print("Hi".upper())', check=True),
    _q("easy", "Which symbol starts a comment in Python?",
       "#", ["//", "/*", "--"],
       "Everything after # on that line is ignored by Python."),
    _q("medium", "What does this print?",
       "3", ["2", "1", "6"],
       "words[2] is \"ccc\", and it has 3 characters.",
       code='words = ["a", "bb", "ccc"]\nprint(len(words[2]))', check=True),
    _q("medium", "What does this print?",
       "12", ["6", "9", "14"],
       "total collects 1*2 + 2*2 + 3*2 = 2 + 4 + 6.",
       code="total = 0\nfor i in range(1, 4):\n    total += i * 2\nprint(total)", check=True),
    _q("medium", "What does this print?",
       "ell", ["hel", "ello", "hell"],
       "The slice [1:4] takes indexes 1, 2 and 3.",
       code='s = "hello"\nprint(s[1:4])', check=True),
    _q("medium", "What does this print?",
       "['a', 'b', 'c']", ["['a,b,c']", "a b c", "('a', 'b', 'c')"],
       "split(\",\") cuts the text at every comma and returns a list.",
       code='print("a,b,c".split(","))', check=True),
    _q("medium", "What does this print?",
       "Py Quest", ["PyQuest", "['Py', 'Quest']", "Py, Quest"],
       "join() glues the list items together with the text before the dot between them.",
       code='print(" ".join(["Py", "Quest"]))', check=True),
    _q("medium", "What does this print?",
       "odd even", ["even odd", "odd odd", "even even"],
       "3 % 2 is 1 (odd) and 4 % 2 is 0 (even).",
       code='def f(n):\n    return "even" if n % 2 == 0 else "odd"\nprint(f(3), f(4))', check=True),
    _q("medium", "What does this print?",
       "3", ["5", "2", "7"],
       "-= subtracts from the value stored under the key: 5 - 2 = 3.",
       code='data = {"hp": 5}\ndata["hp"] -= 2\nprint(data["hp"])', check=True),
    _q("hard", "What does this print?",
       "[0, 2, 4]", ["[2, 4, 6]", "[0, 1, 2]", "[2, 4]"],
       "i goes 0, 1, 2 and each one is multiplied by n (which is 2).",
       code="def make(n):\n    return [i * n for i in range(3)]\nprint(make(2))", check=True),
    _q("hard", "What does this print?",
       "['a', 'b']", ["[1, 2]", "[('a', 1), ('b', 2)]", "{'a': 1, 'b': 2}"],
       "sorted() on a dictionary sorts its keys and returns them as a list.",
       code='print(sorted({"b": 2, "a": 1}))', check=True),
    _q("hard", "What does this print?",
       "False True", ["True True", "False False", "True False"],
       'any() is True if at least one item is truthy (0, "" and None are all falsy). all() is True when every item is truthy.',
       code='print(any([0, "", None]), all([1, "x"]))', check=True),
    _q("hard", "What does this print?",
       "[1, 2, 3]", ["[1, 2, 3, 4]", "[4]", "[1, 2, 3, [4]]"],
       "x[:] makes a copy of the list, so appending to y leaves x alone.",
       code="x = [1, 2, 3]\ny = x[:]\ny.append(4)\nprint(x)", check=True),
]

# ---------------------------------------------------------------------------
# Registry. prefix -> (topic key used by Worlds, label shown in the UI, list)
# ---------------------------------------------------------------------------
_TOPIC_TABLE = [
    ("VAR", "variables",    "Variables",    VARIABLES),
    ("INP", "input",        "Input",        INPUT),
    ("CON", "conditions",   "Conditions",   CONDITIONS),
    ("LOP", "loops",        "Loops",        LOOPS),
    ("LST", "lists",        "Lists",        LISTS),
    ("FUN", "functions",    "Functions",    FUNCTIONS),
    ("DCT", "dictionaries", "Dictionaries", DICTIONARIES),
    ("OOP", "oop",          "OOP",          OOP),
    ("DBG", "debugging",    "Debugging",    DEBUGGING),
    ("MIX", "mastery",      "Mastery",      MASTERY),
]


# Public (topic_slug, topic_label) pairs — used by the admin panel's "Add
# Daily Quiz Question" form so it offers the same topics as the built-in bank.
TOPICS = [(topic, label) for _prefix, topic, label, _items in _TOPIC_TABLE]


def _build_bank():
    bank = []
    for prefix, topic, label, items in _TOPIC_TABLE:
        for n, item in enumerate(items, start=1):
            entry = dict(item)
            entry["id"] = f"{prefix}{n:02d}"
            entry["topic"] = topic
            entry["topic_label"] = label
            bank.append(entry)
    return bank


BANK = _build_bank()
BANK_BY_ID = {q["id"]: q for q in BANK}


# ---------------------------------------------------------------------------
# Self-check:  python -m services.daily_quiz_bank
# Runs every check=True snippet and confirms the listed answer really is what
# the code does. Also sanity-checks option lists.
# ---------------------------------------------------------------------------
def _run_snippet(code):
    """Returns (stdout_text, exception_name_or_None)."""
    import contextlib
    import io

    buf = io.StringIO()
    exc_name = None
    with contextlib.redirect_stdout(buf):
        try:
            exec(compile(code, "<snippet>", "exec"), {"__name__": "__snippet__"})
        except BaseException as e:  # noqa: BLE001 - we want every kind of failure
            exc_name = type(e).__name__
    lines = [ln.rstrip() for ln in buf.getvalue().rstrip("\n").split("\n")]
    return "\n".join(lines).rstrip(), exc_name


def verify(verbose=True):
    problems = []
    ids = set()
    for q in BANK:
        qid = q["id"]
        if qid in ids:
            problems.append(f"{qid}: duplicate id")
        ids.add(qid)

        if q["diff"] not in DIFFICULTY:
            problems.append(f"{qid}: bad difficulty {q['diff']!r}")
        opts = [q["correct"]] + q["wrong"]
        if len(q["wrong"]) != 3:
            problems.append(f"{qid}: needs exactly 3 wrong answers")
        if len({o.strip() for o in opts}) != len(opts):
            problems.append(f"{qid}: duplicate options {opts}")

        if q["check"]:
            if not q["code"]:
                problems.append(f"{qid}: check=True but no code")
                continue
            out, exc = _run_snippet(q["code"])
            observed = exc if exc else out
            if observed != q["correct"]:
                problems.append(f"{qid}: listed answer {q['correct']!r} but code gives {observed!r}")
            for w in q["wrong"]:
                if w == observed:
                    problems.append(f"{qid}: wrong option {w!r} is actually correct")

    per_diff = {d: sum(1 for q in BANK if q["diff"] == d) for d in DIFFICULTY}
    if verbose:
        print(f"{len(BANK)} questions  |  " + "  ".join(f"{d}: {n}" for d, n in per_diff.items()))
        checked = sum(1 for q in BANK if q["check"])
        print(f"{checked} answers verified by running the code")
    for need, d in zip((2, 2, 1), ("easy", "medium", "hard")):
        if per_diff[d] < need * 7:
            problems.append(f"only {per_diff[d]} {d} questions — add more so students don't see repeats")
    return problems


if __name__ == "__main__":
    import sys

    issues = verify()
    if issues:
        print("\nPROBLEMS:")
        for i in issues:
            print(" -", i)
        sys.exit(1)
    print("All good.")
