"""Adds String Village to an EXISTING Python Quest database.

Unlike seed.py this never drops anything, so student accounts, XP and quiz
history are kept. It is safe to run more than once (it does nothing if the
world already exists).

Run with:
    python database/add_string_village.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from models import db
from models.world import World
import string_village_content as sv


def main():
    app = create_app()
    with app.app_context():
        if World.query.filter_by(slug=sv.SLUG).first():
            print("String Village is already in this database — nothing to do.")
            return
        world = sv.install(db, order_index=2, shift_others=True)  # stays 2nd: run before add_numeric_village.py
        db.session.commit()
        print(f"✅ Added {world.name} (order {world.order_index}); later worlds were moved down by one.")


if __name__ == "__main__":
    main()
