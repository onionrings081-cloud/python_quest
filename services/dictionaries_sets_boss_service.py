"""Boss fight for Dictionaries and Sets Village — "The Sky Archive".

Same shape and conventions as services/loops_sequence_boss_service.py, but it
grades a 23-step hands-on workshop about dictionaries and sets:

  steps 1-11   the Archive Spire (a dictionary of treasure prices): creating,
               bracket access, adding/updating, .get(), .update(), .pop(),
               .keys()/.values(), looping with .items(), changing every value,
               enumerate()
  steps 12-22  the Wind Gardens (sets of crystal ids): unique elements, set(),
               .add(), .discard(), .remove(), `in`, | & - ^, issubset(),
               isdisjoint()
  step 23      both ideas together: a dictionary of sets, looped with .items()

  * STEPS  — the step-by-step instructions shown in the left panel
  * HINTS  — what Russel whispers when a Hint Potion is used (only ever sent
             to the browser AFTER the potion has been paid for)
  * grade_step() — runs the student's code in the existing sandbox
             (services.challenge_service), then checks the code with Python's
             `ast` module (so spacing doesn't matter) and the real terminal
             output against what the step expects.

The browser never decides whether a step passed — it only asks.
"""
import ast
import re
from collections import Counter

from services.challenge_service import run_code, SecurityViolation

WORLD_SLUG = "dictionaries-sets-village"
TOTAL_STEPS = 23

