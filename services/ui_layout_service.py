"""UI Editor support: stores the admin's visual edits and applies them to the
student portal.

Three jobs live here:
  1. sanitising what the editor sends (it ends up inside a <style> tag and in
     image src attributes, so only a strict whitelist is accepted),
  2. loading the saved edits for whichever page is being rendered,
  3. a *read-only* preview mode so the editor can show real student pages to
     an admin (who normally gets 403 on /app/*) without ever changing a
     student's data.
"""
import json
import re
from datetime import datetime

from flask import g, request, jsonify, has_request_context, current_app
from flask_login import current_user

from models import db
from models.ui_layout import UILayout

GLOBAL_KEY = "*"
PAGE_BLUEPRINTS = {"student", "main", "auth"}
PUBLIC_EDIT_ENDPOINTS = {"main.landing", "auth.login", "auth.register", "auth.verify"}

MAX_SELECTORS_PER_PAGE = 400

_SELECTOR_RE = re.compile(r"^[A-Za-z0-9_\-#.\s>:()+~*\[\]=\"'^$|,]+$")
_COLOR_RE = re.compile(r"^(#[0-9a-fA-F]{3,8}|rgba?\(\s*[\d.\s,%]+\)|transparent)$")
_URL_RE = re.compile(r"^/static/[A-Za-z0-9_\-./]+$")
_PAGE_KEY_RE = re.compile(r"^[A-Za-z0-9_.:\-]{1,160}$")
_BG_SIZES = {"cover", "contain", "auto", "100% 100%"}


# --------------------------------------------------------------------------
# Sanitising
# --------------------------------------------------------------------------
def _num(v, lo, hi):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f or f in (float("inf"), float("-inf")):
        return None
    f = max(lo, min(hi, f))
    return round(f, 2)


def clean_props(raw):
    """Whitelist + clamp one element's properties."""
    if not isinstance(raw, dict):
        return {}
    out = {}
    for key, lo, hi in (("dx", -5000, 5000), ("dy", -5000, 5000), ("w", 1, 5000), ("h", 1, 5000),
                        ("rot", -360, 360), ("op", 0, 1), ("fs", 6, 200)):
        if key in raw:
            n = _num(raw[key], lo, hi)
            if n is not None:
                out[key] = n
    if "z" in raw:
        n = _num(raw["z"], -100, 9999)
        if n is not None:
            out["z"] = int(n)
    for key in ("hid", "ib", "pos"):
        if raw.get(key):
            out[key] = 1
    for key in ("bg", "src"):
        v = raw.get(key)
        if isinstance(v, str) and _URL_RE.match(v) and ".." not in v and len(v) <= 300:
            out[key] = v
    for key in ("bgc", "col"):
        v = raw.get(key)
        if isinstance(v, str) and _COLOR_RE.match(v.strip()) and len(v) <= 60:
            out[key] = v.strip()
    if raw.get("bgs") in _BG_SIZES:
        out["bgs"] = raw["bgs"]
    if isinstance(raw.get("text"), str):
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", raw["text"])[:600]
        out["text"] = text
    return out


def clean_map(raw):
    if not isinstance(raw, dict):
        return {}
    out = {}
    for sel, props in raw.items():
        if len(out) >= MAX_SELECTORS_PER_PAGE:
            break
        if not isinstance(sel, str):
            continue
        sel = sel.strip()
        if not sel or len(sel) > 700 or not _SELECTOR_RE.match(sel):
            continue
        cleaned = clean_props(props)
        if cleaned:
            out[sel] = cleaned
    return out


def valid_page_key(key):
    if key == GLOBAL_KEY:
        return True
    return isinstance(key, str) and bool(_PAGE_KEY_RE.match(key)) and key.split(".")[0] in PAGE_BLUEPRINTS


# --------------------------------------------------------------------------
# Load / save
# --------------------------------------------------------------------------
def load_map(page_key):
    row = UILayout.query.filter_by(page_key=page_key).first()
    if not row:
        return {}
    try:
        return clean_map(json.loads(row.data or "{}"))
    except ValueError:
        return {}


