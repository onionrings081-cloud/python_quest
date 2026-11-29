"""OOP Village — world, missions and quizzes.

The village that comes AFTER Classes and Object Village. That village teaches
how to write a class, make objects, and use attributes, methods and special
methods. This one teaches how classes are *designed and combined* — the four
pillars of Object-Oriented Programming plus composition:

  Mission 1  Encapsulation   public / _protected / __private, getters, setters, @property
  Mission 2  Inheritance     parent and child classes, super(), overriding, isinstance
  Mission 3  Polymorphism    one method name, many behaviours, duck typing
  Mission 4  Abstraction     abc, ABC, @abstractmethod, interfaces as contracts
  Mission 5  Composition     "has-a" vs "is-a", delegation, swapping parts

Every code sample in the readings was run before it was written down, and
every printed result in a comment is the real output.

This module is the single source of truth. It is used by:
  * database/seed.py              -> fresh installs (wipes + reseeds everything)
  * database/add_oop_village.py   -> adds it to an EXISTING database without
                                     touching any student progress
  * app.py (_ensure_oop_village)  -> adds it automatically on startup if missing
"""
import json

SLUG = "oop-village"

WORLD = dict(
    name="OOP Village",
    slug=SLUG,
    topic="oop_village",
    description="A jungle sky-island of living machines, glowing mushrooms and rope bridges, where every part keeps its secrets, inherits from its elders and answers to the same call — 5 missions on encapsulation, inheritance, polymorphism, abstraction and composition.",
    boss_name="Polymorra, the Pillar Serpent",
    boss_description=(
        "An obsidian-and-gold serpent coiled around the Arcane Nexus, its scales etched with half-erased class diagrams "
        "and twenty-sided dice spinning off its coils. Every attribute left unprotected, every class copy-pasted instead "
        "of inherited, every object that only answers to its own type feeds another coil. Only a firm grip on "
        "encapsulation, inheritance, polymorphism, abstraction and composition can unwind it."
    ),
    boss_xp_reward=400,
    boss_coin_reward=160,
    mission_mode=True,
)

# ---------------------------------------------------------------------------
# Mission readings (Markdown, rendered by services/markdown_lite)
# ---------------------------------------------------------------------------
MISSION_1 = """In Classes and Object Village you learned to build a class and make objects from it. Now comes the next question: **who is allowed to touch an object's data?**

Imagine a bank account where anyone can write `account.balance = 1000000` from anywhere in the program. That would be a disaster. **Encapsulation** is the first pillar of Object-Oriented Programming (OOP), and it solves exactly this: it bundles the data and the methods that work on that data into one class, and it controls how the outside world can reach that data.

## Three Levels of Access

Python does not have strict `public` or `private` keywords like some other languages. Instead, it uses naming conventions:

- `name` (no underscore) is **public**. Anyone can read and change it.
- `_name` (one underscore) is **protected by convention**. It means "this is internal, please don't touch it from outside". Python will not stop you, but other programmers will know you are breaking the rules.
- `__name` (two underscores at the start) is **private**. Python actually renames it behind the scenes, so it cannot be reached by its normal name from outside the class.

```python
class Account:
    def __init__(self, owner, balance):
        self.owner = owner        # public
        self._bank = "Python Bank"  # protected by convention
        self.__balance = balance  # private

acc = Account("Ana", 500)
print(acc.owner)  # Ana
print(acc._bank)  # Python Bank (works, but you are not supposed to do this)

try:
    print(acc.__balance)
except AttributeError:
    print("Cannot reach __balance from outside")
# Cannot reach __balance from outside
```

The private attribute is not gone. Python renamed it to `_Account__balance` (this is called **name mangling**). That is why `acc.__balance` fails, and also why a child class cannot use `self.__balance` directly. Name mangling is there to prevent accidents, not to be a vault.

## Getters and Setters

If the data is private, how does the outside world use it? Through public methods that you control. A method that reads a value is a **getter**. A method that changes a value is a **setter**, and it can **validate** the new value before accepting it.

```python
class Account:
    def __init__(self, owner, balance):
        self.owner = owner
        self.__balance = balance

    def get_balance(self):
        return self.__balance

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
        else:
            print("Deposit must be positive")

    def withdraw(self, amount):
        if 0 < amount <= self.__balance:
            self.__balance -= amount
        else:
            print("Withdrawal denied")

acc = Account("Ana", 500)
acc.deposit(200)
acc.withdraw(1000)
acc.deposit(-50)
print(acc.get_balance())
# Withdrawal denied
# Deposit must be positive
# 700
```

Because every change goes through `deposit()` and `withdraw()`, the balance can never become negative by accident. The class protects its own rules. That is the whole point of encapsulation.

## The Pythonic Way: @property

Writing `get_balance()` and `set_balance()` everywhere feels heavy. Python has a cleaner tool: the `@property` decorator. It lets you use a method like a normal attribute, with no parentheses, while still running your code behind the scenes.

```python
class Temperature:
    def __init__(self, celsius):
        self.__celsius = celsius

    @property
    def celsius(self):
        return self.__celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("Below absolute zero is impossible")
        self.__celsius = value

    @property
    def fahrenheit(self):
        return self.__celsius * 9 / 5 + 32

t = Temperature(25)
print(t.celsius)     # 25
t.celsius = 30       # runs the setter
print(t.fahrenheit)  # 86.0

try:
    t.celsius = -500
except ValueError as error:
    print(error)     # Below absolute zero is impossible
```

Here is how the pieces fit together:

- `@property` above `def celsius(self)` turns it into a **getter**. You read it as `t.celsius`.
- `@celsius.setter` above a second method with the same name turns it into a **setter**. It runs when you write `t.celsius = 30`.
- A property with **no setter**, like `fahrenheit`, is **read-only**. Trying to assign to it raises an `AttributeError`.

## Why Encapsulation Matters

- **Safety:** invalid data (a negative balance, a temperature below absolute zero) is rejected at the door.
- **Freedom to change:** you can rewrite how the data is stored inside the class and nobody outside breaks, because they only use the public methods.
- **Less confusion:** anyone reading your class knows which parts are the official interface and which parts are internal.
"""

