"""Final Battle — "The Void Gate", against Fredd the Void-Eater, the Null Archmage.

Same shape and conventions as services/oop_boss_service.py, but this is the
FINAL fight: one 36-step hands-on project that mixes every village the student
has finished. The student builds void_gate.py, the sealing ritual that closes
the Void Gate Fredd is using to turn the whole realm into None.

  steps 1-3    VARIABLES & DATATYPES   str / int / float / bool, type(), isinstance(), int()
  steps 4-6    STRINGS                 +, f-strings, slicing, strip / title / replace / len
  steps 7-9    NUMERIC & MATH          * +, // %, += -=, round()
  steps 10-12  BOOLEAN & CONDITIONALS  if / elif / else, and / or / not, truthy, x if c else y
  steps 13-16  FUNCTIONS & SCOPE       default parameter, return, local vs global, global
  steps 17-21  LOOPS & SEQUENCES       list, sort, tuple, for / range / enumerate, zip / while,
                                       list comprehension, lambda
  steps 22-25  DICTIONARIES & SETS     dict, .get, .items(), set & | -, word counter
  steps 26-29  CLASSES & OBJECTS       Hero, methods, __str__ / __eq__, setattr / hasattr / getattr
  steps 30-36  OOP                     encapsulation (property), inheritance (Mage),
                                       polymorphism (attack), abstraction (Spell ABC),
                                       composition (Party), VoidGate, and the Ritual that
                                       ties everything together

  * STEPS  — the step-by-step instructions shown in the left panel
  * HINTS  — what Russel whispers when a Hint Potion is used (only ever sent
             to the browser AFTER the potion has been paid for)
  * grade_step() — runs the student's code in the existing sandbox
             (services.challenge_service), then checks the code with Python's
             `ast` module (so spacing doesn't matter) and the real terminal
             output against what the step expects.

Step 29 uses setattr / hasattr / getattr, so this fight (like the Classes and
Object boss) runs code with allow_attr_builtins=True.
The browser never decides whether a step passed — it only asks.
"""
import ast
import re
from collections import Counter

from services.challenge_service import run_code, SecurityViolation
# The AST helper toolbox is shared with the OOP Village boss.
from services.oop_boss_service import (
    _is_name, _const, _walk, _any_print, _count_prints, _assigns, _fors,
    _is_attr, _is_call, _is_method_call, _method_calls, _class, _method, _params,
    _has_return, _self_attrs, _obj, _loop_over, _body_prints, _bases, _decorated,
    _setter_of, _methods_named, _has_raise, _calls_super_method, _calls_self_method,
    _try_prints, _default_is, _print_isinstance, _is_num, _pr_attr, _in_order,
)

BOSS_NAME = "Fredd the Void-Eater, Null Archmage"
BOSS_REASON = f"Boss defeated: {BOSS_NAME}"
BOSS_XP = 3000
BOSS_COINS = 1500
BOSS_TOPIC = "mastery"
TOTAL_STEPS = 36
MAX_CODE_CHARS = 20000


# --------------------------------------------------------------------------
# Extra AST helpers for the mixed-topic checks
# --------------------------------------------------------------------------
def _print_arg(t, pred):
    """True when some print(x) has exactly one argument that satisfies pred."""
    return _any_print(t, lambda a: len(a) == 1 and pred(a[0]))


def _count_print_arg(t, pred):
    return _count_prints(t, lambda a: len(a) == 1 and pred(a[0]))


def _names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def _fstr_names(node):
    out = set()
    if isinstance(node, ast.JoinedStr):
        for v in node.values:
            if isinstance(v, ast.FormattedValue):
                out |= _names_in(v.value)
    return out


def _attr_names_in(node):
    return {n.func.attr for n in ast.walk(node)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}


def _const_is(name_value):
    return lambda node: _is_num(node, name_value) or _const(node, name_value)


def _assigned(t, name, value):
    return any(_const(v, value) for v in _assigns(t, name))


def _fn(t, name):
    for n in ast.walk(t):
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
    return None


def _call_named(t, name, nargs=None):
    return [n for n in ast.walk(t) if _is_call(n, name, nargs)]


def _binop(node, op, *names):
    return (isinstance(node, ast.BinOp) and isinstance(node.op, op)
            and all(n in _names_in(node) for n in names))


def _ifs(t):
    return [n for n in ast.walk(t) if isinstance(n, ast.If)]


def _aug(t, target_pred, op):
    return any(isinstance(n, ast.AugAssign) and isinstance(n.op, op) and target_pred(n.target)
               for n in ast.walk(t))


def _list_of_str(node, items):
    return (isinstance(node, ast.List) and len(node.elts) == len(items)
            and all(_const(e, s) for e, s in zip(node.elts, items)))


def _subscript_of(node, base):
    return isinstance(node, ast.Subscript) and _is_name(node.value, base)


def _str_key(node, base, key):
    return _subscript_of(node, base) and _const(node.slice, key)


# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "Fredd the Void-Eater, the Null Archmage, has torn open the Void Gate and is turning every value in the realm into None. Only one thing can seal it: a single program that uses everything you learned in all nine villages. Keep all your earlier code as you go, every step builds on the last one."),
            ("p", "Village one is Variable and Datatype Village. Start with the guardian who will carry out the ritual. Create four variables with these exact names and values:"),
            ("code", "hero = \"Aria\"\nlevel = 12\nmana = 45.5\nalive = True"),
            ("p", "Then print each one on its own line. The terminal should show Aria, 12, 45.5 and True."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "Every value has a type, and type() tells you which one. Fredd can only erase what he can't identify, so identify everything."),
            ("code", "print(type(level))"),
            ("p", "Print type(hero), then type(level), then type(mana). The terminal should show <class 'str'>, <class 'int'> and <class 'float'>."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "isinstance() answers yes or no, and int() turns text into a whole number. Constants that never change are written in UPPER_CASE."),
            ("p", "Create MAX_LEVEL = 50 and bonus = int('7'). Then print isinstance(level, int), and print level + bonus. The terminal should show True and 19."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "String Village. Strings can be joined with + and filled in with f-strings."),
            ("code", "banner = hero + \" of the Realm\"\nprint(f\"{hero} is level {level}\")"),
            ("p", "Create banner by joining hero with ' of the Realm' using +, and print banner. Then print an f-string that shows hero and level. The terminal should show Aria of the Realm and Aria is level 12."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "Slicing cuts part of a string. The first number is where to start, the second is where to stop (not included), and a negative number counts from the end."),
            ("code", "word = \"python\"\nword[:2]    # py\nword[-3:]   # hon"),
            ("p", "Create gate_code = 'VOID-GATE-2026'. Print gate_code[:4], then gate_code[-4:], then gate_code[5:9]. The terminal should show VOID, 2026 and GATE."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "String methods return a new string, and you can chain them. Strings never change in place."),
            ("code", "text = \"  hi  \"\ntext.strip().title()"),
            ("p", "Create spell = '  fire bolt  ' (two spaces on each side) and clean = spell.strip().title(). Print clean, then print clean.replace('Fire', 'Ice'), then print len(clean). The terminal should show Fire Bolt, Ice Bolt and 9."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "Numeric and Math Operation Village. Python follows the usual order of operations: ** first, then * / // %, then + and -."),
            ("p", "Create damage = level * 3 + 4 and print damage. The terminal should show 40."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", "// divides and drops the decimals. % gives what is left over."),
            ("code", "47 // 8   # 5\n47 % 8    # 7"),
            ("p", "Create crates = 47 and per_cart = 8. Then create carts = crates // per_cart and leftover = crates % per_cart. Print carts, then leftover. The terminal should show 5 and 7."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "Augmented assignment changes a variable in place, and round() trims decimals."),
            ("code", "mana += 10\nround(10 / 3, 2)   # 3.33"),
            ("p", "Run mana += 10, then mana -= 5.5, then print mana. After that create ratio = round(damage / 7, 2) and print ratio. The terminal should show 50.0 and 5.71."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "Boolean and Conditional Village. if, elif and else choose exactly one path."),
            ("code", "if level >= 20:\n    rank = \"Archmage\"\nelif level >= 10:\n    rank = \"Mage\"\nelse:\n    rank = \"Novice\""),
            ("p", "Write that if / elif / else so rank is Archmage from level 20 up, Mage from level 10 up, and Novice below that. Then print rank. The terminal should show Mage."),
        ],
    },
    {   # 11
        "blocks": [
            ("p", "and needs both sides True, or needs just one, and not flips the answer."),
            ("p", "Create can_enter = level >= 10 and alive, then print can_enter. Then print not alive. Finally print level > 50 or mana > 40. The terminal should show True, False and True."),
        ],
    },
    {   # 12
        "blocks": [
            ("p", "Empty things are falsy: an empty list, an empty string, 0 and None. The or operator returns the first truthy side, and a conditional expression picks a value in one line."),
            ("code", "status = \"Ready\" if mana >= 50 else \"Rest\""),
            ("p", "Create loot = [] and print bool(loot). Then print loot or 'Empty bag'. Then create status with a conditional expression ('Ready' when mana is at least 50, otherwise 'Rest') and print it. The terminal should show False, Empty bag and Ready."),
        ],
    },
    {   # 13
        "blocks": [
            ("p", "Function and Scope Village. A function packages code so you can reuse it. A parameter with a default value is optional when you call the function."),
            ("code", "def spell_damage(power, bonus=0):\n    return power * 2 + bonus"),
            ("p", "Write spell_damage(power, bonus=0) that returns power * 2 + bonus. Print spell_damage(10), then spell_damage(10, 5). The terminal should show 20 and 25."),
        ],
    },
    {   # 14
        "blocks": [
            ("p", "Your rank rules from step 10 belong in a function that returns the rank instead of printing it. Keep your earlier rank code too."),
            ("p", "Write get_rank(lvl) with the same three rules (20 and up, 10 and up, below that) that returns the text. Print get_rank(25), get_rank(12) and get_rank(3). The terminal should show Archmage, Mage and Novice."),
        ],
    },
    {   # 15
        "blocks": [
            ("p", "Scope decides where a name can be seen. A variable created inside a function is local, and it is a different variable from one with the same name outside."),
            ("code", "shield = 10\ndef test_shield():\n    shield = 99\n    return shield"),
            ("p", "Create shield = 10 outside any function, then write test_shield() that creates its own shield = 99 and returns it. Print test_shield(), then print shield. The terminal should show 99 and 10."),
        ],
    },
    {   # 16
        "blocks": [
            ("p", "To change the outside variable from inside a function, declare it with global first."),
            ("code", "def raise_shield(amount):\n    global shield\n    shield += amount"),
            ("p", "Write raise_shield(amount) with a global statement so it adds amount to shield. Call raise_shield(5), then print shield. The terminal should show 15."),
        ],
    },
    {   # 17
        "blocks": [
            ("p", "Loops and Sequence Village. A list keeps items in order. Index 0 is the first item and -1 is the last."),
            ("code", "spells = [\"Fireball\", \"Frost Nova\", \"Spark\"]\nspells.append(\"Heal\")"),
            ("p", "Create spells with those three names, then append 'Heal'. Print spells[0], then spells[-1], then len(spells). The terminal should show Fireball, Heal and 4."),
        ],
    },
    {   # 18
        "blocks": [
            ("p", "sort() puts a list in order. A tuple is like a list that can never change, and you can unpack it into variables."),
            ("code", "gate_pos = (4, 9)\nx, y = gate_pos"),
            ("p", "Call spells.sort() and print spells. Then create the tuple gate_pos = (4, 9), unpack it into x and y, and print x + y. The terminal should show ['Fireball', 'Frost Nova', 'Heal', 'Spark'] and 13."),
        ],
    },
    {   # 19
        "blocks": [
            ("p", "for repeats once per item. range(1, 6) gives 1 to 5, and enumerate() hands you a counter along with each item."),
            ("code", "for i, spell in enumerate(spells, 1):\n    print(f\"{i}. {spell}\")"),
            ("p", "Create total = 0 and write a for loop over range(1, 6) that adds each number to total with +=. Print total. Then write a for loop with enumerate(spells, 1) that prints lines like 1. Fireball. The terminal should show 15, 1. Fireball, 2. Frost Nova, 3. Heal and 4. Spark."),
        ],
    },
    {   # 20
        "blocks": [
            ("p", "zip() walks two lists together. A while loop keeps going as long as its condition is True, so something inside it must change."),
            ("code", "for spell, cost in zip(spells, costs):\n    ..."),
            ("p", "Create costs = [10, 15, 5, 8]. Loop over zip(spells, costs) and print lines like Fireball costs 10. Then create countdown = 3 and write a while countdown > 0 loop that prints countdown and subtracts 1 from it. The terminal should show Fireball costs 10, Frost Nova costs 15, Heal costs 5, Spark costs 8, and then 3, 2 and 1."),
        ],
    },
    {   # 21
        "blocks": [
            ("p", "A list comprehension builds a list in one line, and a lambda is a tiny function with no name."),
            ("code", "loud = [s.upper() for s in spells]\npower_up = lambda x: x * 2"),
            ("p", "Create loud with a list comprehension that uppercases every spell, and print it. Create power_up = lambda x: x * 2 and print power_up(21). Then print sum(costs). The terminal should show ['FIREBALL', 'FROST NOVA', 'HEAL', 'SPARK'], 42 and 38."),
        ],
    },
    {   # 22
        "blocks": [
            ("p", "Dictionaries and Sets Village. A dictionary stores key-value pairs. .get() reads a key safely and gives a default when the key is missing."),
            ("code", "hero_stats = {\"name\": hero, \"level\": level, \"hp\": 100}\nhero_stats[\"hp\"] -= 25\nhero_stats.get(\"pet\", \"none\")"),
            ("p", "Create hero_stats with the keys name, level and hp, in that order (the values come from hero, level and 100). Subtract 25 from hp, then add a new key title that holds rank. Print hero_stats['name'], hero_stats['hp'], hero_stats.get('pet', 'none') and hero_stats['title']. The terminal should show Aria, 75, none and Mage."),
        ],
    },
    {   # 23
        "blocks": [
            ("p", "To walk through every key-value pair, loop over .items()."),
            ("code", "for key, value in hero_stats.items():\n    print(f\"{key}: {value}\")"),
            ("p", "Write that loop. The terminal should show name: Aria, level: 12, hp: 75 and title: Mage."),
        ],
    },
    {   # 24
        "blocks": [
            ("p", "A set keeps only unique items. & finds what two sets share, | joins them, and - keeps what only the left one has. Sets have no fixed order, so wrap them in sorted() when you print."),
            ("code", "fire_tags = {\"burn\", \"light\", \"damage\"}\nice_tags = {\"freeze\", \"damage\", \"slow\"}"),
            ("p", "Create both sets. Print sorted(fire_tags & ice_tags), then len(fire_tags | ice_tags), then sorted(fire_tags - ice_tags). The terminal should show ['damage'], 5 and ['burn', 'light']. The methods intersection, union and difference work too."),
        ],
    },
    {   # 25
        "blocks": [
            ("p", "Strings, loops and dictionaries make a famous trio: counting how often each word appears. Start with an empty dictionary, and for every word add one to its count. .get(word, 0) makes a brand new word start at 0."),
            ("code", "counts[word] = counts.get(word, 0) + 1"),
            ("p", "Create log = 'fire ice fire heal fire ice' and counts = {}. Loop over log.split() and update counts. Then print counts. The terminal should show {'fire': 3, 'ice': 2, 'heal': 1}."),
        ],
    },
    {   # 26
        "blocks": [
            ("p", "Classes and Object Village. Time to turn the guardian into a blueprint. A class describes what every Hero has, and __init__ sets it up for each new object."),
            ("code", "class Hero:\n    def __init__(self, name, level, hp=100):\n        self.name = name"),
            ("p", "Create class Hero with __init__(self, name, level, hp=100) that stores all three on self. Create aria = Hero('Aria', 12) and print aria.name, aria.level and aria.hp. The terminal should show Aria, 12 and 100."),
        ],
    },
    {   # 27
        "blocks": [
            ("p", "Methods are functions inside a class. They always take self first, and they can change the object's attributes."),
            ("p", "Add take_damage(self, amount) to Hero that lowers hp but never below 0 (max(0, ...) is handy), and is_alive(self) that returns True when hp is above 0. Create rook = Hero('Rook', 8, 40)."),
            ("p", "Call aria.take_damage(30), print aria.hp, then print aria.is_alive(). Next call rook.take_damage(60), print rook.hp, then print rook.is_alive(). The terminal should show 70, True, 0 and False."),
        ],
    },
    {   # 28
        "blocks": [
            ("p", "Special methods let your objects work with Python's own tools. __str__ controls what print() shows, and __eq__ decides what == means."),
            ("code", "def __str__(self):\n    return f\"{self.name} (Lv {self.level}, {self.hp} HP)\""),
            ("p", "Add __str__ that returns text like Aria (Lv 12, 70 HP), and __eq__(self, other) that is True when both the name and the level match. Print aria, then print rook, then create twin = Hero('Aria', 12) and print aria == twin. The terminal should show Aria (Lv 12, 70 HP), Rook (Lv 8, 0 HP) and True."),
        ],
    },
    {   # 29
        "blocks": [
            ("p", "Sometimes you only know an attribute's name at run time. setattr(), hasattr() and getattr() work with attribute names written as strings."),
            ("code", "setattr(aria, \"title\", \"Mage\")\nhasattr(aria, \"title\")\ngetattr(aria, \"pet\", \"none\")"),
            ("p", "Use setattr to give aria a title of 'Mage'. Print hasattr(aria, 'title'), then getattr(aria, 'title'), then getattr(aria, 'pet', 'none'). The terminal should show True, Mage and none."),
        ],
    },
    {   # 30
        "blocks": [
            ("p", "OOP Village, and its four pillars. Pillar one is encapsulation. Right now anybody can write nonsense into aria.hp. Make the health private and guard it with a property."),
            ("code", "self.__hp = hp\n\n@property\ndef hp(self):\n    return self.__hp\n\n@hp.setter\ndef hp(self, value):\n    ..."),
            ("p", "Inside Hero, store the health as the private self.__hp. Add an @property called hp that returns it, and an @hp.setter that raises ValueError('HP cannot be negative') when the value is below 0 and stores it otherwise. Keep everything from earlier working (the __init__ can simply say self.hp = hp)."),
            ("p", "Outside the class, use try to print aria.__hp, with except AttributeError printing Locked!. Next use try to run aria.hp = -5, with except ValueError printing Rejected. Finally print aria.hp. The terminal should show Locked!, Rejected and 70."),
        ],
    },
    {   # 31
        "blocks": [
            ("p", "Pillar two is inheritance. A Mage is a Hero with mana. Put the parent in parentheses and call super().__init__() so the parent still sets up its own part."),
            ("code", "class Mage(Hero):\n    def __init__(self, name, level, mana=50):\n        super().__init__(name, level)\n        self.mana = mana"),
            ("p", "Create Mage(Hero) with that __init__, and override __str__ so it returns super().__str__() plus f' [{self.mana} mana]'. Create merlin = Mage('Merlin', 20, 80). Print merlin, then isinstance(merlin, Hero), then issubclass(Mage, Hero). The terminal should show Merlin (Lv 20, 100 HP) [80 mana], True and True."),
        ],
    },
    {   # 32
        "blocks": [
            ("p", "Pillar three is polymorphism: one call, many behaviors. Give Hero an attack() and let Mage override it."),
            ("p", "Add attack(self) to Hero. If the hero is not alive (ask self.is_alive()) return f'{self.name} is down', otherwise return f'{self.name} strikes for {self.level * 2} damage'. Add attack(self) to Mage that returns f'{self.name} blasts for {self.level * 3} damage'."),
            ("p", "Then create squad = [aria, rook, merlin] and write a for loop over squad that prints unit.attack(). The terminal should show Aria strikes for 24 damage, Rook is down and Merlin blasts for 60 damage."),
        ],
    },
    {   # 33
        "blocks": [
            ("p", "Pillar four is abstraction. An abstract class is a contract: it can't be created, and every child has to fill in the abstract methods."),
            ("code", "from abc import ABC, abstractmethod\n\nclass Spell(ABC):\n    @abstractmethod\n    def power(self):\n        pass"),
            ("p", "Import ABC and abstractmethod. Create Spell(ABC) with __init__(self, name, cost), an abstract power(self), and a normal describe(self) that returns f'{self.name} ({self.cost} mana): {self.power()} power'. Create Fireball(Spell) whose power returns 40, and Heal(Spell) whose power returns 25."),
            ("p", "Print Fireball('Fireball', 10).describe(), then Heal('Heal', 5).describe(). Then use try to create Spell('Void', 0), with except TypeError printing Spell is abstract. The terminal should show Fireball (10 mana): 40 power, Heal (5 mana): 25 power and Spell is abstract."),
        ],
    },
    {   # 34
        "blocks": [
            ("p", "Composition means building a big object out of smaller ones. A Party HAS heroes, it isn't one. Keep its list private, just like the hp."),
            ("code", "class Party:\n    def __init__(self, name):\n        self.name = name\n        self.__members = []"),
            ("p", "Create Party with a private self.__members list. Add add(self, hero) that appends a hero, __len__ that returns the number of members, a members property that returns list(self.__members) (a copy), strongest(self) that returns the member with the highest level using max with a lambda key, and total_hp(self) that returns the sum of every member's hp."),
            ("p", "Create party = Party('Dawn Guard') and add aria, rook and merlin. Print len(party), then party.strongest().name, then party.total_hp(). The terminal should show 3, Merlin and 170."),
        ],
    },
    {   # 35
        "blocks": [
            ("p", "The Void Gate is an object too. It holds energy, and a spell hits it with the caster's help: damage is the spell's power times the caster's level, divided by 10 with //. When the energy reaches 0 the gate is sealed."),
            ("code", "class VoidGate:\n    def __init__(self, energy):\n        self.energy = energy\n        self.sealed = False"),
            ("p", "Create VoidGate with energy and sealed (starting False). Add hit(self, spell, caster) that works out damage = spell.power() * caster.level // 10, lowers energy by the damage but never below 0, sets sealed to True when energy is 0, and returns the damage."),
            ("p", "Create fireball = Fireball('Fireball', 10) and gate = VoidGate(100). Print gate.hit(fireball, aria), then gate.energy, then gate.hit(fireball, merlin), then gate.sealed. The terminal should show 48, 52, 80 and True."),
        ],
    },
    {   # 36
        "blocks": [
            ("p", "This is it. Every village, in one object. A Ritual is made of a gate, a party and a spell, and run() sends every living hero at the gate until it is sealed."),
            ("code", "class Ritual:\n    def __init__(self, gate, party, spell):\n        ..."),
            ("p", "Create Ritual with __init__(self, gate, party, spell) that stores all three. Add run(self): loop over self.party.members, and for each hero who is alive while the gate is not sealed, call self.gate.hit(self.spell, hero), print f'{hero.name} hits the gate for {damage}', and count the hit. Return the number of hits."),
            ("p", "Create ritual = Ritual(VoidGate(100), party, Fireball('Fireball', 10)). Print ritual.run(), then print ritual.gate.sealed. Finally write an if that prints The Void Gate is sealed! when ritual.gate.sealed is True. The terminal should show Aria hits the gate for 48, Merlin hits the gate for 80, 2, True and The Void Gate is sealed!"),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["Four plain assignments, then four print calls. Text goes in quotes, True has a capital T and no quotes.",
        "hero = \"Aria\"\nlevel = 12\nmana = 45.5\nalive = True\n\nprint(hero)\nprint(level)\nprint(mana)\nprint(alive)"],
    2: ["type() takes the value (or the variable) and print shows the result.",
        "print(type(hero))\nprint(type(level))\nprint(type(mana))"],
    3: ["int('7') turns the text 7 into the number 7. isinstance takes the value first and the type second.",
        "MAX_LEVEL = 50\nbonus = int('7')\nprint(isinstance(level, int))\nprint(level + bonus)"],
    4: ["+ joins two strings, so the space has to be inside the quotes. An f-string starts with f and uses {name} holes.",
        "banner = hero + \" of the Realm\"\nprint(banner)\nprint(f\"{hero} is level {level}\")"],
    5: ["[:4] means from the start up to index 4. [-4:] means the last four characters. [5:9] starts at index 5 and stops before 9.",
        "gate_code = 'VOID-GATE-2026'\nprint(gate_code[:4])\nprint(gate_code[-4:])\nprint(gate_code[5:9])"],
    6: ["strip() removes the outer spaces, title() capitalizes each word. Chain them with dots.",
        "spell = '  fire bolt  '\nclean = spell.strip().title()\nprint(clean)\nprint(clean.replace('Fire', 'Ice'))\nprint(len(clean))"],
    7: ["* happens before +, so no brackets are needed.",
        "damage = level * 3 + 4\nprint(damage)"],
    8: ["// is the whole-number part, % is the remainder.",
        "crates = 47\nper_cart = 8\ncarts = crates // per_cart\nleftover = crates % per_cart\nprint(carts)\nprint(leftover)"],
    9: ["+= and -= change mana itself. round takes the number and how many decimals to keep.",
        "mana += 10\nmana -= 5.5\nprint(mana)\nratio = round(damage / 7, 2)\nprint(ratio)"],
    10: ["Start with the highest level. elif is only checked when the if above it was False.",
         "if level >= 20:\n    rank = 'Archmage'\nelif level >= 10:\n    rank = 'Mage'\nelse:\n    rank = 'Novice'\nprint(rank)"],
    11: ["Each line is one expression. not alive flips True to False.",
         "can_enter = level >= 10 and alive\nprint(can_enter)\nprint(not alive)\nprint(level > 50 or mana > 40)"],
    12: ["An empty list is falsy, so bool([]) is False and [] or 'Empty bag' gives 'Empty bag'. The conditional expression is value_if_true if condition else value_if_false.",
         "loot = []\nprint(bool(loot))\nprint(loot or 'Empty bag')\nstatus = 'Ready' if mana >= 50 else 'Rest'\nprint(status)"],
    13: ["bonus=0 in the parentheses makes it optional. return sends the result back so print can show it.",
         "def spell_damage(power, bonus=0):\n    return power * 2 + bonus\n\nprint(spell_damage(10))\nprint(spell_damage(10, 5))"],
    14: ["Same if / elif / else as before, but with return instead of assigning rank. Leave your old rank code where it is.",
         "def get_rank(lvl):\n    if lvl >= 20:\n        return 'Archmage'\n    elif lvl >= 10:\n        return 'Mage'\n    else:\n        return 'Novice'\n\nprint(get_rank(25))\nprint(get_rank(12))\nprint(get_rank(3))"],
    15: ["The shield inside the function is a brand new local variable. The outer one stays 10.",
         "shield = 10\n\ndef test_shield():\n    shield = 99\n    return shield\n\nprint(test_shield())\nprint(shield)"],
    16: ["Write global shield on the first line inside the function, before you change it.",
         "def raise_shield(amount):\n    global shield\n    shield += amount\n\nraise_shield(5)\nprint(shield)"],
    17: ["append adds to the end. Index -1 is the last item.",
         "spells = ['Fireball', 'Frost Nova', 'Spark']\nspells.append('Heal')\nprint(spells[0])\nprint(spells[-1])\nprint(len(spells))"],
    18: ["sort() changes the list itself, so you don't need to store its result. A tuple uses round brackets.",
         "spells.sort()\nprint(spells)\ngate_pos = (4, 9)\nx, y = gate_pos\nprint(x + y)"],
    19: ["total += n inside the loop adds each number. enumerate(spells, 1) starts counting at 1.",
         "total = 0\nfor n in range(1, 6):\n    total += n\nprint(total)\n\nfor i, spell in enumerate(spells, 1):\n    print(f\"{i}. {spell}\")"],
    20: ["zip gives one pair per loop. In the while loop, print first, then subtract 1, or the loop never ends.",
         "costs = [10, 15, 5, 8]\nfor spell, cost in zip(spells, costs):\n    print(f\"{spell} costs {cost}\")\n\ncountdown = 3\nwhile countdown > 0:\n    print(countdown)\n    countdown -= 1"],
    21: ["The comprehension is [expression for item in list]. The lambda is lambda x: x * 2.",
         "loud = [s.upper() for s in spells]\nprint(loud)\npower_up = lambda x: x * 2\nprint(power_up(21))\nprint(sum(costs))"],
    22: ["Keys go in quotes. hero_stats['hp'] -= 25 changes one value. Assigning to a new key adds it.",
         "hero_stats = {'name': hero, 'level': level, 'hp': 100}\nhero_stats['hp'] -= 25\nhero_stats['title'] = rank\nprint(hero_stats['name'])\nprint(hero_stats['hp'])\nprint(hero_stats.get('pet', 'none'))\nprint(hero_stats['title'])"],
    23: ["Two loop variables, one for the key and one for the value.",
         "for key, value in hero_stats.items():\n    print(f\"{key}: {value}\")"],
    24: ["Curly brackets with items, no colons, make a set. sorted() turns a set into a list in order.",
         "fire_tags = {'burn', 'light', 'damage'}\nice_tags = {'freeze', 'damage', 'slow'}\nprint(sorted(fire_tags & ice_tags))\nprint(len(fire_tags | ice_tags))\nprint(sorted(fire_tags - ice_tags))"],
    25: ["split() cuts the text into a list of words. counts.get(word, 0) is the old count, so add 1 and store it back.",
         "log = 'fire ice fire heal fire ice'\ncounts = {}\nfor word in log.split():\n    counts[word] = counts.get(word, 0) + 1\nprint(counts)"],
    26: ["Every method needs self first. Store each parameter with self.name = name, and so on.",
         "class Hero:\n    def __init__(self, name, level, hp=100):\n        self.name = name\n        self.level = level\n        self.hp = hp\n\naria = Hero('Aria', 12)\nprint(aria.name)\nprint(aria.level)\nprint(aria.hp)"],
    27: ["max(0, self.hp - amount) never goes below 0. is_alive returns a comparison.",
         "# inside Hero:\ndef take_damage(self, amount):\n    self.hp = max(0, self.hp - amount)\n\ndef is_alive(self):\n    return self.hp > 0\n\n# outside:\nrook = Hero('Rook', 8, 40)\naria.take_damage(30)\nprint(aria.hp)\nprint(aria.is_alive())\nrook.take_damage(60)\nprint(rook.hp)\nprint(rook.is_alive())"],
    28: ["__str__ must return a string. __eq__ compares self with other.",
         "# inside Hero:\ndef __str__(self):\n    return f\"{self.name} (Lv {self.level}, {self.hp} HP)\"\n\ndef __eq__(self, other):\n    return self.name == other.name and self.level == other.level\n\n# outside:\nprint(aria)\nprint(rook)\ntwin = Hero('Aria', 12)\nprint(aria == twin)"],
    29: ["The attribute name is a string, and setattr takes the object, the name and the value.",
         "setattr(aria, 'title', 'Mage')\nprint(hasattr(aria, 'title'))\nprint(getattr(aria, 'title'))\nprint(getattr(aria, 'pet', 'none'))"],
    30: ["The property and its setter share the name hp. Inside the class always use self.__hp, never self.hp, or the setter calls itself forever.",
         "# inside Hero:\n# in __init__:  self.hp = hp\n@property\ndef hp(self):\n    return self.__hp\n\n@hp.setter\ndef hp(self, value):\n    if value < 0:\n        raise ValueError('HP cannot be negative')\n    self.__hp = value\n\n# outside:\ntry:\n    print(aria.__hp)\nexcept AttributeError:\n    print('Locked!')\ntry:\n    aria.hp = -5\nexcept ValueError:\n    print('Rejected')\nprint(aria.hp)"],
    31: ["super().__init__(name, level) runs Hero's init. super().__str__() is Hero's text, and you add the mana part to it.",
         "class Mage(Hero):\n    def __init__(self, name, level, mana=50):\n        super().__init__(name, level)\n        self.mana = mana\n\n    def __str__(self):\n        return super().__str__() + f\" [{self.mana} mana]\"\n\nmerlin = Mage('Merlin', 20, 80)\nprint(merlin)\nprint(isinstance(merlin, Hero))\nprint(issubclass(Mage, Hero))"],
    32: ["Hero.attack starts with if not self.is_alive(). Mage.attack just returns its own text. The loop doesn't care which class each unit is.",
         "# inside Hero:\ndef attack(self):\n    if not self.is_alive():\n        return f\"{self.name} is down\"\n    return f\"{self.name} strikes for {self.level * 2} damage\"\n\n# inside Mage:\ndef attack(self):\n    return f\"{self.name} blasts for {self.level * 3} damage\"\n\n# outside:\nsquad = [aria, rook, merlin]\nfor unit in squad:\n    print(unit.attack())"],
    33: ["The abstract method keeps its decorator and a pass body. Instantiating Spell raises TypeError, so catch it with try.",
         "from abc import ABC, abstractmethod\n\nclass Spell(ABC):\n    def __init__(self, name, cost):\n        self.name = name\n        self.cost = cost\n\n    @abstractmethod\n    def power(self):\n        pass\n\n    def describe(self):\n        return f\"{self.name} ({self.cost} mana): {self.power()} power\"\n\nclass Fireball(Spell):\n    def power(self):\n        return 40\n\nclass Heal(Spell):\n    def power(self):\n        return 25\n\nprint(Fireball('Fireball', 10).describe())\nprint(Heal('Heal', 5).describe())\ntry:\n    Spell('Void', 0)\nexcept TypeError:\n    print('Spell is abstract')"],
    34: ["The list is private, so name it self.__members. max(self.__members, key=lambda h: h.level) finds the highest level. sum() can add a generator: sum(h.hp for h in self.__members).",
         "class Party:\n    def __init__(self, name):\n        self.name = name\n        self.__members = []\n\n    def add(self, hero):\n        self.__members.append(hero)\n\n    def __len__(self):\n        return len(self.__members)\n\n    @property\n    def members(self):\n        return list(self.__members)\n\n    def strongest(self):\n        return max(self.__members, key=lambda h: h.level)\n\n    def total_hp(self):\n        return sum(h.hp for h in self.__members)\n\nparty = Party('Dawn Guard')\nparty.add(aria)\nparty.add(rook)\nparty.add(merlin)\nprint(len(party))\nprint(party.strongest().name)\nprint(party.total_hp())"],
    35: ["Aria's hit is 40 * 12 // 10 = 48. Merlin's is 40 * 20 // 10 = 80, which is more than the 52 energy left, so max(0, ...) stops at 0.",
         "class VoidGate:\n    def __init__(self, energy):\n        self.energy = energy\n        self.sealed = False\n\n    def hit(self, spell, caster):\n        damage = spell.power() * caster.level // 10\n        self.energy = max(0, self.energy - damage)\n        if self.energy == 0:\n            self.sealed = True\n        return damage\n\nfireball = Fireball('Fireball', 10)\ngate = VoidGate(100)\nprint(gate.hit(fireball, aria))\nprint(gate.energy)\nprint(gate.hit(fireball, merlin))\nprint(gate.sealed)"],
    36: ["Rook is down, so is_alive() skips him. Keep a hits counter at 0, add 1 for each hit, and return it after the loop. The last if just prints when sealed.",
         "class Ritual:\n    def __init__(self, gate, party, spell):\n        self.gate = gate\n        self.party = party\n        self.spell = spell\n\n    def run(self):\n        hits = 0\n        for hero in self.party.members:\n            if hero.is_alive() and not self.gate.sealed:\n                damage = self.gate.hit(self.spell, hero)\n                print(f\"{hero.name} hits the gate for {damage}\")\n                hits += 1\n        return hits\n\nritual = Ritual(VoidGate(100), party, Fireball('Fireball', 10))\nprint(ritual.run())\nprint(ritual.gate.sealed)\nif ritual.gate.sealed:\n    print('The Void Gate is sealed!')"],
}


# --------------------------------------------------------------------------
# One feature check per step. Each returns (ok, message). Steps are cumulative:
# step N requires features 1..N to still be in the code.
# --------------------------------------------------------------------------
from services.oop_boss_service import _prints_text  # noqa: E402


def _print_mc(t, var, meth):
    """print(var.meth()) with no arguments."""
    return _any_print(t, lambda a: len(a) == 1 and _is_method_call(a[0], var, meth) and not a[0].args)


def _op_or_method(t, optype, method):
    """A BinOp such as `a & b`, or the equivalent method call such as a.intersection(b)."""
    return (any(isinstance(n, ast.BinOp) and isinstance(n.op, optype) for n in ast.walk(t))
            or method in _attr_names_in(t))


def _show(v):
    return f'"{v}"' if isinstance(v, str) else str(v)


def f1(t):
    for name, val in (("hero", "Aria"), ("level", 12), ("mana", 45.5), ("alive", True)):
        if not _assigned(t, name, val):
            return False, f"Create {name} = {_show(val)} (check the spelling and the type)."
    for name in ("hero", "level", "mana", "alive"):
        if not _print_arg(t, lambda n, nm=name: _is_name(n, nm)):
            return False, f"Print {name} with print({name})."
    return True, ""


def f2(t):
    for v in ("hero", "level", "mana"):
        if not _print_arg(t, lambda n, v=v: _is_call(n, "type", 1) and _is_name(n.args[0], v)):
            return False, f"Print the type with print(type({v}))."
    return True, ""


def f3(t):
    if not _assigned(t, "MAX_LEVEL", 50):
        return False, "Create the constant MAX_LEVEL = 50."
    if not any(_is_call(v, "int", 1) and _const(v.args[0], "7") for v in _assigns(t, "bonus")):
        return False, "Create bonus = int('7') to convert the text 7 into a number."
    if not _print_isinstance(t, "level", "int"):
        return False, "Print isinstance(level, int)."
    if not _print_arg(t, lambda n: _binop(n, ast.Add, "level", "bonus")):
        return False, "Print level + bonus."
    return True, ""


def f4(t):
    if not any(isinstance(v, ast.BinOp) and isinstance(v.op, ast.Add) and "hero" in _names_in(v)
               for v in _assigns(t, "banner")):
        return False, "Create banner = hero + ' of the Realm' (join them with +)."
    if not _print_arg(t, lambda n: _is_name(n, "banner")):
        return False, "Print banner."
    if not _print_arg(t, lambda n: {"hero", "level"} <= _fstr_names(n)):
        return False, "Print an f-string that uses {hero} and {level}, like f\"{hero} is level {level}\"."
    return True, ""


def f5(t):
    if not _assigned(t, "gate_code", "VOID-GATE-2026"):
        return False, "Create gate_code = 'VOID-GATE-2026'."
    n = _count_print_arg(t, lambda x: _subscript_of(x, "gate_code") and isinstance(x.slice, ast.Slice))
    if n < 3:
        return False, "Print three slices of gate_code: [:4], [-4:] and [5:9]."
    return True, ""


def f6(t):
    if not _assigned(t, "spell", "  fire bolt  "):
        return False, "Create spell = '  fire bolt  ' with two spaces on each side."
    if not any({"strip", "title"} <= _attr_names_in(v) for v in _assigns(t, "clean")):
        return False, "Create clean = spell.strip().title()."
    if not _print_arg(t, lambda n: _is_name(n, "clean")):
        return False, "Print clean."
    if not _print_arg(t, lambda n: _is_method_call(n, "clean", "replace") and len(n.args) == 2):
        return False, "Print clean.replace('Fire', 'Ice')."
    if not _print_arg(t, lambda n: _is_call(n, "len", 1) and _is_name(n.args[0], "clean")):
        return False, "Print len(clean)."
    return True, ""


def f7(t):
    if not any(isinstance(v, ast.BinOp) and "level" in _names_in(v) for v in _assigns(t, "damage")):
        return False, "Create damage = level * 3 + 4 (use the variable level)."
    if not _print_arg(t, lambda n: _is_name(n, "damage")):
        return False, "Print damage."
    return True, ""


def f8(t):
    if not (_assigned(t, "crates", 47) and _assigned(t, "per_cart", 8)):
        return False, "Create crates = 47 and per_cart = 8."
    if not any(_binop(v, ast.FloorDiv, "crates", "per_cart") for v in _assigns(t, "carts")):
        return False, "Create carts = crates // per_cart."
    if not any(_binop(v, ast.Mod, "crates", "per_cart") for v in _assigns(t, "leftover")):
        return False, "Create leftover = crates % per_cart."
    if not (_print_arg(t, lambda n: _is_name(n, "carts")) and _print_arg(t, lambda n: _is_name(n, "leftover"))):
        return False, "Print carts, then leftover."
    return True, ""


def f9(t):
    if not _aug(t, lambda tg: _is_name(tg, "mana"), ast.Add):
        return False, "Run mana += 10."
    if not _aug(t, lambda tg: _is_name(tg, "mana"), ast.Sub):
        return False, "Run mana -= 5.5."
    if _count_print_arg(t, lambda n: _is_name(n, "mana")) < 2:
        return False, "Print mana again after the two changes."
    if not any(_is_call(v, "round", 2) and isinstance(v.args[0], ast.BinOp) and isinstance(v.args[0].op, ast.Div)
               for v in _assigns(t, "ratio")):
        return False, "Create ratio = round(damage / 7, 2)."
    if not _print_arg(t, lambda n: _is_name(n, "ratio")):
        return False, "Print ratio."
    return True, ""


def f10(t):
    vals = {v.value for v in _assigns(t, "rank") if isinstance(v, ast.Constant)}
    if not {"Archmage", "Mage", "Novice"} <= vals:
        return False, "Assign rank = 'Archmage', 'Mage' or 'Novice' inside an if / elif / else."
    if not any(len(i.orelse) == 1 and isinstance(i.orelse[0], ast.If) and i.orelse[0].orelse
               and "level" in _names_in(i.test) for i in _ifs(t)):
        return False, "Use if level >= 20, then elif level >= 10, then else."
    if not _print_arg(t, lambda n: _is_name(n, "rank")):
        return False, "Print rank."
    return True, ""


def f11(t):
    if not any(isinstance(v, ast.BoolOp) and isinstance(v.op, ast.And) for v in _assigns(t, "can_enter")):
        return False, "Create can_enter = level >= 10 and alive."
    if not _print_arg(t, lambda n: _is_name(n, "can_enter")):
        return False, "Print can_enter."
    if not _print_arg(t, lambda n: isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not) and _is_name(n.operand, "alive")):
        return False, "Print not alive."
    if not _print_arg(t, lambda n: isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or)
                      and all(isinstance(x, ast.Compare) for x in n.values)):
        return False, "Print level > 50 or mana > 40."
    return True, ""


