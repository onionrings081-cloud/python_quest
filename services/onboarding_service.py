"""First-time onboarding for newly registered students.

The state lives on StudentProfile (server side, per account), never only in the
browser. Stages, in order:

    intro     14-second cinematic
    tutorial  Mike the Great: welcome + choose a nickname
    tour      guided spotlight tour of the REAL navigation, on the dashboard
    profile   the adventurer's starting profile card
    complete  "WELCOME TO PYTHON QUEST" screen
    done      onboarding finished (normal game)

Accounts created before this feature, or outside the sign-up flow (seed/demo
data), are stored as stage "done" and never see any of this.
"""
import re
from datetime import datetime

from flask import url_for

STAGES = ["intro", "tutorial", "tour", "profile", "complete", "done"]
_ORDER = {name: i for i, name in enumerate(STAGES)}

NICK_MIN, NICK_MAX = 2, 20
# Letters (any language), digits, space, underscore, dot, dash, apostrophe.
_NICK_RE = re.compile(r"^[\w .'\-]+$", re.UNICODE)
_HAS_ALNUM = re.compile(r"[^\W_]", re.UNICODE)


# Picture story shown in the intro. Pictures live in static/images/story/<number>.jpg;
# edit the captions here. A slide whose picture file is missing is skipped.
STORY_SLIDES = [
    (1, "Long ago, the realm of Pythonia floated among the stars. Every island was a place where code was born."),
    (2, "A great guardian watched over the islands, and logic and balance ruled the land."),
    (3, "In those days, snakes and people learned together. Python was a friend and a source of wisdom."),
    (4, "Then a shadow rose. A dark figure twisted the snakes with corrupted code."),
    (5, "The snakes turned on the villages. Towns burned and the people fled."),
    (6, "The corruption spread, cracking the land apart and swallowing the islands."),
    (7, "In the Hall of Runes, Mike the Great watched it all unfold, while a wounded warrior fell at his feet."),
    (8, "\"The realm can still be saved,\" Mike said, \"but only by someone who can master the code.\""),
    (9, "The first to fall was the Variable and Datatype Village, coiled in the grip of a giant serpent."),
    (10, "A portal opened, and Mike stepped through. Now the quest needs you, adventurer."),
]


def story_slides():
    """[{src, text}] for the intro, skipping any picture that isn't on disk."""
    import os
    from flask import current_app
    out = []
    for n, text in STORY_SLIDES:
        rel = f"images/story/{n}.jpg"
        if os.path.isfile(os.path.join(current_app.static_folder, rel)):
            out.append({"src": url_for("static", filename=rel), "text": text})
    return out


def needs_onboarding(profile):
    """True only for a student whose onboarding is genuinely unfinished."""
    return bool(profile) and not profile.has_completed_onboarding and profile.onboarding_stage != "done"


def start_for_new_account(profile):
    """Called once, right after a brand-new student account is created."""
    profile.has_completed_intro = False
    profile.has_completed_tutorial = False
    profile.has_completed_onboarding = False
    profile.onboarding_stage = "intro"
    profile.onboarding_step = 0
    profile.display_nickname = None
    profile.onboarding_completed_at = None


def replay_for_existing_account(profile):
    """Admin switch ON: an existing student sees the intro + tutorial again.
    Keeps their nickname (it just prefills the nickname step) and every bit of
    game progress; only the onboarding flags/stage change."""
    profile.has_completed_intro = False
    profile.has_completed_tutorial = False
    profile.has_completed_onboarding = False
    profile.onboarding_stage = "intro"
    profile.onboarding_step = 0


def default_nickname(user):
    return (user.profile.display_nickname if user.profile and user.profile.display_nickname else None) \
        or user.username or (user.full_name or "Adventurer").split(" ")[0]


def validate_nickname(raw):
    """Returns (clean_nickname, error). Exactly one of the two is None."""
    if raw is None:
        return None, "Please enter a nickname."
    nick = re.sub(r"\s+", " ", str(raw)).strip()
    if not nick:
        return None, "A nickname can't be empty."
    if len(nick) < NICK_MIN:
        return None, f"Use at least {NICK_MIN} characters."
    if len(nick) > NICK_MAX:
        return None, f"Keep it to {NICK_MAX} characters or fewer."
    if not _NICK_RE.match(nick) or not _HAS_ALNUM.search(nick):
        return None, "Use letters, numbers, spaces, and . _ - ' only."
    return nick, None