MISSION_2 = """Look at these two classes:

```python
class Dog:
    def __init__(self, name):
        self.name = name
    def eat(self):
        print(self.name + " is eating")

class Cat:
    def __init__(self, name):
        self.name = name
    def eat(self):
        print(self.name + " is eating")
```

They are almost identical. If you later fix a bug in `eat()`, you have to fix it in every copy. **Inheritance**, the second pillar of OOP, removes that problem: a new class can **reuse** everything from an existing class, and then add or change only what is different.

## Parent and Child

The class being reused is the **parent** (also called the base class or superclass). The class that reuses it is the **child** (subclass or derived class). You write the parent's name in parentheses after the child's name:

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(self.name + " is eating")

class Dog(Animal):
    pass

class Cat(Animal):
    pass

rex = Dog("Rex")
rex.eat()  # Rex is eating
print(rex.name)  # Rex
```

`Dog` has no code of its own, yet it already has `name` and `eat()`. It inherited them from `Animal`. This describes an **is-a** relationship: a Dog *is an* Animal.

## Adding to a Child with super()

A child usually needs extra data or behavior. When the child defines its own `__init__`, it should call the parent's `__init__` first using `super()`, so the inherited part is set up properly:

```python
class Animal:
    def __init__(self, name):
        self.name = name

class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)   # let Animal set up the name
        self.breed = breed       # then add what is new

    def bark(self):
        print(self.name + " the " + self.breed + " says woof!")

rex = Dog("Rex", "Aspin")
rex.bark()  # Rex the Aspin says woof!
```

Forget the `super().__init__(...)` call and `self.name` will never be created, and you will get an `AttributeError` later.

## Overriding Methods

A child can **override** a method by defining one with the same name. Python always looks in the child first, so the child's version wins:

```python
class Animal:
    def speak(self):
        return "..."

class Dog(Animal):
    def speak(self):
        return "Woof!"

class Fish(Animal):
    pass

print(Dog().speak())   # Woof!
print(Fish().speak())  # ...
```

You do not have to throw away the parent's version. Call it with `super()` and build on top of it:

```python
class Animal:
    def describe(self):
        return "An animal"

class Dog(Animal):
    def describe(self):
        return super().describe() + " that barks"

print(Dog().describe())  # An animal that barks
```

## Private Data and Inheritance

Remember name mangling from Mission 1? A parent's `__secret` attribute is renamed to `_Parent__secret`, so a child cannot use `self.__secret` directly. The child must go through the parent's public methods or properties instead. This is encapsulation and inheritance working together.

## Checking Types: isinstance() and issubclass()

```python
class Animal:
    pass

class Dog(Animal):
    pass

rex = Dog()
print(isinstance(rex, Dog))      # True
print(isinstance(rex, Animal))   # True  (a Dog is also an Animal)
print(isinstance(Animal(), Dog)) # False (not every Animal is a Dog)
print(issubclass(Dog, Animal))   # True
```

## Many Levels

Inheritance can go several levels deep. Each level adds a little more:

```python
class Animal:
    def move(self):
        return "moves"

class Bird(Animal):
    def fly(self):
        return "flies"

class Eagle(Bird):
    def hunt(self):
        return "hunts"

e = Eagle()
print(e.move(), e.fly(), e.hunt())  # moves flies hunts
```

Python can even inherit from more than one parent (`class C(A, B)`), which is called multiple inheritance. It is powerful, but it is easy to get confusing, so use it carefully.

## When to Use Inheritance

Use it when the sentence "**X is a Y**" is true: a Dog is an Animal, a Lantern is an Artifact. If the sentence is "X *has a* Y" (a Car has an Engine), inheritance is the wrong tool. You will meet that case in Mission 5.
"""