def f12(t):
    if not any(isinstance(v, ast.List) and not v.elts for v in _assigns(t, "loot")):
        return False, "Create loot = [] (an empty list)."
    if not _print_arg(t, lambda n: _is_call(n, "bool", 1) and _is_name(n.args[0], "loot")):
        return False, "Print bool(loot)."
    if not _print_arg(t, lambda n: isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or) and _is_name(n.values[0], "loot")):
        return False, "Print loot or 'Empty bag'."
    if not any(isinstance(v, ast.IfExp) for v in _assigns(t, "status")):
        return False, "Create status = 'Ready' if mana >= 50 else 'Rest' (a conditional expression)."
    if not _print_arg(t, lambda n: _is_name(n, "status")):
        return False, "Print status."
    return True, ""


def f13(t):
    fn = _fn(t, "spell_damage")
    if fn is None or _params(fn) != ["power", "bonus"] or not _default_is(fn, 0) or not _has_return(fn):
        return False, "Write def spell_damage(power, bonus=0): that returns power * 2 + bonus."
    if not (_print_arg(t, lambda n: _is_call(n, "spell_damage", 1)) and _print_arg(t, lambda n: _is_call(n, "spell_damage", 2))):
        return False, "Print spell_damage(10) and spell_damage(10, 5)."
    return True, ""


