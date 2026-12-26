"""Application factory for Mana Illu."""

from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request

from config import CONFIG_MAP, INSTANCE_DIR
from app import database
from app.extensions import db


def create_app(config_name: str = "development", test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    load_dotenv()

    app = Flask(__name__, instance_path=str(INSTANCE_DIR))

    config_cls = CONFIG_MAP.get(config_name, CONFIG_MAP["development"])
    app.config.from_object(config_cls)
    if test_config:
        app.config.update(test_config)

    # Ensure the instance directory exists for the local SQLite database
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    # Initialize extensions and SQLite database
    db.init_app(app)
    database.init_app(app)

    # Register blueprints
    from app.blueprints import register_blueprints

    register_blueprints(app)

    @app.errorhandler(404)
    def handle_not_found(error):
        """Return JSON 404 for API or mutating task requests."""
        if (
            request.path.startswith("/api/")
            or request.method in {"PUT", "PATCH", "DELETE"}
            or request.is_json
        ):
            return jsonify({"error": "సమాచారం కనుగొనబడలేదు — Resource not found."}), 404
        return error

    @app.context_processor
    def inject_app_metadata():
        """Make shared app branding and local logo path available across templates."""
        local_logo = Path(app.static_folder or "") / "images" / "family-logo.jpg"
        logo_filename = (
            "images/family-logo.jpg"
            if local_logo.is_file()
            else "images/family-logo-default.svg"
        )
        return {
            "app_name": app.config["APP_NAME"],
            "app_name_telugu": app.config["APP_NAME_TELUGU"],
            "logo_filename": logo_filename,
        }

    return app
