import random
import string
from datetime import datetime
from app import db
from app.models import GrievanceStatusHistory, Notification

def generate_grievance_id():
    """Generates a unique complaint ID like GRV-20231024-ABCDE"""
    date_str = datetime.now().strftime("%Y%m%d")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"GRV-{date_str}-{random_str}"

def add_status_history(grievance_id, old_status, new_status, user_id, remarks=""):
    """Records a status change in the history table."""
    history = GrievanceStatusHistory(
        grievance_id=grievance_id,
        old_status=old_status,
        new_status=new_status,
        changed_by=user_id,
        remarks=remarks
    )
    db.session.add(history)
    db.session.commit()

def create_notification(user_id, grievance_id, message):
    """Creates a notification for a user."""
    notif = Notification(
        user_id=user_id,
        grievance_id=grievance_id,
        message=message
    )
    db.session.add(notif)
    db.session.commit()
