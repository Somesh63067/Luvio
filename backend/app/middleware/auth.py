from functools import wraps
from datetime import datetime, timezone
import jwt
from flask import current_app, g, jsonify, request
from app.extensions import db
from app.models import Profile


def create_access_token(user_id: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "role": role,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + current_app.config["JWT_ACCESS_EXPIRES"]).timestamp()),
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")


def create_reset_token(user_id: str, purpose: str = "reset") -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "type": purpose,
        "iat": int(now.timestamp()),
        "exp": int((now + current_app.config["JWT_RESET_EXPIRES"]).timestamp()),
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")


def decode_token(token: str) -> dict:
    # Support Supabase Auth JWT when configured
    sb_secret = current_app.config.get("SUPABASE_JWT_SECRET")
    if current_app.config.get("IS_SUPABASE_CONFIGURED") and sb_secret:
        try:
            return jwt.decode(
                token,
                sb_secret,
                algorithms=["HS256"],
                options={"verify_aud": False},
            )
        except jwt.PyJWTError:
            pass
    return jwt.decode(token, current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])


def _extract_token() -> str | None:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:].strip()
    # Allow token query param strictly for SSE EventSource endpoints
    if request.path.endswith("/stream"):
        token = request.args.get("token", "").strip()
        if token:
            return token
    return None


def _load_user_from_request(allow_suspended: bool = False):
    token = _extract_token()
    if not token:
        return None, (jsonify({"error": "Authentication required."}), 401)
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError:
        return None, (jsonify({"error": "Session expired. Please log in again."}), 401)
    except jwt.PyJWTError:
        return None, (jsonify({"error": "Invalid authentication token."}), 401)

    token_type = payload.get("type")
    if token_type and token_type != "access":
        return None, (jsonify({"error": "Invalid token type."}), 401)

    user_id = payload.get("sub")
    if not user_id:
        return None, (jsonify({"error": "Invalid authentication token."}), 401)

    user = db.session.get(Profile, user_id)
    if not user:
        return None, (jsonify({"error": "Account not found."}), 401)

    if user.account_status == "deleted":
        return None, (jsonify({"error": "This account has been deleted."}), 403)
    if not allow_suspended and user.account_status in ("suspended", "banned"):
        reason = user.suspension_reason or "Violation of community guidelines."
        return None, (
            jsonify({"error": f"Your account is {user.account_status}. Reason: {reason}"}),
            403,
        )
    return user, None


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user, err = _load_user_from_request()
        if err:
            return err
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user, err = _load_user_from_request()
        if err:
            return err
        if user.role != "admin":
            return jsonify({"error": "Administrator access required."}), 403
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper
