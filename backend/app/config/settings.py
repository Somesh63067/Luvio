import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BACKEND_DIR.parent

load_dotenv(BACKEND_DIR / ".env")
load_dotenv(ROOT_DIR / ".env")


def _normalize_db_url(raw_url: str) -> str:
    if raw_url.startswith("postgres://"):
        return raw_url.replace("postgres://", "postgresql://", 1)
    return raw_url


class Config:
    ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    SECRET_KEY = os.getenv("SECRET_KEY", "luvio-local-dev-secret-key-change-in-production")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    JWT_ACCESS_EXPIRES = timedelta(hours=int(os.getenv("JWT_ACCESS_HOURS", "24")))
    JWT_RESET_EXPIRES = timedelta(minutes=30)

    RAW_DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
    SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip()
    SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET", "").strip()
    SUPABASE_STORAGE_BUCKET_PROFILE_PHOTOS = os.getenv(
        "SUPABASE_STORAGE_BUCKET_PROFILE_PHOTOS", "profile-photos"
    )
    SUPABASE_STORAGE_BUCKET_CHAT_MEDIA = os.getenv(
        "SUPABASE_STORAGE_BUCKET_CHAT_MEDIA", "chat-media"
    )

    IS_SUPABASE_CONFIGURED = bool(SUPABASE_URL and SUPABASE_JWT_SECRET)
    IS_POSTGRES_CONFIGURED = bool(RAW_DATABASE_URL)

    if RAW_DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = _normalize_db_url(RAW_DATABASE_URL)
    else:
        db_dir = BACKEND_DIR / "instance"
        db_dir.mkdir(parents=True, exist_ok=True)
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{(db_dir / 'luvio.db').as_posix()}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = (
        {"pool_pre_ping": True} if RAW_DATABASE_URL else {"connect_args": {"check_same_thread": False}}
    )

    UPLOAD_FOLDER = str(BACKEND_DIR / os.getenv("UPLOAD_FOLDER", "uploads"))
    MAX_IMAGE_SIZE_MB = int(os.getenv("MAX_IMAGE_SIZE_MB", "5"))
    MAX_VIDEO_SIZE_MB = int(os.getenv("MAX_VIDEO_SIZE_MB", "25"))
    MAX_CONTENT_LENGTH = MAX_VIDEO_SIZE_MB * 1024 * 1024 + (1024 * 1024)

    CORS_ORIGINS = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if o.strip()
    ]

    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    RATELIMIT_DEFAULT = "300 per minute"
    RATELIMIT_ENABLED = True

    PAYMENT_MODE = os.getenv("PAYMENT_MODE", "test").lower()
    STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "").strip()
    ENABLE_GOOGLE_OAUTH = bool(SUPABASE_URL and os.getenv("ENABLE_GOOGLE_OAUTH", "false").lower() == "true")
    SMTP_CONFIGURED = bool(os.getenv("SMTP_HOST", "").strip())

    TURN_URL = os.getenv("TURN_URL", os.getenv("VITE_TURN_URL", "")).strip()
    TURN_USERNAME = os.getenv("TURN_USERNAME", os.getenv("VITE_TURN_USERNAME", "")).strip()
    TURN_CREDENTIAL = os.getenv("TURN_CREDENTIAL", os.getenv("VITE_TURN_CREDENTIAL", "")).strip()
    STUN_URLS = [
        u.strip()
        for u in os.getenv(
            "STUN_URLS",
            os.getenv("VITE_STUN_URLS", "stun:stun.l.google.com:19302,stun:stun1.l.google.com:19302"),
        ).split(",")
        if u.strip()
    ]

    DAILY_LIKE_LIMITS = {
        "free": 20,
        "plus": 100,
        "premium": 500,
    }


class TestConfig(Config):
    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    RATELIMIT_ENABLED = False
    RAW_DATABASE_URL = ""
    SUPABASE_URL = ""
    SUPABASE_JWT_SECRET = ""
    IS_SUPABASE_CONFIGURED = False
    IS_POSTGRES_CONFIGURED = False
    SECRET_KEY = "test-secret-key-for-pytest-only"
    JWT_SECRET_KEY = "test-jwt-secret-key-for-pytest-only"
