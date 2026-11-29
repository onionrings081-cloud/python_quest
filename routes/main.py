from flask import Blueprint, render_template, redirect, url_for, make_response, jsonify, request
from flask_login import current_user

from models import db
from models.world import World

bp = Blueprint("main", __name__)


@bp.route("/")
def landing():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard") if current_user.is_admin else url_for("student.dashboard"))

    world_count = World.query.filter_by(is_published=True).count()
    return render_template("landing.html", world_count=world_count)


@bp.route("/set-theme", methods=["POST"])
def set_theme():
    theme = request.json.get("theme") if request.is_json else request.form.get("theme")
    if theme not in ("dark", "light"):
        theme = "dark"

    if current_user.is_authenticated:
        current_user.theme_preference = theme
        db.session.commit()

    resp = make_response(jsonify({"ok": True, "theme": theme}))
    resp.set_cookie("theme", theme, max_age=60 * 60 * 24 * 365)
    return resp
