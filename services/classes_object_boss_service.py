"""Boss fight for Classes and Object Village — "Tiyangge sa Ulap" (the Cloud Market).

Same shape and conventions as services/dictionaries_sets_boss_service.py, but
it grades a 29-step hands-on workshop about classes and objects. The student
rebuilds the inventory system of the Cloud Market that Initra jammed:

  steps 1-6    the Product blueprint: class, __init__, creating objects, a class
               attribute, and a method that returns text
  steps 7-10   objects that change their own data: a default attribute, sell(),
               restock(), is_available() (objects are independent)
  steps 11-12  special methods __str__ and __eq__
  steps 13-19  the Stall (a class that stores Product objects): a list attribute,
               add(), the container methods __len__, __getitem__, __contains__
               and __iter__, and a method with a loop (total_value)
  steps 20-23  inheritance: FoodItem(Product), super().__init__, overriding
               __str__, isinstance
  steps 24-26  @classmethod, @staticmethod and @property
  steps 27-28  getattr (with a default), hasattr, setattr and delattr
  step 29      everything together: the Stall grows and a loop prints every
               item through each class's own __str__

  * STEPS  — the step-by-step instructions shown in the left panel
  * HINTS  — what Russel whispers when a Hint Potion is used (only ever sent
             to the browser AFTER the potion has been paid for)
  * grade_step() — runs the student's code in the existing sandbox
             (services.challenge_service), then checks the code with Python's
             `ast` module (so spacing doesn't matter) and the real terminal
             output against what the step expects.

Steps 27-28 teach getattr / setattr / delattr, which the normal sandbox blocks,
so this fight (and only this fight) runs code with allow_attr_builtins=True.

The browser never decides whether a step passed — it only asks.
"""
import ast
import re
from collections import Counter

from services.challenge_service import run_code, SecurityViolation

# --------------------------------------------------------------------------
# AST helpers
# --------------------------------------------------------------------------
def _is_name(node, ident):
    return isinstance(node, ast.Name) and node.id == ident


def _const(node, value=None, any_value=False):
    if not isinstance(node, ast.Constant):
        return False
    if any_value:
        return True
    return type(node.value) is type(value) and node.value == value


def _walk(tree):
    return ast.walk(tree)


def _print_args(tree):
    """Argument lists of every print(...) call (keywords not allowed)."""
    return [n.args for n in _walk(tree)
            if isinstance(n, ast.Call) and _is_name(n.func, "print") and not n.keywords]


def _any_print(tree, pred):
    return any(pred(a) for a in _print_args(tree))


def _count_prints(tree, pred):
    return sum(1 for a in _print_args(tree) if pred(a))


def _assigns(tree, name):
    """Value nodes of every plain `name = ...` in the code."""
    return [n.value for n in _walk(tree)
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and _is_name(n.targets[0], name)]


def _fors(tree):
    return [n for n in _walk(tree) if isinstance(n, ast.For)]


def _is_attr(node, base, attr):
    return (isinstance(node, ast.Attribute) and node.attr == attr and _is_name(node.value, base))


def _is_call(node, fname, nargs=None):
    ok = isinstance(node, ast.Call) and _is_name(node.func, fname)
    if ok and nargs is not None:
        ok = len(node.args) == nargs
    return ok


def _is_method_call(node, base, attr):
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == attr and _is_name(node.func.value, base))


def _method_calls(tree, base, attr):
    return [n for n in _walk(tree) if _is_method_call(n, base, attr)]


def _class(tree, name):
    for n in _walk(tree):
        if isinstance(n, ast.ClassDef) and n.name == name:
            return n
    return None


def _method(cls, name):
    if cls is None:
        return None
    for n in cls.body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
    return None


def _params(fn):
    return [a.arg for a in fn.args.args]


def _has_return(fn):
    return any(isinstance(n, ast.Return) and n.value is not None for n in _walk(fn))


def _self_attrs(fn):
    """Names assigned as self.<name> = ... inside a method."""
    first = _params(fn)[0] if _params(fn) else "self"
    names = set()
    for n in _walk(fn):
        targets = []
        if isinstance(n, ast.Assign):
            targets = n.targets
        elif isinstance(n, (ast.AugAssign, ast.AnnAssign)):
            targets = [n.target]
        for tg in targets:
            if isinstance(tg, ast.Attribute) and _is_name(tg.value, first):
                names.add(tg.attr)
    return names


def _obj(tree, var, cls, *consts):
    """True when `var = Cls(const, const, ...)` appears in the code."""
    for v in _assigns(tree, var):
        if (isinstance(v, ast.Call) and _is_name(v.func, cls) and not v.keywords
                and len(v.args) == len(consts)
                and all(_const(a, c) for a, c in zip(v.args, consts))):
            return True
    return False


def _eq_compare(a, left, right):
    return (len(a) == 1 and isinstance(a[0], ast.Compare) and len(a[0].ops) == 1
            and isinstance(a[0].ops[0], ast.Eq) and _is_name(a[0].left, left)
            and len(a[0].comparators) == 1 and _is_name(a[0].comparators[0], right))


def _status_print(var):
    return lambda a: len(a) == 1 and _is_method_call(a[0], var, "status") and not a[0].args


def _loop_over(tree, iter_name):
    """Every `for x in <iter_name>:` loop with a plain-name loop variable."""
    return [l for l in _fors(tree) if isinstance(l.target, ast.Name) and _is_name(l.iter, iter_name)]


