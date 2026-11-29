"""Maps a student's level to a hero appearance "tier".

The player's sprite (and how Mike the Great talks to them) upgrades every
10 levels. Add/adjust tiers here — everything else (world map dialogue,
profile page gallery) reads from this single list.
"""

CHARACTER_TIERS = [
    {
        "key": "tier1",
        "min_level": 1,
        "max_level": 9,
        "name": "Tattered Squire",
        "portrait": "hero_lvl1.png",
        "blurb": "Patched leather, a borrowed sword, and way more confidence than gear.",
    },
    {
        "key": "tier2",
        "min_level": 10,
        "max_level": 19,
        "name": "Bronze Warrior",
        "portrait": "hero_lvl10.png",
        "blurb": "Real plate, a real shield, and a few battles' worth of dents to prove it.",
    },
    {
        "key": "tier3",
        "min_level": 20,
        "max_level": 29,
        "name": "Silver Knight",
        "portrait": "hero_lvl20.png",
        "blurb": "Steel armor, a griffin crest, and a reputation that precedes you now.",
    },
    {
        "key": "tier4",
        "min_level": 30,
        "max_level": 39,
        "name": "Crimson Champion",
        "portrait": "hero_lvl30.png",
        "blurb": "Gold trim, a phoenix on your chest, and villages that cheer when you arrive.",
    },
    {
        "key": "tier5",
        "min_level": 40,
        "max_level": 50,
        "name": "Golden Sovereign",
        "portrait": "hero_lvl40.png",
        "blurb": "Crowned and gilded head to toe. The realm's problems are basically beneath you now.",
    },
]


def tier_for_level(level: int) -> dict:
    """Returns the CHARACTER_TIERS entry matching the given level."""
    for tier in CHARACTER_TIERS:
        if tier["min_level"] <= level <= tier["max_level"]:
            return tier
    # Fallback: clamp to the closest end of the range (handles level 0 or >50 edge cases)
    return CHARACTER_TIERS[0] if level < CHARACTER_TIERS[0]["min_level"] else CHARACTER_TIERS[-1]


def tier_by_key(key):
    """Returns the CHARACTER_TIERS entry with this key, or None."""
    for tier in CHARACTER_TIERS:
        if tier["key"] == key:
            return tier
    return None


def active_tier(profile) -> dict:
    """The hero look the student is actually wearing.

    Default (nothing chosen) = the hero matching their current level. If they
    picked one on the Profile page, use that — but only if it is already
    unlocked (their level reached its min_level). Anything else falls back to
    the level-based hero.
    """
    level = profile.level
    chosen = tier_by_key(getattr(profile, "selected_hero", None))
    if chosen and level >= chosen["min_level"]:
        return chosen
    return tier_for_level(level)


def gallery_for_level(level: int, selected_key=None) -> list:
    """Returns every tier annotated with unlocked/locked + is_current, for the profile page."""
    chosen = tier_by_key(selected_key)
    current = chosen if (chosen and level >= chosen["min_level"]) else tier_for_level(level)
    gallery = []
    for tier in CHARACTER_TIERS:
        entry = dict(tier)
        entry["unlocked"] = level >= tier["min_level"]
        entry["is_current"] = tier["key"] == current["key"]
        gallery.append(entry)
    return gallery
