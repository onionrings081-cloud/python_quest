import os
from flask import Flask, render_template, request
from flask_login import current_user

from config import Config
from models import db, login_manager


def _ensure_schema_up_to_date(app):
    """Lightweight, additive auto-migration for SQLite.

    db.create_all() only creates tables that don't exist yet — it never
    adds new columns to a table that's already there. Since this project
    ships as a plain SQLite file that people already have running, this
    check runs on every startup and adds any column the current models
    expect but the on-disk table is missing, so pulling an update never
    requires a manual ALTER TABLE / re-seed.
    """
    from sqlalchemy import text, inspect

    inspector = inspect(db.engine)
    if "users" in inspector.get_table_names():
        user_cols = {c["name"] for c in inspector.get_columns("users")}
        if "language" not in user_cols:
            with db.engine.connect() as conn:
                conn.execute(text("ALTER TABLE users ADD COLUMN language VARCHAR(5) DEFAULT 'en'"))
                conn.commit()
    if "student_profiles" not in inspector.get_table_names():
        return  # table doesn't exist yet — db.create_all() will make it fresh, with every column

    existing_cols = {c["name"] for c in inspector.get_columns("student_profiles")}
    if "hint_tokens" not in existing_cols:
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE student_profiles ADD COLUMN hint_tokens INTEGER DEFAULT 0"))
            conn.commit()
    if "life_potions" not in existing_cols:
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE student_profiles ADD COLUMN life_potions INTEGER DEFAULT 0"))
            conn.commit()
    if "seen_intros" not in existing_cols:
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE student_profiles ADD COLUMN seen_intros VARCHAR(200) DEFAULT ''"))
            conn.commit()
    if "selected_hero" not in existing_cols:
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE student_profiles ADD COLUMN selected_hero VARCHAR(20)"))
            conn.commit()
    # First-time onboarding. Existing accounts must NOT be sent through it, so the
    # columns are added with "completed" defaults (SQLite fills every existing row
    # with the default). Only brand-new sign-ups are flipped to "not done" (auth.verify).
    for col, ddl in (
        ("has_completed_intro", "BOOLEAN DEFAULT 1"),
        ("has_completed_tutorial", "BOOLEAN DEFAULT 1"),
        ("has_completed_onboarding", "BOOLEAN DEFAULT 1"),
        ("display_nickname", "VARCHAR(30)"),
        ("onboarding_completed_at", "DATETIME"),
        ("onboarding_stage", "VARCHAR(12) DEFAULT 'done'"),
        ("onboarding_step", "INTEGER DEFAULT 0"),
    ):
        if col not in existing_cols:
            with db.engine.connect() as conn:
                conn.execute(text(f"ALTER TABLE student_profiles ADD COLUMN {col} {ddl}"))
                conn.commit()
    # Daily login reward + shop boosts (added together)
    for col, ddl in (
        ("login_day", "INTEGER DEFAULT 0"),
        ("last_login_claim", "DATE"),
        ("coin_boost_until", "DATETIME"),
        ("exp_boost_until", "DATETIME"),
    ):
        if col not in existing_cols:
            with db.engine.connect() as conn:
                conn.execute(text(f"ALTER TABLE student_profiles ADD COLUMN {col} {ddl}"))
                conn.commit()


