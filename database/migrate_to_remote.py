"""Copies ALL data from the local SQLite file to a remote database (TiDB / MySQL).

Run this ONCE from your own PC, before deploying to Vercel:

    # 1. point DATABASE_URL at the remote database (Windows PowerShell shown)
    $env:DATABASE_URL = "mysql+pymysql://USER:PASSWORD@HOST:4000/python_quest"
    $env:DB_SSL = "1"
    # (macOS/Linux:  export DATABASE_URL=...  export DB_SSL=1)

    # 2. run it from the project root
    python database/migrate_to_remote.py

It creates the tables on the remote database and copies every row
(accounts, progress, villages, missions, quizzes, ...) from
database/python_quest.db. It does NOT start the Flask app, so the
_ensure_* seeders never run against the remote database (that would
duplicate the content you are copying).

Options:
    --source PATH   SQLite file to copy from (default database/python_quest.db)
    --wipe          Delete whatever is already in the remote tables first.
"""
import os
import sys
import argparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, ".env"))

from sqlalchemy import create_engine, inspect, select, text, func  # noqa: E402

# Importing the models registers every table on db.metadata. models/__init__
# covers most of them; boss_progress is only imported by the routes, so it is
# imported here explicitly.
from models import db  # noqa: E402
import models.boss_progress  # noqa: E402,F401

CHUNK = 500


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=os.path.join(ROOT, "database", "python_quest.db"))
    ap.add_argument("--wipe", action="store_true")
    args = ap.parse_args()

    target_url = os.environ.get("DATABASE_URL", "")
    if not target_url or target_url.startswith("sqlite"):
        sys.exit("Set DATABASE_URL to your remote MySQL URL first (it must not be sqlite).")
    if not os.path.exists(args.source):
        sys.exit(f"Source SQLite file not found: {args.source}")

    connect_args = {}
    if os.environ.get("DB_SSL", "0") == "1":
        import certifi
        connect_args["ssl"] = {"ca": certifi.where()}

    src = create_engine(f"sqlite:///{args.source}")
    dst = create_engine(target_url, connect_args=connect_args, pool_pre_ping=True)
    is_mysql = dst.dialect.name == "mysql"

    metadata = db.metadata
    tables = metadata.sorted_tables  # parents before children

    print(f"Creating tables on {dst.dialect.name} ...")
    metadata.create_all(dst)

    src_tables = set(inspect(src).get_table_names())

    # Refuse to mix new rows with old ones unless told to wipe.
    with dst.connect() as conn:
        existing = []
        for t in tables:
            if conn.execute(select(func.count()).select_from(t)).scalar():
                existing.append(t.name)
    if existing and not args.wipe:
        sys.exit("The remote database already has data in: " + ", ".join(existing) +
                 "\nRun again with --wipe to replace it.")

    total = 0
    with dst.begin() as conn:
        if is_mysql:
            conn.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        if args.wipe:
            for t in reversed(tables):
                conn.execute(t.delete())

        for t in tables:
            if t.name not in src_tables:
                print(f"  {t.name:<28} (not in SQLite, left empty)")
                continue
            src_cols = {c["name"] for c in inspect(src).get_columns(t.name)}
            cols = [c for c in t.columns if c.name in src_cols]
            if not cols:
                continue
            count = 0
            with src.connect() as sconn:
                result = sconn.execute(select(*cols))
                while True:
                    rows = result.fetchmany(CHUNK)
                    if not rows:
                        break
                    conn.execute(t.insert(), [dict(zip([c.name for c in cols], r)) for r in rows])
                    count += len(rows)
            total += count
            print(f"  {t.name:<28} {count} rows")

        if is_mysql:
            conn.execute(text("SET FOREIGN_KEY_CHECKS=1"))

    print(f"\nDone. {total} rows copied.")


if __name__ == "__main__":
    main()
