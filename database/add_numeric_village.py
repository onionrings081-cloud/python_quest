"""Adds Numeric and Math Operation Village to an EXISTING Python Quest database.

Unlike seed.py this never drops anything, so student accounts, XP and quiz
history are kept. It is safe to run more than once (it does nothing if the
world already exists).

Run with:
    python database/add_numeric_village.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from models import db
from models.world import World
import numeric_village_content as nv


def main():
    app = create_app()
    with app.app_context():
        if World.query.filter_by(slug=nv.SLUG).first():
            print("Numeric and Math Operation Village is already in this database — nothing to do.")
            return
        world = nv.install(db, order_index=3, shift_others=True)
        db.session.commit()
        print(f"✅ Added {world.name} (order {world.order_index}); later worlds were moved down by one.")


if __name__ == "__main__":
    main()