# --------------------------------------------------------------------------
# Step-by-step text (left panel). ("p", text) = paragraph, ("code", text) = code sample.
# --------------------------------------------------------------------------
STEPS = [
    {   # 1
        "blocks": [
            ("p", "In this workshop you will rebuild the Sky Archive, first its price book (a dictionary), then its crystal gardens (sets). Keep all your earlier code as you go, every step builds on the last one."),
            ("p", "Start by creating a dictionary called archive with three key-value pairs: 'sword' costs 120, 'shield' costs 80 and 'potion' costs 15."),
        ],
    },
    {   # 2
        "blocks": [
            ("p", "To read a value you use bracket notation: the dictionary, then the key inside square brackets."),
            ("code", "dictionary[key]"),
            ("p", "Print the value of the 'sword' key. The terminal should show 120."),
        ],
    },
    {   # 3
        "blocks": [
            ("p", "If you assign a value to a key that doesn't exist yet, a new key-value pair is created. Add a 'crystal' key with the value 40, then print the whole archive."),
        ],
    },
    {   # 4
        "blocks": [
            ("p", "If the key already exists, the same syntax updates its value. The price of the potion went up: set archive['potion'] to 25, then print the new price of the potion."),
        ],
    },
    {   # 5
        "blocks": [
            ("p", "Asking for a key that doesn't exist with brackets raises a KeyError. The .get() method lets you pass a default value as a second argument, so nothing crashes:"),
            ("code", "dictionary.get(key, default)"),
            ("p", "Print archive.get('map', 0). There is no 'map' in the archive yet, so the terminal should show 0."),
        ],
    },
    {   # 6
        "blocks": [
            ("p", "The .update() method merges another dictionary into this one. Keys that already exist get their values overwritten, and new keys are added."),
            ("p", "Call archive.update() with a dictionary that changes 'shield' to 90 and adds 'map' with the value 60. Then print the archive."),
        ],
    },
    {   # 7
        "blocks": [
            ("p", "The .pop() method removes a key-value pair and gives you back its value. The map was a mistake, so remove it with archive.pop('map') and print the value you got back. The terminal should show 60."),
            ("p", "Tip: save it in a variable first, or put the call straight inside print()."),
        ],
    },
    {   # 8
        "blocks": [
            ("p", ".keys() and .values() return view objects. Wrap them in list() to see their contents as plain lists."),
            ("p", "Print list(archive.keys()) and then print list(archive.values())."),
        ],
    },
    {   # 9
        "blocks": [
            ("p", "To work with keys and values at the same time, loop over .items() and give the loop two variables, the key first and the value second:"),
            ("code", "for product, price in products.items():\n    print(product, price)"),
            ("p", "Create a loop over archive.items() with item and price as loop variables, and print item and price side by side."),
        ],
    },
    {   # 10
        "blocks": [
            ("p", "The Archive is having a sale! Create another loop over archive.items() and, inside it, replace every price with round(price * 0.8) using bracket assignment, which gives a 20% discount."),
            ("p", "After the loop, print the archive. Every price should now be lower."),
        ],
    },
    {   # 11
        "blocks": [
            ("p", "enumerate() adds a counter while you loop. You can start the count from any number by passing it as a second argument."),
            ("p", "After the discount, create a loop over enumerate(archive.items(), 1) with number and entry as loop variables, and print number and entry. The counter should start at 1."),
        ],
    },
    {   # 12
        "blocks": [
            ("p", "The dictionary is done. Now for the Wind Gardens, where every crystal must appear only once. Sets never store duplicate values."),
            ("p", "Create a set called north_garden with the crystal ids 1, 2, 3, 4, 5 and 5 again (yes, five twice). Then print len(north_garden). The terminal should show 5, because the duplicate was dropped."),
        ],
    },
    {   # 13
        "blocks": [
            ("p", "Create a second set called south_garden with the ids 4, 5, 6 and 7."),
            ("p", "Also create an empty set called lost_garden. Be careful: empty curly braces {} make a dictionary, so you must use the set() function. Print lost_garden to check it."),
        ],
    },
    {   # 14
        "blocks": [
            ("p", "Use the .add() method to put an element into a set. Add 6 to north_garden, then try to add 5 again. The duplicate is ignored and the set doesn't change."),
            ("p", "Print north_garden after both calls."),
        ],
    },
    {   # 15
        "blocks": [
            ("p", "To remove an element you can use .discard(), which does nothing if the element isn't there, or .remove(), which raises a KeyError instead."),
            ("p", "Discard 1 from north_garden, and also discard 99 (it isn't there, so nothing happens and nothing crashes). Then print north_garden."),
        ],
    },
    {   # 16
        "blocks": [
            ("p", "Now try .remove(). Add 9 to lost_garden and print it. Then remove 9 from lost_garden and print it again. The terminal should show {9} and then set()."),
        ],
    },
    {   # 17
        "blocks": [
            ("p", "The in operator checks whether an element is in a set. The result is True or False."),
            ("p", "Print 1 in north_garden. You discarded it a moment ago, so the terminal should show False."),
        ],
    },
    {   # 18
        "blocks": [
            ("p", "Sets support math operations. The union operator | returns a new set with all the elements from both sets."),
            ("p", "Print north_garden | south_garden."),
        ],
    },
    {   # 19
        "blocks": [
            ("p", "The intersection operator & returns only the elements that both sets have in common."),
            ("p", "Save north_garden & south_garden in a variable called shared and print it."),
        ],
    },
    {   # 20
        "blocks": [
            ("p", "The difference operator - returns the elements of the first set that are not in the other one."),
            ("p", "Print north_garden - south_garden. These are the crystals that only grow in the north."),
        ],
    },
    {   # 21
        "blocks": [
            ("p", "The symmetric difference operator ^ returns the elements that are in one set or the other, but not in both."),
            ("p", "Print north_garden ^ south_garden."),
        ],
    },
    {   # 22
        "blocks": [
            ("p", "You can also compare sets with methods. .issubset() checks that every element of a set is inside another one, and .isdisjoint() checks that two sets have nothing in common."),
            ("p", "Print shared.issubset(north_garden), and then print north_garden.isdisjoint(lost_garden). Both should be True."),
        ],
    },
    {   # 23
        "blocks": [
            ("p", "Final step: dictionaries can hold sets as values. Create a dictionary called gardens with the key 'north' for north_garden and the key 'south' for south_garden."),
            ("p", "Then loop over gardens.items() with name and crystals as loop variables, and for each garden print its name and len(crystals). The terminal should show north 5 and south 4."),
        ],
    },
]

