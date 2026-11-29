from flask_login import current_user

from models import db
from models.progress import AdminActivityLog


def log_admin_activity(action, target_type=None, target_name=None, detail=None):
    """Records one accurate entry in the Admin Activity Log.

    Call this right before the route's db.session.commit() (it only adds
    to the session — it doesn't commit on its own, so it lands in the same
    transaction as the change it's describing). `action` should read like a
    short sentence, e.g. "Reset password for Alex Rivera".
    """
    entry = AdminActivityLog(
        admin_id=current_user.id if current_user.is_authenticated else None,
        admin_name=current_user.full_name if current_user.is_authenticated else "Unknown",
        action=action,
        target_type=target_type,
        target_name=target_name,
        detail=detail,
    )
    db.session.add(entry)
    return entry
