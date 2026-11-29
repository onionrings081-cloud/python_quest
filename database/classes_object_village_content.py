"""Classes and Object Village — world, missions and quizzes.

Content comes straight from MISSIONS.docx (4 missions: classes vs objects,
methods and attributes, special methods, and handling attributes dynamically).
The docx doesn't mark the correct answers, so they were filled in from the
lesson text itself, the same way dictionaries_sets_village_content.py did.

Note: the docx cuts Mission 4 off mid-way — its title and the first lines of
its Car example are missing. The title below is written from what the mission
teaches (getattr / setattr / hasattr / delattr), and the first example was
completed so the code runs.

This module is the single source of truth. It is used by:
  * database/seed.py                           -> fresh installs (wipes + reseeds everything)
  * database/add_classes_object_village.py     -> adds it to an EXISTING database without
                                                  touching any student progress
"""
import json

SLUG = "classes-object-village"

WORLD = dict(
    name="Classes and Object Village",
    slug=SLUG,
    topic="classes_objects",
    description="A scrapyard sky-village of rusted pipes, neon signs and drone traffic, where every shop is built from one blueprint — 4 missions on classes, objects, attributes, methods and special methods.",
    boss_name="Initra, the Blueprint Cobra",
    boss_description=(
        "A chrome cobra coiled around a stolen data cube, its scales etched with logic gates and half-finished "
        "flowcharts. Every class without an initializer and every method that forgot its self feeds another coil. "
        "Only a firm grip on classes, objects, attributes, methods and special methods can unwind it."
    ),
    boss_xp_reward=350,
    boss_coin_reward=140,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """In Python, classes and objects work hand in hand to organize and manage data. You build a class to define shared behavior, then create objects that use those behaviors.

In other words, a class is like a blueprint or template you use to create objects with. Let's look at what classes are, and how to use them to create objects.

## Creating a Class

To create a class, you use the `class` keyword followed by the name of the class and a colon. Then within the class, you can add an initializer, along with any attributes and methods.

Attributes are like variables within a class, and are used to store data. Methods are functions defined within a class, and are the actions objects created with a class can perform.

Here's the basic syntax of a class:

```python
class ClassName:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def sample_method(self):
        print(self.name.upper())
```

- `class ClassName` is made up of the `class` keyword to create a class, followed by the name of the class, here called `ClassName`. It is common in Python to use the PascalCase convention when naming classes.
- `def __init__(self, name, age)` is the special method automatically called when a new object is created. It initializes the attributes of the objects that will be created with the class.
- The first parameter of `__init__` is always a reference to the specific object being created or used. By convention, this parameter is named `self`, but technically, you can use any name. `self` lets you access the object's own attributes and methods.
- `self.name = name` and `self.age = age` are the attributes the objects will have.
- `def sample_method(self):` is the method each object created can call.
- `print(self.name.upper())` is what the `sample_method` method will do, in this case, it prints the name in uppercase.

If that all sounds like a lot, don't worry. Let's take a look at a similar example of a `Dog` class, and how you can create objects from that:

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def bark(self):
        print(f"{self.name.upper()} says woof woof!")
```

## Creating Objects

With this `Dog` class, you can create an object. Here's the basic syntax for creating objects from a class:

```python
object_1 = ClassName(attribute_1, attribute_2)
object_2 = ClassName(attribute_1, attribute_2)
```

You can also call any of the methods defined in the class from each object:

```python
object_1.method_name()
object_2.method_name()
```

Now let's create two dogs by using the `Dog` class as the blueprint:

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def bark(self):
        print(f"{self.name.upper()} says woof woof! I'm {self.age} years old!")

dog_1 = Dog("Jack", 3)
dog_2 = Dog("Thatcher", 5)

# Call the bark method
dog_1.bark() # JACK says woof woof! I'm 3 years old!
dog_2.bark() # THATCHER says woof woof! I'm 5 years old!
```

As you can see, we create two dog objects using the `Dog` class. When initializing `dog_1`, the string `Jack` and the number `3` are passed, which sets the `name` and `age` attributes for that instance. And `dog_2` is initialized with the string `Thatcher` and number `5` as its name and age, respectively.

Then when you call the `.bark()` method on `dog_1` and `dog_2`, you can see how both outputs differ, and use the unique `name` and `age` attributes you passed in when creating each object.

## Classes vs Objects

In summary, the difference between a class and an object is that a class is the template or the blueprint, and an object is what is created using that template.

Also, a class defines what data and behavior the object should have, and an object holds the actual data and uses that behavior. You write a class once, and you can make many objects from it, each with different data.
"""

MISSION_2 = """In the last lesson, you learned about classes and how they act as blueprints for creating objects. Here, we will dive deeper into attributes and methods. Let's take a closer look at attributes first, then methods.

## Attributes

Attributes are variables that belong to an object, so they hold data. There are two kinds of attributes: instance attributes and class attributes.

Instance attributes are unique to each object created from a class, and you usually set them with the `__init__` method. Class attributes, on the other hand, belong to the class itself and are shared by all instances of that class.

To access an attribute, you use dot notation. Here are examples of both instance and class attributes, and how to access them from objects:

```python
class Dog:
    species = "French Bulldog" # Class attribute

    def __init__(self, name):
        self.name = name # Instance attribute

print(Dog.species) # French Bulldog

dog1 = Dog("Jack")
print(dog1.name)    # Jack
print(dog1.species) # French Bulldog

dog2 = Dog("Tom")
print(dog2.name)    # Tom
print(dog2.species) # French Bulldog
```

Note that you can access class attributes directly from the class itself, but you need to create an object and pass it data first before you can access instance attributes.

Cars are another good example, since all cars have a model and color:

```python
class Car:
    def __init__(self, color, model):
        self.color = color
        self.model = model

car_1 = Car("red", "Toyota Corolla")
car_2 = Car("green", "Lamborghini Revuelto")

print(car_1.model) # Toyota Corolla
print(car_2.model) # Lamborghini Revuelto
print(car_1.color) # red
print(car_2.color) # green
```

## Methods

Methods are functions defined inside a class. With them, any object defined from a class can perform actions that operate on or modify its own data. You also access a method with dot notation.

For example, dogs can bark. So we can have a `bark` method in the `Dog` class like you saw in a previous lesson:

```python
class Dog:
    species = "French Bulldog"

    def __init__(self, name):
        self.name = name

    def bark(self):
        return f"{self.name} says woof woof!"

jack = Dog("Jack")
jill = Dog("Jill")

print(jack.bark()) # Jack says woof woof!
print(jill.bark()) # Jill says woof woof!
```

A `Car` class can also have a `describe` method:

```python
class Car:
    def __init__(self, color, model):
        self.color = color  # Instance attribute
        self.model = model  # Instance attribute

    def describe(self):
        return f"This car is a {self.color} {self.model}"

car_1 = Car("red", "Toyota Corolla")
car_2 = Car("green", "Lamborghini Revuelto")

print(car_1.describe()) # This car is a red Toyota Corolla
print(car_2.describe()) # This car is a green Lamborghini Revuelto
```
"""

MISSION_3 = """Special methods in Python, also known as "magic methods" or "dunder methods", are special Python methods that start and end with double underscores (`__`). The word "dunder" itself comes from double underscores (d for double, under for underscores).

You've probably used special methods already without knowing it. Every time you write something like `3 + 4`, Python quietly runs `3.__add__(4)` under the hood. That's a special method in action. So while you can call special methods directly, you rarely do. Something like `3 + 4` is much clearer and easier to read than calling `3.__add__(4)` yourself.

Apart from `__add__`, `__init__()` is another special method you'll see and use the most, as it's a class initializer. There are also others like `__len__()` and `__str__()`. Think of special methods as the directors of the activities between a person programming and the Python language interpreter itself.

## When Python Calls Them

Remember, you don't need to call special methods directly. Instead, Python automatically calls them when certain actions happen. These operations include:

- **Arithmetic operations** like addition, subtraction, multiplication, division, and others. For addition, `__add__()` is called, `__sub__()` for subtraction, `__mul__()` for multiplication, and `__truediv__()` for division.
- **String operations** like concatenation, repetition, formatting, and conversion to text. `__add__()` is called for concatenation, `__mul__()` for repetition, `__format__()` for formatting, `__str__()` and `__repr__()` for text conversion, and so on.
- **Comparison operations** like equality, less-than, greater-than, and others. `__eq__()` is called for equality checks, `__lt__()` for less-than, `__gt__()` for greater-than, and so on.
- **Iteration operations** like making an object iterable and advancing through items. `__iter__()` is called to return an iterator and `__next__()` to fetch the next item.

Normally, Python data types like strings and numbers already know how to add things, do concatenation, compare for equality, be used in loops, and others. But when you create your own class, Python won't know how to handle things automatically. This is where special methods come in, they let you customize Python's built-in behavior.

## Without Special Methods

Let's say you want to get the number of pages in book objects created with the class below, or compare them and get a readable string of the objects. Here's what happens without special methods:

```python
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

book1 = Book("Built Wealth Like a Boss", 420)
book2 = Book("Be Your Own Start", 420)

print(len(book1)) # TypeError: object of type 'Book' has no len()
print(str(book1)) # <__main__.Book object at 0x102ed2900>
print(book1 == book2) # False even though they have the same number of pages
```

In the example:

- `len(book1)` failed because Python doesn't know how to get the length of your book object without `__len__()`.
- `str(book1)` printed something like `<__main__.Book object at 0x102ed2900>` because that's the default representation when you don't use `__str__()`.
- `book1 == book2` resulted in `False` because Python just checks if both objects are the same in memory, not by content.

## With Special Methods

Here's how you can define your own `__len__()`, `__str__()`, and `__eq__()` special methods to make working with objects created from the `Book` class easier:

```python
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

    def __len__(self):
        return self.pages

    def __str__(self):
        return f"'{self.title}' has {self.pages} pages"

    def __eq__(self, other):
        return self.pages == other.pages

book1 = Book("Built Wealth Like a Boss", 420)
book2 = Book("Be Your Own Start", 420)

print(len(book1)) # 420
print(len(book2)) # 420
print(str(book1)) # 'Built Wealth Like a Boss' has 420 pages
print(str(book2)) # 'Be Your Own Start' has 420 pages
print(book1 == book2) # True
```

## A Shopping Cart

Another example is a shopping cart where you do the following:

- Add items to the cart
- Remove items from the cart
- Get the number of items in the cart
- Check what items are in the cart
- Check if a specific item is in the cart
- Return or display an item at a specific index in the cart

While you might have a method that adds items to the cart and removes certain items from the cart, you can create special methods for all the other functionality:

- `__len__()` to get the length of the items in the cart
- `__iter__()` to loop through the items in the cart so you can see them
- `__contains__()` to check if a specific item is in the cart
- `__getitem__()` to return or display an item at a specific index in the cart

Here's an example of a `Cart` class with these user-defined methods and special methods:

```python
class Cart:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def remove(self, item):
        if item in self.items:
            self.items.remove(item)
        else:
            print(f'{item} is not in cart')

    def list_items(self):
        return self.items

    def __len__(self):
        return len(self.items)

    def __getitem__(self, index):
        return self.items[index]

    def __contains__(self, item):
        return item in self.items

    def __iter__(self):
        return iter(self.items)
```

And here's how you can use them:

```python
cart = Cart()
cart.add('Laptop')
cart.add('Wireless mouse')
cart.add('Ergo keyboard')
cart.add('Monitor')

for item in cart:
    print(item, end=' ') # Laptop Wireless mouse Ergo keyboard Monitor

print(len(cart)) # 4
print(cart[3]) # Monitor

print('Monitor' in cart) # True
print('banana' in cart) # False

cart.remove('Ergo keyboard')

print(cart.list_items()) # ['Laptop', 'Wireless mouse', 'Monitor']

cart.remove('banana') # banana is not in cart
```

And those are a few ways you'll use special methods in Python in the real-world.
"""

MISSION_4 = """So far, you've accessed an object's attributes by writing their names directly in your code, like this:

```python
class Car:
    def __init__(self, brand, model):
        self.brand = brand
        self.model = model

my_car = Car('Lamborghini', 'Gallardo')
print(my_car.brand) # Lamborghini
print(my_car.model) # Gallardo
```

But sometimes, you might not know which attributes you need until your program is running. Imagine you're writing a script that receives attribute names from a user or a configuration file. Those are not attributes you can hardcode ahead of time.

That's where handling attributes dynamically comes in. This way, you can access, modify, check, or even delete attributes using their names as variables, and not as fixed names in your code. This gives your program the flexibility to respond to different data or user input on the fly.

Python gives you four handy built-in functions to dynamically work with object attributes. They are `getattr()`, `setattr()`, `hasattr()`, and `delattr()`. They let you access, create, check, and remove attributes using variable names. Let's take a look at each one in action.

## getattr()

`getattr()` makes it possible to read an attribute from an object when you don't know its name until runtime. If the attribute doesn't exist, it raises an `AttributeError`, unless you provide a default value.

To use it, you pass in the object, attribute name, and an optional default value:

```python
getattr(object, attribute_name, default_value)
```

Here's an example:

```python
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

person = Person('John Doe', 30)

print(getattr(person, 'name')) # John Doe
print(getattr(person, 'age')) # 30
print(getattr(person, 'city', 'Milano')) # Milano
```

In the example above, `Milano` is a default value because `city` doesn't exist in the `Person` class.

As we said earlier, the real power of `getattr()` is apparent when the attribute name comes from a variable, such as from user input or some file. In that case, you can't use the regular `object.attribute_name` syntax because the attribute name is not fixed.

```python
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

person = Person('John Doe', 30)

attr_name = input('Enter the attribute you want to see: ')
print(getattr(person, attr_name, 'Attribute not found'))
```

In this case, if the user types in `name`, they see `John Doe`, and if they type in `age`, they see `30`. And if they type something that doesn't exist in the class like `email`, they see `Attribute not found`. This is exactly where dynamic attribute handling shines. It lets your code respond to input and data it hasn't seen before.

## Looping Through Attributes with dir()

You might want to look through all the attributes an object has, not just the ones you already know. The built-in `dir()` function lets you do that. It returns a list of all attribute names on the object. Here's how to use it:

```python
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

person = Person('John Doe', 30)

# Loop through all attributes of the person object with dir() function
for attr in dir(person):
    # Ignore dunder methods like __init__ or __str__ and regular methods
    if not attr.startswith('__') and not callable(getattr(person, attr)):
        value = getattr(person, attr)
        print(f'{attr}: {value}')

# Output
# age: 30
# name: John Doe
```

In the loop above, `callable()` is a built-in function that returns `True` if the object passed to it can be called like a function or method, and `False` otherwise. By checking `not callable(getattr(person, attr))`, the loop skips over methods and only prints the data attributes like `name` and `age`.

## setattr()

The `setattr()` function lets you create a new attribute or update an existing one dynamically. The syntax looks like this:

```python
setattr(object, attribute_name, value)
```

Here's an example that sets config attributes based on data from some config or environment variable file:

```python
class Configuration:
    pass

# Data loaded at runtime (like from a config or env file)
settings_data = {
    'server_url': 'https://api.example.com',
    'timeout_sec': 30,
    'max_retries': 5
}

config_obj = Configuration()

# Dynamically set attributes using dictionary keys and values
for attr_name, attr_value in settings_data.items():
    setattr(config_obj, attr_name, attr_value)

print(config_obj.server_url) # https://api.example.com
print(config_obj.timeout_sec) # 30
```

## hasattr()

Before you do something with an attribute or delete it, it's a good practice to check if it exists. That's what `hasattr()` lets you do. It checks if an attribute exists and returns `True` or `False` based on the result. Here's the basic syntax:

```python
hasattr(object, attribute_name)
```

And here's an example that dynamically checks for the existence of attributes in a `Product` class instance:

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

product_a = Product('T-Shirt', 25)

required_attributes = ['name', 'price', 'inventory_id']

for attr in required_attributes:
    if not hasattr(product_a, attr):
        print(f"ERROR: Product is missing the required attribute: '{attr}'")
    else:
        # Access the attributes dynamically once their existence is confirmed
        print(f'{attr}: {getattr(product_a, attr)}')

# Output:
# name: T-Shirt
# price: 25
# ERROR: Product is missing the required attribute: 'inventory_id'
```

The `ERROR` output occurred because `inventory_id` is missing from the `Product` class and its instance.

## delattr()

Lastly, `delattr()` lets you remove an attribute dynamically:

```python
delattr(object, attribute_name)
```

For example, imagine an object has been fully processed, then you decide to clean up any sensitive or temporary attributes that might exist before saving the final version. After that, you can use `dir()` to loop through the remaining attributes:

```python
class UserSession:
    def __init__(self, user_id, token):
        self.user_id = user_id
        self.auth_token = token # sensitive
        self.temp_counter = 0 # temporary

session = UserSession(101, 'a1b2c3d4e5')

# List of attributes to remove dynamically before "saving" the session
attributes_to_clean = ['auth_token', 'temp_counter']

# Dynamically remove specified attributes
for attr in attributes_to_clean:
    if hasattr(session, attr):
        delattr(session, attr)
        print(f'Removed attribute: {attr}')

print('\\nFinal attributes remaining:')

# Loop through the remaining attributes with dir()
for attr in dir(session):
    # Ignore dunder methods like __init__ or __str__ and regular methods
    if not attr.startswith('__') and not callable(getattr(session, attr)):
        print(f' - {attr}: {getattr(session, attr)}')

# Output:
# Removed attribute: auth_token
# Removed attribute: temp_counter
# Final attributes remaining:
#  - user_id: 101
```

And that's how you can handle attributes dynamically!
"""

LESSONS = [
    ("Mission 1: How Do Classes Work, and How Do They Differ From Objects?", MISSION_1, 30),
    ("Mission 2: What Are Methods and Attributes, and How Do They Work?", MISSION_2, 30),
    ("Mission 3: What Are Special Methods, and What Are They Used For?", MISSION_3, 30),
    ("Mission 4: How Do You Handle Object Attributes Dynamically?", MISSION_4, 30),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS)
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Classes and Objects", "easy", [
        dict(type="multiple_choice",
             prompt="What is the output of this code?",
             code=("class Dog:\n"
                   "    def __init__(self, name):\n"
                   "        self.name = name\n"
                   "\n"
                   "    def bark(self):\n"
                   "        print(f\"{self.name} says Woof!\")\n"
                   "\n"
                   "my_dog = Dog(\"Rex\")\n"
                   "print(my_dog.name)"),
             options=["Rex says Woof!", "name", "Rex", "Error"],
             answer="Rex",
             explanation="Only my_dog.name is printed, so you see Rex. The bark() method is never called, so nothing says Woof.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="What is the special method that gets automatically called when a new object is created?",
             options=["__create_object__", "__init__", "__new__", "__setup__"],
             answer="__init__",
             explanation="__init__ is the initializer. Python calls it automatically for every new object, and it sets up the object's attributes.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is the blueprint or template for creating objects?",
             options=["A variable", "A function", "A class", "A loop"],
             answer="A class",
             explanation="A class is the blueprint. You write it once, then create as many objects from it as you need.", xp=40, coins=10),
    ]),
    ("Mission 2 Quiz: Methods and Attributes", "easy", [
        dict(type="multiple_choice",
             prompt="What are the two types of attributes in Python?",
             options=["Public and private attributes", "Local and global attributes",
                      "Instance attributes and class attributes", "Mutable and immutable attributes"],
             answer="Instance attributes and class attributes",
             explanation="Instance attributes are unique to each object. Class attributes belong to the class and are shared by every instance.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is required to access instance attributes?",
             options=["The class name only", "Decorators", "An instance or object of the class", "A static method"],
             answer="An instance or object of the class",
             explanation="Instance attributes only exist once an object has been created, so you reach them through the object, like dog1.name.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="How do you define and access methods?",
             options=["As standalone functions outside a class, accessed with brackets",
                      "As variables in a class, accessed like attributes",
                      "With special keywords, called automatically",
                      "They are defined inside a class and accessed with dot notation"],
             answer="They are defined inside a class and accessed with dot notation",
             explanation="Methods are functions written inside a class, and you call them on an object with dot notation, like jack.bark().", xp=40, coins=10),
    ]),
    ("Mission 3 Quiz: Special Methods", "easy", [
        dict(type="multiple_choice",
             prompt="Which of these is the special method called during an addition operation?",
             options=["__plus__()", "__sum__()", "__add__()", "__concat__()"],
             answer="__add__()",
             explanation="Every time you write 3 + 4, Python quietly runs 3.__add__(4) under the hood.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="How was the word \"dunder\" derived?",
             options=["From \"dynamic under-the-hood operations\"",
                      "From shortening \"double underscore\" (__)",
                      "From the creator of Python's nickname",
                      "From \"data under\" in reference to hidden methods"],
             answer="From shortening \"double underscore\" (__)",
             explanation="Dunder is short for double underscore, the two underscores at the start and end of every special method name.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which special method is called when you use the greater-than (>) comparison operator?",
             options=["__more__()", "__compare__()", "__greater__()", "__gt__()"],
             answer="__gt__()",
             explanation="__eq__ handles ==, __lt__ handles <, and __gt__ handles >.", xp=50, coins=10),
    ]),
    ("Mission 4 Quiz: Handling Attributes Dynamically", "easy", [
        dict(type="multiple_choice",
             prompt="What does the getattr() function in Python allow you to do?",
             options=["Read an attribute from an object when its name is unknown until runtime.",
                      "Delete an attribute from an object.",
                      "Set a new attribute on an object.",
                      "Check if an attribute exists in an object."],
             answer="Read an attribute from an object when its name is unknown until runtime.",
             explanation="getattr(object, attribute_name, default) reads an attribute by its name, even when that name only arrives at runtime. Deleting, setting and checking belong to delattr(), setattr() and hasattr().", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="Why would you want to handle object attributes dynamically in Python?",
             options=["To convert attributes to a list automatically.",
                      "To make attributes read-only during runtime.",
                      "To reduce the number of class attributes created.",
                      "To work with attributes whose names aren't known until runtime."],
             answer="To work with attributes whose names aren't known until runtime.",
             explanation="When names come from user input or a config file, you can't hardcode them, so you use their names as variables instead.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is the correct syntax for checking if an object has a specific attribute in Python?",
             options=["checkattr(object, attribute_name)", "hasattr(object, attribute_name)",
                      "setattr(object, attribute_name)", "getattr(object, attribute_name)"],
             answer="hasattr(object, attribute_name)",
             explanation="hasattr() returns True or False depending on whether the attribute exists.", xp=40, coins=10),
    ]),
]


def install(db, order_index=8, shift_others=False):
    """Creates the Classes and Object Village world + its 4 missions + 4 quizzes.

    order_index   where the village sits on the world map (8 = right after
                  Dictionaries and Sets Village).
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