def _body_prints(loop):
    return [n for n in _walk(ast.Module(body=loop.body, type_ignores=[]))
            if isinstance(n, ast.Call) and _is_name(n.func, "print") and not n.keywords]


WORLD_SLUG = "classes-object-village"
TOTAL_STEPS = 29

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "Initra jammed the inventory system of the Tiyangge sa Ulap, the Cloud Market of Cyber Vill. Your job: rebuild it from scratch. First the Product blueprint (a class), then the Stall that sells the products. Keep all your earlier code as you go, every step builds on the last one."),
            ("p", "Start with the blueprint: create a class called Product with the class keyword. Class names use PascalCase. Use pass as its body for now."),
            ("code", "class ClassName:\n    pass"),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "A blueprint needs an initializer. The special method __init__ runs automatically every time an object is created, and its first parameter is always self (the object being built)."),
            ("code", "def __init__(self, thing):\n    self.thing = thing"),
            ("p", "Replace pass with an __init__ method that takes self, name and price, and stores name and price as attributes of the object."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "Time to build your first object. Calling the class like a function creates an object. Create item_1 from the Product class with the name 'Cyber Rice' and a price of 50, then print item_1.name."),
            ("p", "The terminal should show Cyber Rice."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "One class, many objects. Create a second product called item_2 with the name 'Neon Tea' and a price of 30."),
            ("p", "Print item_2.name and item_2.price in one print(), separated by a comma. The terminal should show Neon Tea 30."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "A class attribute belongs to the class itself and is shared by every object. Inside the Product class, outside any method, add a class attribute called currency set to 'PHP'."),
            ("p", "Then print Product.currency and print item_1.currency. Both lines should show PHP."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "Now give products an action. A method is a function inside a class, and it always starts with self. Add a method called label to Product that returns the text name - price currency, for example Cyber Rice - 50 PHP. An f-string is the easiest way:"),
            ("code", "return f\"{self.thing} - {self.other}\""),
            ("p", "Print item_1.label() and then item_2.label(). The terminal should show Cyber Rice - 50 PHP and Neon Tea - 30 PHP."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "Every product should start with some stock. An attribute doesn't have to come from a parameter, __init__ can also give every object a starting value."),
            ("p", "Inside Product's __init__, add self.stock = 10. Don't add a new parameter. Then print item_1.stock. The terminal should show 10."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "Methods can change the object's own data. Add a method sell(self, qty) that lowers the stock by qty."),
            ("p", "Call item_1.sell(3), then print item_1.stock. The terminal should show 7."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "Add the opposite: a method restock(self, qty) that raises the stock by qty."),
            ("p", "Call item_1.restock(5), then print item_1.stock again. The terminal should show 12."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "Objects are independent: item_1 selling something does not touch item_2. Add a method is_available(self) that returns True when the stock is more than 0, otherwise False. A comparison already gives you a True or False:"),
            ("code", "return self.stock > 0"),
            ("p", "Call item_2.sell(10) so Neon Tea sells out. Then print item_1.is_available() and item_2.is_available(). The terminal should show True and then False."),
        ],
    },
    {   # 11
        "blocks": [
            ("p", "Special methods change how Python treats your objects. Right now print(item_1) would show an ugly memory address. Add a __str__(self) method to Product that returns the word Product followed by the name, like Product Cyber Rice."),
            ("p", "Then print(item_1) directly. The terminal should show Product Cyber Rice."),
        ],
    },
    {   # 12
        "blocks": [
            ("p", "Python can't compare two products by itself. The __eq__ method decides what == means for your objects. Add __eq__(self, other) to Product so that two products are equal when their names are equal."),
            ("p", "Create item_3 = Product('Cyber Rice', 55), another seller with the same product but a different price. Print item_1 == item_3, then item_1 == item_2. The terminal should show True and then False."),
        ],
    },
    {   # 13
        "blocks": [
            ("p", "The Product blueprint is done. Now the products need a stall to sit in. Create a second class called Stall."),
            ("p", "Its __init__ takes only self and creates an empty list attribute called items. Also add a method add(self, item) that appends the item to that list. This is an object that holds other objects."),
        ],
    },
    {   # 14
        "blocks": [
            ("p", "Create stall = Stall(), then put both products inside with stall.add(item_1) and stall.add(item_2)."),
            ("p", "Print len(stall.items). The terminal should show 2."),
        ],
    },
    {   # 15
        "blocks": [
            ("p", "Reaching into stall.items just to count is clumsy. The __len__ special method teaches Python what len() means for your own object. Add __len__(self) to Stall so it returns the number of items."),
            ("p", "Then print len(stall). The terminal should show 2."),
        ],
    },
    {   # 16
        "blocks": [
            ("p", "Add __getitem__(self, index) to Stall so square brackets work on it. It should return the item at that index of the list."),
            ("p", "Print stall[1]. Thanks to __str__ the terminal should show Product Neon Tea."),
        ],
    },
    {   # 17
        "blocks": [
            ("p", "Add __contains__(self, item) to Stall so the in operator works on it. It should return whether the item is in the list."),
            ("p", "Print item_1 in stall, then item_3 in stall. item_3 was never added, but it has the same name as item_1, so your __eq__ says it matches. The terminal should show True and True."),
        ],
    },
    {   # 18
        "blocks": [
            ("p", "Add __iter__(self) to Stall that returns iter(self.items). Now the Stall itself can be used in a loop."),
            ("p", "Write a for loop directly over stall, with item as the loop variable, and print item.name each time. The terminal should show Cyber Rice and Neon Tea."),
        ],
    },
    {   # 19
        "blocks": [
            ("p", "Methods can do real work. Add a method total_value(self) to Stall that adds up price * stock for every item and returns the total. Start a total at 0, loop over the items, then return it."),
            ("p", "Print stall.total_value(). Cyber Rice is 50 x 12 and Neon Tea sold out, so the terminal should show 600."),
        ],
    },
    {   # 20
        "blocks": [
            ("p", "Inheritance lets a new class reuse an old one. A FoodItem is a Product with extra features. Put the parent class in parentheses:"),
            ("code", "class Child(Parent):\n    pass"),
            ("p", "Create a class FoodItem that inherits from Product, with pass as its body. Then create meal = FoodItem('Adobo Bowl', 120) and print meal.label(). FoodItem has no label of its own, so it borrows Product's. The terminal should show Adobo Bowl - 120 PHP."),
        ],
    },
    {   # 21
        "blocks": [
            ("p", "Food needs calories. Give FoodItem its own __init__(self, name, price, calories=0). It must call the parent's initializer first with super(), then store its own attribute:"),
            ("code", "super().__init__(name, price)\nself.calories = calories"),
            ("p", "The default calories=0 keeps your old meal working. Create meal_2 = FoodItem('Mochi Cake', 80, 300), then print meal_2.calories and meal.calories. The terminal should show 300 and 0."),
        ],
    },
    {   # 22
        "blocks": [
            ("p", "A child class can override a parent's method by defining the same name. Add a __str__(self) to FoodItem that returns the word Food followed by the name, like Food Mochi Cake."),
            ("p", "Print meal_2. The terminal should show Food Mochi Cake."),
        ],
    },
    {   # 23
        "blocks": [
            ("p", "isinstance(object, Class) asks whether an object belongs to a class, parents included. It answers True or False."),
            ("p", "Print isinstance(meal_2, FoodItem), then isinstance(meal_2, Product), then isinstance(item_1, FoodItem). A FoodItem is also a Product, but a plain Product is not a FoodItem. The terminal should show True, True and False."),
        ],
    },
    {   # 24
        "blocks": [
            ("p", "A class method belongs to the class, not to one object, and receives the class as cls. It is great for alternative ways to build objects:"),
            ("code", "@classmethod\ndef from_text(cls, text):\n    ...\n    return cls(a, b)"),
            ("p", "Add a @classmethod called from_text(cls, text) to Product. It receives text like 'Pandesal:5', splits it at the colon, and returns cls(name, int(price)). Then create item_4 = Product.from_text('Pandesal:5') and print item_4.label(). The terminal should show Pandesal - 5 PHP."),
        ],
    },
    {   # 25
        "blocks": [
            ("p", "A static method is a plain function that lives inside the class. It gets no self and no cls, so it is perfect for helpers that need no object:"),
            ("code", "@staticmethod\ndef helper(value):\n    return value > 0"),
            ("p", "Add a @staticmethod called is_valid_price(price) to Product that returns True when the price is more than 0. Print Product.is_valid_price(10), then Product.is_valid_price(-1). The terminal should show True and False."),
        ],
    },
    {   # 26
        "blocks": [
            ("p", "A property is a method that you read like an attribute, with no parentheses. Put @property above the method:"),
            ("code", "@property\ndef worth(self):\n    return self.price * self.stock"),
            ("p", "Add a property called worth to Product that returns price times stock. Then print item_1.worth, without parentheses. The terminal should show 600."),
        ],
    },
    {   # 27
        "blocks": [
            ("p", "Sometimes the attribute name is only known at runtime, so Python lets you work with the name as a string. getattr() reads an attribute by its name, with an optional default if it's missing. hasattr() asks whether it exists:"),
            ("code", "getattr(object, attribute_name, default_value)\nhasattr(object, attribute_name)"),
            ("p", "Print getattr(item_1, 'name'), then getattr(item_1, 'promo', 'none'), then hasattr(item_1, 'promo'). item_1 has no promo yet. The terminal should show Cyber Rice, none and False."),
        ],
    },
    {   # 28
        "blocks": [
            ("p", "setattr() creates or updates an attribute by name, and delattr() removes one:"),
            ("code", "setattr(object, attribute_name, value)\ndelattr(object, attribute_name)"),
            ("p", "Run setattr(item_1, 'promo', 'sale') and print item_1.promo. Then print hasattr(item_1, 'promo'). Now run delattr(item_1, 'promo') and print hasattr(item_1, 'promo') again. The terminal should show sale, True and False."),
        ],
    },
    {   # 29
        "blocks": [
            ("p", "Final step: open the whole market. Add meal_2 and item_4 to the stall with stall.add(). Print len(stall), which should now be 4."),
            ("p", "Then loop over stall with item as the loop variable and print every item itself, not its name. Each object's own __str__ decides what shows. The terminal should show Product Cyber Rice, Product Neon Tea, Food Mochi Cake and Product Pandesal."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["The class keyword, the name, a colon, and an indented pass.",
        "class Product:\n    pass"],
    2: ["__init__ always starts with self. Store each value with self.something = something.",
        "class Product:\n    def __init__(self, name, price):\n        self.name = name\n        self.price = price"],
    3: ["Call the class like a function, passing the name and the price.",
        "item_1 = Product('Cyber Rice', 50)\nprint(item_1.name)"],
    4: ["Same idea, new variable. Print two things by separating them with a comma.",
        "item_2 = Product('Neon Tea', 30)\nprint(item_2.name, item_2.price)"],
    5: ["A class attribute sits directly in the class body, at the same level as the methods.",
        "class Product:\n    currency = 'PHP'\n    def __init__(self, name, price):\n        ...\n\nprint(Product.currency)\nprint(item_1.currency)"],
    6: ["Methods take self first and can use the object's attributes (and the class attribute through self). This one returns a string.",
        "def label(self):\n    return f\"{self.name} - {self.price} {self.currency}\"\n\n# outside the class:\nprint(item_1.label())\nprint(item_2.label())"],
    7: ["Add one more line inside __init__, no new parameter needed.",
        "def __init__(self, name, price):\n    self.name = name\n    self.price = price\n    self.stock = 10\n\n# outside the class:\nprint(item_1.stock)"],
    8: ["Change the object's own stock inside the method.",
        "def sell(self, qty):\n    self.stock = self.stock - qty\n\n# outside the class:\nitem_1.sell(3)\nprint(item_1.stock)"],
    9: ["Same shape as sell(), but the stock goes up.",
        "def restock(self, qty):\n    self.stock = self.stock + qty\n\n# outside the class:\nitem_1.restock(5)\nprint(item_1.stock)"],
    10: ["A comparison like self.stock > 0 is already True or False, so you can return it directly.",
         "def is_available(self):\n    return self.stock > 0\n\n# outside the class:\nitem_2.sell(10)\nprint(item_1.is_available())\nprint(item_2.is_available())"],
    11: ["__str__ must return a string. Python calls it whenever the object is printed.",
         "def __str__(self):\n    return f\"Product {self.name}\"\n\n# outside the class:\nprint(item_1)"],
    12: ["__eq__ receives the other object. Compare the two names and return the result.",
         "def __eq__(self, other):\n    return self.name == other.name\n\n# outside the class:\nitem_3 = Product('Cyber Rice', 55)\nprint(item_1 == item_3)\nprint(item_1 == item_2)"],
    13: ["A second class, outside Product. Its list starts empty, and add() appends to it.",
         "class Stall:\n    def __init__(self):\n        self.items = []\n\n    def add(self, item):\n        self.items.append(item)"],
    14: ["Create the Stall, then call add() twice.",
         "stall = Stall()\nstall.add(item_1)\nstall.add(item_2)\nprint(len(stall.items))"],
    15: ["__len__ returns a number. Reuse len() on the inner list.",
         "def __len__(self):\n    return len(self.items)\n\n# outside the class:\nprint(len(stall))"],
    16: ["__getitem__ receives the index. Return the same index of the list.",
         "def __getitem__(self, index):\n    return self.items[index]\n\n# outside the class:\nprint(stall[1])"],
    17: ["__contains__ receives the thing being searched for. The in operator can do the work.",
         "def __contains__(self, item):\n    return item in self.items\n\n# outside the class:\nprint(item_1 in stall)\nprint(item_3 in stall)"],
    18: ["__iter__ hands Python an iterator over the inner list.",
         "def __iter__(self):\n    return iter(self.items)\n\n# outside the class:\nfor item in stall:\n    print(item.name)"],
    19: ["Start a total at 0, add price * stock for each item in the loop, then return the total after the loop.",
         "def total_value(self):\n    total = 0\n    for item in self.items:\n        total += item.price * item.stock\n    return total\n\n# outside the class:\nprint(stall.total_value())"],
    20: ["The parent goes in parentheses after the child's name. pass is enough for the body.",
         "class FoodItem(Product):\n    pass\n\nmeal = FoodItem('Adobo Bowl', 120)\nprint(meal.label())"],
    21: ["super().__init__(...) runs the parent's initializer. Then store the new attribute.",
         "class FoodItem(Product):\n    def __init__(self, name, price, calories=0):\n        super().__init__(name, price)\n        self.calories = calories\n\nmeal_2 = FoodItem('Mochi Cake', 80, 300)\nprint(meal_2.calories)\nprint(meal.calories)"],
    22: ["Same name as the parent's method, so FoodItem's version wins.",
         "def __str__(self):\n    return f\"Food {self.name}\"\n\n# outside the class:\nprint(meal_2)"],
    23: ["isinstance takes the object first and the class second.",
         "print(isinstance(meal_2, FoodItem))\nprint(isinstance(meal_2, Product))\nprint(isinstance(item_1, FoodItem))"],
    24: ["Put @classmethod right above the def. Split the text, convert the price with int(), and build the object with cls(...).",
         "@classmethod\ndef from_text(cls, text):\n    name, price = text.split(':')\n    return cls(name, int(price))\n\n# outside the class:\nitem_4 = Product.from_text('Pandesal:5')\nprint(item_4.label())"],
    25: ["A static method has no self. Call it from the class itself.",
         "@staticmethod\ndef is_valid_price(price):\n    return price > 0\n\n# outside the class:\nprint(Product.is_valid_price(10))\nprint(Product.is_valid_price(-1))"],
    26: ["@property goes right above the def. Reading item_1.worth has no parentheses.",
         "@property\ndef worth(self):\n    return self.price * self.stock\n\n# outside the class:\nprint(item_1.worth)"],
    27: ["The attribute name is a string. The third argument of getattr is only used when the attribute is missing.",
         "print(getattr(item_1, 'name'))\nprint(getattr(item_1, 'promo', 'none'))\nprint(hasattr(item_1, 'promo'))"],
    28: ["setattr takes the object, the attribute name as a string, and the value. delattr takes just the object and the name.",
         "setattr(item_1, 'promo', 'sale')\nprint(item_1.promo)\nprint(hasattr(item_1, 'promo'))\ndelattr(item_1, 'promo')\nprint(hasattr(item_1, 'promo'))"],
    29: ["Add the two objects, print the length, then loop and print the loop variable itself.",
         "stall.add(meal_2)\nstall.add(item_4)\nprint(len(stall))\nfor item in stall:\n    print(item)"],
}


def _is_num(node, value):
    """A plain number, including a negative one like -1."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return _is_num(node.operand, -value)
    return isinstance(node, ast.Constant) and type(node.value) is type(value) and node.value == value


def _pr_attr(var, attr):
    return lambda a: len(a) == 1 and _is_attr(a[0], var, attr)


def _pr_call(var, meth):
    return lambda a: len(a) == 1 and _is_method_call(a[0], var, meth) and not a[0].args


def _decorated(fn, deco):
    return fn is not None and any(_is_name(d, deco) for d in fn.decorator_list)


def _stall_init_ok(t):
    init = _method(_class(t, "Stall"), "__init__")
    if init is None or _params(init) != ["self"]:
        return False
    if "items" not in _self_attrs(init):
        return False
    return any(isinstance(n, ast.List) and not n.elts for n in ast.walk(init))


def _isinstance_print(t, obj, cls):
    return _any_print(t, lambda a: len(a) == 1 and _is_call(a[0], "isinstance", 2)
                      and _is_name(a[0].args[0], obj) and _is_name(a[0].args[1], cls))


# --------------------------------------------------------------------------
# One feature check per step. Each returns (ok, message). Steps are cumulative:
# step N requires features 1..N to still be in the code.
# --------------------------------------------------------------------------
def f1(t):
    if _class(t, "Product") is None:
        return False, "Create the blueprint with class Product: (PascalCase, with a colon) and an indented pass."
    return True, ""


def f2(t):
    init = _method(_class(t, "Product"), "__init__")
    if init is None:
        return False, "Add an __init__ method inside the Product class."
    if _params(init) != ["self", "name", "price"]:
        return False, "__init__ should take exactly self, name and price."
    if not {"name", "price"} <= _self_attrs(init):
        return False, "Store both values with self.name = name and self.price = price."
    return True, ""


def f3(t):
    if not _obj(t, "item_1", "Product", "Cyber Rice", 50):
        return False, "Create item_1 = Product('Cyber Rice', 50)."
    if not _any_print(t, _pr_attr("item_1", "name")):
        return False, "Print item_1.name."
    return True, ""


def f4(t):
    if not _obj(t, "item_2", "Product", "Neon Tea", 30):
        return False, "Create item_2 = Product('Neon Tea', 30)."
    ok = _any_print(t, lambda a: len(a) == 2 and _is_attr(a[0], "item_2", "name") and _is_attr(a[1], "item_2", "price"))
    return (ok, "") if ok else (False, "Print item_2.name and item_2.price in one print(), separated by a comma.")


def f5(t):
    cls = _class(t, "Product")
    ok_attr = any(isinstance(n, ast.Assign) and len(n.targets) == 1 and _is_name(n.targets[0], "currency")
                  and _const(n.value, "PHP") for n in cls.body)
    if not ok_attr:
        return False, "Inside the Product class, outside any method, add currency = 'PHP'."
    if not _any_print(t, _pr_attr("Product", "currency")):
        return False, "Print Product.currency, reading the class attribute from the class itself."
    if not _any_print(t, _pr_attr("item_1", "currency")):
        return False, "Print item_1.currency too, objects can read class attributes."
    return True, ""


def f6(t):
    m = _method(_class(t, "Product"), "label")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a method label(self) to Product that returns the text with return."
    if not _any_print(t, _pr_call("item_1", "label")):
        return False, "Print item_1.label()."
    if not _any_print(t, _pr_call("item_2", "label")):
        return False, "Print item_2.label() too."
    return True, ""


def f7(t):
    init = _method(_class(t, "Product"), "__init__")
    if "stock" not in _self_attrs(init):
        return False, "Inside __init__, add self.stock = 10 (no new parameter)."
    if not _any_print(t, _pr_attr("item_1", "stock")):
        return False, "Print item_1.stock."
    return True, ""


def f8(t):
    m = _method(_class(t, "Product"), "sell")
    if m is None or _params(m) != ["self", "qty"]:
        return False, "Add a method sell(self, qty) to Product."
    if not any(len(c.args) == 1 and _is_num(c.args[0], 3) for c in _method_calls(t, "item_1", "sell")):
        return False, "Call item_1.sell(3)."
    if _count_prints(t, _pr_attr("item_1", "stock")) < 2:
        return False, "Print item_1.stock again, after selling."
    return True, ""


def f9(t):
    m = _method(_class(t, "Product"), "restock")
    if m is None or _params(m) != ["self", "qty"]:
        return False, "Add a method restock(self, qty) to Product."
    if not any(len(c.args) == 1 and _is_num(c.args[0], 5) for c in _method_calls(t, "item_1", "restock")):
        return False, "Call item_1.restock(5)."
    if _count_prints(t, _pr_attr("item_1", "stock")) < 3:
        return False, "Print item_1.stock a third time, after restocking."
    return True, ""


def f10(t):
    m = _method(_class(t, "Product"), "is_available")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a method is_available(self) to Product that returns the comparison."
    if not any(len(c.args) == 1 and _is_num(c.args[0], 10) for c in _method_calls(t, "item_2", "sell")):
        return False, "Call item_2.sell(10) so Neon Tea sells out."
    if not _any_print(t, _pr_call("item_1", "is_available")) or not _any_print(t, _pr_call("item_2", "is_available")):
        return False, "Print item_1.is_available() and item_2.is_available()."
    return True, ""


def f11(t):
    m = _method(_class(t, "Product"), "__str__")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add __str__(self) to Product, and make it return a string."
    if not _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "item_1")):
        return False, "Print the object itself with print(item_1)."
    return True, ""


def f12(t):
    m = _method(_class(t, "Product"), "__eq__")
    if m is None or _params(m) != ["self", "other"] or not _has_return(m):
        return False, "Add __eq__(self, other) to Product, and make it return the comparison."
    if not _obj(t, "item_3", "Product", "Cyber Rice", 55):
        return False, "Create item_3 = Product('Cyber Rice', 55)."
    if not _any_print(t, lambda a: _eq_compare(a, "item_1", "item_3")):
        return False, "Print item_1 == item_3."
    if not _any_print(t, lambda a: _eq_compare(a, "item_1", "item_2")):
        return False, "Print item_1 == item_2."
    return True, ""


def f13(t):
    cls = _class(t, "Stall")
    if cls is None:
        return False, "Create a second class called Stall."
    if not _stall_init_ok(t):
        return False, "Stall's __init__ takes only self and sets self.items = [] (an empty list)."
    m = _method(cls, "add")
    if m is None or len(_params(m)) != 2:
        return False, "Add a method add(self, item) to Stall."
    if not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "append" for n in ast.walk(m)):
        return False, "Inside add(), append the item to self.items."
    return True, ""


def f14(t):
    if not any(isinstance(v, ast.Call) and _is_name(v.func, "Stall") and not v.args for v in _assigns(t, "stall")):
        return False, "Create stall = Stall()."
    adds = [c.args[0].id for c in _method_calls(t, "stall", "add") if len(c.args) == 1 and isinstance(c.args[0], ast.Name)]
    if "item_1" not in adds or "item_2" not in adds:
        return False, "Add both products with stall.add(item_1) and stall.add(item_2)."
    if not _any_print(t, lambda a: len(a) == 1 and _is_call(a[0], "len", 1) and _is_attr(a[0].args[0], "stall", "items")):
        return False, "Print len(stall.items)."
    return True, ""


def f15(t):
    m = _method(_class(t, "Stall"), "__len__")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add __len__(self) to Stall, and make it return the number of items."
    if not _any_print(t, lambda a: len(a) == 1 and _is_call(a[0], "len", 1) and _is_name(a[0].args[0], "stall")):
        return False, "Print len(stall)."
    return True, ""


def f16(t):
    m = _method(_class(t, "Stall"), "__getitem__")
    if m is None or len(_params(m)) != 2 or not _has_return(m):
        return False, "Add __getitem__(self, index) to Stall, and make it return the item."
    if not _any_print(t, lambda a: len(a) == 1 and isinstance(a[0], ast.Subscript)
                      and _is_name(a[0].value, "stall") and _is_num(a[0].slice, 1)):
        return False, "Print stall[1]."
    return True, ""


def f17(t):
    m = _method(_class(t, "Stall"), "__contains__")
    if m is None or len(_params(m)) != 2 or not _has_return(m):
        return False, "Add __contains__(self, item) to Stall, and make it return the result."

    def in_print(var):
        return _any_print(t, lambda a: len(a) == 1 and isinstance(a[0], ast.Compare) and len(a[0].ops) == 1
                          and isinstance(a[0].ops[0], ast.In) and _is_name(a[0].left, var)
                          and _is_name(a[0].comparators[0], "stall"))
    if not in_print("item_1") or not in_print("item_3"):
        return False, "Print item_1 in stall and item_3 in stall."
    return True, ""


def f18(t):
    m = _method(_class(t, "Stall"), "__iter__")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add __iter__(self) to Stall, and make it return iter(self.items)."
    for loop in _loop_over(t, "stall"):
        var = loop.target.id
        if any(len(p.args) == 1 and _is_attr(p.args[0], var, "name") for p in _body_prints(loop)):
            return True, ""
    return False, "Write a for loop over stall and print item.name inside it."


def f19(t):
    m = _method(_class(t, "Stall"), "total_value")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a method total_value(self) to Stall that returns the total."
    if not any(isinstance(n, ast.For) or (isinstance(n, ast.Call) and _is_name(n.func, "sum")) for n in ast.walk(m)):
        return False, "Inside total_value(), loop over the items and add up price * stock."
    if not _any_print(t, _pr_call("stall", "total_value")):
        return False, "Print stall.total_value()."
    return True, ""


def f20(t):
    cls = _class(t, "FoodItem")
    if cls is None or not any(_is_name(b, "Product") for b in cls.bases):
        return False, "Create class FoodItem(Product): so it inherits from Product."
    if not _obj(t, "meal", "FoodItem", "Adobo Bowl", 120):
        return False, "Create meal = FoodItem('Adobo Bowl', 120)."
    if not _any_print(t, _pr_call("meal", "label")):
        return False, "Print meal.label()."
    return True, ""


def f21(t):
    init = _method(_class(t, "FoodItem"), "__init__")
    if init is None or _params(init) != ["self", "name", "price", "calories"] or not init.args.defaults:
        return False, "Give FoodItem an __init__(self, name, price, calories=0) with a default for calories."
    if not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "__init__"
               and isinstance(n.func.value, ast.Call) and _is_name(n.func.value.func, "super") for n in ast.walk(init)):
        return False, "Call the parent's initializer with super().__init__(name, price)."
    if "calories" not in _self_attrs(init):
        return False, "Store self.calories = calories."
    if not _obj(t, "meal_2", "FoodItem", "Mochi Cake", 80, 300):
        return False, "Create meal_2 = FoodItem('Mochi Cake', 80, 300)."
    if not _any_print(t, _pr_attr("meal_2", "calories")) or not _any_print(t, _pr_attr("meal", "calories")):
        return False, "Print meal_2.calories and meal.calories."
    return True, ""


def f22(t):
    m = _method(_class(t, "FoodItem"), "__str__")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add __str__(self) to FoodItem, and make it return a string."
    if not _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "meal_2")):
        return False, "Print the object itself with print(meal_2)."
    return True, ""


def f23(t):
    for obj, cls in (("meal_2", "FoodItem"), ("meal_2", "Product"), ("item_1", "FoodItem")):
        if not _isinstance_print(t, obj, cls):
            return False, f"Print isinstance({obj}, {cls})."
    return True, ""


def f24(t):
    m = _method(_class(t, "Product"), "from_text")
    if not _decorated(m, "classmethod") or _params(m) != ["cls", "text"] or not _has_return(m):
        return False, "Add @classmethod above from_text(cls, text) in Product, and make it return cls(...)."
    ok = any(isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "from_text"
             and _is_name(v.func.value, "Product") and len(v.args) == 1 and _const(v.args[0], "Pandesal:5")
             for v in _assigns(t, "item_4"))
    if not ok:
        return False, "Create item_4 = Product.from_text('Pandesal:5')."
    if not _any_print(t, _pr_call("item_4", "label")):
        return False, "Print item_4.label()."
    return True, ""


def f25(t):
    m = _method(_class(t, "Product"), "is_valid_price")
    if not _decorated(m, "staticmethod") or len(_params(m)) != 1 or _params(m)[0] == "self" or not _has_return(m):
        return False, "Add @staticmethod above is_valid_price(price) in Product, with no self, and make it return the result."

    def call_print(v):
        return _any_print(t, lambda a: len(a) == 1 and isinstance(a[0], ast.Call) and isinstance(a[0].func, ast.Attribute)
                          and a[0].func.attr == "is_valid_price" and _is_name(a[0].func.value, "Product")
                          and len(a[0].args) == 1 and _is_num(a[0].args[0], v))
    if not call_print(10) or not call_print(-1):
        return False, "Print Product.is_valid_price(10) and Product.is_valid_price(-1)."
    return True, ""


def f26(t):
    m = _method(_class(t, "Product"), "worth")
    if not _decorated(m, "property") or _params(m) != ["self"] or not _has_return(m):
        return False, "Add @property above worth(self) in Product, and make it return price times stock."
    if not _any_print(t, _pr_attr("item_1", "worth")):
        return False, "Print item_1.worth, with no parentheses."
    return True, ""


def f27(t):
    def gprint(nargs, third=None):
        def pred(a):
            if len(a) != 1 or not _is_call(a[0], "getattr", nargs):
                return False
            c = a[0]
            return (_is_name(c.args[0], "item_1") and _const(c.args[1], third[0])
                    and (nargs == 2 or _const(c.args[2], third[1])))
        return pred
    if not _any_print(t, gprint(2, ("name",))):
        return False, "Print getattr(item_1, 'name')."
    if not _any_print(t, gprint(3, ("promo", "none"))):
        return False, "Print getattr(item_1, 'promo', 'none') with a default."
    if not _any_print(t, lambda a: len(a) == 1 and _is_call(a[0], "hasattr", 2) and _is_name(a[0].args[0], "item_1")
                      and _const(a[0].args[1], "promo")):
        return False, "Print hasattr(item_1, 'promo')."
    return True, ""


def f28(t):
    def stmt(fname, nargs):
        return any(isinstance(n, ast.Expr) and _is_call(n.value, fname, nargs) and _is_name(n.value.args[0], "item_1")
                   and _const(n.value.args[1], "promo") for n in ast.walk(t))
    if not stmt("setattr", 3):
        return False, "Run setattr(item_1, 'promo', 'sale')."
    if not _any_print(t, _pr_attr("item_1", "promo")):
        return False, "Print item_1.promo."
    if not stmt("delattr", 2):
        return False, "Run delattr(item_1, 'promo')."
    if _count_prints(t, lambda a: len(a) == 1 and _is_call(a[0], "hasattr", 2)) < 3:
        return False, "Print hasattr(item_1, 'promo') once after setattr and once after delattr."
    return True, ""


def f29(t):
    adds = [c.args[0].id for c in _method_calls(t, "stall", "add") if len(c.args) == 1 and isinstance(c.args[0], ast.Name)]
    if "meal_2" not in adds or "item_4" not in adds:
        return False, "Add both with stall.add(meal_2) and stall.add(item_4)."
    if _count_prints(t, lambda a: len(a) == 1 and _is_call(a[0], "len", 1) and _is_name(a[0].args[0], "stall")) < 2:
        return False, "Print len(stall) again, it should show 4 now."
    for loop in _loop_over(t, "stall"):
        var = loop.target.id
        if any(len(p.args) == 1 and _is_name(p.args[0], var) for p in _body_prints(loop)):
            return True, ""
    return False, "Loop over stall and print each item itself, with print(item)."


FEATURES = [None, f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15, f16, f17, f18, f19,
            f20, f21, f22, f23, f24, f25, f26, f27, f28, f29]


def _make_check(step):
    def check(t):
        for n in range(1, step + 1):
            ok, msg = FEATURES[n](t)
            if not ok:
                return False, msg
        return True, ""
    return check


STEP_REQUIREMENTS = {n: [_make_check(n)] for n in range(1, TOTAL_STEPS + 1)}

# --------------------------------------------------------------------------
# Terminal output. NEW_LINES[n] is what step n adds to the terminal when the
# program is written the way the steps describe. A step counts only when the
# real output contains every line expected up to that step (repeats count),
# so a half-working earlier step can't be skipped over.
# --------------------------------------------------------------------------
NEW_LINES = {
    1: [],
    2: [],
    3: ["Cyber Rice"],
    4: ["Neon Tea 30"],
    5: ["PHP", "PHP"],
    6: ["Cyber Rice - 50 PHP", "Neon Tea - 30 PHP"],
    7: ["10"],
    8: ["7"],
    9: ["12"],
    10: ["True", "False"],
    11: ["Product Cyber Rice"],
    12: ["True", "False"],
    13: [],
    14: ["2"],
    15: ["2"],
    16: ["Product Neon Tea"],
    17: ["True", "True"],
    18: ["Cyber Rice", "Neon Tea"],
    19: ["600"],
    20: ["Adobo Bowl - 120 PHP"],
    21: ["300", "0"],
    22: ["Food Mochi Cake"],
    23: ["True", "True", "False"],
    24: ["Pandesal - 5 PHP"],
    25: ["True", "False"],
    26: ["600"],
    27: ["Cyber Rice", "none", "False"],
    28: ["sale", "True", "False"],
    29: ["4", "Product Cyber Rice", "Product Neon Tea", "Food Mochi Cake", "Product Pandesal"],
}


EXPECTED_LINES = {}
_running = []
for _n in range(1, TOTAL_STEPS + 1):
    _running = _running + NEW_LINES[_n]
    EXPECTED_LINES[_n] = list(_running)

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line that don't line up. Check which lines belong inside the class or the method.",
    "SyntaxError": "Python couldn't read that line. Check your colons, quotes, brackets and commas.",
    "NameError": "Python doesn't know one of those names. Check the spelling, and whether the variable or class is created before you use it.",
    "TypeError": "Something got the wrong arguments. Every method needs self as its first parameter, and a call must pass the rest.",
    "AttributeError": "Python can't find that attribute or method. Check the spelling, and that you wrote self. inside the class.",
    "ValueError": "A value didn't fit what the code expected. Check the values you pass in.",
    "RecursionError": "A method is calling itself forever. Check that a method isn't using its own name where it needs an attribute.",
}


def _in_order(lines, expected):
    """True when `expected` shows up in `lines` in that order (other lines may sit in between)."""
    it = iter(lines)
    return all(any(ln == want for ln in it) for want in expected)


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `tiyangge_sa_ulap.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "tiyangge_sa_ulap.py"', stderr or "")
    return text.strip()


def _error_tip(stderr):
    last = (stderr or "").strip().splitlines()[-1:] or [""]
    kind = last[0].split(":")[0].strip()
    return _ERROR_TIPS.get(kind, "Your code crashed. Read the last line of the error in the terminal.")


def grade_step(step, code):
    """Grade `code` for `step`.

    Returns a dict:
      passed   bool   — did the step clear?
      counted  bool   — should a failure cost a heart? (False for sandbox-rule blocks)
      stdout / stderr — what to show in the terminal
      message  str    — one short line explaining the result
    """
    result = {"passed": False, "counted": True, "stdout": "", "stderr": "", "message": "", "prints_expected": True}

    if step not in STEP_REQUIREMENTS:
        result.update(counted=False, message="Unknown step.")
        return result

    try:
        outcome = run_code(code or "", allow_attr_builtins=True)
    except SecurityViolation as e:
        result.update(counted=False, stderr=str(e), message="That code isn't allowed in the sandbox.")
        return result

    if outcome["timed_out"]:
        result.update(stderr=outcome["error"] or "Timed out.", message="Your code took too long to run.")
        return result

    stdout = outcome["stdout"].rstrip("\n")
    stderr = _clean_stderr(outcome["stderr"])
    result["stdout"], result["stderr"] = stdout, stderr

    if outcome["error"] or stderr:
        result["message"] = _error_tip(stderr or outcome["error"] or "")
        return result

    try:
        tree = ast.parse(code)
    except SyntaxError:  # can't happen after a clean run, but never trust it
        result["message"] = "Python couldn't read your code."
        return result

    for check in STEP_REQUIREMENTS[step]:
        ok, message = check(tree)
        if not ok:
            result["message"] = message
            return result

    have = Counter(ln.strip() for ln in stdout.splitlines())
    for line, need in Counter(EXPECTED_LINES[step]).items():
        if have[line] < need:
            result["message"] = "The terminal output isn't what this step expects yet. Run it and compare."
            return result
    if not _in_order([ln.strip() for ln in stdout.splitlines()], NEW_LINES[step]):
        result["message"] = "The terminal output isn't what this step expects yet. Run it and compare."
        return result

    result.update(passed=True, message=f"Step {step} cleared!", prints_expected=bool(NEW_LINES[step]))
    return result
