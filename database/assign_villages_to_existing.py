"""One-time script: gives a village to EXISTING students that have none.

Villages are a new feature, so old accounts have users.village_id = NULL
("Unassigned"). This fills them in.

Run from the project root (same place as app.py):

    python database/assign_villages_to_existing.py --dry-run     # preview only
    python database/assign_villages_to_existing.py               # spread evenly
    python database/assign_villages_to_existing.py --village "Emberfall Village"   # all into one

Rules:
  - Only students (role = "student") with NO village are touched.
  - Students that already have a village are never changed.
  - Admins are skipped.
  - Default mode spreads students evenly across the active villages
    (always filling whichever village currently has the fewest members).
  - Safe to run more than once.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module
from sqlalchemy import func

from models import db
from models.user import User, Village

parser = argparse.ArgumentParser()
parser.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
parser.add_argument("--village", help="put ALL unassigned students into this one village (by name)")
args = parser.parse_args()

flask_app = app_module.create_app() if hasattr(app_module, "create_app") else app_module.app

with flask_app.app_context():
    unassigned = (
        User.query.filter(User.role == "student", User.village_id.is_(None))
        .order_by(User.id)
        .all()
    )
    if not unassigned:
        print("No unassigned students. Nothing to do.")
        sys.exit(0)

    if args.village:
        target = Village.query.filter(func.lower(Village.name) == args.village.strip().lower()).first()
        if not target:
            names = ", ".join(v.name for v in Village.query.order_by(Village.name))
            sys.exit(f"Village '{args.village}' not found. Available: {names}")
        plan = [(u, target) for u in unassigned]
    else:
        villages = Village.query.filter_by(is_active=True).order_by(Village.id).all()
        if not villages:
            sys.exit("No active villages. Create villages first (python database/add_villages.py).")
        # current member count per village (students only), so we balance on top of it
        counts = {v.id: 0 for v in villages}
        for vid, n in (
            db.session.query(User.village_id, func.count(User.id))
            .filter(User.role == "student", User.village_id.isnot(None))
            .group_by(User.village_id)
            .all()
        ):
            if vid in counts:
                counts[vid] = n
        plan = []
        for u in unassigned:
            v = min(villages, key=lambda x: (counts[x.id], x.id))
            counts[v.id] += 1
            plan.append((u, v))

    print(f"{'DRY RUN - ' if args.dry_run else ''}Assigning {len(plan)} student(s):")
    for u, v in plan:
        print(f"  {u.username:<20} -> {v.name}")
        if not args.dry_run:
            u.village_id = v.id

    if args.dry_run:
        print("Nothing saved (dry run).")
    else:
        db.session.commit()
        print("Done. Saved.")