# --------------------------------------------------------------------------
# Russel's hints (revealed only after a Hint Potion / hint token is spent)
# --------------------------------------------------------------------------
HINTS = {
    1: ["Curly braces, three 'key': value pairs separated by commas.",
        "archive = {\n    'sword': 120,\n    'shield': 80,\n    'potion': 15,\n}"],
    2: ["Dictionary name, then the key in square brackets, inside print().",
        "print(archive['sword'])"],
    3: ["Assign to a key that doesn't exist yet, then print the whole dictionary.",
        "archive['crystal'] = 40\nprint(archive)"],
    4: ["Same syntax as before, but the key already exists, so it gets updated.",
        "archive['potion'] = 25\nprint(archive['potion'])"],
    5: ["The second argument of .get() is what you get back when the key is missing.",
        "print(archive.get('map', 0))"],
    6: [".update() takes a dictionary. Existing keys are overwritten, new keys are added.",
        "archive.update({'shield': 90, 'map': 60})\nprint(archive)"],
    7: [".pop(key) removes the pair and returns its value.",
        "removed = archive.pop('map')\nprint(removed)"],
    8: ["list() turns a view object into a plain list.",
        "print(list(archive.keys()))\nprint(list(archive.values()))"],
    9: ["Two loop variables, key first and value second, separated by a comma.",
        "for item, price in archive.items():\n    print(item, price)"],
    10: ["Reassign archive[item] inside the loop, and print after the loop (not inside it).",
         "for item, price in archive.items():\n    archive[item] = round(price * 0.8)\nprint(archive)"],
    11: ["enumerate() takes the start number as a second argument.",
         "for number, entry in enumerate(archive.items(), 1):\n    print(number, entry)"],
    12: ["A set uses curly braces with plain values and no colons.",
         "north_garden = {1, 2, 3, 4, 5, 5}\nprint(len(north_garden))"],
    13: ["An empty set must come from set(), not from {}.",
         "south_garden = {4, 5, 6, 7}\nlost_garden = set()\nprint(lost_garden)"],
    14: [".add() takes one element. Adding 5 again changes nothing.",
         "north_garden.add(6)\nnorth_garden.add(5)\nprint(north_garden)"],
    15: [".discard() never raises an error, even if the element is missing.",
         "north_garden.discard(1)\nnorth_garden.discard(99)\nprint(north_garden)"],
    16: ["Add, print, remove, print.",
         "lost_garden.add(9)\nprint(lost_garden)\nlost_garden.remove(9)\nprint(lost_garden)"],
    17: ["in goes between the element and the set, all inside print().",
         "print(1 in north_garden)"],
    18: ["The union operator is a vertical bar.",
         "print(north_garden | south_garden)"],
    19: ["The intersection operator is &, and the result goes into shared.",
         "shared = north_garden & south_garden\nprint(shared)"],
    20: ["The difference operator is a minus sign. Order matters.",
         "print(north_garden - south_garden)"],
    21: ["The symmetric difference operator is ^.",
         "print(north_garden ^ south_garden)"],
    22: ["Two prints: a subset check and a disjoint check.",
         "print(shared.issubset(north_garden))\nprint(north_garden.isdisjoint(lost_garden))"],
    23: ["The values of gardens are the two sets. Loop over .items() and print the name and len() of the set.",
         "gardens = {'north': north_garden, 'south': south_garden}\nfor name, crystals in gardens.items():\n    print(name, len(crystals))"],
}


# --------------------------------------------------------------------------
# AST helpers
# --------------------------------------------------------------------------
def _is_name(node, ident):
    return isinstance(node, ast.Name) and node.id == ident


def _const(node, value=None, typ=None, any_value=False):
    if not isinstance(node, ast.Constant):
        return False
    if any_value:
        return True
    if typ is not None and type(node.value) is not typ:
        return False
    return node.value == value


def _walk(tree):
    return ast.walk(tree)


def _method_calls(tree, base, attr):
    """Every `base.attr(...)` call anywhere in the code."""
    return [n for n in _walk(tree)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == attr and _is_name(n.func.value, base)]


def _print_args(tree):
    """Argument lists of every print(...) call (keywords not allowed)."""
    return [n.args for n in _walk(tree)
            if isinstance(n, ast.Call) and _is_name(n.func, "print") and not n.keywords]


def _any_print(tree, pred):
    return any(pred(a) for a in _print_args(tree))


def _dict_pairs(node):
    """{const_key: const_value} for a dict literal (non-constant parts are skipped)."""
    out = {}
    if isinstance(node, ast.Dict):
        for k, v in zip(node.keys, node.values):
            if isinstance(k, ast.Constant) and isinstance(v, ast.Constant):
                out[k.value] = v.value
    return out


def _assigns(tree, name):
    """Value nodes of every plain `name = ...` in the code."""
    return [n.value for n in _walk(tree)
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and _is_name(n.targets[0], name)]


def _sub_assigns(tree, base, key):
    """Value nodes of every `base[key] = ...` (key is a constant)."""
    out = []
    for n in _walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            t = n.targets[0]
            if isinstance(t, ast.Subscript) and _is_name(t.value, base) and _const(t.slice, key):
                out.append(n.value)
    return out


def _fors(tree):
    return [n for n in _walk(tree) if isinstance(n, ast.For)]


def _target_names(target, count):
    if isinstance(target, ast.Tuple) and len(target.elts) == count and all(isinstance(e, ast.Name) for e in target.elts):
        return [e.id for e in target.elts]
    return None


