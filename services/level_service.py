"""Handles XP -> Level progression math.

XP required to go from level N to N+1 = LEVEL_BASE_XP * N^LEVEL_XP_EXPONENT (rounded).
This gives a smooth, ever-increasing curve typical of RPGs.
"""
import math
from flask import current_app


def xp_required_for_level(level: int) -> int:
    base = current_app.config["LEVEL_BASE_XP"]
    exponent = current_app.config.get("LEVEL_XP_EXPONENT", 1.4)
    return int(round(base * (level ** exponent)))


def xp_progress(profile):
    """Returns (xp_into_level, xp_needed_for_next_level)."""
    settle_levels(profile)
    needed = xp_required_for_level(profile.level)
    return profile.xp, needed


def apply_xp(profile, amount, db, reason=""):
    """Adds XP to a profile, handling level-ups. Returns list of level-up events."""
    from models.progress import XPTransaction

    profile.xp += amount
    profile.total_xp += amount

    db.session.add(XPTransaction(user_id=profile.user_id, amount=amount, reason=reason))

    # Handle potentially multiple level-ups in one big XP grant
    return settle_levels(profile)


def settle_levels(profile):
    """Level up while the stored XP already covers the requirement.

    Needed when the curve changes: existing accounts can hold more XP than the
    new requirement (e.g. 742 / 343) and would otherwise stay stuck until their
    next XP gain. Safe to call any time; does nothing if no level-up is due."""
    events = []
    while profile.xp >= xp_required_for_level(profile.level) and profile.level < 50:
        needed = xp_required_for_level(profile.level)
        profile.xp -= needed
        profile.level += 1
        level_up_coins = 50 + profile.level * 10
        profile.coins += level_up_coins
        profile.max_hp = min(10, 5 + profile.level // 3)
        profile.hp = profile.max_hp
        events.append({
            "level": profile.level,
            "title": profile.title,
            "coins_awarded": level_up_coins,
        })

    return events
