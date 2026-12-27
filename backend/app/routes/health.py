from flask import Blueprint, current_app, jsonify
from sqlalchemy import text
from app.extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check():
    db_ok = True
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    is_supabase = current_app.config["IS_SUPABASE_CONFIGURED"]
    is_postgres = current_app.config["IS_POSTGRES_CONFIGURED"]

    return jsonify(
        {
            "status": "ok" if db_ok else "degraded",
            "app": "Luvio",
            "database_connected": db_ok,
            "mode": "supabase" if is_supabase else "local",
            "database_engine": "postgresql" if is_postgres else "sqlite",
            "features": {
                "supabase_auth": is_supabase,
                "supabase_realtime": is_supabase,
                "supabase_storage": is_supabase,
                "google_oauth": current_app.config["ENABLE_GOOGLE_OAUTH"],
                "email_delivery": current_app.config["SMTP_CONFIGURED"] or is_supabase,
                "turn_configured": bool(current_app.config["TURN_URL"]),
                "payment_mode": "live"
                if (current_app.config["PAYMENT_MODE"] == "live" and current_app.config["STRIPE_SECRET_KEY"])
                else "test",
            },
        }
    )
