from app.extensions import db
from .base import new_uuid, utcnow, iso


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    actor_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    type = db.Column(db.String(30), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.String(500), nullable=False)
    data = db.Column(db.JSON, nullable=False, default=dict)
    is_read = db.Column(db.Boolean, nullable=False, default=False, index=True)
    read_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "actor_id": self.actor_id,
            "type": self.type,
            "title": self.title,
            "body": self.body,
            "data": self.data or {},
            "is_read": self.is_read,
            "read_at": iso(self.read_at),
            "created_at": iso(self.created_at),
        }


class Block(db.Model):
    __tablename__ = "blocks"
    __table_args__ = (
        db.UniqueConstraint("blocker_id", "blocked_id", name="uq_blocks_pair"),
        db.CheckConstraint("blocker_id <> blocked_id", name="ck_blocks_not_self"),
    )

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    blocker_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    blocked_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    reason = db.Column(db.String(300), default="")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)


class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    reporter_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    reported_user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    reported_message_id = db.Column(db.String(36), db.ForeignKey("messages.id", ondelete="SET NULL"), nullable=True)
    reported_photo_id = db.Column(db.String(36), db.ForeignKey("profile_photos.id", ondelete="SET NULL"), nullable=True)
    target_type = db.Column(db.String(20), nullable=False)  # 'user' | 'message' | 'photo'
    reason = db.Column(db.String(120), nullable=False)
    details = db.Column(db.Text, default="")
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    resolution_note = db.Column(db.Text, default="")
    resolved_by = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    resolved_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "reporter_id": self.reporter_id,
            "reported_user_id": self.reported_user_id,
            "reported_message_id": self.reported_message_id,
            "reported_photo_id": self.reported_photo_id,
            "target_type": self.target_type,
            "reason": self.reason,
            "details": self.details or "",
            "status": self.status,
            "resolution_note": self.resolution_note or "",
            "resolved_by": self.resolved_by,
            "resolved_at": iso(self.resolved_at),
            "created_at": iso(self.created_at),
        }


class VerificationRequest(db.Model):
    __tablename__ = "verification_requests"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    note = db.Column(db.String(500), default="")
    proof_storage_path = db.Column(db.String(500), nullable=True)
    proof_url = db.Column(db.String(600), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    reviewed_by = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    review_note = db.Column(db.String(500), default="")
    reviewed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "note": self.note or "",
            "proof_url": self.proof_url,
            "status": self.status,
            "reviewed_by": self.reviewed_by,
            "review_note": self.review_note or "",
            "reviewed_at": iso(self.reviewed_at),
            "created_at": iso(self.created_at),
        }


class Subscription(db.Model):
    __tablename__ = "subscriptions"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    plan = db.Column(db.String(20), nullable=False, default="free")  # 'free' | 'plus' | 'premium'
    status = db.Column(db.String(20), nullable=False, default="active")
    payment_mode = db.Column(db.String(10), nullable=False, default="test")
    provider = db.Column(db.String(40), default="none")
    provider_subscription_id = db.Column(db.String(120), nullable=True)
    current_period_start = db.Column(db.DateTime(timezone=True), default=utcnow)
    current_period_end = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "plan": self.plan,
            "status": self.status,
            "payment_mode": self.payment_mode,
            "provider": self.provider,
            "current_period_start": iso(self.current_period_start),
            "current_period_end": iso(self.current_period_end),
            "created_at": iso(self.created_at),
        }


class UserActivity(db.Model):
    __tablename__ = "user_activity"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True, index=True)
    action = db.Column(db.String(80), nullable=False)
    resource_type = db.Column(db.String(40), default="")
    resource_id = db.Column(db.String(80), default="")
    metadata_json = db.Column("metadata", db.JSON, nullable=False, default=dict)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "metadata": self.metadata_json or {},
            "created_at": iso(self.created_at),
        }
