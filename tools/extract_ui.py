"""List the static English text in the student-facing templates (for translations/<lang>_ui.py)."""
import glob, html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["templates/base.html", "templates/landing.html", "templates/errors/error.html"] \
    + sorted(glob.glob(os.path.join(ROOT, "templates/auth/*.html"))) \
    + sorted(glob.glob(os.path.join(ROOT, "templates/student/*.html")))


def strings():
    out, seen = [], set()
    for f in FILES:
        path = f if os.path.isabs(f) else os.path.join(ROOT, f)
        src = open(path, encoding="utf8").read()
        src = re.sub(r"\{#.*?#\}", "", src, flags=re.S)
        src = re.sub(r"<(script|style)\b.*?</\1>", "", src, flags=re.S | re.I)
        src = re.sub(r"\{%.*?%\}", "\x00", src, flags=re.S)
        src = re.sub(r"\{\{.*?\}\}", "\x01", src, flags=re.S)
        cands = [m for m in re.findall(r">([^<>]+)<", src)]
        cands += re.findall(r'(?:placeholder|title|aria-label|alt)="([^"{}]+)"', src)
        for c in cands:
            for part in c.split("\x00"):
                if "\x01" in part:
                    continue          # dynamic text: handled by patterns / content tables
                t = html.unescape(part).strip()
                if re.search(r"[A-Za-z]{3,}", t) and t not in seen:
                    seen.add(t); out.append(t)
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(strings(), ensure_ascii=False, indent=0))