def _is_method_call(node, base, attr):
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == attr and _is_name(node.func.value, base))


def _is_call(node, fname, nargs=None):
    ok = isinstance(node, ast.Call) and _is_name(node.func, fname)
    if ok and nargs is not None:
        ok = len(node.args) == nargs
    return ok


def _set_elts(node):
    """Set of constant elements of a set literal, or None."""
    if isinstance(node, ast.Set) and all(isinstance(e, ast.Constant) for e in node.elts):
        return {e.value for e in node.elts}
    return None


def _binop(node, op, left, right):
    return (isinstance(node, ast.BinOp) and isinstance(node.op, op)
            and _is_name(node.left, left) and _is_name(node.right, right))


# --------------------------------------------------------------------------
# One feature check per step. Each returns (ok, message). Steps are cumulative:
# step N requires features 1..N to still be in the code.
# --------------------------------------------------------------------------
def f1(t):
    for v in _assigns(t, "archive"):
        pairs = _dict_pairs(v)
        if pairs.get("sword") == 120 and pairs.get("shield") == 80 and pairs.get("potion") == 15:
            return True, ""
    return False, "Create a dictionary called archive with 'sword': 120, 'shield': 80 and 'potion': 15."


def f2(t):
    ok = _any_print(t, lambda a: len(a) == 1 and isinstance(a[0], ast.Subscript)
                    and _is_name(a[0].value, "archive") and _const(a[0].slice, "sword"))
    return (ok, "") if ok else (False, "Print archive['sword'] using bracket notation.")


def f3(t):
    if not any(_const(v, 40) for v in _sub_assigns(t, "archive", "crystal")):
        return False, "Add the key with archive['crystal'] = 40."
    if not _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "archive")):
        return False, "Print the whole archive with print(archive)."
    return True, ""


def f4(t):
    if not any(_const(v, 25) for v in _sub_assigns(t, "archive", "potion")):
        return False, "Update the price with archive['potion'] = 25."
    ok = _any_print(t, lambda a: len(a) == 1 and isinstance(a[0], ast.Subscript)
                    and _is_name(a[0].value, "archive") and _const(a[0].slice, "potion"))
    return (ok, "") if ok else (False, "Print archive['potion'] to see the new price.")


def f5(t):
    def is_get(n):
        return (_is_method_call(n, "archive", "get") and len(n.args) == 2
                and _const(n.args[0], "map") and _const(n.args[1], 0))
    ok = _any_print(t, lambda a: len(a) == 1 and is_get(a[0]))
    return (ok, "") if ok else (False, "Print archive.get('map', 0), with 0 as the default value.")


def f6(t):
    for c in _method_calls(t, "archive", "update"):
        if len(c.args) == 1:
            pairs = _dict_pairs(c.args[0])
            if pairs.get("shield") == 90 and pairs.get("map") == 60:
                return True, ""
    return False, "Call archive.update({'shield': 90, 'map': 60}) — change 'shield' and add 'map'."


def f7(t):
    for c in _method_calls(t, "archive", "pop"):
        if c.args and _const(c.args[0], "map"):
            return True, ""
    return False, "Remove the map with archive.pop('map') and print the value it returns."


def f8(t):
    def listed(n, attr):
        return _is_call(n, "list", 1) and _is_method_call(n.args[0], "archive", attr)
    if not _any_print(t, lambda a: len(a) == 1 and listed(a[0], "keys")):
        return False, "Print list(archive.keys())."
    if not _any_print(t, lambda a: len(a) == 1 and listed(a[0], "values")):
        return False, "Print list(archive.values())."
    return True, ""


def f9(t):
    for loop in _fors(t):
        names = _target_names(loop.target, 2)
        if names and _is_method_call(loop.iter, "archive", "items") and not loop.iter.args:
            for n in ast.walk(ast.Module(body=loop.body, type_ignores=[])):
                if isinstance(n, ast.Call) and _is_name(n.func, "print") and len(n.args) == 2 \
                        and _is_name(n.args[0], names[0]) and _is_name(n.args[1], names[1]):
                    return True, ""
    return False, "Loop over archive.items() with two loop variables (item, price) and print both of them."