def f14(t):
    fn = _fn(t, "get_rank")
    if fn is None or len(_params(fn)) != 1 or not _has_return(fn) or not any(isinstance(n, ast.If) for n in ast.walk(fn)):
        return False, "Write def get_rank(lvl): with if / elif / else that returns the rank text."
    if _count_print_arg(t, lambda n: _is_call(n, "get_rank", 1)) < 3:
        return False, "Print get_rank(25), get_rank(12) and get_rank(3)."
    return True, ""


def f15(t):
    if not _assigned(t, "shield", 10):
        return False, "Create shield = 10 outside any function."
    fn = _fn(t, "test_shield")
    if fn is None or _params(fn) != [] or not _has_return(fn):
        return False, "Write def test_shield(): with no parameters that returns shield."
    if any(isinstance(n, ast.Global) for n in ast.walk(fn)) or not any(
            isinstance(n, ast.Assign) and any(_is_name(tg, "shield") for tg in n.targets) for n in ast.walk(fn)):
        return False, "Inside test_shield create its own local shield = 99 (no global here)."
    if not _print_arg(t, lambda n: _is_call(n, "test_shield", 0)):
        return False, "Print test_shield()."
    if not _print_arg(t, lambda n: _is_name(n, "shield")):
        return False, "Print shield (the outside one)."
    return True, ""