def _ensure_mission_upgrades(app):
    """Adds coding_challenges.lesson_id (code-exercise missions) and installs the
    backup quiz questions + code-exercise missions. Additive and idempotent."""
    import importlib.util
    from sqlalchemy import text, inspect
    from models.world import World

    try:
        inspector = inspect(db.engine)
        if "coding_challenges" in inspector.get_table_names():
            cols = {c["name"] for c in inspector.get_columns("coding_challenges")}
            if "lesson_id" not in cols:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE coding_challenges ADD COLUMN lesson_id INTEGER"))
                    conn.commit()
        if World.query.filter_by(slug="variables-village").first() is None:
            return  # brand-new empty DB: seed.py runs first, the next start installs these
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "mission_upgrades.py")
        spec = importlib.util.spec_from_file_location("mission_upgrades", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        q, c = mod.install_all(db)
        db.session.commit()
        if q or c:
            app.logger.info("Mission upgrades: +%s quiz questions, +%s code missions.", q, c)
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not install mission upgrades automatically")


def _ensure_string_village(app):
    """Makes sure String Village exists in the database.

    The village lives in the DB (world + missions + quizzes), so a database
    created before it was added would show no tile on the World Map. Like the
    column check above, this is additive: it only inserts String Village when
    it is missing, right after Variable and Datatype Village, and never touches
    student progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="variables-village").first() is None:
            return
        if World.query.filter_by(slug="string-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "string_village_content.py")
        spec = importlib.util.spec_from_file_location("string_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=2, shift_others=True)
        db.session.commit()
        app.logger.info("Added String Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add String Village automatically")


def _ensure_numeric_village(app):
    """Makes sure Numeric and Math Operation Village exists in the database.

    Same reasoning as _ensure_string_village: the village lives in the DB, so
    any database created before it was added would show no tile for it on
    the World Map. Additive only — inserts it when missing, never touches
    student progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="variables-village").first() is None:
            return
        if World.query.filter_by(slug="numeric-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "numeric_village_content.py")
        spec = importlib.util.spec_from_file_location("numeric_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=3, shift_others=True)
        db.session.commit()
        app.logger.info("Added Numeric and Math Operation Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add Numeric and Math Operation Village automatically")


def _ensure_boolean_village(app):
    """Makes sure Boolean and Conditional Village exists in the database.

    Same reasoning as _ensure_string_village: the village lives in the DB, so
    any database created before it was added would show no tile for it on
    the World Map — this is exactly why its icon can go missing after a
    deploy. Additive only — inserts it when missing, never touches student
    progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="string-village").first() is None:
            return
        if World.query.filter_by(slug="boolean-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "boolean_village_content.py")
        spec = importlib.util.spec_from_file_location("boolean_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=4, shift_others=True)
        db.session.commit()
        app.logger.info("Added Boolean and Conditional Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add Boolean and Conditional Village automatically")


def _ensure_function_scope_village(app):
    """Makes sure Function and Scope Village exists in the database.

    Same reasoning as _ensure_string_village: the village lives in the DB, so
    any database created before it was added would show no tile for it on
    the World Map. Additive only — inserts it when missing, never touches
    student progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="boolean-village").first() is None:
            return
        if World.query.filter_by(slug="function-scope-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "function_scope_village_content.py")
        spec = importlib.util.spec_from_file_location("function_scope_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=5, shift_others=True)
        db.session.commit()
        app.logger.info("Added Function and Scope Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add Function and Scope Village automatically")


def _ensure_loops_sequence_village(app):
    """Makes sure Loops and Sequence Village exists in the database.

    Same reasoning as _ensure_function_scope_village: the village lives in the
    DB, so any database created before it was added would show no tile for it
    on the World Map. Additive only — inserts it when missing, never touches
    student progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="function-scope-village").first() is None:
            return
        if World.query.filter_by(slug="loops-sequence-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "loops_sequence_village_content.py")
        spec = importlib.util.spec_from_file_location("loops_sequence_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=6, shift_others=True)
        db.session.commit()
        app.logger.info("Added Loops and Sequence Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add Loops and Sequence Village automatically")


def _ensure_dictionaries_sets_village(app):
    """Makes sure Dictionaries and Sets Village exists in the database.

    Same reasoning as _ensure_loops_sequence_village: the village lives in the
    DB, so any database created before it was added would show no tile for it
    on the World Map. Additive only — inserts it when missing, never touches
    student progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="loops-sequence-village").first() is None:
            return
        if World.query.filter_by(slug="dictionaries-sets-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "dictionaries_sets_village_content.py")
        spec = importlib.util.spec_from_file_location("dictionaries_sets_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=7, shift_others=True)
        db.session.commit()
        app.logger.info("Added Dictionaries and Sets Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add Dictionaries and Sets Village automatically")


def _ensure_classes_object_village(app):
    """Makes sure Classes and Object Village exists in the database.

    Same reasoning as _ensure_dictionaries_sets_village: the village lives in
    the DB, so any database created before it was added would show no tile for
    it on the World Map. Additive only — inserts it when missing, never touches
    student progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="dictionaries-sets-village").first() is None:
            return
        if World.query.filter_by(slug="classes-object-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "classes_object_village_content.py")
        spec = importlib.util.spec_from_file_location("classes_object_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=8, shift_others=True)
        db.session.commit()
        app.logger.info("Added Classes and Object Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add Classes and Object Village automatically")


def _ensure_oop_village(app):
    """Makes sure OOP Village exists in the database.

    Same reasoning as _ensure_classes_object_village: the village lives in the
    DB, so any database created before it was added would show no tile for it
    on the World Map. Additive only — inserts it when missing, never touches
    student progress. A brand-new empty DB is skipped (seed.py adds it there).
    """
    import importlib.util
    from models.world import World

    try:
        if World.query.filter_by(slug="classes-object-village").first() is None:
            return
        if World.query.filter_by(slug="oop-village").first() is not None:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "oop_village_content.py")
        spec = importlib.util.spec_from_file_location("oop_village_content", path)
        content = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(content)
        content.install(db, order_index=9, shift_others=True)
        db.session.commit()
        app.logger.info("Added OOP Village to the database.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not add OOP Village automatically")


def _ensure_village_order(app):
    """World Map order should be Variable/Datatype -> String -> Numeric.

    A previous change accidentally swapped Numeric and String's order_index.
    This is a one-time, idempotent correction: it only swaps the two
    villages' order_index when they're still in the wrong order, and never
    touches anything else about them.
    """
    from models.world import World

    try:
        numeric = World.query.filter_by(slug="numeric-village").first()
        string = World.query.filter_by(slug="string-village").first()
        if not numeric or not string:
            return
        if string.order_index > numeric.order_index:
            numeric.order_index, string.order_index = string.order_index, numeric.order_index
            db.session.commit()
            app.logger.info("Reordered World Map: String Village now comes before Numeric Village.")
    except Exception:
        db.session.rollback()
        app.logger.exception("Could not fix village order automatically")


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)

    # On Vercel every cold start would re-run all of this against the remote
    # database (slow, can time out). The tables/content are already set up by
    # database/migrate_to_remote.py, so skip it there. Locally it runs as before.
    # Set RUN_STARTUP_TASKS=1 on Vercel to force it once after you change the schema.
    _on_vercel = bool(os.environ.get("VERCEL")) and os.environ.get("RUN_STARTUP_TASKS") != "1"
    if not _on_vercel:
        with app.app_context():
            db.create_all()
            _ensure_schema_up_to_date(app)
            _ensure_string_village(app)
            _ensure_numeric_village(app)
            _ensure_boolean_village(app)
            _ensure_function_scope_village(app)
            _ensure_loops_sequence_village(app)
            _ensure_dictionaries_sets_village(app)
            _ensure_classes_object_village(app)
            _ensure_oop_village(app)
            _ensure_village_order(app)
            _ensure_mission_upgrades(app)

    from routes.main import bp as main_bp
    from routes.auth import bp as auth_bp
    from routes.student import bp as student_bp
    from routes.admin import bp as admin_bp
    from routes.ui_editor import bp as ui_editor_bp
    from routes.onboarding import bp as onboarding_bp
    from services import ui_layout_service

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ui_editor_bp)
    app.register_blueprint(onboarding_bp)
    ui_layout_service.init_preview_mode(app)

    @app.context_processor
    def inject_ui_layout():
        # Admin's saved UI Editor changes for the page being rendered (student side only)
        return {"ui_layout": ui_layout_service.payload_for_request()}

    @app.context_processor
    def inject_onboarding_tour():
        """While a new student is in the guided tour step of onboarding, base.html
        shows the spotlight overlay on top of the real navigation."""
        if current_user.is_authenticated and not current_user.is_admin:
            from services import onboarding_service
            tour = onboarding_service.tour_payload(current_user)
            if tour:
                return {"onboarding_tour": tour}
        return {"onboarding_tour": None}

    @app.context_processor
    def inject_theme():
        if current_user.is_authenticated:
            theme = current_user.theme_preference or "dark"
        else:
            theme = request.cookies.get("theme", "dark")
        return {"active_theme": theme}

    @app.context_processor
    def inject_language():
        from services import i18n
        return {"t": i18n.t, "lang": i18n.get_lang(), "LANGUAGES": i18n.LANGUAGES,
                "client_tr": i18n.client_table}

    @app.context_processor
    def inject_unread_notifications():
        if current_user.is_authenticated and not current_user.is_admin:
            from models.progress import Notification
            count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
            return {"unread_notifications": count}
        return {"unread_notifications": 0}

    @app.after_request
    def translate_response(response):
        """Show pages and JSON answers in the student's chosen language.

        Exact-text lookup (services/i18n.tr): anything without a translation
        stays English, and nothing is ever written back to the database."""
        from services import i18n
        path = request.path
        if (response.direct_passthrough or response.status_code >= 400 or path.startswith(("/static", "/admin"))):
            return response
        lang = i18n.get_lang()
        if lang == i18n.DEFAULT_LANG:
            return response
        if response.mimetype == "text/html":
            response.set_data(i18n.translate_html(response.get_data(as_text=True), lang))
        elif response.mimetype == "application/json":
            data = response.get_json(silent=True)
            if data is not None:
                import json
                response.set_data(json.dumps(i18n.tr_deep(data, lang), ensure_ascii=False))
        return response

    @app.after_request
    def cache_bgm_audio(response):
        # The background-music tracks never change at runtime, but every
        # page navigation reloads them from scratch (this is a classic
        # multi-page app, not a single-page app). Telling the browser to
        # cache them hard means every navigation after the first uses the
        # local copy instantly instead of re-checking the network, which
        # was the main source of the "slight delay" when switching pages.
        if request.path.startswith("/static/audio/"):
            response.headers["Cache-Control"] = "public, max-age=604800, immutable"
        return response

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("errors/error.html", code=400, message="Bad request."), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return render_template("errors/error.html", code=401, message="Please log in to continue."), 401

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/error.html", code=403, message="You don't have permission to view this."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/error.html", code=404, message="This page doesn't exist."), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception("Internal server error")
        return render_template("errors/error.html", code=500, message="Something went wrong on our end."), 500

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "1") == "1")