def f10(t):
    for loop in _fors(t):
        names = _target_names(loop.target, 2)
        if not (names and _is_method_call(loop.iter, "archive", "items")):
            continue
        for stmt in ast.walk(ast.Module(body=loop.body, type_ignores=[])):
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                tg = stmt.targets[0]
                if (isinstance(tg, ast.Subscript) and _is_name(tg.value, "archive") and _is_name(tg.slice, names[0])
                        and any(_is_call(n, "round") for n in ast.walk(stmt.value))
                        and any(_is_name(n, names[1]) for n in ast.walk(stmt.value))):
                    return True, ""
    return False, "Inside a loop over archive.items(), do archive[item] = round(price * 0.8)."


def f11(t):
    for loop in _fors(t):
        names = _target_names(loop.target, 2)
        it = loop.iter
        if (names and _is_call(it, "enumerate", 2) and _is_method_call(it.args[0], "archive", "items")
                and _const(it.args[1], 1)):
            for n in ast.walk(ast.Module(body=loop.body, type_ignores=[])):
                if isinstance(n, ast.Call) and _is_name(n.func, "print") and len(n.args) == 2 \
                        and _is_name(n.args[0], names[0]) and _is_name(n.args[1], names[1]):
                    return True, ""
    return False, "Loop over enumerate(archive.items(), 1) with two loop variables (number, entry) and print both."


def f12(t):
    ok_set = any(_set_elts(v) == {1, 2, 3, 4, 5} for v in _assigns(t, "north_garden"))
    if not ok_set:
        return False, "Create north_garden = {1, 2, 3, 4, 5, 5} — a set literal with those ids."
    ok = _any_print(t, lambda a: len(a) == 1 and _is_call(a[0], "len", 1) and _is_name(a[0].args[0], "north_garden"))
    return (ok, "") if ok else (False, "Print len(north_garden).")


def f13(t):
    if not any(_set_elts(v) == {4, 5, 6, 7} for v in _assigns(t, "south_garden")):
        return False, "Create south_garden = {4, 5, 6, 7}."
    if not any(_is_call(v, "set", 0) for v in _assigns(t, "lost_garden")):
        return False, "Create the empty set with lost_garden = set() — {} would make a dictionary."
    if not _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "lost_garden")):
        return False, "Print lost_garden."
    return True, ""


def f14(t):
    adds = [c for c in _method_calls(t, "north_garden", "add") if len(c.args) == 1 and isinstance(c.args[0], ast.Constant)]
    vals = [c.args[0].value for c in adds]
    if 6 not in vals:
        return False, "Add 6 with north_garden.add(6)."
    if 5 not in vals:
        return False, "Also try north_garden.add(5) — the duplicate will be ignored."
    if not _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "north_garden")):
        return False, "Print north_garden."
    return True, ""


def f15(t):
    vals = [c.args[0].value for c in _method_calls(t, "north_garden", "discard")
            if len(c.args) == 1 and isinstance(c.args[0], ast.Constant)]
    if 1 not in vals:
        return False, "Remove 1 with north_garden.discard(1)."
    if 99 not in vals:
        return False, "Also call north_garden.discard(99) — it isn't there, and nothing breaks."
    return True, ""


def f16(t):
    adds = [c for c in _method_calls(t, "lost_garden", "add") if c.args and _const(c.args[0], 9)]
    rems = [c for c in _method_calls(t, "lost_garden", "remove") if c.args and _const(c.args[0], 9)]
    if not adds:
        return False, "Add 9 with lost_garden.add(9)."
    if not rems:
        return False, "Remove it again with lost_garden.remove(9)."
    return True, ""


def f17(t):
    def check(a):
        if len(a) != 1 or not isinstance(a[0], ast.Compare):
            return False
        c = a[0]
        return (len(c.ops) == 1 and isinstance(c.ops[0], ast.In) and _const(c.left, 1)
                and len(c.comparators) == 1 and _is_name(c.comparators[0], "north_garden"))
    ok = _any_print(t, check)
    return (ok, "") if ok else (False, "Print 1 in north_garden.")


def f18(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _binop(a[0], ast.BitOr, "north_garden", "south_garden"))
    return (ok, "") if ok else (False, "Print north_garden | south_garden.")


def f19(t):
    if not any(_binop(v, ast.BitAnd, "north_garden", "south_garden") for v in _assigns(t, "shared")):
        return False, "Create shared = north_garden & south_garden."
    if not _any_print(t, lambda a: len(a) == 1 and _is_name(a[0], "shared")):
        return False, "Print shared."
    return True, ""


def f20(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _binop(a[0], ast.Sub, "north_garden", "south_garden"))
    return (ok, "") if ok else (False, "Print north_garden - south_garden.")


