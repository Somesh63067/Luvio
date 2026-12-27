from pathlib import Path
from flask import Flask, send_from_directory
from app.config import Config
from app.extensions import cors, db, limiter
from app.middleware.error_handlers import register_error_handlers
from app.models import Interest

DEFAULT_INTERESTS = [
    ("Music", "arts", "bi-music-note-beamed"),
    ("Movies", "entertainment", "bi-film"),
    ("Sports", "active", "bi-trophy"),
    ("Travel", "lifestyle", "bi-airplane"),
    ("Technology", "career", "bi-cpu"),
    ("Food", "lifestyle", "bi-cup-hot"),
    ("Reading", "mind", "bi-book"),
    ("Fitness", "active", "bi-heart-pulse"),
    ("Art", "arts", "bi-palette"),
    ("Photography", "arts", "bi-camera"),
    ("Gaming", "entertainment", "bi-controller"),
    ("Nature", "active", "bi-tree"),
    ("Cooking", "lifestyle", "bi-egg-fried"),
    ("Dancing", "arts", "bi-stars"),
    ("Volunteering", "community", "bi-people-fill"),
    ("Pets", "lifestyle", "bi-suit-heart"),
]


def _seed_interests():
    existing = {i.name for i in Interest.query.all()}
    added = False
    for name, category, icon in DEFAULT_INTERESTS:
        if name not in existing:
            db.session.add(Interest(name=name, category=category, icon=icon))
            added = True
    if added:
        db.session.commit()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )
    limiter.init_app(app)
    register_error_handlers(app)

    from app.routes.health import health_bp
    from app.routes.auth import auth_bp
    from app.routes.profiles import profiles_bp
    from app.routes.discover import discover_bp
    from app.routes.chat import chat_bp
    from app.routes.safety import safety_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(profiles_bp, url_prefix="/api")
    app.register_blueprint(discover_bp, url_prefix="/api")
    app.register_blueprint(chat_bp, url_prefix="/api")
    app.register_blueprint(safety_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")

    @app.route("/uploads/<path:filename>")
    def serve_upload(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    with app.app_context():
        db.create_all()
        _seed_interests()

    return app
