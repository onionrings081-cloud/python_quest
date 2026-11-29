"""Adds Dictionaries and Sets Village to an EXISTING Python Quest database.

Unlike seed.py this never drops anything, so student accounts, XP and quiz
history are kept. It is safe to run more than once (it does nothing if the
world already exists).

Run with:
    python database/add_dictionaries_sets_village.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from models import db
from models.world import World
import dictionaries_sets_village_content as lv


def main():
    app = create_app()
    with app.app_context():
        if World.query.filter_by(slug=lv.SLUG).first():
            print("Dictionaries and Sets Village is already in this database — nothing to do.")
            return
        world = lv.install(db, order_index=7, shift_others=True)
        db.session.commit()
        print(f"✅ Added {world.name} (order {world.order_index}); later worlds were moved down by one.")


if __name__ == "__main__":
    main()