def f16(t):
    fn = _fn(t, "raise_shield")
    if fn is None or _params(fn) != ["amount"]:
        return False, "Write def raise_shield(amount):."
    if not any(isinstance(n, ast.Global) and "shield" in n.names for n in ast.walk(fn)):
        return False, "Start raise_shield with global shield."
    if not _aug(fn, lambda tg: _is_name(tg, "shield"), ast.Add):
        return False, "Inside raise_shield, run shield += amount."
    if not any(isinstance(n, ast.Expr) and _is_call(n.value, "raise_shield", 1) for n in ast.walk(t)):
        return False, "Call raise_shield(5)."
    if _count_print_arg(t, lambda n: _is_name(n, "shield")) < 2:
        return False, "Print shield again after calling raise_shield(5)."
    return True, ""


def f17(t):
    if not any(_list_of_str(v, ["Fireball", "Frost Nova", "Spark"]) for v in _assigns(t, "spells")):
        return False, "Create spells = ['Fireball', 'Frost Nova', 'Spark'] in that order."
    if not any(len(c.args) == 1 and _const(c.args[0], "Heal") for c in _method_calls(t, "spells", "append")):
        return False, "Append 'Heal' with spells.append('Heal')."
    if not _print_arg(t, lambda n: _subscript_of(n, "spells") and _is_num(n.slice, 0)):
        return False, "Print spells[0]."
    if not _print_arg(t, lambda n: _subscript_of(n, "spells") and _is_num(n.slice, -1)):
        return False, "Print spells[-1]."
    if not _print_arg(t, lambda n: _is_call(n, "len", 1) and _is_name(n.args[0], "spells")):
        return False, "Print len(spells)."
    return True, ""