MISSION_3 = """The word **polymorphism** comes from Greek and means "many forms". In programming it means: **the same call can do different things depending on the object that receives it.** This is the third pillar of OOP, and it is what makes inheritance truly useful.

## One Method Name, Many Behaviors

```python
class Dog:
    def speak(self):
        return "Woof!"

class Cat:
    def speak(self):
        return "Meow!"

class Duck:
    def speak(self):
        return "Quack!"

animals = [Dog(), Cat(), Duck()]
for animal in animals:
    print(animal.speak())
# Woof!
# Meow!
# Quack!
```

The loop does not care which kind of animal it is holding. It simply says `speak()`, and every object answers in its own way. You can add a `Cow` class tomorrow and the loop will still work without a single change.

## Polymorphism with Inheritance

Polymorphism shines when child classes **override** a parent's method (Mission 2). The code that uses the parent type works with every child automatically:

```python
class Shape:
    def area(self):
        return 0

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return round(3.14159 * self.radius ** 2, 2)

def print_area(shape):
    print("Area:", shape.area())

print_area(Rectangle(4, 5))  # Area: 20
print_area(Circle(3))        # Area: 28.27
```

`print_area()` is written once. It never asks "is this a Rectangle or a Circle?" It just calls `area()`, and Python picks the right version at run time. That is polymorphism.

## Duck Typing

Python goes one step further. The shapes above do not even need to share a parent. If an object has the method you call, it works:

```python
class Robot:
    def speak(self):
        return "Beep boop"

class Parrot:
    def speak(self):
        return "Hello!"

for thing in [Robot(), Parrot()]:
    print(thing.speak())
# Beep boop
# Hello!
```

This is called **duck typing**, from the saying: "If it walks like a duck and quacks like a duck, then it must be a duck." Python only cares that the object *can do* what you ask, not what class it comes from.

## Built-in Polymorphism

You have been using polymorphism all along. `len()` works on very different things:

```python
print(len("python"))          # 6
print(len([1, 2, 3]))         # 3
print(len({"a": 1, "b": 2}))  # 2
```

The `+` operator also changes meaning with its operands:

```python
print(3 + 4)          # 7
print("Py" + "thon")  # Python
print([1] + [2])      # [1, 2]
```

Behind the scenes, `len()` calls the object's `__len__` method, and `+` calls `__add__`. Those are the special methods from Classes and Object Village. When you define them in your own class, your objects join the same polymorphism:

```python
class Money:
    def __init__(self, amount):
        self.amount = amount

    def __add__(self, other):
        return Money(self.amount + other.amount)

    def __str__(self):
        return "PHP " + str(self.amount)

print(Money(50) + Money(25))  # PHP 75
```

## Polymorphism Through super()

Because a child's override can call the parent's version, behaviors can be layered:

```python
class Employee:
    def pay(self):
        return 20000

class Manager(Employee):
    def pay(self):
        return super().pay() + 5000

for person in [Employee(), Manager()]:
    print(person.pay())
# 20000
# 25000
```

## Why Polymorphism Matters

- **Less branching:** no long chains of `if type == ...` to decide what to do.
- **Easy to extend:** add a new class that answers the same method and the existing code keeps working.
- **Cleaner code:** the code that uses objects stays short, and each class owns its own behavior.
"""

