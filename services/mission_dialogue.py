"""Short RPG dialogue for every mission of every mission-mode village.

Each village has a mentor (Russel), a civilian and its boss. For every mission
there are three beats:
  intro  - plays when the mission is opened: civilian worry -> boss taunt -> Russel's tip
  clear  - plays when the mission is finished (quiz passed / code exercise solved)

DATA[world_slug] -> {"civilian": (name, image), "boss_image": file, "missions": [ ... ]}
Each mission entry is (civilian_line, boss_taunt, russel_tip, clear_line).
Mission numbers are 1-based and follow the village's mission order.
"""

DATA = {
    "variables-village": {
        "civilian": ("Village Elder", "village_elder.png"),
        "boss_image": "datatype_serpent.png",
        "missions": [
            ("Nobody here can name their things anymore. A box without a label is just a lost box.",
             "Ssssomething without a name... is nothing at all. I'll corrupt every one of them.",
             "Variables are labeled boxes. Learn the naming rules and nothing can be lost again.",
             "Names are back in their rightful places. Not bad, rookie."),
            ("Our announcements come out as garbage. Nothing prints the way it should.",
             "Sssilence is the best output. I'll swallow every print() in this village.",
             "print() is how your code talks. Make it speak clearly and the village hears you.",
             "Loud and clear. The whole village heard that."),
            ("A number just introduced itself as a word. I don't know what to believe anymore!",
             "Sssstring, int, float... I'll swap them all and watch you panic.",
             "Every value has a type. Know the types and the serpent can't fool you.",
             "Types sorted. That's one less trick for the serpent."),
            ("How do we even check what a thing really is?",
             "Sssuspicious, aren't you? Doesn't matter. You can't tell what's real.",
             "type() tells you what it is, isinstance() tells you if it belongs. Use them as your lie detectors.",
             "You can see through its disguises now. Impressive."),
            ("They say the next test is real code. Writing it yourself, no quiz.",
             "Sssyntax errors await you, little coder...",
             "No more reading. Use everything you learned and write it yourself. You've got this.",
             "Your own code, working. That's what I call a real hero."),
        ],
    },
    "string-village": {
        "civilian": ("Scribe", "string_civilian.png"),
        "boss_image": "string_boss.png",
        "missions": [
            ("Our words keep falling apart. Once a string is written, how do we even fix it?",
             "Every word is mine to splice. Not one letter will stay in place.",
             "Strings can't be changed in place. That's immutability. Learn it and you'll never be surprised.",
             "Now you know why strings never change. The Splicer won't like that."),
            ("Names, greetings, labels, all of them need joining together.",
             "Join them wrong and I'll make them sing out of tune.",
             "Concatenate with +, or use f-strings to drop values right into the text. F-strings are cleaner.",
             "Smooth sentences. The village sounds alive again."),
            ("A single character out of place and a whole sentence breaks!",
             "I'll slice your words to ribbons.",
             "Slicing is word[start:stop]. Remember: the stop is NOT included.",
             "Clean cuts. You slice better than the Splicer."),
            ("There must be tools for shouting, trimming and replacing, right?",
             "My blades are sharper than any method you know.",
             "upper(), lower(), strip(), replace(), split(). A whole toolbox. Pick the right one.",
             "You wield string methods like a pro. The Splicer is sweating."),
            ("The Splicer's lair is close. The Scribe says we must prove ourselves in code.",
             "Write something worthy, if you dare...",
             "Time to write it yourself. Take it one line at a time and run your tests.",
             "That's real string mastery. The lair is within reach."),
        ],
    },
    "numeric-village": {
        "civilian": ("Merchant", "numeric_civilian.png"),
        "boss_image": "numeric_boss.png",
        "missions": [
            ("My prices freeze mid-sum! Whole numbers, decimals, I can't tell them apart anymore.",
             "Frozen numbers cannot add up. Everything stops here.",
             "Integers are whole, floats have decimals. Know which one you're holding.",
             "The numbers are thawing. Glacius felt that."),
            ("Updating my scores one by one is exhausting.",
             "Count it all slowly, mortal. I have all winter.",
             "+=, -=, *= update a variable in one move. Shorter code, same result.",
             "Fast, clean updates. Glacius is losing its grip."),
            ("How many fit in each crate, and what's left over?",
             "Division bores me. Let the remainders pile up.",
             "// gives the quotient, % gives the remainder. Two tiny operators, huge power.",
             "Quotient and remainder, both correct. The ice is cracking."),
            ("The scoreboard needs a boost. Add, multiply, subtract, in order!",
             "Order matters, and you'll lose it.",
             "Do the steps exactly in order using augmented assignment. Read the task twice.",
             "Score boosted. Glacius is shaking."),
            ("One last test: the area of my round market stall.",
             "Round it badly and I'll freeze your answer forever.",
             "radius ** 2 for the power, then round(area, 2). Use 3.14 as told.",
             "Perfect circle, perfect math. The Equation Serpent has nowhere to hide."),
        ],
    },
    "boolean-village": {
        "civilian": ("Gatekeeper", "boolean_civilian.png"),
        "boss_image": "boolean_boss.png",
        "missions": [
            ("The gate can't decide who may pass. Every answer is a coin flip!",
             "True or False? I'll make both answers wrong.",
             "Comparison operators give True or False, and if/else uses them to choose a path.",
             "The gate makes decisions again. Paradox flinched."),
            ("Some things count as true even when they aren't True. What's going on?",
             "Truthy, falsy, who can tell? Not you.",
             "0, '', [] and None are falsy; most other things are truthy. and/or/not combine them, and they short-circuit.",
             "Logic untangled. Paradox hates that."),
            ("Pass or fail. Simple, but the gate needs it written in code.",
             "A single wrong comparison and the gate stays shut.",
             "Compare the score with >=, then choose with if/else. Watch the exact word you print.",
             "Passed! The gate groans open a little."),
            ("Grades from A to F, and each one has its own limit!",
             "Check them in the wrong order and everyone fails.",
             "Check the highest grade first, then use elif down the chain. First true branch wins.",
             "Every grade in its place. Paradox is losing it."),
            ("The final gate check mixes age and student status. Don't mess up.",
             "or, and, not... I live in your conditions.",
             "Join the three conditions with or. Test the edge cases like age 12 and 60.",
             "Flawless logic. The Logic Gateway is almost sealed."),
        ],
    },
    "function-scope-village": {
        "civilian": ("Clockmaker", "function_scope_civilian.png"),
        "boss_image": "function_scope_boss.png",
        "missions": [
            ("I keep repeating the same work over and over. There has to be a better way.",
             "Repeat yourself forever. I like it that way.",
             "A function is code you write once and reuse. def it, give it parameters, and return a result.",
             "Write once, use forever. Namespace didn't see that coming."),
            ("Names leak everywhere, and my tools end up in the wrong workshops!",
             "Every name belongs to me. Leaks are my favorite.",
             "Variables inside a function are local; outside are global. Know where each name lives.",
             "Every name in its own place. The scopes are sealing."),
            ("Can you build me a greeter that welcomes every customer by name?",
             "Greetings are wasted on the dead.",
             "Use return, not print, inside the function. The last line already calls it for you.",
             "A greeter that never forgets a name. Nice work."),
            ("Next I need the area of every rectangular workshop.",
             "Two inputs and one answer. Too much for you.",
             "Two parameters, separated by a comma. Multiply them and return the result.",
             "Two parameters, one clean return. Namespace is slipping."),
            ("The last one reads a global tax rate. Mind the scope!",
             "Global, local, who owns what? Not you.",
             "A function can read a global directly. Add the tax to the price and return it.",
             "Global scope mastered. The serpent can't touch you now."),
            ("Namespace is hiding its secrets in a cipher. I can't read a single word of it!",
             "Shift every letter and nobody can read a thing. My favorite trick.",
             "Build a table with str.maketrans(), then translate() with it. That's how you shift letters.",
             "Ciphers, tables and translations. You're ready to read the serpent's code."),
            ("My machines break when someone gives them bad numbers. How do I stop them?",
             "Bad input is my best friend. Let it crash everything.",
             "Use return inside an if to stop early, give a parameter a default value, and let one function call another.",
             "Smart functions that guard themselves. The boss is next, hero."),
        ],
    },
    "loops-sequence-village": {
        "civilian": ("Cogwright", "loops_sequence_civilian.png"),
        "boss_image": "loops_sequence_boss.png",
        "missions": [
            ("Our parts list is a mess. Where do we keep many things in order?",
             "One head, two heads, three heads. I repeat forever.",
             "A list holds many items in order, and you reach them by index starting at 0.",
             "Lists in order. One head down."),
            ("Add, remove, sort, we do it all day. Is there a faster way?",
             "Sort it, reverse it, I'll scramble it again.",
             "append(), insert(), remove(), pop(), sort(). Learn them and lists obey you.",
             "You command lists like a general. Iterax winced."),
            ("Some things must never change once built. What holds those?",
             "Fixed things bore me. I prefer chaos.",
             "A tuple is like a list that can't be changed. Perfect for fixed data.",
             "Fixed and safe. The hydra can't break these."),
            ("Tuples have fewer tools. Which ones can we use?",
             "Fewer tools, fewer chances. Good luck.",
             "Tuples have count() and index(). Unpacking is the real power move.",
             "Tuples fully understood. That's two heads down."),
            ("The same job again and again, with no end. Can't a loop do it?",
             "Loop forever! I never tire.",
             "for loops go through items, while loops run until a condition fails. Always make sure it ends.",
             "You tamed the loop. Iterax screams."),
            ("I need to count from 1 to 100 without writing 100 lines!",
             "Count, count, count. You'll never finish.",
             "range(start, stop, step) generates the numbers for you. The stop is not included.",
             "Counting like a machine. The hydra is weakening."),
            ("We need the number and the item together, and two lists side by side!",
             "Two lists, one mind. I'll tangle them.",
             "enumerate() gives index and item, zip() pairs lists together. Both belong in your toolbox.",
             "Pairs and positions, perfectly matched. Almost there."),
            ("Can a whole list be built in one single line?",
             "Short code, short life, mortal.",
             "[expression for item in items if condition] is a list comprehension. Read it like a sentence.",
             "One line, one list. Iterax can't keep up."),
            ("This last trick is a tiny nameless function. Sounds suspicious.",
             "A function with no name? I can't even curse it.",
             "lambda args: expression. Use it with sorted(), map() and filter() for quick wins.",
             "Lambda mastered. Only the hydra's last head remains."),
        ],
    },
    "dictionaries-sets-village": {
        "civilian": ("Archivist", "dictionaries_sets_civilian.png"),
        "boss_image": "dictionaries_sets_boss.png",
        "missions": [
            ("The archive lost its index. I can't find anything by name!",
             "Keys, values... I'll swallow every one.",
             "A dictionary maps keys to values. Look things up by key, never by position.",
             "Keys and values restored. Aethryn growls."),
            ("I need to go through every entry of the archive.",
             "Loop all you want. I'll hide the best entries.",
             "Loop with .keys(), .values() or .items(). items() gives you both at once.",
             "Every entry visited. The archive remembers."),
            ("Duplicates are multiplying like crystals!",
             "More crystals, more chaos!",
             "A set keeps only unique items. Use union, intersection and difference to combine them.",
             "Unique and tidy. The crystals stop multiplying."),
            ("A customer asks about a fruit that might not be in stock.",
             "A missing key will crash you. Hehehe.",
             "dict.get(key, default) never crashes on a missing key. The default is your safety net.",
             "No crash, no problem. Aethryn is rattled."),
            ("Last test for the archive: how many different words are there?",
             "Count them all, and I'll make a few disappear.",
             "Turn the list into a set, then len() it. Duplicates vanish by themselves.",
             "Unique count, correct. The Sky Archive is nearly saved."),
        ],
    },
    "classes-object-village": {
        "civilian": ("Stall Owner", "classes_object_civilian.png"),
        "boss_image": "classes_object_boss.png",
        "missions": [
            ("Every stall is built differently. We need one blueprint to copy!",
             "Blueprints? I'll shred every one.",
             "A class is the blueprint. An object is one thing built from it.",
             "Blueprint ready. Initra recoils."),
            ("What can each stall remember, and what can it do?",
             "Attributes and methods will rot away.",
             "Attributes are data, methods are actions. self is the object itself.",
             "Data and actions in the right place. The market lights up."),
            ("There are strange methods with double underscores. Are they cursed?",
             "__init__, __str__... I know their dark secrets.",
             "Special methods like __init__ and __str__ run automatically. They're not cursed, they're helpers.",
             "Special methods, no longer scary. Nice."),
            ("Can we read and change attributes by their name, as text?",
             "Dynamic things are out of your control.",
             "getattr, setattr, hasattr and delattr work with attribute names as strings. Handle with care.",
             "Dynamic attributes under control. Initra is cornered."),
            ("Now build the class yourself, a Dog that speaks.",
             "Write it wrong and your Dog will bite you.",
             "__init__ stores the name with self.name. bark() returns the sentence. Keep the exact text.",
             "The Dog barks. The blueprint works. Wonderful."),
        ],
    },
    "oop-village": {
        "civilian": ("Arcane Scholar", "oop_civilian.png"),
        "boss_image": "oop_boss.png",
        "missions": [
            ("Anyone can reach in and wreck our data. Can we lock it up?",
             "Open data is my favorite meal.",
             "Encapsulation: hide data with a leading underscore and expose it through methods and properties.",
             "Data protected. Polymorra can't reach in."),
            ("We keep rewriting the same code for similar classes.",
             "Copy, paste, repeat. You are predictable.",
             "Inheritance lets a child class reuse its parent. Override only what's different, and use super().",
             "Classes reusing classes. Wonderful."),
            ("One command should work differently on different things. Is that possible?",
             "One call, many forms. I am many forms.",
             "Polymorphism: different classes, same method name, different behavior. Duck typing makes it natural.",
             "One call, many results. The Pillar Serpent trembles."),
            ("Some rules must be followed by every class. How do we force it?",
             "Rules are meant to be broken.",
             "An abstract class defines a contract. Subclasses must implement its abstract methods.",
             "The contract holds. Polymorra can't escape it."),
            ("Last pillar: building big objects out of small ones.",
             "Parts cannot make a whole. Never.",
             "Composition: an object holds other objects. Use 'has a' for parts and 'is a' for inheritance.",
             "Objects built from objects. The Arcane Nexus is almost whole."),
        ],
    },
}

