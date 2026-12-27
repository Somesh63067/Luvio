from app.extensions import db
from app.models import Notification
from .realtime_service import broker


def create_notification(
    user_id: str,
    notif_type: str,
    title: str,
    body: str,
    actor_id: str | None = None,
    data: dict | None = None,
) -> Notification:
    notif = Notification(
        user_id=user_id,
        actor_id=actor_id,
        type=notif_type,
        title=title,
        body=body,
        data=data or {},
    )
    db.session.add(notif)
    db.session.flush()
    broker.publish(user_id, "notification", notif.to_dict())
    return notif
