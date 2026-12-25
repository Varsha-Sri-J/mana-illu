"""Application factory for Mana Illu."""

from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from config import CONFIG_MAP, INSTANCE_DIR
from app.extensions import db


def create_app(config_name: str = "development") -> Flask:
    """Create and configure the Flask application instance."""
    load_dotenv()

    app = Flask(__name__, instance_path=str(INSTANCE_DIR))

    config_cls = CONFIG_MAP.get(config_name, CONFIG_MAP["development"])
    app.config.from_object(config_cls)

    # Ensure the instance directory exists for the local SQLite database
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    from app.blueprints import register_blueprints

    register_blueprints(app)

    @app.context_processor
    def inject_app_metadata():
        """Make shared app branding available across all Jinja templates."""
        return {
            "app_name": app.config["APP_NAME"],
            "app_name_telugu": app.config["APP_NAME_TELUGU"],
        }

    return app
