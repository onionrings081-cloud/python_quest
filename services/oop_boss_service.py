"""Boss fight for OOP Village — "The Arcane Nexus".

Same shape and conventions as services/classes_object_boss_service.py, but it
grades a 32-step hands-on workshop about the pillars of OOP. The student
rebuilds the Arcane Nexus Gateway of OOP Village that Polymorra scrambled:

  steps 1-8    ENCAPSULATION  the Artifact class: a private __power, a getter,
               a validating setter, @property + @power.setter, a read-only
               property, and an Inventory that guards its private list
  steps 9-15   INHERITANCE    Lantern(Artifact), super().__init__, new methods,
               a method inherited from the parent, overriding describe() with
               super(), isinstance / issubclass, a second level (CrystalLantern)
  steps 16-22  POLYMORPHISM   Potion(Artifact), use() overridden in each class,
               one loop that calls .use() on everything, duck typing
               (Gateway + activate), __str__ -> describe()
  steps 23-28  ABSTRACTION    abc: Bridge(ABC) with @abstractmethod, concrete
               RopeBridge / VineBridge, BrokenBridge raising TypeError, and
               EnergySystem (abstract + normal method) with CoreAlpha/CoreBeta
  steps 29-32  COMPOSITION    Nexus has a core and a bridge (delegation),
               swapping a part at run time, then everything together through a
               private-list Inventory that hands out a copy

  * STEPS  — the step-by-step instructions shown in the left panel
  * HINTS  — what Russel whispers when a Hint Potion is used (only ever sent
             to the browser AFTER the potion has been paid for)
  * grade_step() — runs the student's code in the existing sandbox
             (services.challenge_service), then checks the code with Python's
             `ast` module (so spacing doesn't matter) and the real terminal
             output against what the step expects.

Nothing here needs getattr / setattr, so the normal (strict) sandbox is used.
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


# --- extra helpers used by the OOP checks ---------------------------------
def _bases(cls):
    """Names of the parent classes of a ClassDef."""
    return [b.id for b in cls.bases if isinstance(b, ast.Name)] if cls is not None else []


def _decorated(fn, deco):
    return fn is not None and any(_is_name(d, deco) for d in fn.decorator_list)


def _setter_of(fn, prop):
    """True when fn is decorated with @<prop>.setter."""
    return fn is not None and any(
        isinstance(d, ast.Attribute) and d.attr == "setter" and _is_name(d.value, prop)
        for d in fn.decorator_list)


def _methods_named(cls, name):
    if cls is None:
        return []
    return [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name]


def _has_raise(fn, exc):
    for n in _walk(fn):
        if isinstance(n, ast.Raise) and n.exc is not None:
            e = n.exc.func if isinstance(n.exc, ast.Call) else n.exc
            if _is_name(e, exc):
                return True
    return False


def _calls_super_method(fn, meth):
    """True when fn contains super().<meth>(...)."""
    for n in _walk(fn):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == meth
                and isinstance(n.func.value, ast.Call) and _is_name(n.func.value.func, "super")):
            return True
    return False


def _calls_self_method(fn, meth):
    first = _params(fn)[0] if _params(fn) else "self"
    return any(_is_method_call(n, first, meth) for n in _walk(fn))


def _tries(tree):
    return [n for n in _walk(tree) if isinstance(n, ast.Try)]


def _handler_names(tr):
    out = []
    for h in tr.handlers:
        if isinstance(h.type, ast.Name):
            out.append(h.type.id)
    return out


def _prints_text(nodes, text):
    """print("text") somewhere inside the given statements."""
    mod = ast.Module(body=list(nodes), type_ignores=[])
    return any(len(a) == 1 and _const(a[0], text) for a in _print_args(mod))


def _try_prints(tree, exc, text, body_pred):
    """A try/except <exc> whose body satisfies body_pred and whose handler prints `text`."""
    for tr in _tries(tree):
        if exc not in _handler_names(tr):
            continue
        body = ast.Module(body=tr.body, type_ignores=[])
        if not body_pred(body):
            continue
        for h in tr.handlers:
            if isinstance(h.type, ast.Name) and h.type.id == exc and _prints_text(h.body, text):
                return True
    return False


def _calls_to(tree, cls_name):
    """Every Name(...) call of the given class name."""
    return [n for n in _walk(tree) if isinstance(n, ast.Call) and _is_name(n.func, cls_name)]


def _print_method_call(tree, var, meth, nargs=0):
    return _any_print(tree, lambda a: len(a) == 1 and _is_method_call(a[0], var, meth) and len(a[0].args) == nargs)


def _count_print_method_call(tree, var, meth, nargs=0):
    return _count_prints(tree, lambda a: len(a) == 1 and _is_method_call(a[0], var, meth) and len(a[0].args) == nargs)


def _print_name(tree, name):
    return _any_print(tree, lambda a: len(a) == 1 and _is_name(a[0], name))


def _default_is(fn, value):
    return len(fn.args.defaults) == 1 and _const(fn.args.defaults[0], value)


def _assign_attr(tree, base, attr):
    """Value nodes of `base.attr = ...`."""
    out = []
    for n in _walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            tg = n.targets[0]
            if isinstance(tg, ast.Attribute) and tg.attr == attr and _is_name(tg.value, base):
                out.append(n.value)
    return out


def _print_isinstance(tree, obj, cls):
    return _any_print(tree, lambda a: len(a) == 1 and _is_call(a[0], "isinstance", 2)
                      and _is_name(a[0].args[0], obj) and _is_name(a[0].args[1], cls))


WORLD_SLUG = "oop-village"
TOTAL_STEPS = 32

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "Polymorra has scrambled the Arcane Nexus, the great gateway of OOP Village. Your job: rebuild it from the ground up with all four pillars of OOP. Keep all your earlier code as you go, every step builds on the last one."),
            ("p", "Pillar one is encapsulation. Start with the Artifact class, the glowing relics that power the village. An Artifact has a public name and a private power, because nobody should be able to set a relic's power from the outside. Two underscores in front of a name make it private:"),
            ("code", "self.__secret = secret"),
            ("p", "Create a class Artifact with an __init__(self, name, power) that stores name as self.name and power as the private self.__power. Then create relic = Artifact('Sun Shard', 40) and print relic.name. The terminal should show Sun Shard."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "A private attribute is hidden from the outside, so the class has to offer a door. A method that returns a value is a getter."),
            ("p", "Add a method get_power(self) to Artifact that returns self.__power. Then print relic.get_power(). The terminal should show 40."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "Prove the lock works. Outside the class, Python cannot find the name __power, so reading it directly raises an AttributeError. Catch the error with try and except:"),
            ("code", "try:\n    risky_line\nexcept AttributeError:\n    print(...)"),
            ("p", "Write a try block that prints relic.__power, and an except AttributeError that prints Locked! The terminal should show Locked!"),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "Getters read data. A setter changes it, and the best part is that it can refuse bad values. A relic's power must stay between 0 and 100."),
            ("p", "Add a method set_power(self, value) to Artifact. If value is between 0 and 100 (inclusive), store it in self.__power. Otherwise print Invalid power. A chained comparison works nicely:"),
            ("code", "if 0 <= value <= 100:"),
            ("p", "Then call relic.set_power(150) and relic.set_power(65), and print relic.get_power(). The terminal should show Invalid power and then 65."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "Pythonistas prefer @property. It lets outside code write relic.power like a normal attribute while your validation still runs behind it."),
            ("code", "@property\ndef power(self):\n    return ...\n\n@power.setter\ndef power(self, value):\n    ..."),
            ("p", "Inside Artifact, add a @property called power that returns self.__power. Right below, add the @power.setter. It stores the value when it is between 0 and 100, and otherwise does raise ValueError('Power must be 0-100'). Keep get_power and set_power too."),
            ("p", "Outside the class, run relic.power = 80, then print relic.power. The terminal should show 80."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "Now watch the setter defend the relic. Try to assign a power that is too large, and catch the ValueError your setter raises."),
            ("p", "Write a try block that runs relic.power = 500, and an except ValueError that prints Rejected. After it, print relic.power again to confirm the old value survived. The terminal should show Rejected and then 80."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "A property with no setter is read-only. That is perfect for values that are calculated, like a relic's rank."),
            ("p", "Add a @property called rank to Artifact. It returns the text Legendary when self.power is 80 or more, otherwise Common. Print relic.rank."),
            ("p", "Then try to overwrite it inside a try block with relic.rank = 'Common'. Python refuses, so add an except AttributeError that prints Read only. The terminal should show Legendary and then Read only."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "Encapsulation also guards collections. The Inventory of Mushrooms and Potions keeps its items in a private list, so nobody can sneak things in without going through add()."),
            ("p", "Create a class Inventory. Its __init__ takes only self and creates an empty private list called self.__items. Add a method add(self, item) that appends to that list, and a method count(self) that returns how many items there are."),
            ("p", "Create bag = Inventory(), add relic with bag.add(relic), and print bag.count(). The terminal should show 1."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "Pillar two is inheritance. A Lantern is an Artifact with extra features, so it should reuse everything instead of copying it. The parent goes in parentheses:"),
            ("code", "class Child(Parent):\n    pass"),
            ("p", "Create a class Lantern that inherits from Artifact, with pass as its body. Then create lamp = Lantern('Moss Lantern', 30) and print lamp.name and lamp.power. Lantern has no code of its own, yet the terminal should show Moss Lantern and 30."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "Lanterns burn fuel. Give Lantern its own __init__(self, name, power, fuel=100). Call the parent's initializer first with super(), then store the new attribute:"),
            ("code", "super().__init__(name, power)\nself.fuel = fuel"),
            ("p", "The default fuel=100 keeps your first lamp working. Create lamp2 = Lantern('Crystal Lantern', 70, 60). Then print lamp2.fuel and lamp.fuel. The terminal should show 60 and 100."),
        ],
    },
    {   # 11
        "blocks": [
            ("p", "A child can add brand new methods. Add light(self) to Lantern. It lowers self.fuel by 10 and returns the text name glows, for example Crystal Lantern glows. An f-string does it:"),
            ("code", "return f\"{self.name} glows\""),
            ("p", "Print lamp2.light() and then lamp2.fuel. The terminal should show Crystal Lantern glows and 50."),
        ],
    },
    {   # 12
        "blocks": [
            ("p", "Methods written in the parent are inherited by every child. Add a method boost(self, amount) to Artifact (the parent, not Lantern) that raises the power by amount. Use the property, so the 0 to 100 rule still protects it:"),
            ("code", "self.power = self.power + amount"),
            ("p", "Now call lamp.boost(20) on the lamp, a Lantern, and print lamp.power. Lantern never wrote boost, but the terminal should show 50."),
        ],
    },
    {   # 13
        "blocks": [
            ("p", "A child can override a parent's method by using the same name. Python picks the child's version first. Inside the child you can still call the parent's version with super(). Why? Because a child cannot touch the parent's private __power directly. It must go through the parent's public methods."),
            ("p", "Add describe(self) to Artifact that returns text like Sun Shard (power 80), using self.name and self.power. Then add describe(self) to Lantern that returns the parent's text plus the fuel:"),
            ("code", "return super().describe() + f\" [fuel {self.fuel}]\""),
            ("p", "Print relic.describe() and then lamp2.describe(). The terminal should show Sun Shard (power 80) and Crystal Lantern (power 70) [fuel 50]."),
        ],
    },
    {   # 14
        "blocks": [
            ("p", "isinstance(object, Class) asks whether an object belongs to a class, parents included. issubclass(Child, Parent) asks the same about two classes. Both answer True or False."),
            ("p", "Print isinstance(lamp2, Lantern), isinstance(lamp2, Artifact), isinstance(relic, Lantern) and issubclass(Lantern, Artifact), in that order. A Lantern is also an Artifact, but a plain Artifact is not a Lantern. The terminal should show True, True, False and True."),
        ],
    },
    {   # 15
        "blocks": [
            ("p", "Inheritance can go many levels deep. A CrystalLantern is a special Lantern that boosts its own power every time it lights. It overrides light() but still reuses the parent's version:"),
            ("code", "def light(self):\n    self.boost(10)\n    return super().light() + \" brightly\""),
            ("p", "Create a class CrystalLantern that inherits from Lantern with that light method. Then create gem = CrystalLantern('Prism Lantern', 50, 40) and print gem.light(), gem.power and isinstance(gem, Artifact). The terminal should show Prism Lantern glows brightly, 60 and True."),
        ],
    },
    {   # 16
        "blocks": [
            ("p", "Pillar three is polymorphism, one call with many behaviors. For that we need a different kind of Artifact. Create a class Potion that inherits from Artifact. Its __init__(self, name, power, doses=3) calls super().__init__(name, power) and stores self.doses."),
            ("p", "Create elixir = Potion('Glow Mushroom Brew', 25) and print elixir.doses. The terminal should show 3."),
        ],
    },
    {   # 17
        "blocks": [
            ("p", "Every artifact in the village can be used. Add a method use(self) to Artifact that returns the text name hums with power power. For example Sun Shard hums with 80 power."),
            ("p", "Print relic.use(). The terminal should show Sun Shard hums with 80 power."),
        ],
    },
    {   # 18
        "blocks": [
            ("p", "A lantern should not hum, it should glow. Override use(self) in Lantern so that it returns self.light()."),
            ("p", "Print lamp2.use(). The terminal should show Crystal Lantern glows."),
        ],
    },
    {   # 19
        "blocks": [
            ("p", "A potion is drunk, one dose at a time. Override use(self) in Potion. If self.doses is more than 0, lower the doses by 1 and return the text name restores power HP, like Glow Mushroom Brew restores 25 HP. Otherwise return the text name is empty."),
            ("p", "Print elixir.use(). The terminal should show Glow Mushroom Brew restores 25 HP."),
        ],
    },
    {   # 20
        "blocks": [
            ("p", "Here is the payoff. Three different classes, one method name. Put the three objects in a list called things (relic, lamp2, elixir, in that order). Loop over it with thing as the loop variable and print thing.use() each time."),
            ("p", "The loop never asks what kind of object it holds. The terminal should show Sun Shard hums with 80 power, Crystal Lantern glows and Glow Mushroom Brew restores 25 HP."),
        ],
    },
    {   # 21
        "blocks": [
            ("p", "Python goes further with duck typing: if an object has the method, it works, even if the class has no parent in common. Create a class Gateway with no parent, whose use(self) returns The Arcane Nexus Gateway opens."),
            ("p", "Then write a function activate(thing) that prints thing.use(). Call activate(gem) and activate(Gateway()). Watch gem: its use() is inherited from Lantern, but it calls light(), and Python picks the CrystalLantern version. The terminal should show Prism Lantern glows brightly and The Arcane Nexus Gateway opens."),
        ],
    },
    {   # 22
        "blocks": [
            ("p", "Special methods are polymorphism too. Python's print() calls __str__ on any object. Add __str__(self) to Artifact that returns self.describe(), so each artifact is printed with its own describe()."),
            ("p", "Print relic and then print elixir, the objects themselves. The terminal should show Sun Shard (power 80) and Glow Mushroom Brew (power 25)."),
        ],
    },
    {   # 23
        "blocks": [
            ("p", "Pillar four is abstraction: a contract that says what every child must be able to do, without saying how. The Bridge Interface is the contract of the village's bridges. It comes from the abc module:"),
            ("code", "from abc import ABC, abstractmethod\n\nclass Thing(ABC):\n    @abstractmethod\n    def action(self):\n        pass"),
            ("p", "Import ABC and abstractmethod, and create an abstract class Bridge(ABC) with an abstract method cross(self, traveler) (with pass as its body)."),
            ("p", "An abstract class cannot be created. Prove it: in a try block run Bridge(), and in an except TypeError print Cannot build an abstract bridge. The terminal should show Cannot build an abstract bridge."),
        ],
    },
    {   # 24
        "blocks": [
            ("p", "A concrete class fills in the contract. Create RopeBridge(Bridge) with a cross(self, traveler) method that returns the text traveler crosses the rope bridge."),
            ("p", "Print RopeBridge().cross('Scout'). The terminal should show Scout crosses the rope bridge."),
        ],
    },
    {   # 25
        "blocks": [
            ("p", "Another bridge, same contract. Create VineBridge(Bridge) whose cross(self, traveler) returns the text traveler swings across on vines."),
            ("p", "Loop over the list [RopeBridge(), VineBridge()] with bridge as the loop variable and print bridge.cross('Scout'). The terminal should show Scout crosses the rope bridge and Scout swings across on vines."),
        ],
    },
    {   # 26
        "blocks": [
            ("p", "The contract is enforced. A child that forgets an abstract method is still abstract, so Python refuses to create it. Create a class BrokenBridge(Bridge) with pass as its body."),
            ("p", "In a try block run BrokenBridge(), and in an except TypeError print BrokenBridge is missing cross(). The terminal should show BrokenBridge is missing cross()."),
        ],
    },
    {   # 27
        "blocks": [
            ("p", "Abstract classes can also contain ready-made code that relies on the abstract parts. The parent decides the steps, the children fill in the details. Create an abstract class EnergySystem(ABC):"),
            ("code", "__init__(self, name)      stores self.name\ngenerate(self)           abstract, no body\nreport(self)             normal method"),
            ("p", "report(self) returns the text name produced amount energy, where the amount comes from calling self.generate(). Like this: Stability Core Alpha produced 40 energy."),
            ("p", "Then create CoreAlpha(EnergySystem) whose generate returns 40, build alpha = CoreAlpha('Stability Core Alpha'), and print alpha.report(). The terminal should show Stability Core Alpha produced 40 energy."),
        ],
    },
    {   # 28
        "blocks": [
            ("p", "A second core with a different output. Create CoreBeta(EnergySystem) whose generate returns 75, build beta = CoreBeta('Stability Core Beta'), and print beta.report()."),
            ("p", "report() was written once and works for both cores. The terminal should show Stability Core Beta produced 75 energy."),
        ],
    },
    {   # 29
        "blocks": [
            ("p", "Last idea: composition. Objects can be built out of other objects, a has-a relationship. The Arcane Nexus is not a kind of core and not a kind of bridge, it has a core and a bridge."),
            ("p", "Create a class Nexus with __init__(self, core, bridge) that stores both. Add power_on(self), which returns self.core.report(), and travel(self, traveler), which returns self.bridge.cross(traveler). The Nexus delegates the work to the parts it holds."),
            ("p", "Create nexus = Nexus(beta, VineBridge()). Print nexus.power_on() and nexus.travel('Hero'). The terminal should show Stability Core Beta produced 75 energy and Hero swings across on vines."),
        ],
    },
    {   # 30
        "blocks": [
            ("p", "Parts can be swapped while the program runs, and Nexus does not change at all. Replace the core by assigning a new one to the attribute: nexus.core = alpha."),
            ("p", "Then print nexus.power_on() again. The terminal should show Stability Core Alpha produced 40 energy."),
        ],
    },
    {   # 31
        "blocks": [
            ("p", "Almost there. Put the other treasures in the Mushrooms and Potions bag. Call bag.add() for lamp2, then elixir, then gem, in that order."),
            ("p", "Print bag.count(). The terminal should show 4."),
        ],
    },
    {   # 32
        "blocks": [
            ("p", "Final step: let the village use everything at once. The bag keeps its list private, so give it a safe way to look inside. Add a @property called items to Inventory that returns a copy of the private list:"),
            ("code", "return list(self.__items)"),
            ("p", "A copy means outsiders can read the items but can never change the real list. Then write a for loop over bag.items with item as the loop variable and print item.use() each time."),
            ("p", "Four different objects, one call. The terminal should show Sun Shard hums with 80 power, Crystal Lantern glows, Glow Mushroom Brew restores 25 HP and Prism Lantern glows brightly."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["Two underscores in front of the attribute name make it private. print the public name with relic.name.",
        "class Artifact:\n    def __init__(self, name, power):\n        self.name = name\n        self.__power = power\n\nrelic = Artifact('Sun Shard', 40)\nprint(relic.name)"],
    2: ["Inside the class the private name works normally, so the getter can return it.",
        "def get_power(self):\n    return self.__power\n\n# outside the class:\nprint(relic.get_power())"],
    3: ["Put the risky line in try, and catch AttributeError in except.",
        "try:\n    print(relic.__power)\nexcept AttributeError:\n    print('Locked!')"],
    4: ["Check the range with 0 <= value <= 100. Store the value in the if branch and print in the else branch.",
        "def set_power(self, value):\n    if 0 <= value <= 100:\n        self.__power = value\n    else:\n        print('Invalid power')\n\n# outside the class:\nrelic.set_power(150)\nrelic.set_power(65)\nprint(relic.get_power())"],
    5: ["@property goes above the getter. The setter is decorated with @power.setter and has the same method name. Use raise ValueError(...) in the else branch.",
        "@property\ndef power(self):\n    return self.__power\n\n@power.setter\ndef power(self, value):\n    if 0 <= value <= 100:\n        self.__power = value\n    else:\n        raise ValueError('Power must be 0-100')\n\n# outside the class:\nrelic.power = 80\nprint(relic.power)"],
    6: ["The setter raises ValueError, so catch exactly that.",
        "try:\n    relic.power = 500\nexcept ValueError:\n    print('Rejected')\nprint(relic.power)"],
    7: ["A property with no setter can only be read. Writing to it raises AttributeError.",
        "@property\ndef rank(self):\n    if self.power >= 80:\n        return 'Legendary'\n    return 'Common'\n\n# outside the class:\nprint(relic.rank)\ntry:\n    relic.rank = 'Common'\nexcept AttributeError:\n    print('Read only')"],
    8: ["The list is private, so name it self.__items. add() appends and count() returns len().",
        "class Inventory:\n    def __init__(self):\n        self.__items = []\n\n    def add(self, item):\n        self.__items.append(item)\n\n    def count(self):\n        return len(self.__items)\n\nbag = Inventory()\nbag.add(relic)\nprint(bag.count())"],
    9: ["The parent goes in parentheses. pass is enough for the body, the init is inherited.",
        "class Lantern(Artifact):\n    pass\n\nlamp = Lantern('Moss Lantern', 30)\nprint(lamp.name)\nprint(lamp.power)"],
    10: ["super().__init__(...) runs the parent's initializer. Then store the new attribute. Replace the pass.",
         "class Lantern(Artifact):\n    def __init__(self, name, power, fuel=100):\n        super().__init__(name, power)\n        self.fuel = fuel\n\nlamp2 = Lantern('Crystal Lantern', 70, 60)\nprint(lamp2.fuel)\nprint(lamp.fuel)"],
    11: ["Change self.fuel inside the method, then return the f-string.",
         "def light(self):\n    self.fuel = self.fuel - 10\n    return f\"{self.name} glows\"\n\n# outside the class:\nprint(lamp2.light())\nprint(lamp2.fuel)"],
    12: ["Write boost inside Artifact, not Lantern. Assigning to self.power runs the setter, so the 0 to 100 rule still applies.",
         "def boost(self, amount):\n    self.power = self.power + amount\n\n# outside the class:\nlamp.boost(20)\nprint(lamp.power)"],
    13: ["Artifact.describe returns the plain text. Lantern.describe starts from super().describe() and adds the fuel.",
         "# inside Artifact:\ndef describe(self):\n    return f\"{self.name} (power {self.power})\"\n\n# inside Lantern:\ndef describe(self):\n    return super().describe() + f\" [fuel {self.fuel}]\"\n\n# outside:\nprint(relic.describe())\nprint(lamp2.describe())"],
    14: ["isinstance takes the object first and the class second. issubclass takes two classes.",
         "print(isinstance(lamp2, Lantern))\nprint(isinstance(lamp2, Artifact))\nprint(isinstance(relic, Lantern))\nprint(issubclass(Lantern, Artifact))"],
    15: ["The child class goes below Lantern. super().light() reaches the Lantern version.",
         "class CrystalLantern(Lantern):\n    def light(self):\n        self.boost(10)\n        return super().light() + ' brightly'\n\ngem = CrystalLantern('Prism Lantern', 50, 40)\nprint(gem.light())\nprint(gem.power)\nprint(isinstance(gem, Artifact))"],
    16: ["Same pattern as Lantern: call super().__init__, then store the new attribute.",
         "class Potion(Artifact):\n    def __init__(self, name, power, doses=3):\n        super().__init__(name, power)\n        self.doses = doses\n\nelixir = Potion('Glow Mushroom Brew', 25)\nprint(elixir.doses)"],
    17: ["Add it inside Artifact. An f-string with self.name and self.power does the job.",
         "def use(self):\n    return f\"{self.name} hums with {self.power} power\"\n\n# outside the class:\nprint(relic.use())"],
    18: ["Add a use method inside Lantern that just hands the work to light().",
         "def use(self):\n    return self.light()\n\n# outside the class:\nprint(lamp2.use())"],
    19: ["Check the doses first. If there are some, use one up and return the message. If not, return the empty message.",
         "def use(self):\n    if self.doses > 0:\n        self.doses = self.doses - 1\n        return f\"{self.name} restores {self.power} HP\"\n    return f\"{self.name} is empty\"\n\n# outside the class:\nprint(elixir.use())"],
    20: ["A normal for loop over a list. The same call, thing.use(), works for every object.",
         "things = [relic, lamp2, elixir]\nfor thing in things:\n    print(thing.use())"],
    21: ["Gateway has no parent, only a use method. activate just prints whatever use() returns.",
         "class Gateway:\n    def use(self):\n        return 'The Arcane Nexus Gateway opens'\n\ndef activate(thing):\n    print(thing.use())\n\nactivate(gem)\nactivate(Gateway())"],
    22: ["__str__ must return a string. Let it return self.describe().",
         "# inside Artifact:\ndef __str__(self):\n    return self.describe()\n\n# outside:\nprint(relic)\nprint(elixir)"],
    23: ["Import both names. The abstract method keeps its decorator and a pass body. Instantiating the abstract class raises TypeError.",
         "from abc import ABC, abstractmethod\n\nclass Bridge(ABC):\n    @abstractmethod\n    def cross(self, traveler):\n        pass\n\ntry:\n    Bridge()\nexcept TypeError:\n    print('Cannot build an abstract bridge')"],
    24: ["The child puts a real body in cross(). Build the text with an f-string.",
         "class RopeBridge(Bridge):\n    def cross(self, traveler):\n        return f\"{traveler} crosses the rope bridge\"\n\nprint(RopeBridge().cross('Scout'))"],
    25: ["Same method name in a second class. The loop uses a list of two new objects.",
         "class VineBridge(Bridge):\n    def cross(self, traveler):\n        return f\"{traveler} swings across on vines\"\n\nfor bridge in [RopeBridge(), VineBridge()]:\n    print(bridge.cross('Scout'))"],
    26: ["The child has no cross method at all, so Python will not create it.",
         "class BrokenBridge(Bridge):\n    pass\n\ntry:\n    BrokenBridge()\nexcept TypeError:\n    print('BrokenBridge is missing cross()')"],
    27: ["report() is a normal method that calls self.generate(). Only generate is abstract.",
         "class EnergySystem(ABC):\n    def __init__(self, name):\n        self.name = name\n\n    @abstractmethod\n    def generate(self):\n        pass\n\n    def report(self):\n        return f\"{self.name} produced {self.generate()} energy\"\n\nclass CoreAlpha(EnergySystem):\n    def generate(self):\n        return 40\n\nalpha = CoreAlpha('Stability Core Alpha')\nprint(alpha.report())"],
    28: ["Only generate() needs to be written again. report() is inherited.",
         "class CoreBeta(EnergySystem):\n    def generate(self):\n        return 75\n\nbeta = CoreBeta('Stability Core Beta')\nprint(beta.report())"],
    29: ["The Nexus only stores its parts and asks them to do the work.",
         "class Nexus:\n    def __init__(self, core, bridge):\n        self.core = core\n        self.bridge = bridge\n\n    def power_on(self):\n        return self.core.report()\n\n    def travel(self, traveler):\n        return self.bridge.cross(traveler)\n\nnexus = Nexus(beta, VineBridge())\nprint(nexus.power_on())\nprint(nexus.travel('Hero'))"],
    30: ["core is a normal attribute, so assign a new one to it.",
         "nexus.core = alpha\nprint(nexus.power_on())"],
    31: ["Three calls to add, then count.",
         "bag.add(lamp2)\nbag.add(elixir)\nbag.add(gem)\nprint(bag.count())"],
    32: ["Add the property inside Inventory. list(...) makes a copy.",
         "# inside Inventory:\n@property\ndef items(self):\n    return list(self.__items)\n\n# outside:\nfor item in bag.items:\n    print(item.use())"],
}


# --------------------------------------------------------------------------
# One feature check per step. Each returns (ok, message). Steps are cumulative:
# step N requires features 1..N to still be in the code.
# --------------------------------------------------------------------------
def f1(t):
    cls = _class(t, "Artifact")
    if cls is None:
        return False, "Create the class with class Artifact: (PascalCase, with a colon)."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "name", "power"]:
        return False, "Artifact needs __init__(self, name, power)."
    attrs = _self_attrs(init)
    if "name" not in attrs:
        return False, "Store the name with self.name = name."
    if "__power" not in attrs:
        return False, "Store the power as a private attribute: self.__power = power (two underscores)."
    if not _obj(t, "relic", "Artifact", "Sun Shard", 40):
        return False, "Create relic = Artifact('Sun Shard', 40)."
    if not _any_print(t, _pr_attr("relic", "name")):
        return False, "Print relic.name."
    return True, ""


def f2(t):
    m = _method(_class(t, "Artifact"), "get_power")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a method get_power(self) to Artifact that returns self.__power."
    if not _print_method_call(t, "relic", "get_power"):
        return False, "Print relic.get_power()."
    return True, ""


def f3(t):
    ok = _try_prints(t, "AttributeError", "Locked!",
                     lambda body: any(_is_attr(n, "relic", "__power") for n in ast.walk(body)))
    if not ok:
        return False, "Use try: print(relic.__power), then except AttributeError: print('Locked!')."
    return True, ""


def f4(t):
    m = _method(_class(t, "Artifact"), "set_power")
    if m is None or _params(m) != ["self", "value"]:
        return False, "Add a method set_power(self, value) to Artifact."
    if not any(isinstance(n, ast.If) for n in _walk(m)) or "__power" not in _self_attrs(m):
        return False, "Inside set_power, use an if: when the value is allowed, store it in self.__power."
    if not _prints_text(m.body, "Invalid power"):
        return False, "When the value is not between 0 and 100, print Invalid power."
    calls = _method_calls(t, "relic", "set_power")
    nums = [c.args[0] for c in calls if len(c.args) == 1]
    if not (any(_is_num(a, 150) for a in nums) and any(_is_num(a, 65) for a in nums)):
        return False, "Call relic.set_power(150) and relic.set_power(65)."
    if _count_print_method_call(t, "relic", "get_power") < 2:
        return False, "Print relic.get_power() again after the two set_power calls."
    return True, ""


def f5(t):
    cls = _class(t, "Artifact")
    getters = [m for m in _methods_named(cls, "power") if _decorated(m, "property")]
    setters = [m for m in _methods_named(cls, "power") if _setter_of(m, "power")]
    if not getters:
        return False, "Add a method power(self) decorated with @property that returns self.__power."
    if not setters:
        return False, "Add a second method power(self, value) decorated with @power.setter."
    s = setters[0]
    if not any(isinstance(n, ast.If) for n in _walk(s)) or "__power" not in _self_attrs(s):
        return False, "In the setter, store the value in self.__power only when it is between 0 and 100."
    if not _has_raise(s, "ValueError"):
        return False, "In the setter, raise ValueError('Power must be 0-100') for a bad value."
    if not any(_is_num(v, 80) for v in _assign_attr(t, "relic", "power")):
        return False, "Run relic.power = 80 (no parentheses, it is a property)."
    if not _any_print(t, _pr_attr("relic", "power")):
        return False, "Print relic.power."
    return True, ""


def f6(t):
    ok = _try_prints(t, "ValueError", "Rejected",
                     lambda body: any(isinstance(n, ast.Assign) and any(
                         isinstance(tg, ast.Attribute) and tg.attr == "power" and _is_name(tg.value, "relic")
                         for tg in n.targets) for n in ast.walk(body)))
    if not ok:
        return False, "Use try: relic.power = 500, then except ValueError: print('Rejected')."
    if _count_prints(t, _pr_attr("relic", "power")) < 2:
        return False, "Print relic.power once more after the try block."
    return True, ""


def f7(t):
    cls = _class(t, "Artifact")
    rk = [m for m in _methods_named(cls, "rank") if _decorated(m, "property")]
    if not rk or not _has_return(rk[0]):
        return False, "Add a method rank(self) decorated with @property that returns the text."
    if _setter_of(next(iter(_methods_named(cls, "rank")), None), "rank"):
        return False, "rank must stay read-only, so do not write a setter for it."
    if not _any_print(t, _pr_attr("relic", "rank")):
        return False, "Print relic.rank."
    ok = _try_prints(t, "AttributeError", "Read only",
                     lambda body: any(isinstance(n, ast.Assign) and any(
                         isinstance(tg, ast.Attribute) and tg.attr == "rank" and _is_name(tg.value, "relic")
                         for tg in n.targets) for n in ast.walk(body)))
    if not ok:
        return False, "Use try: relic.rank = 'Common', then except AttributeError: print('Read only')."
    return True, ""


def f8(t):
    cls = _class(t, "Inventory")
    if cls is None:
        return False, "Create a class called Inventory."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self"] or "__items" not in _self_attrs(init):
        return False, "Inventory.__init__ takes only self and creates the private list self.__items."
    if not any(isinstance(n, ast.List) and not n.elts for n in ast.walk(init)):
        return False, "Start self.__items as an empty list []."
    add = _method(cls, "add")
    if add is None or _params(add) != ["self", "item"] or not any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "append"
            for n in _walk(add)):
        return False, "Add a method add(self, item) that appends the item to the list."
    cnt = _method(cls, "count")
    if cnt is None or _params(cnt) != ["self"] or not _has_return(cnt):
        return False, "Add a method count(self) that returns the number of items."
    if not any(isinstance(v, ast.Call) and _is_name(v.func, "Inventory") for v in _assigns(t, "bag")):
        return False, "Create bag = Inventory()."
    if not any(len(c.args) == 1 and _is_name(c.args[0], "relic") for c in _method_calls(t, "bag", "add")):
        return False, "Add the relic with bag.add(relic)."
    if not _print_method_call(t, "bag", "count"):
        return False, "Print bag.count()."
    return True, ""


def f9(t):
    cls = _class(t, "Lantern")
    if cls is None or _bases(cls) != ["Artifact"]:
        return False, "Create class Lantern(Artifact): so it inherits from Artifact."
    if not _obj(t, "lamp", "Lantern", "Moss Lantern", 30):
        return False, "Create lamp = Lantern('Moss Lantern', 30)."
    if not _any_print(t, _pr_attr("lamp", "name")) or not _any_print(t, _pr_attr("lamp", "power")):
        return False, "Print lamp.name and lamp.power."
    return True, ""


def f10(t):
    init = _method(_class(t, "Lantern"), "__init__")
    if init is None or _params(init) != ["self", "name", "power", "fuel"]:
        return False, "Give Lantern an __init__(self, name, power, fuel=100)."
    if not _default_is(init, 100):
        return False, "Fuel needs a default value of 100: fuel=100."
    if not _calls_super_method(init, "__init__"):
        return False, "Call the parent's initializer first: super().__init__(name, power)."
    if "fuel" not in _self_attrs(init):
        return False, "Store the new attribute with self.fuel = fuel."
    if not _obj(t, "lamp2", "Lantern", "Crystal Lantern", 70, 60):
        return False, "Create lamp2 = Lantern('Crystal Lantern', 70, 60)."
    if not _any_print(t, _pr_attr("lamp2", "fuel")) or not _any_print(t, _pr_attr("lamp", "fuel")):
        return False, "Print lamp2.fuel and lamp.fuel."
    return True, ""


def f11(t):
    m = _method(_class(t, "Lantern"), "light")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a method light(self) to Lantern that returns the text."
    if "fuel" not in _self_attrs(m):
        return False, "light() should lower the fuel: self.fuel = self.fuel - 10."
    if not _print_method_call(t, "lamp2", "light"):
        return False, "Print lamp2.light()."
    if _count_prints(t, _pr_attr("lamp2", "fuel")) < 2:
        return False, "Print lamp2.fuel again after calling light()."
    return True, ""


def f12(t):
    m = _method(_class(t, "Artifact"), "boost")
    if m is None or _params(m) != ["self", "amount"]:
        return False, "Add a method boost(self, amount) to Artifact (the parent class)."
    if not ({"power", "__power"} & _self_attrs(m)):
        return False, "boost should raise the power: self.power = self.power + amount."
    if _method(_class(t, "Lantern"), "boost") is not None:
        return False, "Write boost in Artifact only. Lantern inherits it."
    if not any(len(c.args) == 1 and _is_num(c.args[0], 20) for c in _method_calls(t, "lamp", "boost")):
        return False, "Call lamp.boost(20)."
    if _count_prints(t, _pr_attr("lamp", "power")) < 2:
        return False, "Print lamp.power again after boosting."
    return True, ""


def f13(t):
    a = _method(_class(t, "Artifact"), "describe")
    l = _method(_class(t, "Lantern"), "describe")
    if a is None or _params(a) != ["self"] or not _has_return(a):
        return False, "Add describe(self) to Artifact that returns the text."
    if l is None or _params(l) != ["self"] or not _has_return(l):
        return False, "Add describe(self) to Lantern, too. It overrides the parent's version."
    if not _calls_super_method(l, "describe"):
        return False, "Inside Lantern.describe, start from the parent's text with super().describe()."
    if not _print_method_call(t, "relic", "describe") or not _print_method_call(t, "lamp2", "describe"):
        return False, "Print relic.describe() and lamp2.describe()."
    return True, ""


def f14(t):
    if not (_print_isinstance(t, "lamp2", "Lantern") and _print_isinstance(t, "lamp2", "Artifact")
            and _print_isinstance(t, "relic", "Lantern")):
        return False, "Print isinstance(lamp2, Lantern), isinstance(lamp2, Artifact) and isinstance(relic, Lantern)."
    if not _any_print(t, lambda a: len(a) == 1 and _is_call(a[0], "issubclass", 2)
                      and _is_name(a[0].args[0], "Lantern") and _is_name(a[0].args[1], "Artifact")):
        return False, "Also print issubclass(Lantern, Artifact)."
    return True, ""


def f15(t):
    cls = _class(t, "CrystalLantern")
    if cls is None or _bases(cls) != ["Lantern"]:
        return False, "Create class CrystalLantern(Lantern):"
    m = _method(cls, "light")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "CrystalLantern needs its own light(self) that returns the text."
    if not _calls_self_method(m, "boost"):
        return False, "Inside light(), boost the power first with self.boost(10)."
    if not _calls_super_method(m, "light"):
        return False, "Reuse the parent's light with super().light()."
    if not _obj(t, "gem", "CrystalLantern", "Prism Lantern", 50, 40):
        return False, "Create gem = CrystalLantern('Prism Lantern', 50, 40)."
    if not _print_method_call(t, "gem", "light") or not _any_print(t, _pr_attr("gem", "power")):
        return False, "Print gem.light() and gem.power."
    if not _print_isinstance(t, "gem", "Artifact"):
        return False, "Also print isinstance(gem, Artifact)."
    return True, ""


def f16(t):
    cls = _class(t, "Potion")
    if cls is None or _bases(cls) != ["Artifact"]:
        return False, "Create class Potion(Artifact):"
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "name", "power", "doses"] or not _default_is(init, 3):
        return False, "Potion needs __init__(self, name, power, doses=3)."
    if not _calls_super_method(init, "__init__") or "doses" not in _self_attrs(init):
        return False, "Call super().__init__(name, power) and store self.doses = doses."
    if not _obj(t, "elixir", "Potion", "Glow Mushroom Brew", 25):
        return False, "Create elixir = Potion('Glow Mushroom Brew', 25)."
    if not _any_print(t, _pr_attr("elixir", "doses")):
        return False, "Print elixir.doses."
    return True, ""


def f17(t):
    m = _method(_class(t, "Artifact"), "use")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a method use(self) to Artifact that returns the text."
    if not _print_method_call(t, "relic", "use"):
        return False, "Print relic.use()."
    return True, ""


def f18(t):
    m = _method(_class(t, "Lantern"), "use")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a use(self) method to Lantern that returns self.light()."
    if not _calls_self_method(m, "light"):
        return False, "Lantern.use should hand the work to self.light()."
    if not _print_method_call(t, "lamp2", "use"):
        return False, "Print lamp2.use()."
    return True, ""


def f19(t):
    m = _method(_class(t, "Potion"), "use")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add a use(self) method to Potion."
    if not any(isinstance(n, ast.If) for n in _walk(m)) or "doses" not in _self_attrs(m):
        return False, "In Potion.use, check the doses with an if and lower self.doses by 1 when it is used."
    if not _print_method_call(t, "elixir", "use"):
        return False, "Print elixir.use()."
    return True, ""


def f20(t):
    vals = _assigns(t, "things")
    ok_list = any(isinstance(v, ast.List) and [e.id for e in v.elts if isinstance(e, ast.Name)] == ["relic", "lamp2", "elixir"]
                  and len(v.elts) == 3 for v in vals)
    if not ok_list:
        return False, "Create things = [relic, lamp2, elixir] (in that order)."
    for loop in _loop_over(t, "things"):
        var = loop.target.id
        if any(len(p.args) == 1 and _is_method_call(p.args[0], var, "use") for p in _body_prints(loop)):
            return True, ""
    return False, "Loop over things and print thing.use() each time."


def f21(t):
    g = _class(t, "Gateway")
    if g is None or g.bases:
        return False, "Create a class Gateway with no parent."
    u = _method(g, "use")
    if u is None or _params(u) != ["self"] or not _has_return(u):
        return False, "Gateway needs a use(self) method that returns the text."
    act = next((n for n in _walk(t) if isinstance(n, ast.FunctionDef) and n.name == "activate"), None)
    if act is None or len(_params(act)) != 1:
        return False, "Write a function activate(thing) with one parameter."
    p = _params(act)[0]
    if not _any_print(act, lambda a: len(a) == 1 and _is_method_call(a[0], p, "use")):
        return False, "activate should print thing.use()."
    calls = [c for c in _walk(t) if _is_call(c, "activate", 1)]
    if not any(_is_name(c.args[0], "gem") for c in calls):
        return False, "Call activate(gem)."
    if not any(isinstance(c.args[0], ast.Call) and _is_name(c.args[0].func, "Gateway") for c in calls):
        return False, "Call activate(Gateway())."
    return True, ""


def f22(t):
    m = _method(_class(t, "Artifact"), "__str__")
    if m is None or _params(m) != ["self"] or not _has_return(m):
        return False, "Add __str__(self) to Artifact that returns a string."
    if not _calls_self_method(m, "describe"):
        return False, "Let __str__ return self.describe()."
    if not _print_name(t, "relic") or not _print_name(t, "elixir"):
        return False, "Print the objects themselves: print(relic) and print(elixir)."
    return True, ""


def f23(t):
    imp = [n for n in _walk(t) if isinstance(n, ast.ImportFrom) and n.module == "abc"]
    names = {al.name for n in imp for al in n.names}
    if not {"ABC", "abstractmethod"} <= names:
        return False, "Import both with from abc import ABC, abstractmethod."
    cls = _class(t, "Bridge")
    if cls is None or _bases(cls) != ["ABC"]:
        return False, "Create class Bridge(ABC):"
    m = _method(cls, "cross")
    if m is None or _params(m) != ["self", "traveler"] or not _decorated(m, "abstractmethod"):
        return False, "Bridge needs an abstract method: @abstractmethod above def cross(self, traveler):"
    ok = _try_prints(t, "TypeError", "Cannot build an abstract bridge",
                     lambda body: any(isinstance(n, ast.Call) and _is_name(n.func, "Bridge") for n in ast.walk(body)))
    if not ok:
        return False, "Use try: Bridge(), then except TypeError: print('Cannot build an abstract bridge')."
    return True, ""


def f24(t):
    cls = _class(t, "RopeBridge")
    if cls is None or _bases(cls) != ["Bridge"]:
        return False, "Create class RopeBridge(Bridge):"
    m = _method(cls, "cross")
    if m is None or _params(m) != ["self", "traveler"] or not _has_return(m):
        return False, "RopeBridge needs cross(self, traveler) that returns the text."
    ok = _any_print(t, lambda a: len(a) == 1 and isinstance(a[0], ast.Call)
                    and isinstance(a[0].func, ast.Attribute) and a[0].func.attr == "cross"
                    and isinstance(a[0].func.value, ast.Call) and _is_name(a[0].func.value.func, "RopeBridge")
                    and len(a[0].args) == 1 and _const(a[0].args[0], "Scout"))
    if not ok:
        return False, "Print RopeBridge().cross('Scout')."
    return True, ""


def f25(t):
    cls = _class(t, "VineBridge")
    if cls is None or _bases(cls) != ["Bridge"]:
        return False, "Create class VineBridge(Bridge):"
    m = _method(cls, "cross")
    if m is None or _params(m) != ["self", "traveler"] or not _has_return(m):
        return False, "VineBridge needs cross(self, traveler) that returns the text."
    for loop in _fors(t):
        if isinstance(loop.iter, ast.List) and isinstance(loop.target, ast.Name):
            made = [e.func.id for e in loop.iter.elts if isinstance(e, ast.Call) and isinstance(e.func, ast.Name)]
            if made == ["RopeBridge", "VineBridge"]:
                var = loop.target.id
                if any(len(p.args) == 1 and isinstance(p.args[0], ast.Call)
                       and _is_method_call(p.args[0], var, "cross") and len(p.args[0].args) == 1
                       and _const(p.args[0].args[0], "Scout") for p in _body_prints(loop)):
                    return True, ""
    return False, "Loop over [RopeBridge(), VineBridge()] and print bridge.cross('Scout') for each."


def f26(t):
    cls = _class(t, "BrokenBridge")
    if cls is None or _bases(cls) != ["Bridge"]:
        return False, "Create class BrokenBridge(Bridge):"
    if _method(cls, "cross") is not None:
        return False, "BrokenBridge must NOT define cross, that is the point."
    ok = _try_prints(t, "TypeError", "BrokenBridge is missing cross()",
                     lambda body: any(isinstance(n, ast.Call) and _is_name(n.func, "BrokenBridge") for n in ast.walk(body)))
    if not ok:
        return False, "Use try: BrokenBridge(), then except TypeError: print('BrokenBridge is missing cross()')."
    return True, ""


def f27(t):
    cls = _class(t, "EnergySystem")
    if cls is None or _bases(cls) != ["ABC"]:
        return False, "Create the abstract class EnergySystem(ABC):"
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "name"] or "name" not in _self_attrs(init):
        return False, "EnergySystem needs __init__(self, name) that stores self.name."
    gen = _method(cls, "generate")
    if gen is None or not _decorated(gen, "abstractmethod"):
        return False, "generate(self) must be an abstract method (@abstractmethod)."
    rep = _method(cls, "report")
    if rep is None or _decorated(rep, "abstractmethod") or not _has_return(rep):
        return False, "report(self) is a normal method that returns the text."
    if not _calls_self_method(rep, "generate"):
        return False, "report() should get the amount by calling self.generate()."
    a = _class(t, "CoreAlpha")
    if a is None or _bases(a) != ["EnergySystem"]:
        return False, "Create class CoreAlpha(EnergySystem):"
    g = _method(a, "generate")
    if g is None or not _has_return(g):
        return False, "CoreAlpha must write generate(self) and return 40."
    if not any(isinstance(v, ast.Call) and _is_name(v.func, "CoreAlpha") and len(v.args) == 1
               and _const(v.args[0], "Stability Core Alpha") for v in _assigns(t, "alpha")):
        return False, "Create alpha = CoreAlpha('Stability Core Alpha')."
    if not _print_method_call(t, "alpha", "report"):
        return False, "Print alpha.report()."
    return True, ""


def f28(t):
    b = _class(t, "CoreBeta")
    if b is None or _bases(b) != ["EnergySystem"]:
        return False, "Create class CoreBeta(EnergySystem):"
    g = _method(b, "generate")
    if g is None or not _has_return(g):
        return False, "CoreBeta must write generate(self) and return 75."
    if not any(isinstance(v, ast.Call) and _is_name(v.func, "CoreBeta") and len(v.args) == 1
               and _const(v.args[0], "Stability Core Beta") for v in _assigns(t, "beta")):
        return False, "Create beta = CoreBeta('Stability Core Beta')."
    if not _print_method_call(t, "beta", "report"):
        return False, "Print beta.report()."
    return True, ""


def f29(t):
    cls = _class(t, "Nexus")
    if cls is None:
        return False, "Create a class called Nexus."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "core", "bridge"] or not {"core", "bridge"} <= _self_attrs(init):
        return False, "Nexus.__init__(self, core, bridge) should store self.core and self.bridge."
    po = _method(cls, "power_on")
    if po is None or _params(po) != ["self"] or not _has_return(po):
        return False, "Add power_on(self) that returns self.core.report()."
    if not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "report"
               for n in _walk(po)):
        return False, "power_on should ask the core: self.core.report()."
    tr = _method(cls, "travel")
    if tr is None or _params(tr) != ["self", "traveler"] or not _has_return(tr):
        return False, "Add travel(self, traveler) that returns self.bridge.cross(traveler)."
    if not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "cross"
               for n in _walk(tr)):
        return False, "travel should ask the bridge: self.bridge.cross(traveler)."
    ok_obj = any(isinstance(v, ast.Call) and _is_name(v.func, "Nexus") and len(v.args) == 2
                 and _is_name(v.args[0], "beta") and isinstance(v.args[1], ast.Call)
                 and _is_name(v.args[1].func, "VineBridge") for v in _assigns(t, "nexus"))
    if not ok_obj:
        return False, "Create nexus = Nexus(beta, VineBridge())."
    if not _print_method_call(t, "nexus", "power_on"):
        return False, "Print nexus.power_on()."
    if not _any_print(t, lambda a: len(a) == 1 and _is_method_call(a[0], "nexus", "travel")
                      and len(a[0].args) == 1 and _const(a[0].args[0], "Hero")):
        return False, "Print nexus.travel('Hero')."
    return True, ""


def f30(t):
    if not any(_is_name(v, "alpha") for v in _assign_attr(t, "nexus", "core")):
        return False, "Swap the core with nexus.core = alpha."
    if _count_print_method_call(t, "nexus", "power_on") < 2:
        return False, "Print nexus.power_on() again after the swap."
    return True, ""


def f31(t):
    adds = [c.args[0].id for c in _method_calls(t, "bag", "add")
            if len(c.args) == 1 and isinstance(c.args[0], ast.Name)]
    if not all(n in adds for n in ("lamp2", "elixir", "gem")):
        return False, "Add all three with bag.add(lamp2), bag.add(elixir) and bag.add(gem)."
    if _count_print_method_call(t, "bag", "count") < 2:
        return False, "Print bag.count() again, it should show 4 now."
    return True, ""


def f32(t):
    items = [m for m in _methods_named(_class(t, "Inventory"), "items") if _decorated(m, "property")]
    if not items or not _has_return(items[0]):
        return False, "Add a method items(self) decorated with @property to Inventory that returns a copy of the list."
    if not any(isinstance(n, ast.Call) and (_is_name(n.func, "list") or (
            isinstance(n.func, ast.Attribute) and n.func.attr == "copy")) for n in _walk(items[0])):
        return False, "Return a copy so outsiders cannot change the real list: return list(self.__items)."
    for loop in _fors(t):
        if _is_attr(loop.iter, "bag", "items") and isinstance(loop.target, ast.Name):
            var = loop.target.id
            if any(len(p.args) == 1 and _is_method_call(p.args[0], var, "use") for p in _body_prints(loop)):
                return True, ""
    return False, "Loop over bag.items and print item.use() for each one."


def _is_num(node, value):
    """A plain number, including a negative one like -1."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return _is_num(node.operand, -value)
    return isinstance(node, ast.Constant) and type(node.value) is type(value) and node.value == value