def f21(t):
    ok = _any_print(t, lambda a: len(a) == 1 and _binop(a[0], ast.BitXor, "north_garden", "south_garden"))
    return (ok, "") if ok else (False, "Print north_garden ^ south_garden.")


def f22(t):
    sub = _any_print(t, lambda a: len(a) == 1 and _is_method_call(a[0], "shared", "issubset")
                     and len(a[0].args) == 1 and _is_name(a[0].args[0], "north_garden"))
    if not sub:
        return False, "Print shared.issubset(north_garden)."
    dis = _any_print(t, lambda a: len(a) == 1 and _is_method_call(a[0], "north_garden", "isdisjoint")
                     and len(a[0].args) == 1 and _is_name(a[0].args[0], "lost_garden"))
    if not dis:
        return False, "Print north_garden.isdisjoint(lost_garden)."
    return True, ""


def f23(t):
    good = False
    for v in _assigns(t, "gardens"):
        if isinstance(v, ast.Dict) and len(v.keys) == 2:
            m = {k.value: val for k, val in zip(v.keys, v.values) if isinstance(k, ast.Constant)}
            if _is_name(m.get("north"), "north_garden") and _is_name(m.get("south"), "south_garden"):
                good = True
    if not good:
        return False, "Create gardens = {'north': north_garden, 'south': south_garden}."
    for loop in _fors(t):
        names = _target_names(loop.target, 2)
        if names and _is_method_call(loop.iter, "gardens", "items"):
            for n in ast.walk(ast.Module(body=loop.body, type_ignores=[])):
                if (isinstance(n, ast.Call) and _is_name(n.func, "print") and len(n.args) == 2
                        and _is_name(n.args[0], names[0]) and _is_call(n.args[1], "len", 1)
                        and _is_name(n.args[1].args[0], names[1])):
                    return True, ""
    return False, "Loop over gardens.items() with name and crystals, and print name and len(crystals)."


FEATURES = [None, f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15, f16, f17, f18, f19, f20, f21, f22, f23]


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
# Lines that must appear in the real terminal output for the step to count.
# Each entry is a line; repeating an entry means it must appear that many times.
# --------------------------------------------------------------------------
EXPECTED_LINES = {
    1: [],
    2: ["120"],
    3: ["{'sword': 120, 'shield': 80, 'potion': 15, 'crystal': 40}"],
    4: ["25"],
    5: ["0"],
    6: ["{'sword': 120, 'shield': 90, 'potion': 25, 'crystal': 40, 'map': 60}"],
    7: ["60"],
    8: ["['sword', 'shield', 'potion', 'crystal']", "[120, 90, 25, 40]"],
    9: ["sword 120", "shield 90", "potion 25", "crystal 40"],
    10: ["{'sword': 96, 'shield': 72, 'potion': 20, 'crystal': 32}"],
    11: ["1 ('sword', 96)", "2 ('shield', 72)", "3 ('potion', 20)", "4 ('crystal', 32)"],
    12: ["5"],
    13: ["set()"],
    14: ["{1, 2, 3, 4, 5, 6}"],
    15: ["{2, 3, 4, 5, 6}"],
    16: ["{9}", "set()"],
    17: ["False"],
    18: ["{2, 3, 4, 5, 6, 7}"],
    19: ["{4, 5, 6}"],
    20: ["{2, 3}"],
    21: ["{2, 3, 7}"],
    22: ["True", "True"],
    23: ["north 5", "south 4"],
}

_ERROR_TIPS = {
    "IndentationError": "Python found spaces at the start of a line that don't line up. Check which lines belong inside the loop.",
    "SyntaxError": "Python couldn't read that line. Check your colons, quotes, brackets and commas.",
    "NameError": "Python doesn't know one of those names. Check the spelling, and whether the variable is created before you use it.",
    "KeyError": "You asked a dictionary or a set for something that isn't there. Check your key, or use .get() / .discard().",
    "TypeError": "Something was combined the wrong way. Check what each method expects as arguments.",
    "ValueError": "A loop variable didn't unpack the way you expected. Check how many variables you gave the loop.",
    "AttributeError": "Python doesn't recognise that method. Check the spelling of get, update, pop, add, discard, remove.",
}


def hint_for(step):
    return HINTS.get(step)


def _clean_stderr(stderr):
    """Show the student `sky_archive.py`, not our sandbox temp path."""
    text = re.sub(r'File "[^"]*submission\.py"', 'File "sky_archive.py"', stderr or "")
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

    result.update(passed=True, message=f"Step {step} cleared!", prints_expected=bool(EXPECTED_LINES[step]))
    return result