def f18(t):
    if not (_method_calls(t, "spells", "sort") or any(_is_call(v, "sorted") for v in _assigns(t, "spells"))):
        return False, "Sort the list with spells.sort()."
    if not _print_arg(t, lambda n: _is_name(n, "spells")):
        return False, "Print spells."
    if not any(isinstance(v, ast.Tuple) and len(v.elts) == 2 and _is_num(v.elts[0], 4) and _is_num(v.elts[1], 9)
               for v in _assigns(t, "gate_pos")):
        return False, "Create the tuple gate_pos = (4, 9)."
    if not any(isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple) and _is_name(n.value, "gate_pos")
               for n in ast.walk(t)):
        return False, "Unpack the tuple with x, y = gate_pos."
    if not _print_arg(t, lambda n: _binop(n, ast.Add, "x", "y")):
        return False, "Print x + y."
    return True, ""


def f19(t):
    if not _assigned(t, "total", 0):
        return False, "Create total = 0."
    if not any(_is_call(l.iter, "range") for l in _fors(t)):
        return False, "Write a for loop over range(1, 6)."
    if not _aug(t, lambda tg: _is_name(tg, "total"), ast.Add):
        return False, "Inside the loop, add each number with total += n."
    if not _print_arg(t, lambda n: _is_name(n, "total")):
        return False, "Print total."
    if not any(_is_call(l.iter, "enumerate") and isinstance(l.target, ast.Tuple) for l in _fors(t)):
        return False, "Write a for loop with enumerate(spells, 1) and two loop variables."
    return True, ""


def f20(t):
    if not any(isinstance(v, ast.List) and [e.value for e in v.elts if isinstance(e, ast.Constant)] == [10, 15, 5, 8]
               for v in _assigns(t, "costs")):
        return False, "Create costs = [10, 15, 5, 8]."
    if not any(_is_call(l.iter, "zip", 2) and isinstance(l.target, ast.Tuple) for l in _fors(t)):
        return False, "Write a for loop over zip(spells, costs) with two loop variables."
    if not _assigned(t, "countdown", 3):
        return False, "Create countdown = 3."
    if not any(isinstance(n, ast.While) for n in ast.walk(t)):
        return False, "Write a while countdown > 0: loop."
    if not _aug(t, lambda tg: _is_name(tg, "countdown"), ast.Sub):
        return False, "Inside the while loop, subtract 1 with countdown -= 1."
    return True, ""


def f21(t):
    if not any(isinstance(v, ast.ListComp) for v in _assigns(t, "loud")):
        return False, "Create loud with a list comprehension: [s.upper() for s in spells]."
    if not _print_arg(t, lambda n: _is_name(n, "loud")):
        return False, "Print loud."
    if not any(isinstance(v, ast.Lambda) for v in _assigns(t, "power_up")):
        return False, "Create power_up = lambda x: x * 2."
    if not _print_arg(t, lambda n: _is_call(n, "power_up", 1)):
        return False, "Print power_up(21)."
    if not _print_arg(t, lambda n: _is_call(n, "sum", 1) and _is_name(n.args[0], "costs")):
        return False, "Print sum(costs)."
    return True, ""


def f22(t):
    if not any(isinstance(v, ast.Dict)
               and [k.value for k in v.keys if isinstance(k, ast.Constant)] == ["name", "level", "hp"]
               and len(v.values) == 3 and _is_name(v.values[0], "hero") and _is_name(v.values[1], "level")
               and _is_num(v.values[2], 100) for v in _assigns(t, "hero_stats")):
        return False, "Create hero_stats = {'name': hero, 'level': level, 'hp': 100} with the keys in that order."
    lowered = _aug(t, lambda tg: _str_key(tg, "hero_stats", "hp"), ast.Sub) or any(
        isinstance(n, ast.Assign) and any(_str_key(tg, "hero_stats", "hp") for tg in n.targets) for n in ast.walk(t))
    if not lowered:
        return False, "Subtract 25 from the hp key: hero_stats['hp'] -= 25."
    if not any(isinstance(n, ast.Assign) and any(_str_key(tg, "hero_stats", "title") for tg in n.targets)
               and _is_name(n.value, "rank") for n in ast.walk(t)):
        return False, "Add a new key with hero_stats['title'] = rank."
    for key in ("name", "hp", "title"):
        if not _print_arg(t, lambda n, k=key: _str_key(n, "hero_stats", k)):
            return False, f"Print hero_stats['{key}']."
    if not _print_arg(t, lambda n: _is_method_call(n, "hero_stats", "get") and len(n.args) == 2):
        return False, "Print hero_stats.get('pet', 'none')."
    return True, ""


def f23(t):
    if not any(isinstance(l.target, ast.Tuple) and _is_method_call(l.iter, "hero_stats", "items") for l in _fors(t)):
        return False, "Write for key, value in hero_stats.items():"
    return True, ""


def f24(t):
    for name, items in (("fire_tags", {"burn", "light", "damage"}), ("ice_tags", {"freeze", "damage", "slow"})):
        if not any(isinstance(v, ast.Set) and {e.value for e in v.elts if isinstance(e, ast.Constant)} == items
                   for v in _assigns(t, name)):
            return False, f"Create {name} as a set with {', '.join(sorted(items))} (curly brackets, no colons)."
    if not _op_or_method(t, ast.BitAnd, "intersection"):
        return False, "Use & (or .intersection) to find what both sets share."
    if not _op_or_method(t, ast.BitOr, "union"):
        return False, "Use | (or .union) to join the two sets."
    if not _op_or_method(t, ast.Sub, "difference"):
        return False, "Use - (or .difference) to keep what only fire_tags has."
    return True, ""


def f25(t):
    if not _assigned(t, "log", "fire ice fire heal fire ice"):
        return False, "Create log = 'fire ice fire heal fire ice'."
    if not any(isinstance(v, ast.Dict) and not v.keys for v in _assigns(t, "counts")):
        return False, "Create counts = {} (an empty dictionary)."
    if not any(_is_method_call(l.iter, "log", "split") for l in _fors(t)):
        return False, "Write for word in log.split():"
    if not any(isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and _is_name(n.targets[0].value, "counts")
               for n in ast.walk(t)) or not _method_calls(t, "counts", "get"):
        return False, "Inside the loop, update the count: counts[word] = counts.get(word, 0) + 1."
    if not _print_arg(t, lambda n: _is_name(n, "counts")):
        return False, "Print counts."
    return True, ""


def f26(t):
    cls = _class(t, "Hero")
    if cls is None:
        return False, "Create the class with class Hero: (PascalCase, with a colon)."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "name", "level", "hp"] or not _default_is(init, 100):
        return False, "Hero needs __init__(self, name, level, hp=100)."
    attrs = _self_attrs(init)
    if not ({"name", "level"} <= attrs and ({"hp", "__hp"} & attrs)):
        return False, "Store name, level and hp on self inside __init__."
    if not _obj(t, "aria", "Hero", "Aria", 12):
        return False, "Create aria = Hero('Aria', 12)."
    for attr in ("name", "level", "hp"):
        if not _any_print(t, _pr_attr("aria", attr)):
            return False, f"Print aria.{attr}."
    return True, ""


