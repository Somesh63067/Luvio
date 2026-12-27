from datetime import datetime, timedelta, timezone
from flask import Blueprint, g, jsonify, request
from sqlalchemy import or_
from app.extensions import db
from app.middleware.auth import admin_required
from app.models import (
    Match,
    Message,
    Profile,
    ProfilePhoto,
    Report,
    Subscription,
    UserActivity,
    VerificationRequest,
)
from app.services.matching_service import log_activity
from app.services.notification_service import create_notification
from app.utils.validators import sanitize_text

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/analytics", methods=["GET"])
@admin_required
def analytics():
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    day_ago = now - timedelta(days=1)

    total_users = Profile.query.filter(Profile.account_status != "deleted").count()
    active_users = Profile.query.filter(
        Profile.account_status == "active",
        or_(Profile.is_online.is_(True), Profile.last_seen_at >= day_ago),
    ).count()
    new_registrations = Profile.query.filter(Profile.created_at >= week_ago).count()
    total_matches = Match.query.filter_by(status="active").count()
    total_messages = Message.query.filter(Message.deleted_at.is_(None)).count()
    reported_profiles = Report.query.filter_by(status="pending").count()
    pending_verifications = VerificationRequest.query.filter_by(status="pending").count()
    premium_subs = Subscription.query.filter(
        Subscription.plan.in_(["plus", "premium"]),
        Subscription.status.in_(["active", "test_preview"]),
    ).count()

    return jsonify(
        {
            "analytics": {
                "total_users": total_users,
                "active_users": active_users,
                "new_registrations": new_registrations,
                "total_matches": total_matches,
                "total_messages": total_messages,
                "reported_profiles": reported_profiles,
                "pending_verifications": pending_verifications,
                "premium_subscriptions": premium_subs,
            }
        }
    )


@admin_bp.route("/users", methods=["GET"])
@admin_required
def list_users():
    search = (request.args.get("search") or "").strip().lower()
    status = (request.args.get("status") or "").strip().lower()

    q = Profile.query
    if status:
        q = q.filter(Profile.account_status == status)
    if search:
        q = q.filter(
            or_(
                Profile.full_name.ilike(f"%{search}%"),
                Profile.email.ilike(f"%{search}%"),
                Profile.city.ilike(f"%{search}%"),
            )
        )
    users = q.order_by(Profile.created_at.desc()).limit(100).all()
    items = []
    for u in users:
        sub = Subscription.query.filter_by(user_id=u.id).order_by(Subscription.created_at.desc()).first()
        d = u.to_public_dict(include_private=True, viewer_is_admin=True)
        d["plan"] = sub.plan if sub else "free"
        d["subscription_status"] = sub.status if sub else "active"
        items.append(d)
    return jsonify({"users": items})


@admin_bp.route("/users/<user_id>/status", methods=["PUT"])
@admin_required
def update_user_status(user_id):
    admin = g.current_user
    target = db.session.get(Profile, user_id)
    if not target:
        return jsonify({"error": "User not found."}), 404
    if target.id == admin.id:
        return jsonify({"error": "You cannot suspend or ban your own admin account."}), 400

    data = request.get_json(silent=True) or {}
    new_status = (data.get("account_status") or "").strip().lower()
    reason = sanitize_text(data.get("reason", ""), 300)
    if new_status not in ("active", "suspended", "banned"):
        return jsonify({"error": "Status must be active, suspended, or banned."}), 400

    target.account_status = new_status
    target.suspension_reason = reason if new_status != "active" else None
    if new_status != "active":
        target.is_online = False
        create_notification(
            target.id,
            "safety_alert",
            f"Account {new_status}",
            reason or "Your account status was updated by moderation.",
            actor_id=admin.id,
        )
    log_activity(admin.id, f"admin_user_{new_status}", "profile", target.id, {"reason": reason})
    db.session.commit()
    return jsonify({"user": target.to_public_dict(include_private=True, viewer_is_admin=True)})


@admin_bp.route("/reports", methods=["GET"])
@admin_required
def list_reports():
    status = (request.args.get("status") or "").strip().lower()
    q = Report.query
    if status:
        q = q.filter_by(status=status)
    rows = q.order_by(Report.created_at.desc()).limit(100).all()
    items = []
    for r in rows:
        d = r.to_dict()
        rep = db.session.get(Profile, r.reporter_id)
        tgt = db.session.get(Profile, r.reported_user_id) if r.reported_user_id else None
        d["reporter_name"] = rep.full_name if rep else "Unknown"
        d["reported_user_name"] = tgt.full_name if tgt else "N/A"
        if r.reported_message_id:
            m = db.session.get(Message, r.reported_message_id)
            d["reported_message_content"] = m.content if m else "[deleted]"
        if r.reported_photo_id:
            p = db.session.get(ProfilePhoto, r.reported_photo_id)
            d["reported_photo_url"] = p.photo_url if p else None
        items.append(d)
    return jsonify({"reports": items})


@admin_bp.route("/reports/<report_id>", methods=["PUT"])
@admin_required
def resolve_report(report_id):
    admin = g.current_user
    report = db.session.get(Report, report_id)
    if not report:
        return jsonify({"error": "Report not found."}), 404

    data = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "resolved").strip().lower()
    note = sanitize_text(data.get("resolution_note", ""), 1000)
    if new_status not in ("pending", "reviewing", "resolved", "dismissed"):
        return jsonify({"error": "Invalid report status."}), 400

    report.status = new_status
    report.resolution_note = note
    report.resolved_by = admin.id
    report.resolved_at = datetime.now(timezone.utc)
    log_activity(admin.id, f"admin_report_{new_status}", "report", report.id)
    db.session.commit()
    return jsonify({"report": report.to_dict()})


