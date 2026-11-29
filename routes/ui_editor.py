import os
import uuid

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, current_app, make_response
from flask_login import login_required, current_user

from models import db
from models.user import User, StudentProfile
from models.world import World
from models.lesson import Lesson
from models.quiz import Quiz
from models.challenge import Challenge
from routes.admin import admin_required, BOSS_READY_SLUGS
from services import ui_layout_service as uls
from services.admin_activity_service import log_admin_activity

bp = Blueprint("ui_editor", __name__, url_prefix="/admin/ui-editor")

UPLOAD_SUBDIR = os.path.join("uploads", "ui")
MAX_UPLOAD_BYTES = 8 * 1024 * 1024
# extension -> leading bytes the file must really start with (no SVG on purpose:
# an SVG opened directly can carry script)
_MAGIC = {
    "png": (b"\x89PNG\r\n\x1a\n",),
    "jpg": (b"\xff\xd8\xff",),
    "jpeg": (b"\xff\xd8\xff",),
    "gif": (b"GIF87a", b"GIF89a"),
    "webp": (b"RIFF",),
}

BOSS_ENDPOINTS = {
    "variables-village": "student.boss_fight",
    "string-village": "student.string_boss_fight",
    "numeric-village": "student.numeric_boss_fight",
    "boolean-village": "student.boolean_boss_fight",
    "function-scope-village": "student.function_scope_boss_fight",
    "loops-sequence-village": "student.loops_sequence_boss_fight",
    "dictionaries-sets-village": "student.dictionaries_sets_boss_fight",
    "classes-object-village": "student.classes_object_boss_fight",
    "oop-village": "student.oop_boss_fight",
}


def _pages():
    """The pages the editor can open, grouped for the page picker."""
    def page(label, endpoint, key=None, **values):
        return {"label": label, "key": key or endpoint, "url": url_for(endpoint, **values)}

    groups = [
        {"group": "Before login", "pages": [
            page("Landing page", "main.landing"),
            page("Login", "auth.login"),
            page("Register", "auth.register"),
        ]},
        {"group": "Student portal", "pages": [
            page("Dashboard", "student.dashboard"),
            page("World Map", "student.world_map"),
            page("Practice", "student.practice"),
            page("Shop", "student.shop"),
            page("Leaderboard", "student.leaderboard"),
            page("Analytics", "student.analytics"),
            page("Profile", "student.profile"),
            page("Notifications", "student.notifications"),
            page("Settings", "student.settings"),
        ]},
    ]

    worlds = (World.query.filter(World.slug.in_(BOSS_READY_SLUGS), World.is_published.is_(True))
              .order_by(World.order_index).all())
    groups.append({"group": "Villages", "pages": [
        page(w.name, "student.world_detail", key=f"student.world_detail:{w.slug}", slug=w.slug) for w in worlds]})
    groups.append({"group": "Boss fights", "pages": [
        page(f"Boss: {w.name}", BOSS_ENDPOINTS[w.slug]) for w in worlds if w.slug in BOSS_ENDPOINTS]
        + [page("Final Battle: The Void Gate", "student.final_boss_fight")]})

    lesson, quiz, challenge = Lesson.query.first(), Quiz.query.first(), Challenge.query.first()
    inside = []
    if lesson:
        inside.append(page("Lesson (all lessons)", "student.lesson_view", lesson_id=lesson.id))
    if quiz:
        inside.append(page("Quiz (all quizzes)", "student.quiz_take", quiz_id=quiz.id))
    if challenge:
        inside.append(page("Code mission (all)", "student.challenge_view", challenge_id=challenge.id))
    if inside:
        groups.append({"group": "Lessons & missions", "pages": inside})
    return groups


def _students():
    rows = (User.query.join(StudentProfile, StudentProfile.user_id == User.id)
            .filter(User.role == "student").order_by(StudentProfile.total_xp.desc()).all())
    return [{"id": u.id, "label": f"{u.full_name} (@{u.username}) · Lv {u.profile.level}"} for u in rows]


def _set_preview_cookie(resp, uid):
    resp.set_cookie(uls.PREVIEW_COOKIE, str(uid), path="/app", max_age=2 * 60 * 60,
                    httponly=True, samesite="Lax")
    return resp


@bp.route("/")
@login_required
@admin_required
def editor():
    students = _students()
    resp = make_response(render_template("admin/ui_editor.html", groups=_pages(), students=students))
    if students:
        _set_preview_cookie(resp, request.cookies.get(uls.PREVIEW_COOKIE) if
                            (request.cookies.get(uls.PREVIEW_COOKIE) or "").isdigit() else students[0]["id"])
    return resp


