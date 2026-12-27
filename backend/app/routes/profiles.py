from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.middleware.auth import login_required
from app.models import (
    Interest,
    Match,
    Profile,
    ProfilePhoto,
    UserInterest,
    UserPreference,
    VerificationRequest,
)
from app.services.matching_service import is_blocked, log_activity, shared_interest_names
from app.services.upload_service import UploadError, delete_local_media, save_uploaded_media
from app.utils.validators import (
    ALLOWED_GENDERS,
    ALLOWED_GOALS,
    ALLOWED_VISIBILITY,
    parse_and_validate_dob,
    sanitize_text,
)

profiles_bp = Blueprint("profiles", __name__)


@profiles_bp.route("/interests", methods=["GET"])
def list_interests():
    items = Interest.query.order_by(Interest.name.asc()).all()
    return jsonify({"interests": [i.to_dict() for i in items]})


@profiles_bp.route("/profiles/me", methods=["GET"])
@login_required
def get_my_profile():
    return jsonify({"profile": g.current_user.to_public_dict(include_private=True)})


@profiles_bp.route("/profiles/me", methods=["PUT", "PATCH"])
@login_required
def update_my_profile():
    user = g.current_user
    data = request.get_json(silent=True) or {}

    if "full_name" in data:
        name = sanitize_text(data["full_name"], 120)
        if len(name) < 2:
            return jsonify({"error": "Full name must be at least 2 characters."}), 400
        user.full_name = name

    if "date_of_birth" in data:
        dob, err = parse_and_validate_dob(data["date_of_birth"])
        if err:
            return jsonify({"error": err}), 400
        user.date_of_birth = dob

    if "gender" in data:
        gender = str(data["gender"]).strip().lower()
        if gender not in ALLOWED_GENDERS:
            return jsonify({"error": "Invalid gender option."}), 400
        user.gender = gender

    if "connection_preference" in data:
        goal = str(data["connection_preference"]).strip().lower()
        if goal not in ALLOWED_GOALS:
            return jsonify({"error": "Invalid connection preference."}), 400
        user.connection_preference = goal

    if "profile_visibility" in data:
        vis = str(data["profile_visibility"]).strip().lower()
        if vis not in ALLOWED_VISIBILITY:
            return jsonify({"error": "Invalid visibility setting."}), 400
        user.profile_visibility = vis

    for field, max_len in [
        ("headline", 120),
        ("bio", 1000),
        ("city", 100),
        ("state", 100),
        ("country", 100),
        ("education", 150),
        ("profession", 150),
        ("hobbies", 300),
    ]:
        if field in data:
            setattr(user, field, sanitize_text(data[field], max_len))

    if "onboarding_step" in data:
        try:
            step = int(data["onboarding_step"])
            user.onboarding_step = max(1, min(5, step))
        except (TypeError, ValueError):
            pass

    if "onboarding_completed" in data:
        user.onboarding_completed = bool(data["onboarding_completed"])

    if "interest_ids" in data and isinstance(data["interest_ids"], list):
        valid_ids = {
            row.id
            for row in Interest.query.filter(Interest.id.in_(data["interest_ids"])).all()
        }
        UserInterest.query.filter_by(user_id=user.id).delete()
        for iid in valid_ids:
            db.session.add(UserInterest(user_id=user.id, interest_id=iid))

    if "preferences" in data and isinstance(data["preferences"], dict):
        _apply_preferences(user, data["preferences"])

    user.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({"profile": user.to_public_dict(include_private=True), "message": "Profile updated."})


def _apply_preferences(user: Profile, data: dict):
    prefs = user.preferences
    if not prefs:
        prefs = UserPreference(user_id=user.id)
        db.session.add(prefs)

    if "min_age" in data:
        try:
            prefs.min_age = max(18, min(99, int(data["min_age"])))
        except (TypeError, ValueError):
            pass
    if "max_age" in data:
        try:
            prefs.max_age = max(prefs.min_age, min(100, int(data["max_age"])))
        except (TypeError, ValueError):
            pass
    if "preferred_genders" in data and isinstance(data["preferred_genders"], list):
        cleaned = [g_val for g_val in data["preferred_genders"] if g_val in ALLOWED_GENDERS]
        if cleaned:
            prefs.preferred_genders = cleaned
    if "preferred_goals" in data and isinstance(data["preferred_goals"], list):
        cleaned = [g_val for g_val in data["preferred_goals"] if g_val in ALLOWED_GOALS]
        if cleaned:
            prefs.preferred_goals = cleaned
    if "preferred_city" in data:
        prefs.preferred_city = sanitize_text(data["preferred_city"], 100)
    for bfield in ("show_online_status", "show_last_seen", "hide_profile"):
        if bfield in data:
            setattr(prefs, bfield, bool(data[bfield]))
    if "who_can_message" in data and data["who_can_message"] in ("matches_only", "verified_matches"):
        prefs.who_can_message = data["who_can_message"]


@profiles_bp.route("/profiles/me/preferences", methods=["GET", "PUT"])
@login_required
def my_preferences():
    user = g.current_user
    if not user.preferences:
        user.preferences = UserPreference(user_id=user.id)
        db.session.commit()
    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        _apply_preferences(user, data)
        if data.get("hide_profile") is True:
            user.profile_visibility = "hidden"
        elif data.get("hide_profile") is False and user.profile_visibility == "hidden":
            user.profile_visibility = "public"
        db.session.commit()
    return jsonify({"preferences": user.preferences.to_dict()})