CLEAR_SPEAKER = "russel"


def _entry(slug, number):
    data = DATA.get(slug)
    if not data:
        return None, None
    missions = data["missions"]
    if number < 1 or number > len(missions):
        return data, None
    return data, missions[number - 1]


def _translations(lang):
    """Translation module for a language code, or None for English."""
    if lang == "tl":
        from services import mission_dialogue_tl as mod
    elif lang == "zh":
        from services import mission_dialogue_zh as mod
    else:
        return None
    return mod


def build(world, number, lang="en"):
    """Dialogue pack for one mission, or None if the village has no script.

    lang is "en", "tl" (Tagalog) or "zh" (Chinese). Anything missing from a
    translation falls back to the English line.

    Returns {"civilian": (name, image), "boss_name", "boss_image",
             "intro": [(speaker, line), ...], "clear": [(speaker, line), ...],
             "hint_leads": [...], "hint_replies": [...]}
    """
    data, entry = _entry(world.slug, number)
    if not entry:
        return None
    civilian_name, civilian_image = data["civilian"]
    player_intro, player_clear = "Not scared. Let's do this.", "One step closer."
    hint_leads = hint_replies = None

    mod = _translations(lang)
    if mod:
        tr_village = mod.DATA.get(world.slug) or {}
        tr_missions = tr_village.get("missions") or []
        if number - 1 < len(tr_missions):
            entry = tr_missions[number - 1]
        civilian_name = tr_village.get("civilian_name", civilian_name)
        player_intro, player_clear = mod.PLAYER_INTRO, mod.PLAYER_CLEAR
        hint_leads, hint_replies = mod.HINT_LEADS, mod.HINT_REPLIES

    civilian_line, boss_line, tip, clear = entry
    return {
        "civilian": (civilian_name, civilian_image),
        "boss_name": world.boss_name or "???",
        "boss_image": data["boss_image"],
        "intro": [
            ("civilian", civilian_line),
            ("boss", boss_line),
            ("player", player_intro),
            ("russel", tip),
        ],
        "clear": [
            ("russel", clear),
            ("player", player_clear),
        ],
        "hint_leads": hint_leads,
        "hint_replies": hint_replies,
    }