@admin_bp.route("/photos", methods=["GET"])
@admin_required
def list_photos():
    status = (request.args.get("status") or "").strip().lower()
    q = ProfilePhoto.query
    if status:
        q = q.filter_by(moderation_status=status)
    rows = q.order_by(ProfilePhoto.created_at.desc()).limit(100).all()
    items = []
    for ph in rows:
        owner = db.session.get(Profile, ph.user_id)
        d = ph.to_dict()
        d["owner_name"] = owner.full_name if owner else "Unknown"
        items.append(d)
    return jsonify({"photos": items})


@admin_bp.route("/photos/<photo_id>/moderate", methods=["PUT"])
@admin_required
def moderate_photo(photo_id):
    admin = g.current_user
    photo = db.session.get(ProfilePhoto, photo_id)
    if not photo:
        return jsonify({"error": "Photo not found."}), 404

    data = request.get_json(silent=True) or {}
    new_status = (data.get("moderation_status") or "").strip().lower()
    note = sanitize_text(data.get("moderation_note", ""), 300)
    if new_status not in ("pending", "approved", "rejected"):
        return jsonify({"error": "Invalid moderation status."}), 400

    photo.moderation_status = new_status
    photo.moderation_note = note
    if new_status == "rejected":
        create_notification(
            photo.user_id,
            "safety_alert",
            "Photo removed from visibility",
            note or "One of your uploaded photos did not meet our guidelines.",
            actor_id=admin.id,
        )
    log_activity(admin.id, f"admin_photo_{new_status}", "profile_photo", photo.id)
    db.session.commit()
    return jsonify({"photo": photo.to_dict()})


@admin_bp.route("/verifications", methods=["GET"])
@admin_required
def list_verifications():
    status = (request.args.get("status") or "").strip().lower()
    q = VerificationRequest.query
    if status:
        q = q.filter_by(status=status)
    rows = q.order_by(VerificationRequest.created_at.desc()).limit(100).all()
    items = []
    for vr in rows:
        owner = db.session.get(Profile, vr.user_id)
        d = vr.to_dict()
        d["user_name"] = owner.full_name if owner else "Unknown"
        d["user_email"] = owner.email if owner else ""
        items.append(d)
    return jsonify({"verifications": items})


@admin_bp.route("/verifications/<req_id>", methods=["PUT"])
@admin_required
def review_verification(req_id):
    admin = g.current_user
    vr = db.session.get(VerificationRequest, req_id)
    if not vr:
        return jsonify({"error": "Verification request not found."}), 404

    data = request.get_json(silent=True) or {}
    decision = (data.get("status") or "").strip().lower()
    note = sanitize_text(data.get("review_note", ""), 500)
    if decision not in ("approved", "rejected"):
        return jsonify({"error": "Decision must be approved or rejected."}), 400

    vr.status = decision
    vr.review_note = note
    vr.reviewed_by = admin.id
    vr.reviewed_at = datetime.now(timezone.utc)

    user = db.session.get(Profile, vr.user_id)
    if user:
        user.is_verified = decision == "approved"
        create_notification(
            user.id,
            "verification_update",
            "Verification Approved!" if decision == "approved" else "Verification Update",
            (
                "Your profile now displays the Luvio verified badge."
                if decision == "approved"
                else (note or "Your verification request was not approved at this time.")
            ),
            actor_id=admin.id,
        )
    log_activity(admin.id, f"admin_verification_{decision}", "verification_request", vr.id)
    db.session.commit()
    return jsonify({"verification": vr.to_dict()})


@admin_bp.route("/subscriptions", methods=["GET", "POST"])
@admin_required
def manage_subscriptions():
    admin = g.current_user
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        user_id = (data.get("user_id") or "").strip()
        plan = (data.get("plan") or "free").strip().lower()
        if not db.session.get(Profile, user_id):
            return jsonify({"error": "User not found."}), 404
        if plan not in ("free", "plus", "premium"):
            return jsonify({"error": "Invalid plan."}), 400
        sub = Subscription(
            user_id=user_id,
            plan=plan,
            status="active" if plan == "free" else "test_preview",
            payment_mode="test",
            provider="admin_override",
        )
        db.session.add(sub)
        log_activity(admin.id, "admin_subscription_updated", "subscription", user_id, {"plan": plan})
        db.session.commit()
        return jsonify({"subscription": sub.to_dict(), "message": f"Assigned {plan.title()} (test mode)."}), 201

    rows = Subscription.query.order_by(Subscription.created_at.desc()).limit(100).all()
    items = []
    for s in rows:
        owner = db.session.get(Profile, s.user_id)
        d = s.to_dict()
        d["user_name"] = owner.full_name if owner else "Unknown"
        d["user_email"] = owner.email if owner else ""
        items.append(d)
    return jsonify({"subscriptions": items})


@admin_bp.route("/activity", methods=["GET"])
@admin_required
def activity_log():
    rows = UserActivity.query.order_by(UserActivity.created_at.desc()).limit(120).all()
    items = []
    for r in rows:
        u = db.session.get(Profile, r.user_id) if r.user_id else None
        d = r.to_dict()
        d["user_name"] = u.full_name if u else "System"
        items.append(d)
    return jsonify({"activity": items})
