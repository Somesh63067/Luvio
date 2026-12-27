from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request
from sqlalchemy import or_
from app.extensions import db
from app.middleware.auth import login_required
from app.models import Conversation, Like, Match, Profile
from app.services.matching_service import (
    compute_compatibility,
    count_today_likes,
    get_active_plan,
    get_blocked_ids,
    get_daily_like_limit,
    get_or_create_match,
    is_blocked,
    log_activity,
    shared_interest_names,
)
from app.services.notification_service import create_notification
from app.services.realtime_service import broker

discover_bp = Blueprint("discover", __name__)


@discover_bp.route("/discover", methods=["GET"])
@login_required
def discover_people():
    user = g.current_user
    blocked = get_blocked_ids(user.id)

    search = (request.args.get("search") or "").strip().lower()
    city = (request.args.get("city") or "").strip().lower()
    goal = (request.args.get("goal") or "").strip().lower()
    interest_id = (request.args.get("interest_id") or "").strip()
    sort = (request.args.get("sort") or "recommended").strip().lower()
    include_seen = request.args.get("include_seen", "false").lower() == "true"

    prefs = user.preferences
    try:
        min_age = int(request.args.get("min_age", prefs.min_age if prefs else 18))
        max_age = int(request.args.get("max_age", prefs.max_age if prefs else 80))
    except (TypeError, ValueError):
        min_age, max_age = 18, 80

    # Exclude profiles already liked/passed unless browsing with search/include_seen
    seen_ids = set()
    if not include_seen and not search:
        seen_rows = Like.query.filter_by(liker_id=user.id).all()
        seen_ids = {r.liked_id for r in seen_rows}

    candidates = (
        Profile.query.filter(
            Profile.id != user.id,
            Profile.account_status == "active",
            Profile.profile_visibility == "public",
        ).all()
    )

    my_pref_genders = set(prefs.preferred_genders) if (prefs and prefs.preferred_genders) else None
    results = []

    for cand in candidates:
        if cand.id in blocked or cand.id in seen_ids:
            continue
        if cand.preferences and cand.preferences.hide_profile:
            continue
        # Respect both users' gender preferences when set
        if my_pref_genders and cand.gender not in my_pref_genders and not search:
            continue
        if cand.preferences and cand.preferences.preferred_genders and not search:
            if user.gender not in cand.preferences.preferred_genders:
                continue

        age = cand.age
        if age is None or age < min_age or age > max_age:
            continue
        if search and search not in cand.full_name.lower() and search not in (cand.bio or "").lower() and search not in (cand.city or "").lower():
            continue
        if city and city not in (cand.city or "").lower():
            continue
        if goal and cand.connection_preference != goal:
            continue
        if interest_id and interest_id not in {l.interest_id for l in cand.interest_links}:
            continue

        item = cand.to_public_dict()
        item["compatibility_score"] = compute_compatibility(user, cand)
        item["shared_interests"] = shared_interest_names(user.id, cand.id)
        results.append(item)

    if sort == "recent":
        results.sort(key=lambda x: (x["is_boosted"], x["last_seen_at"] or ""), reverse=True)
    elif sort == "newest":
        results.sort(key=lambda x: x["is_boosted"], reverse=True)
    else:
        results.sort(key=lambda x: (x["is_boosted"], x["compatibility_score"]), reverse=True)

    plan = get_active_plan(user.id)
    limit = get_daily_like_limit(plan)
    used_today = count_today_likes(user.id)

    return jsonify(
        {
            "profiles": results[:50],
            "total": len(results),
            "daily_likes": {
                "used": used_today,
                "limit": limit,
                "remaining": max(0, limit - used_today),
                "plan": plan,
            },
        }
    )