MISSION_4 = """Think about driving a car. You press the pedal and the car moves. You do not need to know how fuel is injected or how the engine's pistons fire. The complicated parts are hidden behind a simple set of controls. That idea is **abstraction**, the fourth pillar of OOP: **show what an object does, hide how it does it.**

Encapsulation (Mission 1) hides the *data*. Abstraction hides the *complexity* and defines a *contract*: a list of things every class of a certain kind promises to be able to do.

## The Problem: Promises You Cannot Enforce

Suppose every payment method must have a `pay()` method. With a normal parent class, nothing forces a child to write it:

```python
class Payment:
    def pay(self, amount):
        pass  # every child is supposed to replace this

class Gcash(Payment):
    pass     # forgot to write pay()!

Gcash().pay(100)  # runs, does nothing, and nobody notices
```

The bug is silent. Python offers a better way: the `abc` module (Abstract Base Classes).

## Abstract Classes and Abstract Methods

```python
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def pay(self, amount):
        pass
```

- A class that inherits from `ABC` can be an **abstract class**.
- A method marked with `@abstractmethod` is an **abstract method**: it declares the name and parameters, but the body is left for the children to write.
- You can **never create an object from an abstract class**:

```python
try:
    p = Payment()
except TypeError:
    print("Cannot create an abstract Payment")
# Cannot create an abstract Payment
```

## Concrete Classes Fulfil the Contract

A child that implements every abstract method is a **concrete class**, and it can be used normally:

```python
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def pay(self, amount):
        pass

class Gcash(Payment):
    def pay(self, amount):
        return "Paid " + str(amount) + " via GCash"

class CreditCard(Payment):
    def pay(self, amount):
        return "Paid " + str(amount) + " by card"

for method in [Gcash(), CreditCard()]:
    print(method.pay(100))
# Paid 100 via GCash
# Paid 100 by card
```

A child that forgets an abstract method is itself still abstract, and Python refuses to create it. The mistake is caught immediately instead of silently:

```python
class Broken(Payment):
    pass

try:
    Broken()
except TypeError:
    print("Broken is missing pay()")
# Broken is missing pay()
```

## Abstract Classes Can Also Have Normal Methods

An abstract class does not have to be 100 percent empty. It can hold shared, ready-made code that uses the abstract methods. The parent decides the *steps*, and each child fills in the *details*:

```python
from abc import ABC, abstractmethod

class Report(ABC):
    def __init__(self, title):
        self.title = title

    @abstractmethod
    def body(self):
        pass

    def show(self):               # shared code, written once
        return "== " + self.title + " ==\\n" + self.body()

class SalesReport(Report):
    def body(self):
        return "Sales are up 10 percent"

print(SalesReport("Q1").show())
# == Q1 ==
# Sales are up 10 percent
```

## Interfaces

In many languages an **interface** is a class with only abstract methods: a pure list of promises. Python does not have a separate `interface` keyword, so an abstract class with only abstract methods plays that role. Code that depends on the interface does not care which concrete class it receives, which gives you polymorphism with a guarantee.

## Why Abstraction Matters

- **Clear contracts:** every concrete class is guaranteed to have the required methods.
- **Early errors:** a missing method is caught when the object is created, not in the middle of a running program.
- **Simpler thinking:** users of the class only need to know the few public methods, not the details underneath.
"""

