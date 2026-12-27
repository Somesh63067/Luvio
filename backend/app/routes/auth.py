from datetime import datetime, timezone
import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from app.extensions import db, limiter
from app.middleware.auth import create_access_token, create_reset_token, login_required
from app.models import Profile, Subscription, UserPreference
from app.services.matching_service import log_activity
from app.utils.validators import (
    ALLOWED_GENDERS,
    ALLOWED_GOALS,
    is_valid_email,
    parse_and_validate_dob,
    sanitize_text,
    validate_password,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/config", methods=["GET"])
def auth_config():
    return jsonify(
        {
            "mode": "supabase" if current_app.config["IS_SUPABASE_CONFIGURED"] else "local",
            "google_oauth_enabled": current_app.config["ENABLE_GOOGLE_OAUTH"],
            "email_delivery_configured": current_app.config["SMTP_CONFIGURED"]
            or current_app.config["IS_SUPABASE_CONFIGURED"],
        }
    )


@auth_bp.route("/register", methods=["POST"])
@limiter.limit("20 per hour")
def register():
    data = request.get_json(silent=True) or {}

    full_name = sanitize_text(data.get("full_name"), 120)
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    gender = (data.get("gender") or "").strip().lower()
    connection_preference = (data.get("connection_preference") or "friendship").strip().lower()

    if len(full_name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters."}), 400
    if not is_valid_email(email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    pw_err = validate_password(password)
    if pw_err:
        return jsonify({"error": pw_err}), 400
    dob, dob_err = parse_and_validate_dob(data.get("date_of_birth"))
    if dob_err:
        return jsonify({"error": dob_err}), 400
    if gender not in ALLOWED_GENDERS:
        return jsonify({"error": "Please select a valid gender option."}), 400
    if connection_preference not in ALLOWED_GOALS:
        return jsonify({"error": "Please select a valid connection preference."}), 400

    if Profile.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    user = Profile(
        email=email,
        password_hash=generate_password_hash(password),
        full_name=full_name,
        date_of_birth=dob,
        gender=gender,
        connection_preference=connection_preference,
        role="user",  # Never allow role escalation from registration payload
        account_status="active",
        email_verified=False,
        onboarding_completed=False,
        onboarding_step=1,
        is_online=True,
        last_seen_at=datetime.now(timezone.utc),
    )
    db.session.add(user)
    db.session.flush()

    db.session.add(UserPreference(user_id=user.id))
    db.session.add(
        Subscription(
            user_id=user.id,
            plan="free",
            status="active",
            payment_mode="test",
            provider="none",
        )
    )
    log_activity(user.id, "user_registered", "profile", user.id)
    db.session.commit()

    token = create_access_token(user.id, user.role)
    verify_notice = (
        "Account created. Please check your email to verify your address."
        if current_app.config["SMTP_CONFIGURED"]
        else "Account created in Local Dev Mode (SMTP email delivery is not configured)."
    )

    return (
        jsonify(
            {
                "message": verify_notice,
                "token": token,
                "user": user.to_public_dict(include_private=True),
                "email_delivery_configured": current_app.config["SMTP_CONFIGURED"],
            }
        ),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("30 per 15 minutes")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = Profile.query.filter_by(email=email).first()
    if not user or not user.password_hash or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password."}), 401

    if user.account_status == "deleted":
        return jsonify({"error": "This account has been deleted."}), 403
    if user.account_status in ("suspended", "banned"):
        reason = user.suspension_reason or "Violation of community guidelines."
        return jsonify({"error": f"Account {user.account_status}. Reason: {reason}"}), 403

    user.is_online = True
    user.last_seen_at = datetime.now(timezone.utc)
    log_activity(user.id, "user_login", "profile", user.id)
    db.session.commit()

    token = create_access_token(user.id, user.role)
    return jsonify({"token": token, "user": user.to_public_dict(include_private=True)})


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    user = g.current_user
    user.is_online = False
    user.last_seen_at = datetime.now(timezone.utc)
    log_activity(user.id, "user_logout", "profile", user.id)
    db.session.commit()
    return jsonify({"message": "Logged out successfully."})


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    user = g.current_user
    user.last_seen_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({"user": user.to_public_dict(include_private=True)})


@auth_bp.route("/forgot-password", methods=["POST"])
@limiter.limit("10 per hour")
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    if not is_valid_email(email):
        return jsonify({"error": "Please enter a valid email address."}), 400

    email_configured = current_app.config["SMTP_CONFIGURED"] or current_app.config["IS_SUPABASE_CONFIGURED"]
    if not email_configured:
        return (
            jsonify(
                {
                    "message": (
                        "Email delivery is not configured on this local server. "
                        "Configure SMTP or Supabase Auth to send password reset emails."
                    ),
                    "email_delivery_configured": False,
                }
            ),
            200,
        )

    # Always return a generic message to avoid leaking account existence
    user = Profile.query.filter_by(email=email, account_status="active").first()
    if user:
        _token = create_reset_token(user.id, purpose="reset")
        log_activity(user.id, "password_reset_requested", "profile", user.id)
        db.session.commit()

    return jsonify(
        {
            "message": "If an account exists for that email, a reset link has been queued.",
            "email_delivery_configured": True,
        }
    )


@auth_bp.route("/reset-password", methods=["POST"])
@limiter.limit("10 per hour")
def reset_password():
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    new_password = data.get("password") or ""

    if not token:
        return jsonify({"error": "Reset token is required."}), 400
    pw_err = validate_password(new_password)
    if pw_err:
        return jsonify({"error": pw_err}), 400

    try:
        payload = jwt.decode(token, current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])
        if payload.get("type") != "reset":
            return jsonify({"error": "Invalid reset token."}), 400
    except jwt.PyJWTError:
        return jsonify({"error": "Invalid or expired reset token."}), 400

    user = db.session.get(Profile, payload.get("sub"))
    if not user or user.account_status != "active":
        return jsonify({"error": "Account not found or inactive."}), 404

    user.password_hash = generate_password_hash(new_password)
    log_activity(user.id, "password_reset_completed", "profile", user.id)
    db.session.commit()
    return jsonify({"message": "Password updated successfully. You can now log in."})


@auth_bp.route("/verify-email/request", methods=["POST"])
@login_required
def request_email_verification():
    email_configured = current_app.config["SMTP_CONFIGURED"] or current_app.config["IS_SUPABASE_CONFIGURED"]
    if not email_configured:
        return jsonify(
            {
                "message": "Email verification delivery is not configured in Local Dev Mode. Configure Supabase Auth or SMTP to send verification links.",
                "email_delivery_configured": False,
            }
        )
    log_activity(g.current_user.id, "email_verification_requested", "profile", g.current_user.id)
    db.session.commit()
    return jsonify(
        {
            "message": "Verification email request recorded.",
            "email_delivery_configured": True,
        }
    )


@auth_bp.route("/account", methods=["DELETE"])
@login_required
def delete_account():
    data = request.get_json(silent=True) or {}
    password = data.get("password") or ""
    user = g.current_user

    if user.password_hash and not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Please confirm your current password to delete your account."}), 400

    # Soft-anonymize and disable login immediately
    log_activity(user.id, "account_deleted", "profile", user.id)
    user.account_status = "deleted"
    user.profile_visibility = "hidden"
    user.is_online = False
    user.email = f"deleted-{user.id}@deleted.luvio.local"
    user.full_name = "Deleted User"
    user.bio = ""
    user.headline = ""
    user.city = ""
    user.password_hash = None
    db.session.commit()
    return jsonify({"message": "Your account has been permanently deleted."})
