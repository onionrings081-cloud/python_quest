"""Loops and Sequence Village — world, missions and quizzes.

Content comes straight from MISSIONS.docx (9 missions: lists, list methods,
tuples, tuple methods, loops, range(), enumerate()/zip(), list
comprehensions + map/filter/sum, and lambda functions). The docx doesn't mark
the correct answers, so they were filled in from the lesson text itself, the
same way function_scope_village_content.py did.

This module is the single source of truth. It is used by:
  * database/seed.py                          -> fresh installs (wipes + reseeds everything)
  * database/add_loops_sequence_village.py    -> adds it to an EXISTING database without
                                                  touching any student progress
"""
import json

SLUG = "loops-sequence-village"

WORLD = dict(
    name="Loops and Sequence Village",
    slug=SLUG,
    topic="loops_sequences",
    description="A dark floating island of chained gears, glowing rune-houses and a harbor ship, ruled by a great cogwheel spire — 9 missions on lists, tuples, loops, range(), enumerate(), zip(), list comprehensions and lambda functions.",
    boss_name="Iterax, the Infinite Hydra",
    boss_description=(
        "A three-headed hydra coiled into an endless loop, its scales carved with half-finished for-loops, "
        "runaway while-conditions and tangled sequences. Every head repeats the same instruction forever, and "
        "every time a loop forgets to stop, another coil grows. Only clean iteration, correct indexing and a "
        "firm grip on lists, tuples and comprehensions can break its cycle."
    ),
    boss_xp_reward=350,
    boss_coin_reward=150,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """Over the next few lessons we are going to learn about lists, tuples, and ranges, which are three basic sequence types used in Python.

## What is a List?

The list data type is an ordered sequence of elements that can be comprised of strings, numbers, or even other lists. Lists are mutable and use zero-based indexing, meaning that the first element of the list is at index zero. Here is the basic syntax for a list:

```python
cities = ['Los Angeles', 'London', 'Tokyo']
```

## Accessing List Elements

To access an element from the `cities` list, you can reference its index number in the sequence. Here is an example of accessing the first element of the `cities` list:

```python
cities = ['Los Angeles', 'London', 'Tokyo']
cities[0] # 'Los Angeles'
```

Negative indexing is used to access elements starting from the end of the list instead of the beginning at index 0. To access the last element of any list, you can use `-1` like this:

```python
cities = ['Los Angeles', 'London', 'Tokyo']
cities[-1] # 'Tokyo'
```

## Using the list() Constructor

Another way to create a list is to use the `list()` constructor. The `list()` constructor is used to convert an iterable into a list like this:

```python
developer = 'Jessica'
list(developer) # ['J', 'e', 's', 's', 'i', 'c', 'a']
```

An iterable is a special type of object that can be looped over one item at a time. You will learn more about loops in Python later on.

## Getting the Length of a List

To get the total number of elements in a list, you can use the `len()` function like this:

```python
numbers = [1, 2, 3, 4, 5]
len(numbers) # 5
```

## Updating List Elements

If you wanted to update a value at a particular index, you can do something like this:

```python
programming_languages = ['Python', 'Java', 'C++', 'Rust']
programming_languages[0] = 'JavaScript'
print(programming_languages) # ['JavaScript', 'Java', 'C++', 'Rust']
```

Since lists are mutable, you can update any element in the list as long as you pass in a valid index number. If you pass in an index (either positive or negative) that is out of bounds for the list, then you will receive an `IndexError`:

```python
programming_languages = ['Python', 'Java', 'C++', 'Rust']
programming_languages[10] = 'JavaScript'
# Traceback (most recent call last):
#   File "<stdin>", line 2, in <module>
# IndexError: list assignment index out of range
```

## Removing Elements From a List

If you want to remove an element from a list you can use the `del` keyword like this:

```python
developer = ['Jane Doe', 23, 'Python Developer']
del developer[1]
print(developer) # ['Jane Doe', 'Python Developer']
```

## Checking If an Element Is in a List

Sometimes it is helpful to check if an element is inside the list. To do that, you can use the `in` keyword like this:

```python
programming_languages = ['Python', 'Java', 'C++', 'Rust']
'Rust' in programming_languages # True
'JavaScript' in programming_languages # False
```

## Working With Nested Lists

Sometimes it is common to have lists nested inside of other lists like this:

```python
developer = ['Alice', 25, ['Python', 'Rust', 'C++']]
```

In this example, we have one nested list containing three popular programming languages. To access the nested list, you will need to access it using index 2 since lists are zero based indexed:

```python
developer = ['Alice', 25, ['Python', 'Rust', 'C++']]
developer[2] # ['Python', 'Rust', 'C++']
```

Then to access the second language from that nested list, you will need to access it using index 1 like this:

```python
developer = ['Alice', 25, ['Python', 'Rust', 'C++']]
developer[2][1] # 'Rust'
```

## Unpacking Values From a List

Another common technique used with lists is unpacking values. Unpacking values from a list is a technique used to assign values from a list to new variables. Here is an example of unpacking a `developer` list into new variables called `name`, `age` and `job`.

```python
developer = ['Alice', 34, 'Rust Developer']
name, age, job = developer
print(name) # 'Alice'
print(age) # 34
print(job) # 'Rust Developer'
```

Here, `name` has the value `'Alice'`, `age` has the value `34`, and `job` has the value `'Rust Developer'`.

If you need to collect any remaining elements from a list, you can use the asterisk (`*`) operator like this:

```python
developer = ['Alice', 34, 'Rust Developer']
name, *rest = developer
print(name) # 'Alice'
print(rest) # [34, 'Rust Developer']
```

In this example, `name` will still have the value `'Alice'`, and `rest` is a list of two items: the number `34` and the string `'Rust Developer'`.

If the numbers of variables on the left side of the assignment operator doesn't match the total numbers of items in the list, then you will receive a `ValueError`:

```python
developer = ['Alice', 34, 'Rust Developer']
name, age, job, city = developer
# Traceback (most recent call last):
#   File "<stdin>", line 2, in <module>
# ValueError: not enough values to unpack (expected 4, got 3)
```

## Slicing Lists

The last concept we will look at is the slice operator (`:`). Similar to strings, you can access portions of a list by using the slice operator like this:

```python
desserts = ['Cake', 'Cookies', 'Ice Cream', 'Pie', 'Brownies']
desserts[1:4] # ['Cookies', 'Ice Cream', 'Pie']
```

In this example, the start index is 1 since that points to the second item in the list. Then we use the slice operator followed by an end index of 4, which includes everything up to (but not including), the item at that index.

Another thing you can do with the slice operator `:` is specify a step interval which determines how much to increment between the indices. Let's say you had a list of numbers like this:

```python
numbers = [1, 2, 3, 4, 5, 6]
```

If you wanted to extract a list of just even numbers, you can use the slicing operator like this:

```python
numbers = [1, 2, 3, 4, 5, 6]
numbers[1::2] # [2, 4, 6]
```

The first even number is at index 1, so that will be the start index. Since we want to go through the end of the list, then we omit the end index. Lastly, we specify 2 for the optional step interval so it will only increment by 2 instead of the default 1.

Lists are a useful and flexible data structure that you will use a lot in your Python programs. In the next lesson, you will learn about common methods that you can use with lists."""

MISSION_2 = """In the previous lesson, you were introduced to the list data type and learned how to access elements from a list as well as list slicing. In this lesson, you will continue to learn about lists and some common methods associated with them like `append()`, `pop()`, and `sort()`.

## append()

The first method we will look at is the `append()` method. This is used to add an item to the end of the list. Here is an example of using the `append()` method to add the number 6 to list of numbers:

```python
numbers = [1, 2, 3, 4, 5]
numbers.append(6)
print(numbers) # [1, 2, 3, 4, 5, 6]
```

If you want to add one list at the end of another, you can also use the `append()` method like this:

```python
numbers = [1, 2, 3, 4, 5]
even_numbers = [6, 8, 10]
numbers.append(even_numbers)
print(numbers) # [1, 2, 3, 4, 5, [6, 8, 10]]
```

Notice how the entire `even_numbers` list is nested inside of the `numbers` list.

## extend()

But if you want to add all of the individual numbers from the `even_numbers` list at the end of the `numbers` list, then you can use the `extend()` method.

The `extend()` method is similar to the `append()` method, but with `extend()` you can add multiple elements from one list to another. Here's an example of adding the numbers 6, 8, and 10 from one list to the end of the `numbers` list:

```python
numbers = [1, 2, 3, 4, 5]
even_numbers = [6, 8, 10]
numbers.extend(even_numbers)
print(numbers) # [1, 2, 3, 4, 5, 6, 8, 10]
```

As you can see, the nested list is gone and it's just a list of numbers.

## insert()

To insert an element at a specific index in a list, you can use the `insert()` method. This method accepts two arguments: the index where you wish to insert the new item and the item you want to insert.

Here is an example of using the `insert()` method:

```python
numbers = [1, 2, 3, 4, 5]
numbers.insert(2, 2.5)
print(numbers) # [1, 2, 2.5, 3, 4, 5]
```

The following code will insert the number 2.5 at index 2 in the `numbers` list.

## remove()

If you want to remove an element from a list, you can use the `remove()` method. The `remove()` method takes the value of the element to remove as an argument:

```python
numbers = [10, 20, 30, 40, 50, 50]
numbers.remove(50)
print(numbers) # [10, 20, 30, 40, 50]
```

It is important to note that this method will only remove the first occurrence of an item. Not all of them:

```python
numbers = [10, 20, 30, 40, 50, 50, 50]
numbers.remove(50)
print(numbers) # [10, 20, 30, 40, 50, 50]
```

## pop()

To remove an element at a specific index in the list, you can use the `pop()` method like this:

```python
numbers = [1, 2, 3, 4, 5]
numbers.pop(1) # The number 2 is returned
```

If you don't specify an element for the pop method, then the last element is removed.

```python
numbers = [1, 2, 3, 4, 5]
numbers.pop() # The number 5 is returned
```

## clear()

If you need to empty the list, then you can use the `clear()` method like this:

```python
numbers = [1, 2, 3, 4, 5]
numbers.clear()
print(numbers) # []
```

## sort() and sorted()

The next method we will take a look at is the `sort()` method. This method is used to sort the elements in place. Here is an example of sorting a random list of numbers in place:

```python
numbers = [19, 2, 35, 1, 67, 41]
numbers.sort()
print(numbers) # [1, 2, 19, 35, 41, 67]
```

In contrast to the `sort()` method, there is the `sorted()` function which works for any iterable and returns a new sorted list instead of modifying the original list. For example:

```python
numbers = [19, 2, 35, 1, 67, 41]
sorted_numbers = sorted(numbers)
print(numbers) # [19, 2, 35, 1, 67, 41]
print(sorted_numbers) # [1, 2, 19, 35, 41, 67]
```

As a reminder, an iterable is a special type of object that you can loop over, allowing you to access each item one at a time. You'll learn more about how loops work in Python in a future lesson.

Both the `sort()` method and `sorted()` function accept optional `key` and `reverse` parameters. You will learn more about these optional parameters in a future lesson when you learn about tuples. You'll also learn more about other built-in functions like `sorted()` in future lessons.

## reverse()

The next method we will take a look at is the `reverse()` method. This method, will reverse a list of elements in place like this:

```python
numbers = [6, 5, 4, 3, 2, 1]
numbers.reverse()
print(numbers) # [1, 2, 3, 4, 5, 6]
```

## index()

The last method we will take a look at is the `index()` method. This is used to find the first index where an element can be found in a list. Here is an example of using the `index()` method to find the language `'Java'` in a `programming_languages` list:

```python
programming_languages = ['Rust', 'Java', 'Python', 'C++']
programming_languages.index('Java') # 1
```

If the element cannot be found, then Python throws a `ValueError`:

```python
programming_languages = ['Rust', 'Java', 'Python', 'C++']
programming_languages.index('JavaScript')
# Traceback (most recent call last):
#   File "<stdin>", line 1, in <module>
# ValueError: 'JavaScript' is not in list
```

There are a few more methods for Python lists, but this initial list of methods is a good place to start."""

MISSION_3 = """A tuple is a Python data type used to create an ordered sequence of values. Tuples can contain a mixed set of data types like this:

```python
developer = ('Alice', 34, 'Rust Developer')
```

Tuples are similar to lists, but while lists are a mutable data type, tuples are immutable. This means that the elements in a tuple cannot be changed once it's created.

If you try to update one of the items in the tuple, you will get a `TypeError`:

```python
programming_languages = ('Python', 'Java', 'C++', 'Rust')
programming_languages[0] = 'JavaScript'
# Traceback (most recent call last):
#   File "<stdin>", line 2, in <module>
# TypeError: 'tuple' object does not support item assignment
```

## Accessing Tuple Elements

To access an element from a tuple, you can use bracket notation and the index number:

```python
developer = ('Alice', 34, 'Rust Developer')
developer[1] # 34
```

If you need to access elements starting from the end of a tuple, then you can use negative indexing. Here is an example of using a negative index to access the second to last element in a tuple:

```python
numbers = (1, 2, 3, 4, 5)
numbers[-2] # 4
```

If you try to pass in an index number that exceeds or equals the length of the tuple, then you will receive an `IndexError` like this:

```python
numbers = (1, 2, 3, 4, 5)
numbers[7]
# Traceback (most recent call last):
#   File "<stdin>", line 2, in <module>
# IndexError: tuple index out of range
```

## The tuple() Constructor

Another way to create a tuple is by using the `tuple()` constructor like this:

```python
developer = 'Jessica'
tuple(developer) # ('J', 'e', 's', 's', 'i', 'c', 'a')
```

For the `tuple()` constructor, you can pass in different iterables like strings, lists and even other tuples.

## Checking If an Item Is in a Tuple

To check if an item is in a tuple, you can use the `in` keyword like this:

```python
programming_languages = ('Python', 'Java', 'C++', 'Rust')
'Rust' in programming_languages # True
'JavaScript' in programming_languages # False
```

## Unpacking Tuples

You can also unpack items from a tuple just like you did with lists:

```python
developer = ('Alice', 34, 'Rust Developer')
name, age, job = developer
print(name) # 'Alice'
print(age) # 34
print(job) # 'Rust Developer'
```

In this example, `name` has the value `'Alice'`, `age` has the value `34`, and `job` has the value `'Rust Developer'`.

If you need to collect any remaining elements from a tuple, you can use the asterisk (`*`) operator like this:

```python
developer = ('Alice', 34, 'Rust Developer')
name, *rest = developer
print(name) # 'Alice'
print(rest) # [34, 'Rust Developer']
```

Here, `name` has the value `'Alice'`, and `rest` is a list comprised of the number `34` and the string `'Rust Developer'`.

## Slicing Tuples

Just like with a list, you can use the slice operator on a tuple to extract a portion of it. Here is an example of extracting the items `'pie'` and `'cookies'` into a separate tuple:

```python
desserts = ('cake', 'pie', 'cookies', 'ice cream')
desserts[1:3] # ('pie', 'cookies')
```

Remember that the first number represents the starting index for the extraction while the second number represents the ending index. But note that the item at the ending index is not included in the extracted tuple.

## Removing Items From a Tuple

If you need to remove an item from a tuple, that isn't possible because tuples are immutable. So this example, will produce an error:

```python
developer = ('Jane Doe', 23, 'Python Developer')
del developer[1]
# Traceback (most recent call last):
#   File "<stdin>", line 2, in <module>
# TypeError: 'tuple' object doesn't support item deletion
```

## Lists or Tuples?

So when might you use a tuple over a list?

If you need a dynamic collection of elements where you can add, remove and update elements, then you should use a list. If you know that you are working with a fixed and immutable collection of data, then you should use a tuple.

In the next lesson, we will take a look at some common methods you will use when working with tuples."""

MISSION_4 = """In the previous lesson, you learned how to work with the tuple data type. In this lesson, you'll learn about some common methods you'll use when working with tuples.

## count()

The first method we will cover is `count()`. This method is used to determine how many times an item appears in a tuple. Here is an example of checking how many times the string `Rust` appears in a tuple named `programming_languages`:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')
programming_languages.count('Rust') # 2
```

Since `Rust` appears twice in the tuple, the `count()` method returns the number 2.

If the specified item in the `count()` function is not present at all in the tuple, then the return value is 0:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')
programming_languages.count('JavaScript') # 0
```

If no arguments are passed into the `count()` function, then Python raises a `TypeError`:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')
programming_languages.count()
# Traceback (most recent call last):
#   File "<stdin>", line 2, in <module>
# TypeError: tuple.count() takes exactly one argument (0 given)
```

## index()

The next method we will look at is the `index()` method. This method is used to find the index where a particular item is present in a tuple. Here is an example of using the `index()` method to find the index for the string `Java`:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')
programming_languages.index('Java') # 1
```

If the specified item cannot be found, then Python raises a `ValueError`:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')
programming_languages.index('JavaScript')
# Traceback (most recent call last):
#   File "<stdin>", line 2, in <module>
# ValueError: tuple.index(x): x not in tuple
```

Another thing you can do with the `index()` method is to pass in optional start and stop index arguments. Here is an example of passing in an optional start index:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust', 'Python')
programming_languages.index('Python', 3) # 5
```

In this example, we are specifying where to start searching for the string `Python`. By passing in the number 3 as the second argument to the `index()` function, we are specifying to start searching at index 3. Since `Python` appears twice in the tuple, the `index()` function will return index 5 instead of index 2 because of the use of the optional start index argument.

You can also pass in an optional stop index. Here is a modified example of specifying a start and stop index:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust', 'Python', 'JavaScript', 'Python')
programming_languages.index('Python', 2, 5) # 2
```

Now the result is index 2 because we are starting the search at index 2, and searching up to, but not including, index 5.

## sorted()

Another commonly used function used with tuples is the `sorted()` function. In a previous lesson you learned about the `sort()` method for lists. Well, the `sorted()` function can be used on any iterable including tuples. Here is an example of creating a new list of numbers using the `sorted()` function:

```python
numbers = (13, 2, 78, 3, 45, 67, 18, 7)
sorted(numbers) # [2, 3, 7, 13, 18, 45, 67, 78]
```

The `sorted()` function will always create a new list of the sorted values. This differs from the `sort()` method which sorts the elements of a list in place and does not return a new list.

If you need to customize the sorting behavior for an iterable, you can use the optional `reverse` and `key` arguments. Here is an example of using `key` argument to sort items in a tuple by length:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust', 'Python')
sorted(programming_languages, key=len)
# Result
# ['C++', 'Rust', 'Java', 'Rust', 'Python', 'Python']
```

If you want to create a new list of values in reverse order, then you can use the `reverse` argument like this:

```python
programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust', 'Python')
print(sorted(programming_languages, reverse=True))
# Result
# ['Rust', 'Rust', 'Python', 'Python', 'Java', 'C++']
```

Tuples are a common data type in Python. Understanding how to work with them, along with some helpful methods and functions, will help you write more efficient code."""

MISSION_5 = """Loops are used to repeat a block of code. In this lesson, you will learn how to work with different types of loops in Python.

## Using for Loops

The first loop we will go over is the `for` loop. Here is an example of using a `for` loop to iterate through a list and print each item to the console:

```python
programming_languages = ['Rust', 'Java', 'Python', 'C++']

for language in programming_languages:
    print(language)
```

The result would be:

```python
Rust
Java
Python
C++
```

Notice that the `print(language)` is indented inside of the loop. Without that indentation, you would get an `IndentationError`:

```python
# Traceback (most recent call last):
#   File "<stdin>", line 4, in <module>
# IndentationError: expected an indented block after 'for' statement on line 3
```

## Looping Through Other Iterables

You can also use a `for` loop to iterate through other iterables like a string. Here is an example of using a `for` loop to loop through the string `code` and print out each character:

```python
for char in 'code':
    print(char)
```

The result would be:

```python
c
o
d
e
```

## Nesting for Loops

You can nest `for` loops in Python. Here is an example of a nested `for` loop:

```python
categories = ['Fruit', 'Vegetable']
foods = ['Apple', 'Carrot', 'Banana']

for category in categories:
    for food in foods:
        print(category, food)
```

The outer loop will iterate through each category in the `categories` list. For each category, the inner loop will iterate through each food in the `foods` list. Here is the result that will be printed to the console:

```python
Fruit Apple
Fruit Carrot
Fruit Banana
Vegetable Apple
Vegetable Carrot
Vegetable Banana
```

## Using while Loops

Another type of loop you can use in Python is the `while` loop. This type of loop will repeat a block of code until the condition is `False`. Here is an example of using a `while` loop for a guessing game:

```python
secret_number = 3
guess = 0

while guess != secret_number:
    guess = int(input('Guess the number (1-5): '))
    if guess != secret_number:
        print('Wrong! Try again.')

print('You got it!')
```

In this example we have a `secret_number` variable with the value of 3 and an initial guess of 0. Then we use the `input` function to get input from the user, then convert the input string into an integer with the `int()` function, and assign it to the `guess` variable. If the user guesses correctly by inputting 3, the `while` loop is broken out of and the message `You got it!` is printed to the console. Otherwise, the message `Wrong! Try again.` is printed to the console, and the loop repeats, prompting the user to guess again.

Here's an example result:

```python
Guess the number (1-5): 2
Wrong! Try again.
Guess the number (1-5): 1
Wrong! Try again.
Guess the number (1-5): 3
You got it!
```

## Using break and continue

Python supports the `break` and `continue` statements. The `break` statement is used to stop the execution of a loop. Here is an example of using the `break` statement for a list of `developer_names`:

```python
developer_names = ['Jess', 'Naomi', 'Tom']

for developer in developer_names:
    if developer == 'Naomi':
        break
    print(developer)
```

In this example, we iterate through a list of `developer_names` and print each name to the console. If the name is equal to `Naomi`, then we break out of the loop. This results in only the name `Jess` being printed to the console.

The `continue` statement is used to skip the current iteration of a loop and move onto the next iteration. Let's modify the example from earlier to use the `continue` statement instead of `break`:

```python
developer_names = ['Jess', 'Naomi', 'Tom']

for developer in developer_names:
    if developer == 'Naomi':
        continue
    print(developer)
```

Now the result in the console will be different. The names `Jess` and `Tom` are printed because the `continue` statement skips the second iteration of the loop when `developer` is equal to `Naomi`, and does not print that name to the console.

## Adding an else Clause to a Loop

Both `for` and `while` loops can be combined with an `else` clause, which is executed only when the loop is not terminated by a `break` statement. Here is an example of using multiple `for` loops:

```python
words = ['sky', 'apple', 'rhythm', 'fly', 'orange']

for word in words:
    for letter in word:
        if letter.lower() in 'aeiou':
            print(f"'{word}' contains the vowel '{letter}'")
            break
    else:
        print(f"'{word}' has no vowels")
```

In this example we have a list of random words, and a `for` loop is used to loop through each word. Inside the outer `for` loop, we have another `for` loop to loop through each letter of each word. If the lowercase version of the letter is a vowel, we print the word followed by what vowels it contains, then break out of the inner loop. If the word contains no vowels, then we print a message indicating that. Here is what the result looks like in the console:

```python
'sky' has no vowels
'apple' contains the vowel 'a'
'rhythm' has no vowels
'fly' has no vowels
'orange' contains the vowel 'o'
```

Loops are very common in Python, so it's important to get comfortable with them. In the next few lessons, you will learn how to work with the `enumerate()` and `range()` functions in loops."""

MISSION_6 = """The `range()` function is used to generate a sequence of integers. Here is the basic syntax for the `range()` function:

```python
range(start, stop, step)
```

The required `stop` argument is an integer that represents the end point for the sequence of numbers being generated. Here is an example of using the `range()` function:

```python
for num in range(3):
    print(num)
```

The following code generates a sequence of numbers between 0 and 2. The integer 3 is not included because the `stop` argument is non-inclusive.

If a `start` argument is not specified, then the default is 0. Otherwise, you can use the optional `start` argument to start the sequence of integers at a integer other than 0. Here is an example of generating a sequence of integers between 1 and 4:

```python
for num in range(1, 5):
    print(num)
```

## The step Argument

By default the sequence of integers will increment by 1. But if you want to change that default, then you can use the optional `step` argument. Here is an example of generating a sequence of even integers between 2 and 10:

```python
for num in range(2, 11, 2):
    print(num)
```

As mentioned earlier, there is only one required argument for the `range()` function. If you don't provide any arguments to `range()`, then you'll get a `TypeError`:

```python
range()
# ERROR!
# Traceback (most recent call last):
#   File "<main.py>", line 1, in <module>
# TypeError: range expected at least 1 argument, got 0
```

It is important to note that the `range()` function only accepts integers as arguments, not floats. Remember that floats are numbers with decimal points like `3.4`. If you try to pass floats as arguments, you'll get a `TypeError`:

```python
range(3.4)
# ERROR!
# Traceback (most recent call last):
#   File "<main.py>", line 1, in <module>
# TypeError: 'float' object cannot be interpreted as an integer
```

## Counting Backwards

If you want to generate a sequence of integers in decrementing order, then you can use a negative integer for the `step` argument, like this:

```python
for num in range(40, 0, -10):
    print(num)
```

The following code prints the numbers 40, 30, 20, and 10 in that order to the console.

## From range() to a List

A `range` object is immutable, which means it cannot be changed after it is created. A list is mutable, so you can change its values. To generate a list of integers, pass a range to the `list()` constructor. The `list()` constructor converts an iterable into a list. Here is an example of generating a list of even integers between 2 and 10:

```python
numbers = list(range(2, 11, 2))
print(numbers) # [2, 4, 6, 8, 10]
```

The `range()` function is a very handy way to generate a sequence of integers in Python. Once you get the hang of it, you'll probably find yourself using it a lot in your Python programs."""

MISSION_7 = """In previous lessons you learned how to work with the `for` loop, which is used to repeat a block of code a set number of times. Here is an example of using a `for` loop to print each language from the `languages` list to the console:

```python
languages = ['Spanish', 'English', 'Russian', 'Chinese']

for language in languages:
    print(language)
```

But what if you wanted to keep track of the index for each element? Well, one option is to create an `index` variable and increment it by 1 for each iteration of the loop, like this:

```python
languages = ['Spanish', 'English', 'Russian', 'Chinese']

index = 0
for language in languages:
    print(f'Index {index} and language {language}')
    index += 1
```

## enumerate()

While that works, an easier way to do that is by using the `enumerate()` function. The `enumerate()` function keeps track of the index for an iterable and returns an enumerate object. If we pass the `languages` list to the `enumerate()` function and convert its returned value into a list with the `list()` function, it looks like this:

```python
languages = ['Spanish', 'English', 'Russian', 'Chinese']
list(enumerate(languages))
# [(0, 'Spanish'), (1, 'English'), (2, 'Russian'), (3, 'Chinese')]
```

Each entry in the enumerate object (now a list) is a tuple containing a count, followed by a value from the iterable passed to the `enumerate()` function.

Now, let's refactor the example from earlier to use the `enumerate()` function:

```python
languages = ['Spanish', 'English', 'Russian', 'Chinese']

for index, language in enumerate(languages):
    print(f'Index {index} and language {language}')
```

We unpack the count and value for each tuple in the enumerate object into variables named `index` and `language`, respectively. Finally, both those variables are used in an f-string that's printed to the console in each iteration of the loop.

```python
Index 0 and language Spanish
Index 1 and language English
Index 2 and language Russian
Index 3 and language Chinese
```

This removes the need for manually creating and updating an `index` variable.

The `enumerate()` function also accepts an optional `start` argument that specifies the starting value for the count. If this argument is omitted, then the count will begin at 0. Here is an example of using the optional `start` argument:

```python
languages = ['Spanish', 'English', 'Russian', 'Chinese']

for index, language in enumerate(languages, 1):
    print(f'Index {index} and language {language}')
```

And here is what the result will look like in the console:

```python
Index 1 and language Spanish
Index 2 and language English
Index 3 and language Russian
Index 4 and language Chinese
```

## zip()

So far we've only been iterating over one list. But what if you need to iterate over multiple iterables in parallel? Well, you can use the `zip()` function for that, which combines lists into pairs of elements and returns an iterator of tuples. If we pass a list of `developers` and `ids` to the `zip()` function and convert its returned value into a list with the `list()` function, here's what it looks like:

```python
developers = ['Naomi', 'Dario', 'Jessica', 'Tom']
ids = [1, 2, 3, 4]

list(zip(developers, ids))
# [('Naomi', 1), ('Dario', 2), ('Jessica', 3), ('Tom', 4)]
```

And here's an example of using the `zip()` function with a `for` loop to iterate over `developers` and `ids`:

```python
developers = ['Naomi', 'Dario', 'Jessica', 'Tom']
ids = [1, 2, 3, 4]

for name, dev_id in zip(developers, ids):
    print(f'Name: {name}')
    print(f'ID: {dev_id}')
```

In this example, `zip()` combines the two lists into pairs of elements and returns an iterator of tuples. The `for` loop then unpacks each tuple into `name` and `dev_id`. Finally, for each print statement, we are printing each `name` and `dev_id` from the `ids` and `developers` lists respectively. Here is what the result looks like in the console:

```python
Name: Naomi
ID: 1
Name: Dario
ID: 2
Name: Jessica
ID: 3
Name: Tom
ID: 4
```

The `enumerate()` and `zip()` functions are very powerful, and when combined with loops, can make your code much more concise."""

MISSION_8 = """For the past few lessons, you have been getting comfortable working with loops like this:

```python
even_numbers = []

for num in range(21):
    if num % 2 == 0:
        even_numbers.append(num)

print(even_numbers)
```

This example creates a new empty list called `even_numbers` and loops through a sequence of numbers between 0 and 20. Inside the loop, there's a condition that checks if the current number has a remainder of 0 when divided by 2. This is used to determine if the number is even. If the condition is `True`, then the current `num` is appended at the end of the `even_numbers` list. Finally, we print the `even_numbers` list to the console.

## What Is List Comprehension?

While this code works, there is a more concise way to write this that uses list comprehension instead. List comprehension allows you to create a new list in a single line by combining a loop and condition directly within square brackets. This makes the code shorter and often easier to read. Here is the refactored example from earlier using square brackets:

```python
even_numbers = [num for num in range(21) if num % 2 == 0]
print(even_numbers)
```

In this refactored example, the `even_numbers` list is created using a single line of code. The list comprehension loops through numbers from 0 to 20, and includes only those that are divisible by 2. This approach is more compact and eliminates the need for a separate loop and conditional block.

## Using Conditional Expressions in List Comprehensions

Let's take a look at another example so we can better understand how list comprehension works:

```python
numbers = [1, 2, 3, 4, 5]
result = [(num, 'Even') if num % 2 == 0 else (num, 'Odd') for num in numbers]
print(result)
```

In this example, we have a list of numbers and want to create a new list of tuples indicating which numbers are even or odd. In the first part of the list comprehension, we use an `if` statement to check if the number is evenly divisible by 2. If so, then the result is a tuple of that number followed by the word `Even`. Otherwise, the result is a tuple with the number followed by the word `Odd`. Here is what the result looks like printed in the console:

```python
[(1, 'Odd'), (2, 'Even'), (3, 'Odd'), (4, 'Even'), (5, 'Odd')]
```

## Filtering Lists with filter()

Another way to create a list starting from an existing iterable is the `filter()` function. Here is an example of creating a new list of just words longer than four characters:

```python
words = ['tree', 'sky', 'mountain', 'river', 'cloud', 'sun']

def is_long_word(word):
    return len(word) > 4

long_words = list(filter(is_long_word, words))
print(long_words) # ['mountain', 'river', 'cloud']
```

The `filter()` function is used to select elements from an iterable that meet a specific condition. The `filter()` function accepts a function and an iterable for its arguments. In this example, we are passing in an `is_long_word` function into the `filter()` function to check if the current word count is greater than 4. All words that have a character count greater than 4 are added into a new list and assigned to the `long_words` variable.

## Transforming Lists with map()

Aside from the `filter()` function, there are a few more functions that are helpful when working with lists. Another function to be aware of is the `map()` function, which takes an iterable and applies a function to each of its elements. Here is an example of using the `map()` function to convert a list of temperatures from Celsius to Fahrenheit:

```python
celsius = [0, 10, 20, 30, 40]

def to_fahrenheit(temp):
    return (temp * 9/5) + 32

fahrenheit = list(map(to_fahrenheit, celsius))
print(fahrenheit) # [32.0, 50.0, 68.0, 86.0, 104.0]
```

Just like the `filter()` function, `map()` accepts a function and an iterable for its arguments. The `to_fahrenheit` function takes a temperature and converts it from Celsius to Fahrenheit.

## Adding Up Values with sum()

The last function we will look at is the `sum()` function. This function is used to get the sum from an iterable like a list or tuple. Here is an example of using the `sum()` function:

```python
numbers = [5, 10, 15, 20]
total = sum(numbers)
print(total) # Result: 50
```

You can also pass in an optional `start` argument which sets the initial value for the summation. Here is an updated example using the `start` argument as a positional argument:

```python
numbers = [5, 10, 15, 20]
total = sum(numbers, 10) # positional argument
print(total) # 60
```

You can also choose to use the `start` argument as a keyword argument like this instead:

```python
numbers = [5, 10, 15, 20]
total = sum(numbers, start=10) # keyword argument
print(total) # 60
```

Both versions will produce the same result, but the keyword argument is a little more explicit.

List comprehension as well as other functions like `map()`, `filter()`, and `sum()` might seem a little confusing at first. But with enough practice and time, you will start to feel more comfortable using them in your Python programs."""

MISSION_9 = """Throughout the previous lessons, you have been used to defining functions by using the `def` keyword like this:

```python
def square(num):
    return num ** 2

print(square(4)) # 16
```

But when it comes to working with high order functions like `map()` and `filter()`, you can use an anonymous inline function. This is where lambda functions come in.

Here's what the `square()` function looks like when refactored into a lambda function:

```python
lambda num: num ** 2
```

As mentioned earlier, lambda functions are anonymous, so this function no longer has the name `square` associated with it. Lambda functions are great when you need to use them in higher order functions like this:

```python
numbers = [1, 2, 3, 4, 5]
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))
print(even_numbers) # [2, 4]
```

In this example, we have a list of numbers and want to create a new list of even numbers. So we pass in a lambda function as one of the arguments to the `filter()` function to get a new list containing the numbers 2 and 4.

## Lambda Best Practices

When working with lambda functions it is important to be aware of best practices. For example, it is not a good practice to assign a lambda function to a variable like this:

```python
numbers = [1, 2, 3, 4, 5]
square = lambda x: x ** 2
squared_numbers = list(map(square, numbers))
print(squared_numbers) # [1, 4, 9, 16, 25]
```

This defeats the purpose of using anonymous functions. In this case, you should use a regular function, like this:

```python
numbers = [1, 2, 3, 4, 5]

def square(x):
    return x ** 2

squared_numbers = list(map(square, numbers))
print(squared_numbers) # [1, 4, 9, 16, 25]
```

Also, you should avoid creating lambda functions that are difficult to read or unnecessarily complicated, like this:

```python
result = (lambda x: (x**2 + 2*x - 1) if x > 0 else (x**3 - x + 4))(3)
print(result) # 14
```

While this function runs fine and produces the correct result of 14, it is not easy to read or look at. In this case, it would be better to create a separate function with an if/else statement, and then call that function:

```python
def calculate_expression(x):
    if x > 0:
        return x**2 + 2*x - 1
    else:
        return x**3 - x + 4

print(calculate_expression(3)) # 14
```

Both regular functions and lambda functions have their use cases in Python programs. If you are dealing with a single inline expressions, then you might consider using a lambda function. Otherwise, using a regular function would be the way to go."""

# (title, explanation, xp_reward)
LESSONS = [
    ("Mission 1: What Are Lists and How Do They Work?", MISSION_1, 30),
    ("Mission 2: What Are Some Common Methods Used for Lists?", MISSION_2, 30),
    ("Mission 3: What Are Tuples and How Do They Work?", MISSION_3, 30),
    ("Mission 4: What Are Some Common Methods for Tuples?", MISSION_4, 30),
    ("Mission 5: How Do Loops Work?", MISSION_5, 30),
    ("Mission 6: What Are Ranges and How Can You Use Them in a Loop?", MISSION_6, 30),
    ("Mission 7: What Are the Enumerate and Zip Functions and How Do They Work?", MISSION_7, 30),
    ("Mission 8: What Are List Comprehensions and What Are Some Useful Functions to Work With Lists?", MISSION_8, 30),
    ("Mission 9: What Are Lambda Functions and How Do They Work?", MISSION_9, 30),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS)
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Lists", "easy", [
        dict(type="multiple_choice", prompt="Which of the following is true about lists?",
             options=["They are two-based indexed.", "They are zero-based indexed.",
                      "They are only used inside of classes.", "They are rarely used in Python programs."],
             answer="They are zero-based indexed.",
             explanation="Lists use zero-based indexing — the first element sits at index 0.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which of the following is the correct way to access the second element in the list?\n\ncities = ['Los Angeles', 'London', 'Tokyo']",
             code="cities = ['Los Angeles', 'London', 'Tokyo']",
             options=["cities[1]", "cities[2]", "cities[0]", "cities[-1]"],
             answer="cities[1]",
             explanation="Indexing starts at 0, so the second element is at index 1 ('London').", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which of the following is the correct way to access the second element from the end?\n\nnumbers = [1, 2, 3, 4, 5, 6]",
             code="numbers = [1, 2, 3, 4, 5, 6]",
             options=["numbers[-5]", "numbers[2]", "numbers[0]", "numbers[-2]"],
             answer="numbers[-2]",
             explanation="Negative indexing counts from the end: -1 is the last element and -2 is the second from the end (5).", xp=50, coins=10),
    ]),
    ("Mission 2 Quiz: List Methods", "easy", [
        dict(type="multiple_choice",
             prompt="Which of the following examples will correctly insert the number 2.5 at index 2 in the numbers list?",
             options=["numbers = [1, 2, 3, 4, 5]\nnumbers.insertInto(2.5, 2)",
                      "numbers = [1, 2, 3, 4, 5]\nnumbers.insert(2, 2.5)",
                      "numbers = [1, 2, 3, 4, 5]\nnumbers.insertInto(2, 2.5)",
                      "numbers = [1, 2, 3, 4, 5]\nnumbers.insert(2.5, 2)"],
             answer="numbers = [1, 2, 3, 4, 5]\nnumbers.insert(2, 2.5)",
             explanation="insert() takes the index first and the item second: numbers.insert(2, 2.5).", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Which of the following methods will reverse a list of elements in place?",
             options=["reverse()", "reversing()", "reversedList()", "reversingList()"],
             answer="reverse()",
             explanation="The reverse() method reverses a list in place.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Which of the following is NOT a list method?",
             options=["pop()", "clear()", "splice()", "append()"],
             answer="splice()",
             explanation="Python lists have pop(), clear() and append(), but there is no splice() method.", xp=50, coins=10),
    ]),
    ("Mission 3 Quiz: Tuples", "easy", [
        dict(type="multiple_choice",
             prompt="What will be output to the console?\n\ndeveloper = ('Alice', 34, 'Rust Developer')\nprint(developer[1]) # ?",
             code="developer = ('Alice', 34, 'Rust Developer')\nprint(developer[1]) # ?",
             options=["'Rust Developer'", "IndexError", "34", "'Alice'"],
             answer="34",
             explanation="Index 1 is the second element of the tuple, which is 34.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What will be the result for the following code?\n\ndesserts = ('cake', 'pie', 'cookies', 'ice cream')\ndesserts[1:3]",
             code="desserts = ('cake', 'pie', 'cookies', 'ice cream')\ndesserts[1:3]",
             options=["('cookies', 'ice cream')", "('cake', 'pie')", "('pie', 'cookies')", "('pie', 'ice cream')"],
             answer="('pie', 'cookies')",
             explanation="The slice starts at index 1 and stops before index 3, giving ('pie', 'cookies').", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="What will be the result for the following code?\n\ndeveloper = (\"Jane Doe\", 23, \"Python Developer\")\ndel developer[1]",
             code="developer = (\"Jane Doe\", 23, \"Python Developer\")\ndel developer[1]",
             options=["The first item will be deleted.", "You will get a TypeError.",
                      "You will get an IndexError.", "The second item will be deleted."],
             answer="You will get a TypeError.",
             explanation="Tuples are immutable, so deleting an item raises a TypeError.", xp=50, coins=10),
    ]),
    ("Mission 4 Quiz: Tuple Methods", "easy", [
        dict(type="multiple_choice",
             prompt="What will the following code return?\n\nprogramming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')\nprogramming_languages.count('Rust')",
             code="programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')\nprogramming_languages.count('Rust')",
             options=["2", "1", "0", "3"],
             answer="2",
             explanation="'Rust' appears twice in the tuple, so count() returns 2.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What will be the result for the following code?\n\nprogramming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')\nprogramming_languages.index('JavaScript')",
             code="programming_languages = ('Rust', 'Java', 'Python', 'C++', 'Rust')\nprogramming_languages.index('JavaScript')",
             options=["IndexError", "RangeError", "ValueError", "SyntaxError"],
             answer="ValueError",
             explanation="If the item can't be found, index() raises a ValueError.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="Which of the following functions is used to return a new list of sorted results from an iterable?",
             options=["sorts()", "sorting()", "sort()", "sorted()"],
             answer="sorted()",
             explanation="sorted() works on any iterable and always returns a new sorted list.", xp=40, coins=10),
    ]),
    ("Mission 5 Quiz: Loops", "easy", [
        dict(type="multiple_choice",
             prompt="What will the following code print to the console?\n\nprogramming_languages = ['Rust', 'Java', 'Python', 'C++']\nfor language in programming_languages:\n    print(language)",
             code="programming_languages = ['Rust', 'Java', 'Python', 'C++']\nfor language in programming_languages:\n    print(language)",
             options=["Rust\nJava\nPython\nC++", "Rust\nPython\nC++", "Rust\nJava", "Rust\nPython\nJava\nC++"],
             answer="Rust\nJava\nPython\nC++",
             explanation="The for loop visits every item in the list in order and prints each one.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Which of the following loops is used to repeat a block of code until a condition is False?",
             options=["list", "while", "continue", "break"],
             answer="while",
             explanation="A while loop keeps repeating its block for as long as its condition stays True.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Which of the following is used to stop the execution of a loop?",
             options=["stop", "end", "break", "halt"],
             answer="break",
             explanation="The break statement immediately stops the loop.", xp=40, coins=10),
    ]),
    ("Mission 6 Quiz: The range() Function", "easy", [
        dict(type="multiple_choice", prompt="What is the range() function used for?",
             options=["To generate a list of lists.", "To generate list of strings.",
                      "To generate a sequence of integers.", "To generate a list of characters."],
             answer="To generate a sequence of integers.",
             explanation="range() generates a sequence of integers, which you can loop over or convert with list().", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Which of the following is the only required argument needed for the range() function?",
             options=["stop", "start", "step", "index"],
             answer="stop",
             explanation="Only stop is required. start defaults to 0 and step defaults to 1.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which of the following errors will be returned from the following code?\n\nrange()",
             code="range()",
             options=["IndexError", "RangeError", "TypeError", "SyntaxError"],
             answer="TypeError",
             explanation="Calling range() with no arguments raises a TypeError: it expected at least 1 argument, got 0.", xp=50, coins=10),
    ]),
    ("Mission 7 Quiz: enumerate() and zip()", "easy", [
        dict(type="multiple_choice", prompt="What does the enumerate() function do?",
             options=["It is used to print the memory addresses for each element in a list.",
                      "It is used to create tuples and sets from lists and return an enumerate object.",
                      "It is used to keep track of the index of an iterable and return an enumerate object.",
                      "It is used to speed up the performance for your Python applications."],
             answer="It is used to keep track of the index of an iterable and return an enumerate object.",
             explanation="enumerate() pairs each value of an iterable with its count/index, so you don't need a manual index variable.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Which of the following optional arguments in the enumerate() function specifies the starting value for the count?",
             options=["set", "position", "start", "count"],
             answer="start",
             explanation="enumerate(iterable, start) — the optional start argument sets where the count begins.", xp=40, coins=10),
        dict(type="multiple_choice", prompt="What does the zip() function do?",
             options=["It is used to iterate over multiple iterables in parallel.",
                      "It is used to create zip files.",
                      "It is used to break out of a nested loop.",
                      "It is used to create an iterable that saves memory starting from a list."],
             answer="It is used to iterate over multiple iterables in parallel.",
             explanation="zip() combines iterables into pairs (tuples) so you can loop over them together.", xp=40, coins=10),
    ]),
    ("Mission 8 Quiz: List Comprehensions, map(), filter() and sum()", "medium", [
        dict(type="multiple_choice", prompt="Which of the following is the correct way to use list comprehension?",
             options=["[while for loop num in range(21)]", "[num for num in range(21) if num % 2 == 0]",
                      "[num for num]", "[for num in range(21) if num % 2 == 0]"],
             answer="[num for num in range(21) if num % 2 == 0]",
             explanation="A list comprehension puts the expression first, then the for loop, then an optional if condition, all inside square brackets.", xp=50, coins=10),
        dict(type="multiple_choice", prompt="Which of the following functions takes an iterable and applies a function to each of its elements?",
             options=["memoryview", "map", "max", "min"],
             answer="map",
             explanation="map() applies a function to every element of an iterable.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What will be printed to the console?\n\nnumbers = [5, 10, 15, 20]\ntotal = sum(numbers, start=10)\nprint(total) # ?",
             code="numbers = [5, 10, 15, 20]\ntotal = sum(numbers, start=10)\nprint(total) # ?",
             options=["60", "50", "40", "70"],
             answer="60",
             explanation="The numbers add up to 50, and the start value of 10 is added on top: 60.", xp=50, coins=10),
    ]),
    ("Mission 9 Quiz: Lambda Functions", "medium", [
        dict(type="multiple_choice", prompt="Which of the following is the best use case for a lambda function?",
             options=["Defining a function with multiple lines and conditional logic.",
                      "Creating a reusable function across multiple modules.",
                      "Writing a small function for use inside a map() or filter() call.",
                      "Creating a function with a descriptive name for clarity."],
             answer="Writing a small function for use inside a map() or filter() call.",
             explanation="Lambda functions shine as small, anonymous, inline functions passed into higher-order functions like map() and filter().", xp=40, coins=10),
        dict(type="multiple_choice", prompt="Why is it generally considered bad practice to assign a lambda function to a variable?",
             options=["It results in syntax errors.", "It defeats the purpose of using an anonymous function.",
                      "Lambda functions are slower than regular functions.", "Python does not allow this in most versions."],
             answer="It defeats the purpose of using an anonymous function.",
             explanation="A lambda is meant to be anonymous. If you're going to give it a name, a regular def function is the better choice.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="What is the primary disadvantage of using a complex lambda function like the one shown below?\n\nresult = (lambda x: (x**2 + 2*x - 1) if x > 0 else (x**3 - x + 4))(3)",
             code="result = (lambda x: (x**2 + 2*x - 1) if x > 0 else (x**3 - x + 4))(3)",
             options=["It makes the code more readable.", "It could lead to unexpected behavior due to ambiguity.",
                      "It is harder to understand and maintain.", "It requires too many resources to execute."],
             answer="It is harder to understand and maintain.",
             explanation="The code runs fine and gives the right answer (14), but a long one-line lambda is hard to read. A separate function with if/else is clearer.", xp=50, coins=10),
    ]),
]


def install(db, order_index=6, shift_others=False):
    """Creates the Loops and Sequence Village world + its 9 missions + 9 quizzes.

    order_index   where the village sits on the world map (6 = right after
                  Function and Scope Village).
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