@discover_bp.route("/likes", methods=["POST"])
@login_required
def send_like_or_pass():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    target_id = (data.get("target_user_id") or "").strip()
    action = (data.get("action") or "like").strip().lower()

    if action not in ("like", "pass"):
        return jsonify({"error": "Action must be 'like' or 'pass'."}), 400
    if not target_id or target_id == user.id:
        return jsonify({"error": "Invalid target user."}), 400

    target = db.session.get(Profile, target_id)
    if not target or target.account_status != "active":
        return jsonify({"error": "User not found."}), 404
    if is_blocked(user.id, target.id):
        return jsonify({"error": "Action not allowed."}), 403

    existing = Like.query.filter_by(liker_id=user.id, liked_id=target.id).first()

    # Enforce daily like limit only when recording a new 'like'
    if action == "like" and (not existing or existing.action != "like"):
        plan = get_active_plan(user.id)
        limit = get_daily_like_limit(plan)
        if count_today_likes(user.id) >= limit:
            return jsonify({"error": f"Daily like limit ({limit}) reached on your {plan.title()} plan."}), 429

    if existing:
        existing.action = action
        existing.updated_at = datetime.now(timezone.utc)
    else:
        db.session.add(Like(liker_id=user.id, liked_id=target.id, action=action))
    db.session.flush()

    if action == "pass":
        db.session.commit()
        return jsonify({"matched": False, "action": "pass"})

    reverse_like = Like.query.filter_by(liker_id=target.id, liked_id=user.id, action="like").first()
    if reverse_like:
        score = compute_compatibility(user, target)
        match, conv, created_new = get_or_create_match(user.id, target.id, score)
        if created_new:
            create_notification(
                target.id,
                "match",
                "It's a Mutual Match!",
                f"You and {user.full_name} liked each other.",
                actor_id=user.id,
                data={"match_id": match.id, "conversation_id": conv.id, "partner_id": user.id},
            )
            create_notification(
                user.id,
                "match",
                "It's a Mutual Match!",
                f"You and {target.full_name} liked each other.",
                actor_id=target.id,
                data={"match_id": match.id, "conversation_id": conv.id, "partner_id": target.id},
            )
            broker.publish(target.id, "match", {"match_id": match.id, "conversation_id": conv.id})
            log_activity(user.id, "mutual_match", "match", match.id, {"partner_id": target.id})
        db.session.commit()
        return jsonify(
            {
                "matched": True,
                "action": "like",
                "match": {
                    "id": match.id,
                    "conversation_id": conv.id,
                    "compatibility_score": match.compatibility_score,
                    "partner": target.to_public_dict(),
                },
            }
        )

    create_notification(
        target.id,
        "like",
        "Someone liked your profile",
        f"{user.full_name} sent you a like on Luvio.",
        actor_id=user.id,
        data={"liker_id": user.id},
    )
    db.session.commit()
    return jsonify({"matched": False, "action": "like"})


@discover_bp.route("/likes/received", methods=["GET"])
@login_required
def who_liked_me():
    user = g.current_user
    plan = get_active_plan(user.id)
    blocked = get_blocked_ids(user.id)

    incoming = (
        Like.query.filter_by(liked_id=user.id, action="like")
        .order_by(Like.created_at.desc())
        .all()
    )
    # Exclude already-matched users
    matched_partner_ids = set()
    my_matches = Match.query.filter(
        Match.status == "active",
        or_(Match.user_one_id == user.id, Match.user_two_id == user.id),
    ).all()
    for m in my_matches:
        matched_partner_ids.add(m.user_two_id if m.user_one_id == user.id else m.user_one_id)

    likers = []
    for l in incoming:
        if l.liker_id in blocked or l.liker_id in matched_partner_ids:
            continue
        p = db.session.get(Profile, l.liker_id)
        if not p or p.account_status != "active":
            continue
        if plan in ("plus", "premium") or user.role == "admin":
            entry = p.to_public_dict()
            entry["liked_at"] = l.created_at.isoformat() if l.created_at else None
            likers.append(entry)
        else:
            likers.append({"blurred": True, "id": l.id, "liked_at": l.created_at.isoformat() if l.created_at else None})

    return jsonify(
        {
            "count": len(likers),
            "unlocked": plan in ("plus", "premium") or user.role == "admin",
            "plan": plan,
            "likers": likers,
        }
    )


@discover_bp.route("/matches", methods=["GET"])
@login_required
def list_matches():
    user = g.current_user
    blocked = get_blocked_ids(user.id)
    rows = (
        Match.query.filter(
            Match.status == "active",
            or_(Match.user_one_id == user.id, Match.user_two_id == user.id),
        )
        .order_by(Match.created_at.desc())
        .all()
    )

    items = []
    for m in rows:
        partner_id = m.user_two_id if m.user_one_id == user.id else m.user_one_id
        if partner_id in blocked:
            continue
        partner = db.session.get(Profile, partner_id)
        if not partner or partner.account_status != "active":
            continue
        conv = Conversation.query.filter_by(match_id=m.id).first()
        items.append(
            {
                "id": m.id,
                "conversation_id": conv.id if conv else None,
                "compatibility_score": m.compatibility_score,
                "matched_at": m.created_at.isoformat() if m.created_at else None,
                "partner": partner.to_public_dict(),
                "shared_interests": shared_interest_names(user.id, partner.id),
            }
        )

    return jsonify({"matches": items})


@discover_bp.route("/matches/<match_id>", methods=["DELETE"])
@login_required
def unmatch(match_id):
    user = g.current_user
    match = db.session.get(Match, match_id)
    if not match or user.id not in (match.user_one_id, match.user_two_id):
        return jsonify({"error": "Match not found."}), 404

    match.status = "unmatched"
    match.unmatched_by = user.id
    match.unmatched_at = datetime.now(timezone.utc)
    log_activity(user.id, "unmatched", "match", match.id)
    db.session.commit()
    return jsonify({"message": "Unmatched successfully."})
