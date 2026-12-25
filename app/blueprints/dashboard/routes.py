"""Routes for the main Mana Illu family dashboard."""

from flask import render_template

from app.blueprints.dashboard import dashboard_bp
from app.blueprints.dashboard.placeholder_data import get_dashboard_context


@dashboard_bp.route("/")
def index():
    """Render the main living-room and mobile home dashboard."""
    context = get_dashboard_context()
    return render_template("dashboard/index.html", **context)
