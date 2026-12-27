from datetime import datetime, timezone
from sqlalchemy import and_, or_
from flask import current_app
from app.extensions import db
from app.models import (
    Block,
    Conversation,
    ConversationMember,
    Like,
    Match,
    Profile,
    Subscription,
    UserActivity,
    UserInterest,
)


def log_activity(user_id: str | None, action: str, resource_type: str = "", resource_id: str = "", metadata: dict | None = None):
    entry = UserActivity(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        metadata_json=metadata or {},
    )
    db.session.add(entry)


def get_blocked_ids(user_id: str) -> set[str]:
    rows = Block.query.filter(or_(Block.blocker_id == user_id, Block.blocked_id == user_id)).all()
    blocked: set[str] = set()
    for r in rows:
        if r.blocker_id == user_id:
            blocked.add(r.blocked_id)
        else:
            blocked.add(r.blocker_id)
    return blocked


def is_blocked(user_a: str, user_b: str) -> bool:
    return (
        Block.query.filter(
            or_(
                and_(Block.blocker_id == user_a, Block.blocked_id == user_b),
                and_(Block.blocker_id == user_b, Block.blocked_id == user_a),
            )
        ).first()
        is not None
    )


def get_active_plan(user_id: str) -> str:
    sub = (
        Subscription.query.filter(
            Subscription.user_id == user_id,
            Subscription.status.in_(["active", "test_preview"]),
        )
        .order_by(Subscription.created_at.desc())
        .first()
    )
    return sub.plan if sub else "free"


def count_today_likes(user_id: str) -> int:
    start_of_day = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return (
        Like.query.filter(
            Like.liker_id == user_id,
            Like.action == "like",
            Like.created_at >= start_of_day,
        ).count()
    )


def compute_compatibility(user_a: Profile, user_b: Profile) -> int:
    ids_a = {l.interest_id for l in user_a.interest_links}
    ids_b = {l.interest_id for l in user_b.interest_links}
    shared = len(ids_a & ids_b)
    score = 35 + shared * 13
    if user_a.connection_preference == user_b.connection_preference:
        score += 10
    if user_a.city and user_b.city and user_a.city.strip().lower() == user_b.city.strip().lower():
        score += 10
    return min(100, score)


def get_or_create_match(user_a_id: str, user_b_id: str, score: int) -> tuple[Match, Conversation, bool]:
    u1, u2 = sorted([user_a_id, user_b_id])
    match = Match.query.filter_by(user_one_id=u1, user_two_id=u2).first()
    created_new = False
    if match:
        if match.status != "active":
            match.status = "active"
            match.unmatched_by = None
            match.unmatched_at = None
            match.compatibility_score = score
            created_new = True
    else:
        match = Match(
            user_one_id=u1,
            user_two_id=u2,
            status="active",
            compatibility_score=score,
        )
        db.session.add(match)
        db.session.flush()
        created_new = True

    conv = Conversation.query.filter_by(match_id=match.id).first()
    if not conv:
        conv = Conversation(match_id=match.id)
        db.session.add(conv)
        db.session.flush()

    for uid in (u1, u2):
        member = ConversationMember.query.filter_by(conversation_id=conv.id, user_id=uid).first()
        if not member:
            db.session.add(ConversationMember(conversation_id=conv.id, user_id=uid))

    return match, conv, created_new


def get_daily_like_limit(plan: str) -> int:
    return current_app.config["DAILY_LIKE_LIMITS"].get(plan, 20)


def shared_interest_names(user_a_id: str, user_b_id: str) -> list[str]:
    links_a = UserInterest.query.filter_by(user_id=user_a_id).all()
    links_b = UserInterest.query.filter_by(user_id=user_b_id).all()
    names_a = {l.interest.name for l in links_a if l.interest}
    names_b = {l.interest.name for l in links_b if l.interest}
    return sorted(names_a & names_b)
