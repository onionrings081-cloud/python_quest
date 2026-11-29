from datetime import datetime
from . import db


class BossProgress(db.Model):
    """Saved boss-fight progress (current step + the student's code), per account.

    The boss fight scripts used to keep this only in the browser's localStorage,
    so it vanished whenever the browser data was cleared or another browser /
    device was used. It now lives here, keyed by the same localStorage key
    (e.g. "pq_boss_ov_state_5", "pq_final_state_5").
    """
    __tablename__ = "boss_progress"
    __table_args__ = (db.UniqueConstraint("user_id", "key", name="uq_boss_progress_user_key"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    key = db.Column(db.String(80), nullable=False)
    value = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
