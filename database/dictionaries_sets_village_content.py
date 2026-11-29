"""Dictionaries and Sets Village — world, missions and quizzes.

Content comes straight from MISSIONS.docx (3 missions: dictionaries, looping
over dictionaries, and sets). The docx doesn't mark the correct answers, so
they were filled in from the lesson text itself, the same way
loops_sequence_village_content.py did.

This module is the single source of truth. It is used by:
  * database/seed.py                              -> fresh installs (wipes + reseeds everything)
  * database/add_dictionaries_sets_village.py     -> adds it to an EXISTING database without
                                                      touching any student progress
"""
import json

SLUG = "dictionaries-sets-village"

WORLD = dict(
    name="Dictionaries and Sets Village",
    slug=SLUG,
    topic="dictionaries_sets",
    description="A frost-wreathed village of cloud houses, crystal spires and wind-driven machinery floating above the sky — 3 missions on dictionaries, looping over key-value pairs, and sets.",
    boss_name="Aethryn, the Keyed Serpent",
    boss_description=(
        "A frost-scaled sky dragon coiled into an endless figure-eight, its body inscribed with half-written "
        "dictionaries and set operations. Every missing key and every duplicate value feeds another coil. "
        "Only a firm grip on key-value pairs, unique elements and set operators can unravel it."
    ),
    boss_xp_reward=300,
    boss_coin_reward=120,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """In Python, dictionaries are built-in data structures that store collections of key-value pairs. They work very similarly to real dictionaries, where you search for a word to find its corresponding meaning.

With Python dictionaries, you use a key to find its corresponding value. You should use dictionaries when you need to associate values to unique keys. This is helpful when you need to find a value fast based on the key, and when you need to represent structured data.

## The Dictionary Syntax

This is the general syntax of a Python dictionary:

```python
dictionary = {
    key1: value1,
    key2: value2
}
```

First, we find the variable that holds the dictionary. You don't necessarily need to assign the dictionary to a variable, but it's very common to do this to keep it in memory and use it later in the code.

Then that's followed by curly braces, which are sometimes called curly brackets. And within the curly braces, there are key-value pairs.

Each key is associated with a value, so you can use the key to access that value. After each value, except the last one, there's a comma to separate the different key-value pairs. Keys must be unique in the dictionary, and they must be an immutable data type. However, the values can be repeated, and they can be of any data type.

## Creating a Dictionary

Here we have an example of a dictionary that stores information about a Margherita pizza recipe:

```python
pizza = {
    'name': 'Margherita Pizza',
    'price': 8.9,
    'calories_per_slice': 250,
    'toppings': ['mozzarella', 'basil']
}
```

The dictionary is assigned to the `pizza` variable. It has four key-value pairs: `name`, `price`, `calories_per_slice`, and `toppings`.

Another alternative would be using the `dict()` constructor, which builds the dictionary from a sequence of key-value pairs.

This would be the equivalent syntax for our pizza example. We pass a list of tuples as argument to the `dict()` constructor. These tuples contain the key as the first element and the value as the second element.

```python
pizza = dict([('name', 'Margherita Pizza'), ('price', 8.9), ('calories_per_slice', 250), ('toppings', ['mozzarella', 'basil'])])
```

## Accessing Dictionary Values

To access the value of a key-value pair, you can use this syntax, known as bracket notation. It's the name of the variable that holds the dictionary, followed by square brackets, and the key you want to access within the square brackets:

```python
dictionary[key]
```

In our pizza example, if you want to access the value of `name`, you would write the name of the variable, `pizza`, followed by square brackets, and the key, `name`, within quotes:

```python
pizza['name']
```

This will evaluate to:

```python
'Margherita Pizza'
```

## Updating Dictionary Values

To update a value, you just need to add the assignment operator, followed by the new value.

If the key doesn't exist in the dictionary, a new key-value pair will be created. In recent versions of Python, dictionaries preserve the order of insertion. This is helpful when you need to iterate over the dictionary:

```python
pizza['name'] = 'Margherita'
```

Now the value of the key `name` is `'Margherita'`:

```python
print(pizza['name']) # 'Margherita'
```

## Dictionary Methods

Dictionaries also have helpful methods to perform common operations.

The `.get()` method retrieves the value associated with a key. It's similar to the bracket notation that we just used, but its advantage is that you can set a default value, so you won't get an error if the key doesn't exist:

```python
dictionary.get(key, default)
```

In this example, if the `toppings` key doesn't exist, it will return an empty list, which is the default value that we are passing here as the second argument. But if `toppings` does exist, it will return that value:

```python
pizza.get('toppings', []) # ['mozzarella', 'basil']
```

The `.keys()` and `.values()` methods return a view object with all the keys and values in the dictionary, respectively:

```python
pizza.keys()
# dict_keys(['name', 'price', 'calories_per_slice'])

pizza.values()
# dict_values(['Margherita Pizza', 8.9, 250])
```

A view object is just a way to see the content of a dictionary without creating a separate copy of the data.

The `.items()` method returns a view object with all the key-value pairs in the dictionary, including both the keys and the values:

```python
pizza.items()
# dict_items([('name', 'Margherita Pizza'), ('price', 8.9), ('calories_per_slice', 250)])
```

The `.clear()` method removes all the key-value pairs from the dictionary:

```python
pizza.clear()
```

The `.pop()` method removes the key-value pair with the key that you specify as the first argument and returns its value. If the key doesn't exist, it returns the default value that you specify as the second argument. If the key doesn't exist and you don't pass a default value, a `KeyError` is raised:

```python
pizza.pop('price', 10)
pizza.pop('total_price') # KeyError
```

In Python 3.7 and more recent versions, the `.popitem()` method removes the last inserted item:

```python
pizza.popitem()
```

And finally, the `.update()` method updates the key-value pairs with the key-value pairs of another dictionary. If they have keys in common, their values are overwritten.

In this example, we are updating the `pizza` dictionary. The `price` key exists in both of them, so its value will be replaced with `15`.

But `total_time` is new, so it will be added to the `pizza` dictionary as a new key-value pair:

```python
pizza.update({ 'price': 15, 'total_time': 25 })
```

This is the new dictionary with the updated `price` and the new `total_time`. Notice how the price is now `15` and `total_time` is a new key-value pair:

```python
{
    'name': 'Margherita Pizza',
    'price': 15,
    'calories_per_slice': 250,
    'toppings': ['mozzarella', 'basil'],
    'total_time': 25
}
```

These are some of the most commonly used dictionary methods, but there are many more. Choosing the right one can be helpful for performing complex operations efficiently.
"""

MISSION_2 = """You can loop over a dictionary if you need to access and process its key-value pairs. This is helpful for updating their values or applying some logic to them.

Let's take a look at some of the techniques you can use.

Let's say that we have a `products` dictionary that associates every product with its price:

```python
products = {
    'Laptop': 990,
    'Smartphone': 600,
    'Tablet': 250,
    'Headphones': 70,
}
```

If we want to offer a 20% discount on all our products, we can loop over all the key-value pairs and modify the prices.

The `.values()`, `.keys()`, and `.items()` methods are essential for these techniques. We covered them briefly in a previous lesson.

They return a view object with the values, keys, and key-value pairs of the dictionary. You can use these view objects in `for` loops to iterate over the elements.

## Looping Over Values

For example, you can iterate over all the values of the dictionary like this.

You write `for`, the loop variable (`price` in this case), `products.values()` to get all the values of the `products` dictionary, a colon, and then the body of the loop, where you can apply any logic to the values. In this case, we are printing them.

The loop variable will take each one of the values, one per iteration:

```python
for price in products.values():
    print(price)
```

And here is the output. As you can see, each value is printed to the console, one by one:

```python
990
600
250
70
```

## Looping Over Keys

This works exactly the same for `.keys()` if you need to iterate over the keys of a dictionary. You just need to iterate over `products.keys()` or `products` directly, and assign a descriptive name for the loop variable:

```python
for product in products.keys():
    print(product)

# Or
for product in products:
    print(product)
```

This is the output. Each key is printed to the console, one at a time:

```python
Laptop
Smartphone
Tablet
Headphones
```

## Looping Over Key-Value Pairs

And this works exactly the same for key-value pairs if you need to iterate over the keys and their corresponding values simultaneously. You just need to iterate over `products.items()`:

```python
for product in products.items():
    print(product)
```

This is the output. Now you get individual tuples with the keys and their corresponding values:

```python
('Laptop', 990)
('Smartphone', 600)
('Tablet', 250)
('Headphones', 70)
```

If you want to store the key and the value in separate loop variables, you just need to define them and separate them with a comma. Then, you can use them in the body of the loop.

Here, we are defining a `product` loop variable and a `price` loop variable. Each one will hold its corresponding value. It's important to define them in order – the key first, and then the value:

```python
for product, price in products.items():
    print(product, price)
```

This is the output. We are printing them side by side, but you can use these values as you need them in your code.

```python
Laptop 990
Smartphone 600
Tablet 250
Headphones 70
```

## Applying Changes to Every Value in a Key-Value Pair

Now that you know more about this, we can go back to our initial example. If we want to offer a 20% discount, we would multiply each price by `0.8` and reassign it as the value of that product key.

We could also round the result down if we want to work with integers:

```python
products = {
    'Laptop': 990,
    'Smartphone': 600,
    'Tablet': 250,
    'Headphones': 70,
}

for product, price in products.items():
    products[product] = round(price * 0.8)

print(products)
```

Then, if we print the dictionary, we would get these key-value pairs with the discounted prices:

```python
{
    'Laptop': 792,
    'Smartphone': 480,
    'Tablet': 200,
    'Headphones': 56
}
```

## Using enumerate() to Track a Counter

And finally, if you need to iterate over the key-value pairs while keeping track of a counter, you can call the `enumerate()` function. This counter essentially acts as a sort of "index" or "count" for that element within the loop.

The function returns an `enumerate` object, which assigns an integer to each key-value pair, like a counter. You can start the counter from any number, but by default, it starts from `0`.

Here, we are iterating over the keys of the `products` dictionary:

```python
for product in enumerate(products):
    print(product)
```

But the `enumerate()` function also assigns an integer to each key, so we get tuples with the integer and the key.

Here is the output:

```python
(0, 'Laptop')
(1, 'Smartphone')
(2, 'Tablet')
(3, 'Headphones')
```

If you need to, you can assign these values to separate loop variables. Here, we have two loop variables (`index` and `product`). This is what you will commonly see and use when you work with `enumerate()`:

```python
for index, product in enumerate(products):
    print(index, product)
```

## Using enumerate() with Values and Items

If you need to iterate over the values, you can replace `products` by `products.values()`:

```python
for price in enumerate(products.values()):
    print(price)
```

The output will have the index and the price in each tuple:

```python
(0, 990)
(1, 600)
(2, 250)
(3, 70)
```

You can assign them to separate loop variables as well:

```python
for index, price in enumerate(products.values()):
    print(index, price)
```

This will be the output. You can use them as you need to in your code:

```python
0 990
1 600
2 250
3 70
```

And with `products.items()`, you can get the entire key-value pair in addition to the "index" or "counter":

```python
for index, product in enumerate(products.items()):
    print(index, product)
```

In this example, we get the index followed by a tuple that contains the key and the value of the corresponding key-value pair:

```python
0 ('Laptop', 990)
1 ('Smartphone', 600)
2 ('Tablet', 250)
3 ('Headphones', 70)
```

## Customizing the Starting Count

To customize the initial value of the count, you can pass a second argument to `enumerate()`. For example, here we are starting the count from `1`:

```python
for index, product in enumerate(products.items(), 1):
    print(index, product)
```

You can see this change in the output. Now the first integer is `1` instead of `0`:

```python
1 ('Laptop', 990)
2 ('Smartphone', 600)
3 ('Tablet', 250)
4 ('Headphones', 70)
```

This works with any variation we've seen so far. You just need to pass the initial number as the second argument.

There are many techniques to loop over a dictionary. These are some common ways, and you'll need to choose the best one for your project.
"""

MISSION_3 = """## What Are Sets?

Sets are one of Python's built-in data structures. One of the core characteristics of sets is that they don't store duplicate values. If you try to add a duplicate value to a set, only one of them will be stored.

Sets are mutable and unordered, which means that their elements are not stored in any specific order, so you cannot use indices or keys to access them. They can only contain values of immutable data types like numbers, strings, and tuples. And they support mathematical set operations, including union, intersection, difference, and symmetric difference.

## Creating a Set

To define a set, you just need to write its elements within curly braces and separate them with commas. This is an example of a set of numbers:

```python
my_set = {1, 2, 3, 4, 5}
```

One quirk of working with sets is that, if you ever need to define an empty set, you must use the `set()` function. If you just write empty curly braces, like `{}`, Python will automatically create a dictionary.

```python
set() # Set
{}    # Dictionary
```

## Adding Elements to a Set

You can add an element to a set with the `.add()` method, and pass in the new element as argument:

```python
my_set.add(6)
```

In our example, the new set would be:

```python
{1, 2, 3, 4, 5, 6}
```

If you try to add an element that is already in the set, only one will be kept. In this case, we already have the number `5` in the set:

```python
my_set.add(5)
```

So the set will not change:

```python
{1, 2, 3, 4, 5, 6}
```

## Removing Elements From a Set

To remove an element from the set, you have two options. You can either use the `.remove()` method or the `.discard()` method, and pass in the element that you want to remove as argument.

The `.remove()` method will raise a `KeyError` if the element is not found, while the `.discard()` method will not:

```python
my_set.remove(4)
my_set.discard(4)
```

The `.clear()` method removes all the elements from the set:

```python
my_set.clear()
```

## Comparing Sets

Python sets also have powerful methods that perform common mathematical set operations.

The `.issubset()` and the `.issuperset()` methods check if a set is a subset or superset of another set, respectively.

Here, we are checking if `your_set` is a subset of `my_set`, which is `False` because not all the elements of `your_set` are in `my_set`.

We are also checking if `my_set` is a superset of `your_set`. This is also `False` because `my_set` does not have all the elements of `your_set`:

```python
my_set = {1, 2, 3, 4, 5}
your_set = {2, 3, 4, 6}

print(your_set.issubset(my_set)) # False
print(my_set.issuperset(your_set)) # False
```

The `.isdisjoint()` method checks if two sets are disjoint, which means they don't have any elements in common. In this case, that's `False` because `my_set` and `your_set` do have common elements – 2, 3, and 4:

```python
print(my_set.isdisjoint(your_set)) # False
```

## Using Set Operators

The union operator `|` returns a new set with all the elements from both sets:

```python
my_set | your_set # {1, 2, 3, 4, 5, 6}
```

The intersection operator `&` returns a new set with only the elements that the sets have in common:

```python
my_set & your_set # {2, 3, 4}
```

The difference operator `-` returns a new set with the elements of the first set that are not in the other sets. In this example, the numbers 1 and 5 are in `my_set` but NOT in `your_set`:

```python
my_set - your_set # {1, 5}
```

The symmetric difference operator `^` returns a new set with the elements that are either in the first or the second set, but not both. In this case, 1 and 5 are in `my_set` but not in `your_set`, so they are included. And the number 6 is in `your_set` but not in `my_set`, so it's included as well:

```python
my_set ^ your_set # {1, 5, 6}
```

Each one of these operators also has its corresponding compound assignment operator if you add the equal sign next to it. These operators automatically assign the resulting set to the first set in the expression:

```python
|= &= -= ^=
```

For example, the `-=` operator finds the difference between the sets and updates the first set with that result:

```python
my_set -= your_set
```

After this, `my_set` will be updated to `{1, 5}`:

```python
print(my_set) # {1, 5}
```

## Checking If an Element Is in a Set

You can check if an element is in a set or not with the `in` operator. Here, we are checking if `5` is in `my_set`. The result will be a boolean value `True` or `False`:

```python
print(5 in my_set)
```

And those are the fundamentals of sets. They are very helpful when you don't need to store the values in any specific order, and when you only need to store unique values.
"""

LESSONS = [
    ("Mission 1: What Are Dictionaries, and How Do They Work?", MISSION_1, 30),
    ("Mission 2: What Are Some Common Techniques to Loop Over a Dictionary?", MISSION_2, 30),
    ("Mission 3: What Are Sets, and How Do They Work?", MISSION_3, 30),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS)
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Dictionaries", "easy", [
        dict(type="multiple_choice",
             prompt="How are elements primarily organized and accessed in a Python dictionary?",
             options=["Using sequential indices, like a list.",
                      "Using key-value pairs, where keys are unique.",
                      "Using a tree-like structure, similar to file systems.",
                      "Using a linked list, where elements point to the next."],
             answer="Using key-value pairs, where keys are unique.",
             explanation="A dictionary stores key-value pairs, and you use a unique key to reach its value.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is the primary characteristic of a Python dictionary that makes it different from a list or tuple?",
             options=["Dictionaries create duplicates of all key-value pairs.",
                      "Dictionaries are mutable.",
                      "Dictionaries allow fast lookups using keys.",
                      "Dictionaries can store duplicate values."],
             answer="Dictionaries allow fast lookups using keys.",
             explanation="Lists can also be mutable and hold duplicates. What sets a dictionary apart is finding a value fast by its key.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which dictionary method is used to retrieve a value associated with a key, and provide a default value if the key is not found?",
             options=[".keys()", ".values()", ".pop()", ".get()"],
             answer=".get()",
             explanation="dictionary.get(key, default) returns the default instead of raising an error when the key is missing.", xp=50, coins=10),
    ]),
    ("Mission 2 Quiz: Looping Over Dictionaries", "easy", [
        dict(type="multiple_choice",
             prompt="Which dictionary method, when used in a loop, allows you to access the key-value pairs stored in the dictionary?",
             options=[".keys()", ".items()", ".values()", "enumerate()"],
             answer=".items()",
             explanation=".items() gives you each key together with its value, so you can unpack both in the loop.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="When using the enumerate() function with dictionary.items(), what does the first loop variable represent?",
             options=["The dictionary's keys", "The dictionary's values.",
                      "The index or count of the key-value pair.", "The key-value pair as a tuple."],
             answer="The index or count of the key-value pair.",
             explanation="enumerate() yields (counter, item). With .items(), the item is the (key, value) tuple, and the first variable is the counter.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="Which method would you use if you need to iterate over a dictionary and access only the keys?",
             options=[".keys()", ".values()", "enumerate()", ".items()"],
             answer=".keys()",
             explanation="Iterating over dictionary.keys() (or the dictionary itself) gives you only the keys.", xp=40, coins=10),
    ]),
    ("Mission 3 Quiz: Sets", "easy", [
        dict(type="multiple_choice",
             prompt="Which of the following is a core characteristic of Python sets?",
             options=["Elements are ordered and accessed by index.",
                      "Elements are stored as key-value pairs.",
                      "Elements are unique and unordered.",
                      "Elements can be of any data type, including lists and dictionaries."],
             answer="Elements are unique and unordered.",
             explanation="Sets never keep duplicates and have no order, so you can't use an index to reach an element.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What operator is used to check if an element is present in a set?",
             options=["==", "in", "get()", "find()"],
             answer="in",
             explanation="The in operator returns True or False depending on whether the element is in the set.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which set operation returns a new set with the elements that are present in either one of the two sets, but not in both of them?",
             options=["Union", "Intersection", "Difference", "Symmetric Difference"],
             answer="Symmetric Difference",
             explanation="The symmetric difference (^) keeps elements that are in one set or the other, but not both.", xp=50, coins=10),
    ]),
]

def install(db, order_index=7, shift_others=False):
    """Creates the Dictionaries and Sets Village world + its 3 missions + 3 quizzes.

    order_index   where the village sits on the world map (7 = right after
                  Loops and Sequence Village).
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