MISSION_5 = """So far you have used inheritance to build things that **are** other things. But many real objects are built by putting **other objects together**. This is **composition**, and good OOP designers reach for it just as often as inheritance.

## Is-a vs Has-a

Two sentences help you decide which tool to use:

- "A Dog **is an** Animal." This is inheritance. `class Dog(Animal)`.
- "A Car **has an** Engine." This is composition. The Car *holds* an Engine object.

A Car is not a kind of Engine, so `class Car(Engine)` would make no sense. Instead, the Car stores an Engine in one of its attributes:

```python
class Engine:
    def __init__(self, horsepower):
        self.horsepower = horsepower
        self.running = False

    def start(self):
        self.running = True
        return "Engine started (" + str(self.horsepower) + " hp)"

class Car:
    def __init__(self, brand, engine):
        self.brand = brand
        self.engine = engine     # a Car HAS an Engine

    def start(self):
        return self.brand + ": " + self.engine.start()

my_car = Car("Toyota", Engine(120))
print(my_car.start())  # Toyota: Engine started (120 hp)
```

Notice that `Car.start()` does not repeat the engine's code. It **delegates** the work to the engine object. Delegation means "I do not do this myself, I ask the object I hold to do it."

## Swapping Parts

The real power of composition appears when you replace a part. As long as the new part answers the same method, the whole object keeps working, and the `Car` class does not change at all:

```python
class ElectricMotor:
    def __init__(self, kilowatts):
        self.kilowatts = kilowatts

    def start(self):
        return "Silent motor humming (" + str(self.kilowatts) + " kW)"

class Car:
    def __init__(self, brand, engine):
        self.brand = brand
        self.engine = engine

    def start(self):
        return self.brand + ": " + self.engine.start()

my_car = Car("Nissan", ElectricMotor(80))
print(my_car.start())  # Nissan: Silent motor humming (80 kW)

my_car.engine = ElectricMotor(110)   # swap the part while the program runs
print(my_car.start())  # Nissan: Silent motor humming (110 kW)
```

This combines the pillars you already know: polymorphism (any engine that has `start()` will do) and abstraction (the Car only depends on the promise, not on one concrete engine).

## Objects That Hold Collections

A class can also hold a whole group of objects and guard them with encapsulation:

```python
class Playlist:
    def __init__(self):
        self.__songs = []

    def add(self, song):
        self.__songs.append(song)

    @property
    def songs(self):
        return list(self.__songs)  # a COPY, so outsiders cannot change the real list

    def count(self):
        return len(self.__songs)

mix = Playlist()
mix.add("Song A")
mix.add("Song B")
print(mix.count())  # 2

outside_copy = mix.songs
outside_copy.append("Hacked")
print(mix.count())  # still 2
```

Returning a copy keeps the private list safe. Nobody can bypass `add()` and break the rules.

## Inheritance or Composition?

- Choose **inheritance** when the new class truly *is a kind of* the old one and should be usable anywhere the old one is used.
- Choose **composition** when the new class simply *uses* another class's features, or when you may want to swap that part later.
- When in doubt, prefer composition. It is more flexible and easier to change.

## The Four Pillars, Together

- **Encapsulation:** keep data private and control access with methods and properties.
- **Inheritance:** reuse and extend a parent class with `super()` and overriding.
- **Polymorphism:** one method name, many behaviors, chosen by the object.
- **Abstraction:** define contracts with `ABC` and `@abstractmethod`, hide the details.

Add composition on top and you can model almost anything. Ready for the Pillar Serpent?
"""

LESSONS = [
    ("Mission 1: What Is Encapsulation, and How Do You Protect an Object's Data?", MISSION_1, 30),
    ("Mission 2: What Is Inheritance, and How Do Classes Reuse Each Other?", MISSION_2, 30),
    ("Mission 3: What Is Polymorphism, and Why Can One Call Do Many Things?", MISSION_3, 30),
    ("Mission 4: What Is Abstraction, and How Do Abstract Classes Work?", MISSION_4, 30),
    ("Mission 5: How Do You Build Objects Out of Other Objects (Composition)?", MISSION_5, 30),
]