def _pr_attr(var, attr):
    return lambda a: len(a) == 1 and _is_attr(a[0], var, attr)


FEATURES = [None, f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15, f16, f17, f18, f19,
            f20, f21, f22, f23, f24, f25, f26, f27, f28, f29, f30, f31, f32]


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
    1: ["Sun Shard"],
    2: ["40"],
    3: ["Locked!"],
    4: ["Invalid power", "65"],
    5: ["80"],
    6: ["Rejected", "80"],
    7: ["Legendary", "Read only"],
    8: ["1"],
    9: ["Moss Lantern", "30"],
    10: ["60", "100"],
    11: ["Crystal Lantern glows", "50"],
    12: ["50"],
    13: ["Sun Shard (power 80)", "Crystal Lantern (power 70) [fuel 50]"],
    14: ["True", "True", "False", "True"],
    15: ["Prism Lantern glows brightly", "60", "True"],
    16: ["3"],
    17: ["Sun Shard hums with 80 power"],
    18: ["Crystal Lantern glows"],
    19: ["Glow Mushroom Brew restores 25 HP"],
    20: ["Sun Shard hums with 80 power", "Crystal Lantern glows", "Glow Mushroom Brew restores 25 HP"],
    21: ["Prism Lantern glows brightly", "The Arcane Nexus Gateway opens"],
    22: ["Sun Shard (power 80)", "Glow Mushroom Brew (power 25)"],
    23: ["Cannot build an abstract bridge"],
    24: ["Scout crosses the rope bridge"],
    25: ["Scout crosses the rope bridge", "Scout swings across on vines"],
    26: ["BrokenBridge is missing cross()"],
    27: ["Stability Core Alpha produced 40 energy"],
    28: ["Stability Core Beta produced 75 energy"],
    29: ["Stability Core Beta produced 75 energy", "Hero swings across on vines"],
    30: ["Stability Core Alpha produced 40 energy"],
    31: ["4"],
    32: ["Sun Shard hums with 80 power", "Crystal Lantern glows", "Glow Mushroom Brew restores 25 HP", "Prism Lantern glows brightly"],
}

EXPECTED_LINES = {}
_running = []
for _n in range(1, TOTAL_STEPS + 1):
    _running = _running + NEW_LINES[_n]
    EXPECTED_LINES[_n] = list(_running)

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line that don't line up. Check which lines belong inside the class or the method.",
    "SyntaxError": "Python couldn't read that line. Check your colons, quotes, brackets and commas.",
    "NameError": "Python doesn't know one of those names. Check the spelling, and whether the class or variable is created before you use it.",
    "TypeError": "Something got the wrong arguments, or an abstract class was created. Every method needs self first, and a call must pass the rest.",
    "AttributeError": "Python can't find that attribute or method. Check the spelling, and that you wrote self. inside the class. A private __name only works inside its own class.",
    "ValueError": "A value was refused. Check that your try/except catches the right error, and that the value is allowed.",
    "RecursionError": "A method or property is calling itself forever. Inside a property, read the private __attribute, not the property's own name.",
}


def _in_order(lines, expected):
    """True when `expected` shows up in `lines` in that order (other lines may sit in between)."""
    it = iter(lines)
    return all(any(ln == want for ln in it) for want in expected)


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `arcane_nexus.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "arcane_nexus.py"', stderr or "")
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
        outcome = run_code(code or "")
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