def f27(t):
    cls = _class(t, "Hero")
    td = _method(cls, "take_damage")
    if td is None or _params(td) != ["self", "amount"] or not ({"hp", "__hp"} & _self_attrs(td)):
        return False, "Add take_damage(self, amount) to Hero that lowers self.hp."
    ia = _method(cls, "is_alive")
    if ia is None or _params(ia) != ["self"] or not _has_return(ia):
        return False, "Add is_alive(self) to Hero that returns True when hp is above 0."
    if not _obj(t, "rook", "Hero", "Rook", 8, 40):
        return False, "Create rook = Hero('Rook', 8, 40)."
    if not any(len(c.args) == 1 and _is_num(c.args[0], 30) for c in _method_calls(t, "aria", "take_damage")):
        return False, "Call aria.take_damage(30)."
    if not any(len(c.args) == 1 and _is_num(c.args[0], 60) for c in _method_calls(t, "rook", "take_damage")):
        return False, "Call rook.take_damage(60)."
    if _count_prints(t, _pr_attr("aria", "hp")) < 2:
        return False, "Print aria.hp again after take_damage."
    if not _any_print(t, _pr_attr("rook", "hp")):
        return False, "Print rook.hp."
    if not (_print_mc(t, "aria", "is_alive") and _print_mc(t, "rook", "is_alive")):
        return False, "Print aria.is_alive() and rook.is_alive()."
    return True, ""


def f28(t):
    cls = _class(t, "Hero")
    st = _method(cls, "__str__")
    if st is None or _params(st) != ["self"] or not _has_return(st):
        return False, "Add __str__(self) to Hero that returns the text."
    eq = _method(cls, "__eq__")
    if eq is None or _params(eq) != ["self", "other"] or not _has_return(eq):
        return False, "Add __eq__(self, other) to Hero that returns True when name and level match."
    if not _obj(t, "twin", "Hero", "Aria", 12):
        return False, "Create twin = Hero('Aria', 12)."
    if not (_any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "aria"))
            and _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "rook"))):
        return False, "Print aria and print rook (the objects themselves)."
    if not _print_arg(t, lambda n: isinstance(n, ast.Compare) and isinstance(n.ops[0], ast.Eq)
                      and _is_name(n.left, "aria") and _is_name(n.comparators[0], "twin")):
        return False, "Print aria == twin."
    return True, ""


def f29(t):
    if not any(_is_name(c.args[0], "aria") and _const(c.args[1], "title") for c in _call_named(t, "setattr", 3)):
        return False, "Use setattr(aria, 'title', 'Mage')."
    if not _print_arg(t, lambda n: _is_call(n, "hasattr", 2) and _is_name(n.args[0], "aria")):
        return False, "Print hasattr(aria, 'title')."
    if not _print_arg(t, lambda n: _is_call(n, "getattr", 2) and _is_name(n.args[0], "aria")):
        return False, "Print getattr(aria, 'title')."
    if not _print_arg(t, lambda n: _is_call(n, "getattr", 3) and _is_name(n.args[0], "aria")):
        return False, "Print getattr(aria, 'pet', 'none')."
    return True, ""


def f30(t):
    cls = _class(t, "Hero")
    if not any("__hp" in _self_attrs(m) for m in cls.body if isinstance(m, ast.FunctionDef)):
        return False, "Store the health as a private attribute: self.__hp (two underscores)."
    getters = [m for m in _methods_named(cls, "hp") if _decorated(m, "property")]
    setters = [m for m in _methods_named(cls, "hp") if _setter_of(m, "hp")]
    if not getters or not _has_return(getters[0]):
        return False, "Add a method hp(self) decorated with @property that returns self.__hp."
    if not setters:
        return False, "Add a second method hp(self, value) decorated with @hp.setter."
    if not _has_raise(setters[0], "ValueError") or "__hp" not in _self_attrs(setters[0]):
        return False, "In the setter, raise ValueError('HP cannot be negative') for a value below 0, otherwise store it in self.__hp."
    if not _try_prints(t, "AttributeError", "Locked!",
                       lambda body: any(_is_attr(n, "aria", "__hp") for n in ast.walk(body))):
        return False, "Use try: print(aria.__hp), then except AttributeError: print('Locked!')."
    if not _try_prints(t, "ValueError", "Rejected",
                       lambda body: any(isinstance(n, ast.Assign) and any(
                           isinstance(tg, ast.Attribute) and tg.attr == "hp" and _is_name(tg.value, "aria")
                           for tg in n.targets) for n in ast.walk(body))):
        return False, "Use try: aria.hp = -5, then except ValueError: print('Rejected')."
    if _count_prints(t, _pr_attr("aria", "hp")) < 3:
        return False, "Print aria.hp once more at the end."
    return True, ""


def f31(t):
    cls = _class(t, "Mage")
    if cls is None or _bases(cls) != ["Hero"]:
        return False, "Create class Mage(Hero): so it inherits from Hero."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "name", "level", "mana"] or not _default_is(init, 50):
        return False, "Mage needs __init__(self, name, level, mana=50)."
    if not _calls_super_method(init, "__init__"):
        return False, "Start Mage.__init__ with super().__init__(name, level)."
    if "mana" not in _self_attrs(init):
        return False, "Store the new attribute with self.mana = mana."
    st = _method(cls, "__str__")
    if st is None or not _calls_super_method(st, "__str__") or not _has_return(st):
        return False, "Override __str__ in Mage so it returns super().__str__() plus the mana text."
    if not _obj(t, "merlin", "Mage", "Merlin", 20, 80):
        return False, "Create merlin = Mage('Merlin', 20, 80)."
    if not _print_arg(t, lambda n: _is_name(n, "merlin")):
        return False, "Print merlin."
    if not _print_isinstance(t, "merlin", "Hero"):
        return False, "Print isinstance(merlin, Hero)."
    if not _print_arg(t, lambda n: _is_call(n, "issubclass", 2) and _is_name(n.args[0], "Mage") and _is_name(n.args[1], "Hero")):
        return False, "Print issubclass(Mage, Hero)."
    return True, ""


def f32(t):
    ha = _method(_class(t, "Hero"), "attack")
    if (ha is None or _params(ha) != ["self"] or not _has_return(ha) or not _calls_self_method(ha, "is_alive")
            or not any(isinstance(n, ast.If) for n in ast.walk(ha))):
        return False, "Add attack(self) to Hero: if not self.is_alive() return the 'is down' text, otherwise the 'strikes' text."
    ma = _method(_class(t, "Mage"), "attack")
    if ma is None or _params(ma) != ["self"] or not _has_return(ma):
        return False, "Add attack(self) to Mage that returns its own 'blasts' text."
    if not any(isinstance(v, ast.List) and [e.id for e in v.elts if isinstance(e, ast.Name)] == ["aria", "rook", "merlin"]
               for v in _assigns(t, "squad")):
        return False, "Create squad = [aria, rook, merlin]."
    ok = any(any(len(p.args) == 1 and _is_method_call(p.args[0], l.target.id, "attack") for p in _body_prints(l))
             for l in _loop_over(t, "squad"))
    if not ok:
        return False, "Write for unit in squad: and print unit.attack() inside it."
    return True, ""


def f33(t):
    if not any(isinstance(n, ast.ImportFrom) and n.module == "abc" and {"ABC", "abstractmethod"} <= {a.name for a in n.names}
               for n in ast.walk(t)):
        return False, "Import the tools with from abc import ABC, abstractmethod."
    sp = _class(t, "Spell")
    if sp is None or _bases(sp) != ["ABC"]:
        return False, "Create class Spell(ABC): so it is an abstract class."
    init = _method(sp, "__init__")
    if init is None or _params(init) != ["self", "name", "cost"]:
        return False, "Spell needs __init__(self, name, cost)."
    pw = _method(sp, "power")
    if pw is None or not _decorated(pw, "abstractmethod"):
        return False, "Add power(self) to Spell and put @abstractmethod above it."
    de = _method(sp, "describe")
    if de is None or not _has_return(de) or not _calls_self_method(de, "power"):
        return False, "Add a normal describe(self) to Spell that returns text built with self.power()."
    for child in ("Fireball", "Heal"):
        c = _class(t, child)
        if c is None or _bases(c) != ["Spell"]:
            return False, f"Create class {child}(Spell):."
        m = _method(c, "power")
        if m is None or not _has_return(m):
            return False, f"Give {child} its own power(self) that returns a number."
    if _count_print_arg(t, lambda n: isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                        and n.func.attr == "describe" and not n.args) < 2:
        return False, "Print Fireball('Fireball', 10).describe() and Heal('Heal', 5).describe()."
    if not _try_prints(t, "TypeError", "Spell is abstract",
                       lambda body: any(_is_call(n, "Spell") for n in ast.walk(body))):
        return False, "Use try: Spell('Void', 0), then except TypeError: print('Spell is abstract')."
    return True, ""


