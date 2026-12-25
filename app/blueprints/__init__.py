"""Blueprint registration for Mana Illu."""

from flask import Flask


def register_blueprints(app: Flask) -> None:
    """Register all active application blueprints."""
    from app.blueprints.dashboard import dashboard_bp

    app.register_blueprint(dashboard_bp)
