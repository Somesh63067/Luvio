from app.extensions import db
from .base import new_uuid, utcnow, iso


class Like(db.Model):
    __tablename__ = "likes"
    __table_args__ = (
        db.UniqueConstraint("liker_id", "liked_id", name="uq_likes_pair"),
        db.CheckConstraint("liker_id <> liked_id", name="ck_likes_not_self"),
    )

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    liker_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    liked_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    action = db.Column(db.String(10), nullable=False)  # 'like' | 'pass'
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)


class Match(db.Model):
    __tablename__ = "matches"
    __table_args__ = (
        db.UniqueConstraint("user_one_id", "user_two_id", name="uq_matches_pair"),
        db.CheckConstraint("user_one_id < user_two_id", name="ck_matches_ordered"),
    )

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_one_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    user_two_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default="active")  # 'active' | 'unmatched'
    compatibility_score = db.Column(db.Integer, nullable=False, default=0)
    unmatched_by = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    unmatched_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    conversation = db.relationship("Conversation", back_populates="match", uselist=False, cascade="all, delete-orphan")


class Conversation(db.Model):
    __tablename__ = "conversations"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    match_id = db.Column(db.String(36), db.ForeignKey("matches.id", ondelete="CASCADE"), unique=True, nullable=False)
    last_message_preview = db.Column(db.String(200), default="")
    last_message_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    match = db.relationship("Match", back_populates="conversation")
    members = db.relationship("ConversationMember", back_populates="conversation", cascade="all, delete-orphan")
    messages = db.relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class ConversationMember(db.Model):
    __tablename__ = "conversation_members"
    __table_args__ = (db.UniqueConstraint("conversation_id", "user_id", name="uq_conversation_member"),)

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    conversation_id = db.Column(
        db.String(36), db.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    last_read_at = db.Column(db.DateTime(timezone=True), default=utcnow)
    is_muted = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    conversation = db.relationship("Conversation", back_populates="members")


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    conversation_id = db.Column(
        db.String(36), db.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sender_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    reply_to_id = db.Column(db.String(36), db.ForeignKey("messages.id", ondelete="SET NULL"), nullable=True)
    message_type = db.Column(db.String(16), nullable=False, default="text")
    content = db.Column(db.Text, nullable=False, default="")
    deleted_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    conversation = db.relationship("Conversation", back_populates="messages")
    attachments = db.relationship("MessageAttachment", back_populates="message", cascade="all, delete-orphan")
    reply_to = db.relationship("Message", remote_side=[id], uselist=False)

    def to_dict(self) -> dict:
        is_deleted = self.deleted_at is not None
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "sender_id": self.sender_id,
            "reply_to_id": self.reply_to_id,
            "reply_preview": (
                {
                    "id": self.reply_to.id,
                    "sender_id": self.reply_to.sender_id,
                    "content": "Message deleted" if self.reply_to.deleted_at else self.reply_to.content[:120],
                    "message_type": self.reply_to.message_type,
                }
                if self.reply_to
                else None
            ),
            "message_type": self.message_type,
            "content": "This message was deleted" if is_deleted else self.content,
            "is_deleted": is_deleted,
            "attachments": [] if is_deleted else [a.to_dict() for a in self.attachments],
            "created_at": iso(self.created_at),
            "updated_at": iso(self.updated_at),
        }


class MessageAttachment(db.Model):
    __tablename__ = "message_attachments"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    message_id = db.Column(db.String(36), db.ForeignKey("messages.id", ondelete="CASCADE"), nullable=False, index=True)
    storage_path = db.Column(db.String(500), nullable=False)
    file_url = db.Column(db.String(600), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    mime_type = db.Column(db.String(100), nullable=False)
    file_size_bytes = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    message = db.relationship("Message", back_populates="attachments")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "file_url": self.file_url,
            "file_name": self.file_name,
            "mime_type": self.mime_type,
            "file_size_bytes": self.file_size_bytes,
        }


class CallSession(db.Model):
    __tablename__ = "call_sessions"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    conversation_id = db.Column(
        db.String(36), db.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    caller_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    callee_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    call_type = db.Column(db.String(10), nullable=False)  # 'audio' | 'video'
    status = db.Column(db.String(20), nullable=False, default="ringing")
    started_at = db.Column(db.DateTime(timezone=True), nullable=True)
    ended_at = db.Column(db.DateTime(timezone=True), nullable=True)
    duration_seconds = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "caller_id": self.caller_id,
            "callee_id": self.callee_id,
            "call_type": self.call_type,
            "status": self.status,
            "started_at": iso(self.started_at),
            "ended_at": iso(self.ended_at),
            "duration_seconds": self.duration_seconds or 0,
            "created_at": iso(self.created_at),
        }
