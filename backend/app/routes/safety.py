from datetime import datetime, timedelta, timezone
from flask import Blueprint, current_app, g, jsonify, request
from app.extensions import db
from app.middleware.auth import login_required
from app.models import Block, Match, Message, Notification, Profile, ProfilePhoto, Report, Subscription
from app.services.matching_service import get_active_plan, log_activity
from app.utils.validators import sanitize_text

safety_bp = Blueprint("safety", __name__)

PLANS = [
    {
        "id": "free",
        "name": "Free",
        "price_monthly_usd": 0,
        "daily_likes": 20,
        "badge": None,
        "features": [
            "Create profile & upload photos",
            "Discover compatible people",
            "20 likes per day",
            "Mutual matching & private real-time chat",
            "Audio & video calling setup",
            "Blocking & reporting tools",
        ],
    },
    {
        "id": "plus",
        "name": "Luvio Plus",
        "price_monthly_usd": 9.99,
        "daily_likes": 100,
        "badge": "Most Popular",
        "features": [
            "Everything in Free",
            "100 likes per day",
            "See who liked you",
            "Advanced discovery filters",
            "1-hour profile boost preview",
            "Luvio Plus profile badge",
        ],
    },
    {
        "id": "premium",
        "name": "Luvio Premium",
        "price_monthly_usd": 19.99,
        "daily_likes": 500,
        "badge": "Best Experience",
        "features": [
            "Everything in Luvio Plus",
            "500 likes per day",
            "Priority discovery visibility",
            "Additional privacy controls",
            "Custom profile highlights",
            "Priority verification review",
        ],
    },
]


# ----------------------------------------------------------------------------
# Notifications
# ----------------------------------------------------------------------------
@safety_bp.route("/notifications", methods=["GET"])
@login_required
def list_notifications():
    user = g.current_user
    items = (
        Notification.query.filter_by(user_id=user.id)
        .order_by(Notification.created_at.desc())
        .limit(60)
        .all()
    )
    unread = Notification.query.filter_by(user_id=user.id, is_read=False).count()
    return jsonify({"notifications": [n.to_dict() for n in items], "unread_count": unread})


@safety_bp.route("/notifications/<notif_id>/read", methods=["PUT"])
@login_required
def mark_notification_read(notif_id):
    user = g.current_user
    notif = Notification.query.filter_by(id=notif_id, user_id=user.id).first()
    if not notif:
        return jsonify({"error": "Notification not found."}), 404
    notif.is_read = True
    notif.read_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({"notification": notif.to_dict()})


@safety_bp.route("/notifications/read-all", methods=["PUT"])
@login_required
def mark_all_notifications_read():
    user = g.current_user
    now = datetime.now(timezone.utc)
    Notification.query.filter_by(user_id=user.id, is_read=False).update({"is_read": True, "read_at": now})
    db.session.commit()
    return jsonify({"message": "All notifications marked as read."})