def advance(profile, target, skipped=False):
    """Moves the account forward to `target`. Never moves backwards, so a stale
    tab or a double click can't undo progress. Returns the (possibly unchanged) stage."""
    if target not in _ORDER or target == "done":
        return profile.onboarding_stage
    current = profile.onboarding_stage or "intro"
    if _ORDER[target] <= _ORDER[current]:
        return current  # already there or beyond: idempotent
    if _ORDER[target] > _ORDER["intro"]:
        profile.has_completed_intro = True
    if _ORDER[target] >= _ORDER["profile"]:
        profile.has_completed_tutorial = True
    profile.onboarding_stage = target
    profile.onboarding_step = 0
    return target


def finish(profile):
    """Marks onboarding complete. Idempotent; touches nothing but onboarding fields."""
    profile.has_completed_intro = True
    profile.has_completed_tutorial = True
    profile.has_completed_onboarding = True
    profile.onboarding_stage = "done"
    if profile.onboarding_completed_at is None:
        profile.onboarding_completed_at = datetime.utcnow()


def first_mission():
    """The first beginner mission that really exists: (village name, lesson title) or None."""
    from models.world import World
    world = World.query.filter_by(is_published=True).order_by(World.order_index).first()
    if not world:
        return None
    lesson = next((l for l in world.lessons if l.is_published), None)
    if not lesson:
        return None
    return {"village": world.name, "lesson": lesson.title}


# ---------------------------------------------------------------------------
# Guided tour. Every target is a link that already exists in the real navigation
# (resolved with url_for, so a renamed/removed route fails loudly instead of
# pointing at nothing).
# ---------------------------------------------------------------------------
def _tour_steps(user):
    nick = default_nickname(user)
    first = first_mission()
    nav = lambda endpoint: f'a.nav-link[href="{url_for(endpoint)}"]'
    steps = [
        {"group": 3, "selector": nav("student.dashboard"),
         "title": "Dashboard",
         "text": "This is your home base. Your level, XP, coins, hearts, streak, daily missions and the daily reward all live here."},
        {"group": 3, "selector": nav("student.world_map"),
         "title": "World Map",
         "text": "Every village teaches one part of Python. Each mission has a lesson and a quiz, and each village ends with a boss fight."},
        {"group": 3, "selector": nav("student.practice"),
         "title": "Practice",
         "text": "Free coding room. Run your own Python, or pull a random problem whenever you want extra training."},
        {"group": 3, "selector": nav("student.shop"),
         "title": "Shop",
         "text": "Spend the coins you earn on Life Potions, Hint Tokens and boosts."},
        {"group": 3, "selector": nav("student.leaderboard"),
         "title": "Leaderboard",
         "text": "See how your level stacks up against other adventurers."},
        {"group": 3, "selector": nav("student.analytics"),
         "title": "Analytics",
         "text": "Track how your learning is going, topic by topic."},
        {"group": 3, "selector": f'a.nav-icon[href="{url_for("student.profile")}"]',
         "title": "Profile",
         "text": "Your hero, your achievements and your account details. Your hero's look upgrades as you level up."},
        {"group": 4, "selector": ".level-strip",
         "title": "How the quest works",
         "text": "Finish a mission and you earn XP and coins. Enough XP raises your level. Beat a village's missions and its boss to unlock the next village. In boss fights, wrong answers cost hearts, so keep a Life Potion handy."},
    ]
    if first:
        mission_text = (f"Your first stop is {first['village']}, starting with the lesson \"{first['lesson']}\". "
                        "Open the World Map whenever you're ready. Nothing is marked done until you finish it yourself.")
    else:
        mission_text = "Open the World Map whenever you're ready to pick your first mission. Nothing is marked done until you finish it yourself."
    steps.append({"group": 5, "selector": nav("student.world_map"),
                  "title": "Your first mission",
                  "text": mission_text})
    return steps, nick


def tour_payload(user):
    """Data for the spotlight overlay, or None when the student isn't in the tour."""
    profile = user.profile
    if not profile or profile.has_completed_onboarding or profile.onboarding_stage != "tour":
        return None
    steps, nick = _tour_steps(user)
    step = max(0, min(profile.onboarding_step or 0, len(steps) - 1))
    return {
        "steps": steps,
        "step": step,
        "nickname": nick,
        "urls": {
            "step": url_for("onboarding.save_step"),
            "advance": url_for("onboarding.advance_stage"),
            "welcome": url_for("onboarding.welcome"),
            "dashboard": url_for("student.dashboard"),
        },
        "mike": url_for("static", filename="images/characters/mike_the_great.png"),
    }
