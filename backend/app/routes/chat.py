import queue
from datetime import datetime, timezone
from flask import Blueprint, Response, current_app, g, jsonify, request, stream_with_context
from app.extensions import db, limiter
from app.middleware.auth import login_required
from app.models import (
    CallSession,
    Conversation,
    ConversationMember,
    Match,
    Message,
    MessageAttachment,
    Profile,
)
from app.services.matching_service import is_blocked, log_activity
from app.services.notification_service import create_notification
from app.services.realtime_service import broker
from app.services.upload_service import UploadError, save_uploaded_media
from app.utils.validators import sanitize_text

chat_bp = Blueprint("chat", __name__)


def _authorize_conversation(conversation_id: str, user_id: str, require_active_match: bool = False):
    conv = db.session.get(Conversation, conversation_id)
    if not conv:
        return None, None, (jsonify({"error": "Conversation not found."}), 404)
    member = ConversationMember.query.filter_by(conversation_id=conv.id, user_id=user_id).first()
    if not member:
        return None, None, (jsonify({"error": "Access denied to this conversation."}), 403)
    match = db.session.get(Match, conv.match_id)
    partner_id = match.user_two_id if match.user_one_id == user_id else match.user_one_id
    if is_blocked(user_id, partner_id):
        return None, None, (jsonify({"error": "Messaging is unavailable because a block is active."}), 403)
    if require_active_match and (not match or match.status != "active"):
        return None, None, (jsonify({"error": "This match is no longer active."}), 403)
    return conv, partner_id, None


@chat_bp.route("/stream", methods=["GET"])
@login_required
def event_stream():
    """Server-Sent Events stream for real-time messages, notifications, typing, and WebRTC signaling."""
    user_id = g.current_user.id

    def generate():
        q = broker.subscribe(user_id)
        try:
            yield broker.format_sse("connected", {"user_id": user_id})
            while True:
                try:
                    event = q.get(timeout=20)
                    yield broker.format_sse(event["event"], event["data"])
                except queue.Empty:
                    yield ": keep-alive\n\n"
        finally:
            broker.unsubscribe(user_id, q)

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@chat_bp.route("/conversations", methods=["GET"])
@login_required
def list_conversations():
    user = g.current_user
    memberships = ConversationMember.query.filter_by(user_id=user.id).all()
    results = []
    for mem in memberships:
        conv = db.session.get(Conversation, mem.conversation_id)
        if not conv:
            continue
        match = db.session.get(Match, conv.match_id)
        if not match or match.status != "active":
            continue
        partner_id = match.user_two_id if match.user_one_id == user.id else match.user_one_id
        if is_blocked(user.id, partner_id):
            continue
        partner = db.session.get(Profile, partner_id)
        if not partner or partner.account_status != "active":
            continue
        unread = 0
        if mem.last_read_at:
            unread = Message.query.filter(
                Message.conversation_id == conv.id,
                Message.sender_id != user.id,
                Message.deleted_at.is_(None),
                Message.created_at > mem.last_read_at,
            ).count()
        else:
            unread = Message.query.filter(
                Message.conversation_id == conv.id,
                Message.sender_id != user.id,
                Message.deleted_at.is_(None),
            ).count()

        partner_mem = ConversationMember.query.filter_by(conversation_id=conv.id, user_id=partner.id).first()
        results.append(
            {
                "id": conv.id,
                "match_id": match.id,
                "partner": partner.to_public_dict(),
                "last_message_preview": conv.last_message_preview or "",
                "last_message_at": conv.last_message_at.isoformat() if conv.last_message_at else None,
                "unread_count": unread,
                "partner_last_read_at": (
                    partner_mem.last_read_at.isoformat() if (partner_mem and partner_mem.last_read_at) else None
                ),
                "compatibility_score": match.compatibility_score,
            }
        )

    results.sort(key=lambda x: x["last_message_at"] or "", reverse=True)
    return jsonify({"conversations": results})


@chat_bp.route("/conversations/<conversation_id>/messages", methods=["GET"])
@login_required
def get_messages(conversation_id):
    user = g.current_user
    conv, partner_id, err = _authorize_conversation(conversation_id, user.id)
    if err:
        return err

    query_text = (request.args.get("q") or "").strip()
    q = Message.query.filter_by(conversation_id=conv.id)
    if query_text:
        q = q.filter(Message.content.ilike(f"%{query_text}%"), Message.deleted_at.is_(None))
    messages = q.order_by(Message.created_at.asc()).all()

    # Mark conversation as read for viewer
    mem = ConversationMember.query.filter_by(conversation_id=conv.id, user_id=user.id).first()
    now = datetime.now(timezone.utc)
    if mem:
        mem.last_read_at = now
        db.session.commit()
        broker.publish(partner_id, "read_receipt", {"conversation_id": conv.id, "read_by": user.id, "read_at": now.isoformat()})

    partner_mem = ConversationMember.query.filter_by(conversation_id=conv.id, user_id=partner_id).first()
    return jsonify(
        {
            "messages": [m.to_dict() for m in messages],
            "partner_last_read_at": (
                partner_mem.last_read_at.isoformat() if (partner_mem and partner_mem.last_read_at) else None
            ),
        }
    )