# ----------------------------------------------------------------------------
# Blocks & Reports
# ----------------------------------------------------------------------------
@safety_bp.route("/safety/blocks", methods=["GET"])
@login_required
def list_blocks():
    user = g.current_user
    rows = Block.query.filter_by(blocker_id=user.id).order_by(Block.created_at.desc()).all()
    blocked_users = []
    for r in rows:
        p = db.session.get(Profile, r.blocked_id)
        if p:
            blocked_users.append(
                {
                    "id": r.id,
                    "blocked_user": {
                        "id": p.id,
                        "full_name": p.full_name,
                        "primary_photo_url": p.primary_photo_url,
                    },
                    "reason": r.reason or "",
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
            )
    return jsonify({"blocks": blocked_users})


@safety_bp.route("/safety/blocks", methods=["POST"])
@login_required
def block_user():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    target_id = (data.get("user_id") or "").strip()
    reason = sanitize_text(data.get("reason", ""), 300)

    if not target_id or target_id == user.id:
        return jsonify({"error": "Invalid user to block."}), 400
    if not db.session.get(Profile, target_id):
        return jsonify({"error": "User not found."}), 404

    existing = Block.query.filter_by(blocker_id=user.id, blocked_id=target_id).first()
    if not existing:
        db.session.add(Block(blocker_id=user.id, blocked_id=target_id, reason=reason))

    # Automatically deactivate any active match between them
    u1, u2 = sorted([user.id, target_id])
    match = Match.query.filter_by(user_one_id=u1, user_two_id=u2, status="active").first()
    if match:
        match.status = "unmatched"
        match.unmatched_by = user.id
        match.unmatched_at = datetime.now(timezone.utc)

    log_activity(user.id, "user_blocked", "profile", target_id)
    db.session.commit()
    return jsonify({"message": "User blocked. You will no longer see each other or exchange messages."}), 201


@safety_bp.route("/safety/blocks/<blocked_user_id>", methods=["DELETE"])
@login_required
def unblock_user(blocked_user_id):
    user = g.current_user
    row = Block.query.filter_by(blocker_id=user.id, blocked_id=blocked_user_id).first()
    if not row:
        return jsonify({"error": "Block record not found."}), 404
    db.session.delete(row)
    log_activity(user.id, "user_unblocked", "profile", blocked_user_id)
    db.session.commit()
    return jsonify({"message": "User unblocked."})


@safety_bp.route("/safety/reports", methods=["POST"])
@login_required
def create_report():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    target_type = (data.get("target_type") or "user").strip().lower()
    reason = sanitize_text(data.get("reason", ""), 120)
    details = sanitize_text(data.get("details", ""), 2000)

    if target_type not in ("user", "message", "photo"):
        return jsonify({"error": "Invalid report target type."}), 400
    if not reason:
        return jsonify({"error": "Please select or enter a reason for this report."}), 400

    reported_user_id = (data.get("reported_user_id") or "").strip() or None
    reported_message_id = (data.get("reported_message_id") or "").strip() or None
    reported_photo_id = (data.get("reported_photo_id") or "").strip() or None

    if target_type == "message" and reported_message_id:
        msg = db.session.get(Message, reported_message_id)
        if not msg:
            return jsonify({"error": "Message not found."}), 404
        reported_user_id = reported_user_id or msg.sender_id

    if target_type == "photo" and reported_photo_id:
        photo = db.session.get(ProfilePhoto, reported_photo_id)
        if not photo:
            return jsonify({"error": "Photo not found."}), 404
        reported_user_id = reported_user_id or photo.user_id

    report = Report(
        reporter_id=user.id,
        reported_user_id=reported_user_id,
        reported_message_id=reported_message_id,
        reported_photo_id=reported_photo_id,
        target_type=target_type,
        reason=reason,
        details=details,
        status="pending",
    )
    db.session.add(report)
    log_activity(user.id, "report_submitted", "report", target_type, {"reason": reason})
    db.session.commit()
    return jsonify({"report": report.to_dict(), "message": "Report submitted to our safety team for review."}), 201


# ----------------------------------------------------------------------------
# Subscriptions (Strictly Test Mode unless real payment provider configured)
# ----------------------------------------------------------------------------
@safety_bp.route("/subscriptions/plans", methods=["GET"])
def subscription_plans():
    live_ready = current_app.config["PAYMENT_MODE"] == "live" and bool(current_app.config["STRIPE_SECRET_KEY"])
    return jsonify(
        {
            "plans": PLANS,
            "payment_mode": "live" if live_ready else "test",
            "notice": (
                "Live payments enabled."
                if live_ready
                else "Payment integration is in TEST MODE. No real charges are made and paid subscriptions are NOT activated automatically until a payment provider (e.g., Stripe) is configured."
            ),
        }
    )


@safety_bp.route("/subscriptions/me", methods=["GET"])
@login_required
def my_subscription():
    user = g.current_user
    active_plan = get_active_plan(user.id)
    latest = Subscription.query.filter_by(user_id=user.id).order_by(Subscription.created_at.desc()).first()
    live_ready = current_app.config["PAYMENT_MODE"] == "live" and bool(current_app.config["STRIPE_SECRET_KEY"])
    return jsonify(
        {
            "plan": active_plan,
            "subscription": latest.to_dict() if latest else None,
            "payment_mode": "live" if live_ready else "test",
        }
    )


@safety_bp.route("/subscriptions/checkout", methods=["POST"])
@login_required
def subscription_checkout():
    """Never simulates a real successful paid payment."""
    user = g.current_user
    data = request.get_json(silent=True) or {}
    plan = (data.get("plan") or "free").strip().lower()
    if plan not in ("free", "plus", "premium"):
        return jsonify({"error": "Invalid plan."}), 400

    live_ready = current_app.config["PAYMENT_MODE"] == "live" and bool(current_app.config["STRIPE_SECRET_KEY"])
    if plan == "free":
        sub = Subscription(user_id=user.id, plan="free", status="active", payment_mode="test", provider="none")
        db.session.add(sub)
        db.session.commit()
        return jsonify({"subscription": sub.to_dict(), "message": "Switched to Free plan."})

    if not live_ready:
        return (
            jsonify(
                {
                    "error": (
                        "Payments are in TEST MODE because no payment provider is configured. "
                        "Real billing and automatic paid plan activation are disabled. "
                        "An admin can assign a test preview plan from the Admin Dashboard."
                    ),
                    "payment_mode": "test",
                    "configured": False,
                }
            ),
            501,
        )

    return jsonify({"error": "Stripe Checkout integration must be finalized with live keys."}), 501


@safety_bp.route("/subscriptions/boost", methods=["POST"])
@login_required
def boost_profile():
    user = g.current_user
    plan = get_active_plan(user.id)
    if plan not in ("plus", "premium") and user.role != "admin":
        return jsonify({"error": "Profile boost requires Luvio Plus or Luvio Premium."}), 403
    user.boosted_until = datetime.now(timezone.utc) + timedelta(hours=1)
    log_activity(user.id, "profile_boosted", "profile", user.id)
    db.session.commit()
    return jsonify({"boosted_until": user.boosted_until.isoformat(), "message": "Profile boosted for 1 hour."})
