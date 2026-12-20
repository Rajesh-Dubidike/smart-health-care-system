from ..extensions import db
from ..models import Notification

def create_notification(user_id, title, message, notification_type):
    item = Notification(user_id=user_id, title=title, message=message, notification_type=notification_type)
    db.session.add(item)
    return item