def save_map(page_key, data, who=None):
    """Upserts one page's edits (an empty map removes the row). Caller commits."""
    row = UILayout.query.filter_by(page_key=page_key).first()
    if not data:
        if row:
            db.session.delete(row)
        return
    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    if row:
        row.data = payload
        row.updated_at = datetime.utcnow()
        row.updated_by = who
    else:
        db.session.add(UILayout(page_key=page_key, data=payload, updated_by=who))


def page_key_for_request():
    ep = request.endpoint
    if not ep or "." not in ep or ep.split(".")[0] not in PAGE_BLUEPRINTS:
        return None
    key = ep
    slug = (request.view_args or {}).get("slug")
    if slug:
        key = f"{ep}:{slug}"
    return key


def payload_for_request():
    """What base.html embeds on every student-facing page (None = nothing)."""
    try:
        if not has_request_context():
            return None
        if current_user.is_authenticated and current_user.is_admin:
            return None  # the admin panel itself is never restyled
        key = page_key_for_request()
        if not key:
            return None
        return {"pageKey": key, "global": load_map(GLOBAL_KEY), "page": load_map(key)}
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Could not load UI layout")
        return None


# --------------------------------------------------------------------------
# Read-only student preview for the editor
# --------------------------------------------------------------------------
PREVIEW_COOKIE = "pq_as"


def _preview_student():
    from models.user import User, StudentProfile
    raw = request.args.get("pq_as") or request.cookies.get(PREVIEW_COOKIE) or ""
    if raw.isdigit():
        u = User.query.filter_by(id=int(raw), role="student").first()
        if u and u.profile:
            return u
    return (User.query.join(StudentProfile, StudentProfile.user_id == User.id)
            .filter(User.role == "student").order_by(StudentProfile.total_xp.desc()).first())


def init_preview_mode(app):
    """Lets a logged-in admin view student pages for the UI Editor, read-only.

    - Only active for a real admin, only on student/landing/login pages, and
      only while the editor is open (cookie scoped to /app, or ?pq_edit=1).
    - Student pages render as the chosen student, but every write is turned
      into a no-op: POST/PUT/DELETE are answered with a harmless JSON reply and
      commits become flushes that are rolled back when the request ends.
    """
    from sqlalchemy.orm import Session

    if not getattr(Session, "_pq_preview_patched", False):
        original_commit = Session.commit

        def commit(self):
            if has_request_context() and g.get("pq_preview"):
                return self.flush()
            return original_commit(self)

        Session.commit = commit
        Session._pq_preview_patched = True

    @app.before_request
    def _ui_preview_mode():
        path = request.path
        if path.startswith(("/static", "/admin")):
            return None
        ep = request.endpoint or ""
        bp = ep.split(".")[0]
        if bp not in PAGE_BLUEPRINTS:
            return None
        public = ep in PUBLIC_EDIT_ENDPOINTS
        wants = request.args.get("pq_edit") == "1" or (
            path.startswith("/app") and PREVIEW_COOKIE in request.cookies)
        if not wants:
            return None
        real = current_user  # resolves the logged-in user
        if not (real.is_authenticated and real.is_admin):
            return None
        if bp == "auth" and not public:
            return None  # never touch logout etc.

        if public:
            g._login_user = current_app.login_manager.anonymous_user()
        else:
            student = _preview_student()
            if student is None:
                return ("No student accounts exist yet, so there is nothing to preview.", 409)
            g._login_user = student
            try:  # pretend the cutscenes were already seen so they don't cover the page
                from routes.student import INTRO_KEYS
                if student.profile is not None:
                    student.profile.seen_intros = ",".join(sorted(INTRO_KEYS))
            except Exception:
                pass
        g.pq_preview = True
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            return jsonify({"ok": False, "preview": True, "error": "Preview mode: nothing is saved."})
        return None

    @app.teardown_request
    def _ui_preview_rollback(exc):
        if g.get("pq_preview"):
            db.session.rollback()