@chat_bp.route("/conversations/<conversation_id>/messages", methods=["POST"])
@login_required
@limiter.limit("60 per minute")
def send_message(conversation_id):
    user = g.current_user
    conv, partner_id, err = _authorize_conversation(conversation_id, user.id, require_active_match=True)
    if err:
        return err

    partner = db.session.get(Profile, partner_id)
    if partner and partner.preferences and partner.preferences.who_can_message == "verified_matches" and not user.is_verified:
        return jsonify({"error": "This user only accepts messages from verified matches."}), 403

    reply_to_id = None
    msg_type = "text"
    content = ""
    saved_attachment = None

    if request.content_type and "multipart/form-data" in request.content_type:
        content = sanitize_text(request.form.get("content", ""), 4000)
        reply_to_id = (request.form.get("reply_to_id") or "").strip() or None
        file = request.files.get("attachment")
        if file and file.filename:
            try:
                saved_attachment = save_uploaded_media(file, "chat-media", conv.id, allow_video=True)
                msg_type = saved_attachment["media_type"]
            except UploadError as exc:
                return jsonify({"error": str(exc)}), 400
    else:
        data = request.get_json(silent=True) or {}
        content = sanitize_text(data.get("content", ""), 4000)
        reply_to_id = (data.get("reply_to_id") or "").strip() or None

    if not content and not saved_attachment:
        return jsonify({"error": "Message cannot be empty."}), 400

    if reply_to_id:
        ref = Message.query.filter_by(id=reply_to_id, conversation_id=conv.id).first()
        if not ref:
            reply_to_id = None

    msg = Message(
        conversation_id=conv.id,
        sender_id=user.id,
        reply_to_id=reply_to_id,
        message_type=msg_type,
        content=content,
    )
    db.session.add(msg)
    db.session.flush()

    if saved_attachment:
        db.session.add(
            MessageAttachment(
                message_id=msg.id,
                storage_path=saved_attachment["storage_path"],
                file_url=saved_attachment["url"],
                file_name=saved_attachment["file_name"],
                mime_type=saved_attachment["mime_type"],
                file_size_bytes=saved_attachment["file_size_bytes"],
            )
        )

    now = datetime.now(timezone.utc)
    conv.last_message_at = now
    conv.last_message_preview = (content or f"Sent a {msg_type}")[:120]

    mem = ConversationMember.query.filter_by(conversation_id=conv.id, user_id=user.id).first()
    if mem:
        mem.last_read_at = now

    create_notification(
        partner_id,
        "message",
        f"New message from {user.full_name}",
        (content or f"Sent a {msg_type}")[:120],
        actor_id=user.id,
        data={"conversation_id": conv.id, "message_id": msg.id},
    )
    db.session.commit()

    payload = msg.to_dict()
    broker.publish(partner_id, "message", payload)
    broker.publish(user.id, "message", payload)
    return jsonify({"message": payload}), 201


@chat_bp.route("/messages/<message_id>", methods=["DELETE"])
@login_required
def delete_message(message_id):
    user = g.current_user
    msg = db.session.get(Message, message_id)
    if not msg:
        return jsonify({"error": "Message not found."}), 404
    if msg.sender_id != user.id and user.role != "admin":
        return jsonify({"error": "You can only delete your own messages."}), 403

    msg.deleted_at = datetime.now(timezone.utc)
    msg.content = ""
    db.session.commit()
    conv, partner_id, _ = _authorize_conversation(msg.conversation_id, user.id)
    if partner_id:
        broker.publish(partner_id, "message_deleted", {"id": msg.id, "conversation_id": msg.conversation_id})
    return jsonify({"message": msg.to_dict()})


@chat_bp.route("/conversations/<conversation_id>/typing", methods=["POST"])
@login_required
def typing_indicator(conversation_id):
    user = g.current_user
    conv, partner_id, err = _authorize_conversation(conversation_id, user.id)
    if err:
        return err
    data = request.get_json(silent=True) or {}
    is_typing = bool(data.get("is_typing", True))
    broker.publish(
        partner_id,
        "typing",
        {"conversation_id": conv.id, "user_id": user.id, "is_typing": is_typing},
    )
    return jsonify({"ok": True})


