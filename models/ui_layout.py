from datetime import datetime

from . import db


class UILayout(db.Model):
    """Admin-made visual edits for one student-facing page (UI Editor).

    `page_key` is the page's endpoint (e.g. "student.dashboard"; village pages
    add the slug: "student.world_detail:oop-village"). The special key "*" holds
    edits to parts shared by every page (sidebar / navigation).

    `data` is JSON: { "<css selector>": { dx, dy, w, h, bg, src, text, ... } }.
    Nothing else in the database is touched by the editor.
    """
    __tablename__ = "ui_layouts"

    id = db.Column(db.Integer, primary_key=True)
    page_key = db.Column(db.String(160), unique=True, nullable=False, index=True)
    data = db.Column(db.Text, nullable=False, default="{}")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = db.Column(db.String(120))

    def __repr__(self):
        return f"<UILayout {self.page_key}>"
