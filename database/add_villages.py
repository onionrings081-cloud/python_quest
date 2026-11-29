"""One-time migration: adds the Village / section feature to an EXISTING database.

Run from the project root (same place as app.py):

    python database/add_villages.py

Safe to run more than once. It will:
  1. create the `villages` table (and any other missing table, e.g. pending_signups)
  2. add `users.village_id` and `pending_signups.village_id` if they are missing
  3. add starter village names if the villages table is empty

Existing students are left as "Unassigned" until an admin moves them.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module
from sqlalchemy import inspect, text

from models import db
from models.user import Village

STARTER_VILLAGES = [
    "Emberfall Village",
    "Silverbrook Village",
    "Stormhaven Village",
    "Oakshade Village",
    "Ironvale Village",
    "Moonridge Village",
]

flask_app = app_module.create_app() if hasattr(app_module, "create_app") else app_module.app


def add_column_if_missing(table, column, with_fk=False):
    insp = inspect(db.engine)
    if table not in insp.get_table_names():
        return
    if column in [c["name"] for c in insp.get_columns(table)]:
        print(f"  {table}.{column} already exists")
        return
    dialect = db.engine.dialect.name
    with db.engine.begin() as conn:
        if with_fk and dialect == "sqlite":
            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} INTEGER REFERENCES villages(id)"))
        else:
            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} INTEGER NULL"))
            if with_fk:
                conn.execute(text(
                    f"ALTER TABLE {table} ADD CONSTRAINT fk_{table}_{column} "
                    f"FOREIGN KEY ({column}) REFERENCES villages(id)"
                ))
    print(f"  added {table}.{column}")


with flask_app.app_context():
    print("Creating missing tables...")
    db.create_all()

    print("Adding columns...")
    add_column_if_missing("users", "village_id", with_fk=True)
    add_column_if_missing("pending_signups", "village_id")

    if Village.query.count() == 0:
        for name in STARTER_VILLAGES:
            db.session.add(Village(name=name))
        db.session.commit()
        print(f"Added {len(STARTER_VILLAGES)} starter villages.")
    else:
        print("Villages already exist, skipping starter names.")

    print("Done.")