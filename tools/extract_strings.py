"""List every English string a village shows to students, in a stable order.

Usage:  python tools/extract_strings.py string-village [path/to/python_quest.db]

Used with tools/build_translations.py: translators write the translated lines
in the same order, and the build script pairs them into
translations/<lang>_<village>.py  ({english: translated}), which the app looks
up at render time (services/i18n.tr).
"""
import ast
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOSS_MODULE = {
    "variables-village": "boss_service", "string-village": "string_boss_service",
    "numeric-village": "numeric_boss_service", "boolean-village": "boolean_boss_service",
    "function-scope-village": "function_scope_boss_service",
    "loops-sequence-village": "loops_sequence_boss_service",
    "dictionaries-sets-village": "dictionaries_sets_boss_service",
    "classes-object-village": "classes_object_boss_service", "oop-village": "oop_boss_service",
}


# Outputs / values the app compares against or the student must type exactly: never translate.
NEVER = {
    "123 Main Street", " years old", "Data Analyst", "John Doe is 28 years old",
    "Employee: John Doe | Age: 28 | Position: Data Analyst | Salary: $75000",
    "HELLO WORLD", "Hello world", "Hello World", "hello World",
}


def md_chunks(md):
    """Prose paragraphs of a Markdown string (fenced code blocks are skipped)."""
    from services.i18n import split_markdown
    return [text for kind, text in split_markdown(md) if kind == "text" and re.search(r"[A-Za-z]{3,}", text)]


def _is_prose(s):
    return isinstance(s, str) and len(s.strip()) > 3 and re.search(r"[A-Za-z]{3,} [A-Za-z]{2,}", s) is not None


def boss_strings(slug):
    """Prose from STEPS ('p' blocks), HINTS and any other user-facing literal in the boss service."""
    path = os.path.join(ROOT, "services", BOSS_MODULE[slug] + ".py")
    tree = ast.parse(open(path, encoding="utf8").read())
    out, seen = [], set()

    def add(s):
        if _is_prose(s) and s not in NEVER and s not in seen:
            seen.add(s)
            out.append(s)

    def visit(node):
        # skip docstrings and ('code', ...) samples
        if isinstance(node, ast.Tuple) and len(node.elts) == 2 and isinstance(node.elts[0], ast.Constant) \
                and node.elts[0].value == "code":
            return
        if isinstance(node, (ast.FunctionDef, ast.Module)) and node.body \
                and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant):
            node.body = node.body[1:]
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            add(node.value)
        for child in ast.iter_child_nodes(node):
            visit(child)

    visit(tree)
    return out


def db_strings(slug, db_path):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    wid = cur.execute("select id from worlds where slug=?", (slug,)).fetchone()[0]
    out, seen = [], set()

    def add(s):
        if not s or not isinstance(s, str) or s in NEVER:
            return
        if "\n" in s or "```" in s:  # Markdown reading: translate paragraph by paragraph
            chunks = md_chunks(s)
        else:
            chunks = [s] if _is_prose(s) else []
        for c in chunks:
            if c not in seen:
                seen.add(c)
                out.append(c)

    for t, d, bd in cur.execute("select name, description, boss_description from worlds where id=?", (wid,)):
        add(d), add(bd)
    for row in cur.execute("select title, explanation, mini_challenge from lessons where world_id=? order by order_index, id", (wid,)):
        for s in row:
            add(s)
    for qid, title in cur.execute("select id, title from quizzes where world_id=? order by id", (wid,)).fetchall():
        add(title)
        for p, opts, ex in cur.execute("select prompt, options_json, explanation from quiz_questions where quiz_id=? order by order_index, id", (qid,)):
            add(p)
            for o in (json.loads(opts) if opts else []):
                add(o)
            add(ex)
    for title, desc in cur.execute("select title, description from coding_challenges where world_id=? order by order_index, id", (wid,)):
        add(title), add(desc)
    for (content,) in cur.execute("select h.content from hints h join coding_challenges c on c.id=h.challenge_id where c.world_id=? order by h.id", (wid,)):
        add(content)
    return out


def all_strings(slug, db_path):
    out, seen = [], set()
    for s in boss_strings(slug) + db_strings(slug, db_path):
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


if __name__ == "__main__":
    slug = sys.argv[1]
    db = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "database", "python_quest.db")
    strings = all_strings(slug, db)
    print(json.dumps(strings, ensure_ascii=False, indent=1))