def f34(t):
    cls = _class(t, "Party")
    if cls is None:
        return False, "Create a class called Party."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "name"] or not ({"name", "__members"} <= _self_attrs(init)):
        return False, "Party.__init__(self, name) stores the name and creates the private list self.__members."
    add = _method(cls, "add")
    if add is None or _params(add) != ["self", "hero"] or "append" not in _attr_names_in(add):
        return False, "Add add(self, hero) that appends the hero to the private list."
    ln = _method(cls, "__len__")
    if ln is None or not _has_return(ln):
        return False, "Add __len__(self) that returns the number of members."
    mem = [m for m in _methods_named(cls, "members") if _decorated(m, "property")]
    if not mem or not _has_return(mem[0]) or not _call_named(mem[0], "list"):
        return False, "Add a members property that returns list(self.__members) (a copy)."
    st = _method(cls, "strongest")
    if st is None or not _has_return(st) or not any(
            _is_call(n, "max") and any(k.arg == "key" and isinstance(k.value, ast.Lambda) for k in n.keywords)
            for n in ast.walk(st)):
        return False, "Add strongest(self) that returns max(self.__members, key=lambda h: h.level)."
    th = _method(cls, "total_hp")
    if th is None or not _has_return(th) or not _call_named(th, "sum"):
        return False, "Add total_hp(self) that returns the sum of every member's hp."
    if not any(_is_call(v, "Party", 1) for v in _assigns(t, "party")):
        return False, "Create party = Party('Dawn Guard')."
    added = {c.args[0].id for c in _method_calls(t, "party", "add") if len(c.args) == 1 and isinstance(c.args[0], ast.Name)}
    if not {"aria", "rook", "merlin"} <= added:
        return False, "Add aria, rook and merlin with party.add(...)."
    if not _print_arg(t, lambda n: _is_call(n, "len", 1) and _is_name(n.args[0], "party")):
        return False, "Print len(party)."
    if not _print_arg(t, lambda n: isinstance(n, ast.Attribute) and n.attr == "name" and isinstance(n.value, ast.Call)
                      and isinstance(n.value.func, ast.Attribute) and n.value.func.attr == "strongest"):
        return False, "Print party.strongest().name."
    if not _print_mc(t, "party", "total_hp"):
        return False, "Print party.total_hp()."
    return True, ""


def f35(t):
    cls = _class(t, "VoidGate")
    if cls is None:
        return False, "Create a class called VoidGate."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "energy"] or not ({"energy", "sealed"} <= _self_attrs(init)):
        return False, "VoidGate.__init__(self, energy) stores energy and sealed."
    if not any(isinstance(n, ast.Assign) and any(isinstance(tg, ast.Attribute) and tg.attr == "sealed" for tg in n.targets)
               and _const(n.value, False) for n in ast.walk(init)):
        return False, "Start with self.sealed = False."
    hit = _method(cls, "hit")
    if hit is None or _params(hit) != ["self", "spell", "caster"] or not _has_return(hit):
        return False, "Add hit(self, spell, caster) that returns the damage."
    if "power" not in _attr_names_in(hit) or not any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.FloorDiv) for n in ast.walk(hit)):
        return False, "Work out damage = spell.power() * caster.level // 10."
    if not ({"energy", "sealed"} <= _self_attrs(hit)):
        return False, "Inside hit, lower self.energy and set self.sealed to True when the energy reaches 0."
    if not _obj(t, "fireball", "Fireball", "Fireball", 10):
        return False, "Create fireball = Fireball('Fireball', 10)."
    if not any(_is_call(v, "VoidGate", 1) and _is_num(v.args[0], 100) for v in _assigns(t, "gate")):
        return False, "Create gate = VoidGate(100)."
    if _count_print_arg(t, lambda n: isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "hit"
                        and _is_name(n.func.value, "gate") and len(n.args) == 2) < 2:
        return False, "Print gate.hit(fireball, aria) and gate.hit(fireball, merlin)."
    if not _any_print(t, _pr_attr("gate", "energy")):
        return False, "Print gate.energy."
    if not _any_print(t, _pr_attr("gate", "sealed")):
        return False, "Print gate.sealed."
    return True, ""


def f36(t):
    cls = _class(t, "Ritual")
    if cls is None:
        return False, "Create a class called Ritual."
    init = _method(cls, "__init__")
    if init is None or _params(init) != ["self", "gate", "party", "spell"] or not ({"gate", "party", "spell"} <= _self_attrs(init)):
        return False, "Ritual.__init__(self, gate, party, spell) stores all three on self."
    run = _method(cls, "run")
    if run is None or _params(run) != ["self"] or not _has_return(run):
        return False, "Add run(self) that returns the number of hits."
    if not any(isinstance(n, ast.For) for n in ast.walk(run)) or not {"is_alive", "hit"} <= _attr_names_in(run):
        return False, "In run, loop over self.party.members, check is_alive(), and call self.gate.hit(self.spell, hero)."
    if not any(isinstance(n, ast.Call) and _is_name(n.func, "print") for n in ast.walk(run)):
        return False, "In run, print f'{hero.name} hits the gate for {damage}' for every hit."
    if not any(_is_call(v, "Ritual", 3) for v in _assigns(t, "ritual")):
        return False, "Create ritual = Ritual(VoidGate(100), party, Fireball('Fireball', 10))."
    if not _print_mc(t, "ritual", "run"):
        return False, "Print ritual.run()."
    if not _any_print(t, lambda a: len(a) == 1 and isinstance(a[0], ast.Attribute) and a[0].attr == "sealed"
                      and isinstance(a[0].value, ast.Attribute) and a[0].value.attr == "gate"
                      and _is_name(a[0].value.value, "ritual")):
        return False, "Print ritual.gate.sealed."
    if not any(isinstance(i, ast.If) and isinstance(i.test, ast.Attribute) and i.test.attr == "sealed"
               and _prints_text(i.body, "The Void Gate is sealed!") for i in _ifs(t)):
        return False, "Write if ritual.gate.sealed: and print('The Void Gate is sealed!') inside it."
    return True, ""


FEATURES = [None, f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15, f16, f17, f18, f19,
            f20, f21, f22, f23, f24, f25, f26, f27, f28, f29, f30, f31, f32, f33, f34, f35, f36]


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
    1: ["Aria", "12", "45.5", "True"],
    2: ["<class 'str'>", "<class 'int'>", "<class 'float'>"],
    3: ["True", "19"],
    4: ["Aria of the Realm", "Aria is level 12"],
    5: ["VOID", "2026", "GATE"],
    6: ["Fire Bolt", "Ice Bolt", "9"],
    7: ["40"],
    8: ["5", "7"],
    9: ["50.0", "5.71"],
    10: ["Mage"],
    11: ["True", "False", "True"],
    12: ["False", "Empty bag", "Ready"],
    13: ["20", "25"],
    14: ["Archmage", "Mage", "Novice"],
    15: ["99", "10"],
    16: ["15"],
    17: ["Fireball", "Heal", "4"],
    18: ["['Fireball', 'Frost Nova', 'Heal', 'Spark']", "13"],
    19: ["15", "1. Fireball", "2. Frost Nova", "3. Heal", "4. Spark"],
    20: ["Fireball costs 10", "Frost Nova costs 15", "Heal costs 5", "Spark costs 8", "3", "2", "1"],
    21: ["['FIREBALL', 'FROST NOVA', 'HEAL', 'SPARK']", "42", "38"],
    22: ["Aria", "75", "none", "Mage"],
    23: ["name: Aria", "level: 12", "hp: 75", "title: Mage"],
    24: ["['damage']", "5", "['burn', 'light']"],
    25: ["{'fire': 3, 'ice': 2, 'heal': 1}"],
    26: ["Aria", "12", "100"],
    27: ["70", "True", "0", "False"],
    28: ["Aria (Lv 12, 70 HP)", "Rook (Lv 8, 0 HP)", "True"],
    29: ["True", "Mage", "none"],
    30: ["Locked!", "Rejected", "70"],
    31: ["Merlin (Lv 20, 100 HP) [80 mana]", "True", "True"],
    32: ["Aria strikes for 24 damage", "Rook is down", "Merlin blasts for 60 damage"],
    33: ["Fireball (10 mana): 40 power", "Heal (5 mana): 25 power", "Spell is abstract"],
    34: ["3", "Merlin", "170"],
    35: ["48", "52", "80", "True"],
    36: ["Aria hits the gate for 48", "Merlin hits the gate for 80", "2", "True", "The Void Gate is sealed!"],
}

EXPECTED_LINES = {}
_running = []
for _n in range(1, TOTAL_STEPS + 1):
    _running = _running + NEW_LINES[_n]
    EXPECTED_LINES[_n] = list(_running)

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line that don't line up. Check which lines belong inside the function, the class or the loop.",
    "SyntaxError": "Python couldn't read that line. Check your colons, quotes, brackets and commas.",
    "NameError": "Python doesn't know one of those names. Check the spelling, and that the variable, function or class is created before you use it.",
    "TypeError": "Something got the wrong arguments, or an abstract class was created at the wrong moment. Every method needs self first, and a call must pass the rest.",
    "AttributeError": "Python can't find that attribute or method. Check the spelling, and that you wrote self. inside the class. A private __name only works inside its own class.",
    "ValueError": "A value was refused. Check that your try/except catches the right error, and that the value is allowed.",
    "KeyError": "That dictionary key doesn't exist. Check the spelling of the key, or use .get() with a default.",
    "IndexError": "That index is outside the list. Remember the first item is index 0 and the last is -1.",
    "ZeroDivisionError": "Something was divided by zero. Check the numbers on both sides of / // and %.",
    "UnboundLocalError": "A variable inside a function is being used before it has a value. Declare it with global, or give it a value first.",
    "RecursionError": "A method or property is calling itself forever. Inside a property, read the private __attribute, not the property's own name.",
}


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `void_gate.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "void_gate.py"', stderr or "")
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
