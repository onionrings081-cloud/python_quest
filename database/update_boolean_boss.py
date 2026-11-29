"""Refreshes the Boolean and Conditional Village boss name/description on an
EXISTING database, now that the boss fight was rebuilt as "The Ticket
Booth" (Spoiler) instead of "The Logic Gateway" (Paradox).

Unlike seed.py this never drops anything and never touches student
progress, XP, hearts or completed steps — it only updates the world row's
boss_name / boss_description columns to match database/boolean_village_content.py.
Safe to run more than once.

Run with:
    python database/update_boolean_boss.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from models import db
from models.world import World
import boolean_village_content as bv


def main():
    app = create_app()
    with app.app_context():
        world = World.query.filter_by(slug=bv.SLUG).first()
        if not world:
            print("Boolean and Conditional Village isn't installed yet — run add_boolean_village.py first.")
            return
        if world.boss_name == bv.WORLD["boss_name"] and world.boss_description == bv.WORLD["boss_description"]:
            print("Boss name/description are already up to date — nothing to do.")
            return
        old_name = world.boss_name
        world.boss_name = bv.WORLD["boss_name"]
        world.boss_description = bv.WORLD["boss_description"]
        db.session.commit()
        print(f"✅ Updated boss: {old_name!r} -> {world.boss_name!r}")


if __name__ == "__main__":
    main()
