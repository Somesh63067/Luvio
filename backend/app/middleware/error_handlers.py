from flask import jsonify
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):
    @app.after_request
    def add_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(self), microphone=(self), geolocation=()"
        return response

    @app.errorhandler(413)
    def request_entity_too_large(_err):
        return jsonify({"error": "Uploaded file exceeds the allowed size limit."}), 413

    @app.errorhandler(429)
    def rate_limit_exceeded(_err):
        return jsonify({"error": "Too many requests. Please slow down and try again."}), 429

    @app.errorhandler(HTTPException)
    def handle_http_exception(err):
        return jsonify({"error": err.description or "Request error."}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        if app.config.get("DEBUG") or app.config.get("TESTING"):
            app.logger.exception("Unhandled exception: %s", err)
        else:
            app.logger.error("Unhandled server error: %s", type(err).__name__)
        return jsonify({"error": "An unexpected server error occurred."}), 500
