"""SecureCloud Flask REST API.

Provides lightweight, secure REST API endpoints for the SecureCloud service.
Designed for containerized environments and AWS Lambda execution.
"""

import logging
import os
from typing import Any, Dict, Optional, Tuple

from flask import Flask, Response, jsonify


def configure_logging() -> None:
    """Configure structured application logging."""
    log_level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_name, logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def validate_environment(env: str) -> str:
    """Validate and normalize the deployment environment string."""
    allowed_envs = {"development", "staging", "production", "testing"}
    normalized = env.lower().strip()
    if normalized not in allowed_envs:
        return "development"
    return normalized


def create_app(test_config: Optional[Dict[str, Any]] = None) -> Flask:
    """Application factory for the SecureCloud Flask REST API.

    Args:
        test_config: Optional dictionary containing test configuration overrides.

    Returns:
        Configured Flask application instance.
    """
    configure_logging()
    logger = logging.getLogger(__name__)

    app = Flask(__name__)

    # Default application configurations from environment variables
    app_name = os.getenv("APP_NAME", "SecureCloud")
    app_version = os.getenv("APP_VERSION", "1.0.0")
    app_env = validate_environment(os.getenv("APP_ENV", "development"))
    flask_debug = os.getenv("FLASK_DEBUG", "false").lower() in ("true", "1", "yes")

    app.config.from_mapping(
        APP_NAME=app_name,
        APP_VERSION=app_version,
        APP_ENV=app_env,
        DEBUG=flask_debug if app_env != "production" else False,
        TESTING=False,
    )

    if test_config:
        app.config.update(test_config)

    logger.info(
        "Initializing %s in %s environment (v%s)",
        app.config["APP_NAME"],
        app.config["APP_ENV"],
        app.config["APP_VERSION"],
    )

    # --- Endpoints ---

    @app.route("/", methods=["GET"])
    def root() -> Tuple[Response, int]:
        """Return application metadata and status."""
        payload = {
            "application": app.config["APP_NAME"],
            "description": "SecureCloud lightweight REST API service",
            "version": app.config["APP_VERSION"],
            "status": "running",
        }
        return jsonify(payload), 200

    @app.route("/health", methods=["GET"])
    def health() -> Tuple[Response, int]:
        """Return the application health status."""
        payload = {
            "status": "healthy",
            "application": app.config["APP_NAME"],
        }
        return jsonify(payload), 200

    @app.route("/version", methods=["GET"])
    def version() -> Tuple[Response, int]:
        """Return the application version and environment information."""
        payload = {
            "application": app.config["APP_NAME"],
            "version": app.config["APP_VERSION"],
            "environment": app.config["APP_ENV"],
        }
        return jsonify(payload), 200

    # --- Error Handlers ---

    @app.errorhandler(404)
    def not_found(error: Any) -> Tuple[Response, int]:
        """Handle 404 Not Found with consistent JSON structure."""
        return jsonify({
            "error": "Not Found",
            "message": "The requested resource was not found on this server.",
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error: Any) -> Tuple[Response, int]:
        """Handle 405 Method Not Allowed with consistent JSON structure."""
        return jsonify({
            "error": "Method Not Allowed",
            "message": "The method is not allowed for the requested URL.",
        }), 405

    @app.errorhandler(500)
    def internal_server_error(error: Any) -> Tuple[Response, int]:
        """Handle 500 Internal Server Error without leaking internal stack traces."""
        logger.error("Internal Server Error encountered: %s", error)
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred on the server.",
        }), 500

    @app.errorhandler(Exception)
    def handle_unexpected_exception(error: Any) -> Tuple[Response, int]:
        """Catch-all error handler for unexpected exceptions."""
        logger.error("Unhandled exception encountered: %s", error, exc_info=True)
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred on the server.",
        }), 500

    return app


app = create_app()

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    # Enforce no debug mode in production
    is_debug = app.config.get("DEBUG", False) and app.config.get("APP_ENV") != "production"
    app.run(host=host, port=port, debug=is_debug)