@chat_bp.route("/conversations/<conversation_id>/read", methods=["POST"])
@login_required
def mark_conversation_read(conversation_id):
    user = g.current_user
    conv, partner_id, err = _authorize_conversation(conversation_id, user.id)
    if err:
        return err
    now = datetime.now(timezone.utc)
    mem = ConversationMember.query.filter_by(conversation_id=conv.id, user_id=user.id).first()
    if mem:
        mem.last_read_at = now
        db.session.commit()
    broker.publish(partner_id, "read_receipt", {"conversation_id": conv.id, "read_by": user.id, "read_at": now.isoformat()})
    return jsonify({"read_at": now.isoformat()})


# ----------------------------------------------------------------------------
# WebRTC Audio & Video Calling Sessions + Signaling Relay
# ----------------------------------------------------------------------------
@chat_bp.route("/calls/config", methods=["GET"])
@login_required
def call_config():
    ice_servers = [{"urls": current_app.config["STUN_URLS"]}]
    turn_url = current_app.config["TURN_URL"]
    if turn_url:
        turn_entry = {"urls": [turn_url]}
        if current_app.config["TURN_USERNAME"]:
            turn_entry["username"] = current_app.config["TURN_USERNAME"]
        if current_app.config["TURN_CREDENTIAL"]:
            turn_entry["credential"] = current_app.config["TURN_CREDENTIAL"]
        ice_servers.append(turn_entry)

    return jsonify(
        {
            "ice_servers": ice_servers,
            "turn_configured": bool(turn_url),
            "signaling_mode": "supabase_realtime" if current_app.config["IS_SUPABASE_CONFIGURED"] else "local_sse",
            "note": (
                "TURN server is configured."
                if turn_url
                else "Only STUN is configured. Cross-network calls require a TURN server."
            ),
        }
    )


@chat_bp.route("/calls", methods=["POST"])
@login_required
def start_call():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    conversation_id = (data.get("conversation_id") or "").strip()
    call_type = (data.get("call_type") or "audio").strip().lower()
    if call_type not in ("audio", "video"):
        return jsonify({"error": "call_type must be 'audio' or 'video'."}), 400

    conv, partner_id, err = _authorize_conversation(conversation_id, user.id, require_active_match=True)
    if err:
        return err

    session = CallSession(
        conversation_id=conv.id,
        caller_id=user.id,
        callee_id=partner_id,
        call_type=call_type,
        status="ringing",
    )
    db.session.add(session)
    db.session.flush()

    create_notification(
        partner_id,
        "incoming_call",
        f"Incoming {call_type} call",
        f"{user.full_name} is calling you on Luvio.",
        actor_id=user.id,
        data={"call_id": session.id, "conversation_id": conv.id, "call_type": call_type},
    )
    log_activity(user.id, "call_started", "call_session", session.id, {"call_type": call_type})
    db.session.commit()

    payload = session.to_dict()
    payload["caller"] = user.to_public_dict()
    broker.publish(partner_id, "call_incoming", payload)
    return jsonify({"call": payload}), 201


@chat_bp.route("/calls/<call_id>/signal", methods=["POST"])
@login_required
def relay_signal(call_id):
    user = g.current_user
    session = db.session.get(CallSession, call_id)
    if not session or user.id not in (session.caller_id, session.callee_id):
        return jsonify({"error": "Call session not found."}), 404

    data = request.get_json(silent=True) or {}
    signal_type = data.get("type")
    if signal_type not in ("offer", "answer", "ice-candidate"):
        return jsonify({"error": "Invalid signal type."}), 400

    peer_id = session.callee_id if user.id == session.caller_id else session.caller_id
    broker.publish(
        peer_id,
        "call_signal",
        {
            "call_id": session.id,
            "from_user_id": user.id,
            "type": signal_type,
            "payload": data.get("payload"),
        },
    )
    return jsonify({"ok": True})


@chat_bp.route("/calls/<call_id>/status", methods=["PUT"])
@login_required
def update_call_status(call_id):
    user = g.current_user
    session = db.session.get(CallSession, call_id)
    if not session or user.id not in (session.caller_id, session.callee_id):
        return jsonify({"error": "Call session not found."}), 404

    data = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "").strip().lower()
    if new_status not in ("accepted", "rejected", "ended", "missed", "failed"):
        return jsonify({"error": "Invalid call status."}), 400

    now = datetime.now(timezone.utc)
    session.status = new_status
    if new_status == "accepted" and not session.started_at:
        session.started_at = now
    if new_status in ("rejected", "ended", "missed", "failed"):
        session.ended_at = now
        if session.started_at:
            start = session.started_at.replace(tzinfo=timezone.utc) if session.started_at.tzinfo is None else session.started_at
            session.duration_seconds = max(0, int((now - start).total_seconds()))
    db.session.commit()

    peer_id = session.callee_id if user.id == session.caller_id else session.caller_id
    broker.publish(peer_id, "call_status", session.to_dict())
    return jsonify({"call": session.to_dict()})
