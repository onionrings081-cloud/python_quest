"""Daily Login rewards — a 7-day cycle, one claim per calendar day.

Edit REWARDS below to change what each day gives. After Day 7 the cycle
starts over at Day 1. Daily login rewards are never doubled by shop boosts.
"""
from datetime import date, timedelta

from services.xp_service import award_xp_and_coins

# True  -> missing a day sends the student back to Day 1.
# False -> missing a day just pauses the cycle (they continue where they left off).
RESET_ON_MISS = False

REWARDS = [
    {"day": 1, "coins": 50,  "xp": 0,   "hint": 0, "life": 0, "label": "50 Coins"},
    {"day": 2, "coins": 0,   "xp": 40,  "hint": 0, "life": 0, "label": "40 EXP"},
    {"day": 3, "coins": 0,   "xp": 0,   "hint": 1, "life": 0, "label": "Hint Potion"},
    {"day": 4, "coins": 0,   "xp": 0,   "hint": 0, "life": 1, "label": "Life Potion"},
    {"day": 5, "coins": 100, "xp": 80,  "hint": 0, "life": 0, "label": "100 Coins + 80 EXP"},   # Day 1 & 2 doubled
    {"day": 6, "coins": 200, "xp": 0,   "hint": 0, "life": 0, "label": "200 Coins"},            # Day 5 coins doubled
    {"day": 7, "coins": 300, "xp": 150, "hint": 1, "life": 1, "label": "Bundle: 300 Coins, 150 EXP, Hint + Life Potion"},
]


def _cycle_state(profile, today=None):
    """Returns (claimed_today, claimed_upto, next_day)."""
    today = today or date.today()
    last = profile.last_login_claim
    done = profile.login_day or 0
    if last == today:
        return True, done, done
    if done >= len(REWARDS) or (RESET_ON_MISS and last and last < today - timedelta(days=1)):
        done = 0
    return False, done, done + 1


def status(profile):
    claimed_today, claimed_upto, next_day = _cycle_state(profile)
    days = []
    for r in REWARDS:
        d = r["day"]
        days.append({**r, "claimed": d <= claimed_upto,
                     "current": (not claimed_today) and d == next_day})
    return {"claimed_today": claimed_today, "next_day": next_day, "days": days}


def claim(profile, db):
    """Pays today's reward. Returns (ok, payload)."""
    claimed_today, claimed_upto, next_day = _cycle_state(profile)
    if claimed_today:
        return False, {"error": "You already claimed today's reward. Come back tomorrow!"}
    reward = REWARDS[next_day - 1]

    events = award_xp_and_coins(profile, reward["xp"], reward["coins"],
                                reason=f"Daily Login: Day {next_day}", boost=False)
    if reward["hint"]:
        profile.hint_tokens = (profile.hint_tokens or 0) + reward["hint"]
    if reward["life"]:
        profile.life_potions = (profile.life_potions or 0) + reward["life"]
    profile.login_day = next_day
    profile.last_login_claim = date.today()
    return True, {"reward": reward, "level_events": events}