@bp.route("/exit")
@login_required
@admin_required
def exit_editor():
    resp = redirect(url_for("admin.dashboard"))
    resp.delete_cookie(uls.PREVIEW_COOKIE, path="/app")
    return resp


@bp.route("/api/exit", methods=["POST"])
@login_required
@admin_required
def api_exit():
    resp = jsonify({"ok": True})
    resp.delete_cookie(uls.PREVIEW_COOKIE, path="/app")
    return resp


@bp.route("/api/preview-as", methods=["POST"])
@login_required
@admin_required
def api_preview_as():
    uid = str((request.get_json(silent=True) or {}).get("user_id", ""))
    if not uid.isdigit() or not User.query.filter_by(id=int(uid), role="student").first():
        return jsonify({"ok": False, "error": "Unknown student."}), 400
    return _set_preview_cookie(jsonify({"ok": True}), uid)


@bp.route("/api/save", methods=["POST"])
@login_required
@admin_required
def api_save():
    body = request.get_json(silent=True) or {}
    key = body.get("page_key")
    if not uls.valid_page_key(key) or key == uls.GLOBAL_KEY:
        return jsonify({"ok": False, "error": "Unknown page."}), 400

    page_map = uls.clean_map(body.get("page"))
    global_map = uls.clean_map(body.get("global"))
    uls.save_map(key, page_map, current_user.full_name)
    uls.save_map(uls.GLOBAL_KEY, global_map, current_user.full_name)
    log_admin_activity(f"Saved UI layout for {body.get('label') or key}", "UI Editor", key,
                       f"{len(page_map)} element(s) on this page, {len(global_map)} shared (sidebar)")
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Could not save UI layout")
        return jsonify({"ok": False, "error": "Database error while saving."}), 500
    return jsonify({"ok": True, "page": len(page_map), "global": len(global_map)})


@bp.route("/api/reset", methods=["POST"])
@login_required
@admin_required
def api_reset():
    body = request.get_json(silent=True) or {}
    key = body.get("page_key")
    scope = body.get("scope", "page")
    if not uls.valid_page_key(key):
        return jsonify({"ok": False, "error": "Unknown page."}), 400
    if scope in ("page", "both") and key != uls.GLOBAL_KEY:
        uls.save_map(key, {})
    if scope in ("global", "both"):
        uls.save_map(uls.GLOBAL_KEY, {})
    log_admin_activity(f"Reset UI layout ({scope}) for {body.get('label') or key}", "UI Editor", key)
    db.session.commit()
    return jsonify({"ok": True})


@bp.route("/api/upload", methods=["POST"])
@login_required
@admin_required
def api_upload():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify({"ok": False, "error": "Choose an image first."}), 400
    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    if ext not in _MAGIC:
        return jsonify({"ok": False, "error": "Use a PNG, JPG, GIF or WEBP image."}), 400
    data = f.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        return jsonify({"ok": False, "error": "Image is larger than 8 MB."}), 400
    if not any(data.startswith(m) for m in _MAGIC[ext]) or (ext == "webp" and data[8:12] != b"WEBP"):
        return jsonify({"ok": False, "error": "That file isn't a real image."}), 400

    folder = os.path.join(current_app.static_folder, UPLOAD_SUBDIR)
    os.makedirs(folder, exist_ok=True)
    name = f"{uuid.uuid4().hex}.{ext}"
    with open(os.path.join(folder, name), "wb") as out:
        out.write(data)
    return jsonify({"ok": True, "url": f"/static/uploads/ui/{name}"})


@bp.route("/api/assets")
@login_required
@admin_required
def api_assets():
    """Images the admin can pick from: the game's own art + earlier uploads."""
    static = current_app.static_folder
    exts = (".png", ".jpg", ".jpeg", ".gif", ".webp")
    out = {"uploads": [], "art": []}

    up_dir = os.path.join(static, UPLOAD_SUBDIR)
    if os.path.isdir(up_dir):
        files = [n for n in os.listdir(up_dir) if n.lower().endswith(exts)]
        files.sort(key=lambda n: os.path.getmtime(os.path.join(up_dir, n)), reverse=True)
        out["uploads"] = [f"/static/uploads/ui/{n}" for n in files[:200]]

    img_dir = os.path.join(static, "images")
    for root, _dirs, files in os.walk(img_dir):
        rel_root = os.path.relpath(root, static).replace(os.sep, "/")
        for n in sorted(files):
            if n.lower().endswith(exts):
                out["art"].append(f"/static/{rel_root}/{n}")
    out["art"] = out["art"][:600]
    return jsonify({"ok": True, **out})