# ---------------------------------------------------------------------------
# One quiz per mission (same order as LESSONS). 4 questions each, 70% to pass.
# ---------------------------------------------------------------------------
QUIZZES = [
    ("Mission 1 Quiz: Encapsulation", "easy", [
        dict(type="multiple_choice",
             prompt="What is the main goal of encapsulation?",
             options=["To make code run faster",
                      "To bundle data with its methods and control how the data is accessed",
                      "To let one class copy another class",
                      "To make every attribute public"],
             answer="To bundle data with its methods and control how the data is accessed",
             explanation="Encapsulation keeps an object's data and the methods that use it together, and decides what the outside world may read or change.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is the output of this code?",
             code=("class Account:\n"
                   "    def __init__(self, balance):\n"
                   "        self.__balance = balance\n"
                   "\n"
                   "acc = Account(100)\n"
                   "try:\n"
                   "    print(acc.__balance)\n"
                   "except AttributeError:\n"
                   "    print(\"Hidden\")"),
             options=["100", "Hidden", "None", "TypeError"],
             answer="Hidden",
             explanation="A name that starts with two underscores is private. Python mangles it, so acc.__balance does not exist from outside the class and raises AttributeError.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="What does a single leading underscore, like _name, mean in Python?",
             options=["It is truly private and cannot be accessed",
                      "It is a convention that says the attribute is internal and should not be touched from outside",
                      "It makes the attribute read-only",
                      "It makes the attribute a class attribute"],
             answer="It is a convention that says the attribute is internal and should not be touched from outside",
             explanation="One underscore is only a signal to other programmers. Python does not block access to it.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="Which decorator turns a method into a setter for a property named speed?",
             options=["@speed.set", "@setter.speed", "@speed.setter", "@property.setter"],
             answer="@speed.setter",
             explanation="After defining @property def speed(self), you write @speed.setter above the method that handles assignment to speed.", xp=50, coins=10),
    ]),
    ("Mission 2 Quiz: Inheritance", "easy", [
        dict(type="multiple_choice",
             prompt="How do you make the class Dog inherit from the class Animal?",
             options=["class Dog: Animal", "class Dog(Animal):", "class Dog inherits Animal:", "class Animal(Dog):"],
             answer="class Dog(Animal):",
             explanation="The parent class goes in parentheses after the child's name.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is the output of this code?",
             code=("class Animal:\n"
                   "    def speak(self):\n"
                   "        return \"...\"\n"
                   "\n"
                   "class Dog(Animal):\n"
                   "    def speak(self):\n"
                   "        return \"Woof\"\n"
                   "\n"
                   "print(Dog().speak())"),
             options=["...", "Woof", "...Woof", "Error"],
             answer="Woof",
             explanation="Dog overrides speak(). Python looks in the child class first, so the child's version runs.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="Why does a child class call super().__init__(...) inside its own __init__?",
             options=["To delete the parent class",
                      "To let the parent set up the inherited attributes",
                      "To make the child class abstract",
                      "To create a second object"],
             answer="To let the parent set up the inherited attributes",
             explanation="If the child skips super().__init__(), the attributes the parent creates are never made.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="Given class Dog(Animal) and rex = Dog(), what does isinstance(rex, Animal) return?",
             options=["False", "True", "None", "It raises an error"],
             answer="True",
             explanation="A Dog is an Animal, so isinstance() counts the parent classes too.", xp=40, coins=10),
    ]),
    ("Mission 3 Quiz: Polymorphism", "easy", [
        dict(type="multiple_choice",
             prompt="What does polymorphism mean in OOP?",
             options=["Objects can never change",
                      "The same method call can behave differently depending on the object",
                      "A class can have only one object",
                      "Data is hidden from the outside"],
             answer="The same method call can behave differently depending on the object",
             explanation="Polymorphism means many forms: one call such as speak() does something different for each kind of object.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is the output of this code?",
             code=("class Cat:\n"
                   "    def speak(self):\n"
                   "        return \"Meow\"\n"
                   "\n"
                   "class Cow:\n"
                   "    def speak(self):\n"
                   "        return \"Moo\"\n"
                   "\n"
                   "for animal in [Cat(), Cow()]:\n"
                   "    print(animal.speak())"),
             options=["Meow Moo on one line", "Meow, then Moo on the next line", "Moo, then Meow", "Error, because Cat and Cow share no parent"],
             answer="Meow, then Moo on the next line",
             explanation="Each object answers speak() in its own way. They do not need a shared parent because Python uses duck typing.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="What is duck typing?",
             options=["Only objects of the same class can be used together",
                      "If an object has the method you call, it works, whatever its class is",
                      "A way to rename classes",
                      "A built-in type for ducks"],
             answer="If an object has the method you call, it works, whatever its class is",
             explanation="Python cares about what an object can do, not what class it comes from.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="Which special method runs when you write a + b with two of your own objects?",
             options=["__plus__()", "__add__()", "__sum__()", "__join__()"],
             answer="__add__()",
             explanation="Defining __add__ in your class lets + work on your objects, which is polymorphism of an operator.", xp=40, coins=10),
    ]),
    ("Mission 4 Quiz: Abstraction", "easy", [
        dict(type="multiple_choice",
             prompt="Which module gives Python abstract base classes?",
             options=["abstract", "abc", "oop", "classes"],
             answer="abc",
             explanation="The abc module provides ABC and the @abstractmethod decorator.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What happens when you try to create an object from a class that has an abstract method?",
             code=("from abc import ABC, abstractmethod\n"
                   "\n"
                   "class Shape(ABC):\n"
                   "    @abstractmethod\n"
                   "    def area(self):\n"
                   "        pass\n"
                   "\n"
                   "s = Shape()"),
             options=["It works and area() returns None", "A TypeError is raised", "A NameError is raised", "The program prints Shape"],
             answer="A TypeError is raised",
             explanation="An abstract class cannot be instantiated. Python raises a TypeError.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="A child class inherits from an abstract class but does not implement its abstract method. What happens when you create the child object?",
             options=["It works normally", "A TypeError is raised", "The abstract method is skipped silently", "Python writes the method for you"],
             answer="A TypeError is raised",
             explanation="Until every abstract method is implemented, the child is still abstract, so Python refuses to create it.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="What is the best description of abstraction?",
             options=["Making all attributes public",
                      "Showing what an object does while hiding how it does it, and defining a contract for its children",
                      "Copying code from one class to another",
                      "Deleting unused classes"],
             answer="Showing what an object does while hiding how it does it, and defining a contract for its children",
             explanation="Abstraction hides complexity behind a simple interface and lets an abstract class define what every child must provide.", xp=40, coins=10),
    ]),
    ("Mission 5 Quiz: Composition and Design", "easy", [
        dict(type="multiple_choice",
             prompt="Which relationship is best modeled with composition instead of inheritance?",
             options=["A Dog is an Animal", "A Car has an Engine", "A Circle is a Shape", "A Manager is an Employee"],
             answer="A Car has an Engine",
             explanation="'Has-a' relationships use composition: the Car holds an Engine object. 'Is-a' relationships use inheritance.", xp=40, coins=10),
        dict(type="multiple_choice",
             prompt="What is the output of this code?",
             code=("class Engine:\n"
                   "    def start(self):\n"
                   "        return \"Vroom\"\n"
                   "\n"
                   "class Car:\n"
                   "    def __init__(self, engine):\n"
                   "        self.engine = engine\n"
                   "\n"
                   "    def start(self):\n"
                   "        return self.engine.start()\n"
                   "\n"
                   "print(Car(Engine()).start())"),
             options=["Vroom", "Car", "None", "Error"],
             answer="Vroom",
             explanation="Car.start() delegates the work to the Engine object it holds, so it returns Vroom.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="Why is swapping the engine of a Car easy when the Car uses composition?",
             options=["Because the Car class is abstract",
                      "Because the Car only depends on the engine answering start(), not on one specific engine class",
                      "Because attributes cannot be changed",
                      "Because inheritance is forbidden in Python"],
             answer="Because the Car only depends on the engine answering start(), not on one specific engine class",
             explanation="Any part with the same method works. This is polymorphism and abstraction making the design flexible.", xp=50, coins=10),
        dict(type="multiple_choice",
             prompt="A class keeps a private list and its property returns list(self.__items). Why return a copy?",
             options=["Because lists cannot be returned",
                      "So outside code cannot change the real private list and bypass the class's rules",
                      "To make the program faster",
                      "Because properties must return new objects"],
             answer="So outside code cannot change the real private list and bypass the class's rules",
             explanation="Handing out the real list would break encapsulation. A copy keeps the original safe.", xp=50, coins=10),
    ]),
]


def install(db, order_index=9, shift_others=False):
    """Creates the OOP Village world + its 5 missions + 5 quizzes.

    order_index   where the village sits on the world map (9 = right after
                  Classes and Object Village).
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