@profiles_bp.route("/profiles/me/photos", methods=["POST"])
@login_required
def upload_photo():
    user = g.current_user
    if len(user.photos) >= 6:
        return jsonify({"error": "You can upload up to 6 profile photos."}), 400

    file = request.files.get("photo")
    try:
        saved = save_uploaded_media(file, "profile-photos", user.id, allow_video=False)
    except UploadError as exc:
        return jsonify({"error": str(exc)}), 400

    is_first = len(user.photos) == 0
    wants_primary = request.form.get("is_primary", "").lower() == "true" or is_first

    if wants_primary:
        ProfilePhoto.query.filter_by(user_id=user.id, is_primary=True).update({"is_primary": False})

    photo = ProfilePhoto(
        user_id=user.id,
        storage_path=saved["storage_path"],
        photo_url=saved["url"],
        is_primary=wants_primary,
        display_order=len(user.photos),
        moderation_status="approved",
    )
    db.session.add(photo)
    log_activity(user.id, "photo_uploaded", "profile_photo", user.id)
    db.session.commit()

    return jsonify({"photo": photo.to_dict(), "profile": user.to_public_dict(include_private=True)}), 201


@profiles_bp.route("/profiles/me/photos/<photo_id>/primary", methods=["PUT"])
@login_required
def set_primary_photo(photo_id):
    user = g.current_user
    photo = ProfilePhoto.query.filter_by(id=photo_id, user_id=user.id).first()
    if not photo:
        return jsonify({"error": "Photo not found."}), 404
    ProfilePhoto.query.filter_by(user_id=user.id, is_primary=True).update({"is_primary": False})
    photo.is_primary = True
    db.session.commit()
    return jsonify({"profile": user.to_public_dict(include_private=True)})


@profiles_bp.route("/profiles/me/photos/<photo_id>", methods=["DELETE"])
@login_required
def delete_photo(photo_id):
    user = g.current_user
    photo = ProfilePhoto.query.filter_by(id=photo_id, user_id=user.id).first()
    if not photo:
        return jsonify({"error": "Photo not found."}), 404

    was_primary = photo.is_primary
    path = photo.storage_path
    db.session.delete(photo)
    db.session.flush()

    if was_primary:
        next_photo = ProfilePhoto.query.filter_by(user_id=user.id).order_by(ProfilePhoto.display_order.asc()).first()
        if next_photo:
            next_photo.is_primary = True

    db.session.commit()
    delete_local_media(path)
    return jsonify({"profile": user.to_public_dict(include_private=True), "message": "Photo deleted."})


@profiles_bp.route("/profiles/me/verification", methods=["GET", "POST"])
@login_required
def verification_request():
    user = g.current_user
    if request.method == "GET":
        items = (
            VerificationRequest.query.filter_by(user_id=user.id)
            .order_by(VerificationRequest.created_at.desc())
            .all()
        )
        return jsonify({"requests": [r.to_dict() for r in items], "is_verified": user.is_verified})

    existing = VerificationRequest.query.filter_by(user_id=user.id, status="pending").first()
    if existing:
        return jsonify({"error": "You already have a pending verification request."}), 409

    note = sanitize_text(request.form.get("note") or (request.get_json(silent=True) or {}).get("note", ""), 500)
    proof_path = None
    proof_url = None
    if "proof" in request.files and request.files["proof"].filename:
        try:
            saved = save_uploaded_media(request.files["proof"], "verifications", user.id, allow_video=False)
            proof_path = saved["storage_path"]
            proof_url = saved["url"]
        except UploadError as exc:
            return jsonify({"error": str(exc)}), 400

    vr = VerificationRequest(
        user_id=user.id,
        note=note,
        proof_storage_path=proof_path,
        proof_url=proof_url,
        status="pending",
    )
    db.session.add(vr)
    log_activity(user.id, "verification_requested", "verification_request", user.id)
    db.session.commit()
    return jsonify({"request": vr.to_dict(), "message": "Verification request submitted for review."}), 201


@profiles_bp.route("/profiles/<user_id>", methods=["GET"])
@login_required
def view_profile(user_id):
    viewer = g.current_user
    target = db.session.get(Profile, user_id)
    if not target or target.account_status != "active":
        return jsonify({"error": "Profile not found."}), 404
    if viewer.id != target.id and viewer.role != "admin":
        if is_blocked(viewer.id, target.id):
            return jsonify({"error": "Profile not found."}), 404
        if target.profile_visibility == "hidden":
            return jsonify({"error": "This profile is private."}), 403
        if target.profile_visibility == "matches_only":
            u1, u2 = sorted([viewer.id, target.id])
            m = Match.query.filter_by(user_one_id=u1, user_two_id=u2, status="active").first()
            if not m:
                return jsonify({"error": "This profile is visible to matches only."}), 403

    data = target.to_public_dict(include_private=(viewer.id == target.id), viewer_is_admin=(viewer.role == "admin"))
    if viewer.id != target.id:
        data["shared_interests"] = shared_interest_names(viewer.id, target.id)
    return jsonify({"profile": data})
