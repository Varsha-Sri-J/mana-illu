"""Entry point for running the Mana Illu Flask application."""

import os

from app import create_app

env_name = os.environ.get("FLASK_ENV", "development")
app = create_app(env_name)

if __name__ == "__main__":
    # Bind to 0.0.0.0 so phones/tablets on the home Wi-Fi can access the dashboard
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))
