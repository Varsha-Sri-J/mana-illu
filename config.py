"""Application configuration classes for Mana Illu."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


def _normalize_database_url(raw_url: str | None) -> str:
    """Return a SQLAlchemy-compatible database URI (SQLite default, PostgreSQL ready)."""
    if not raw_url:
        return f"sqlite:///{INSTANCE_DIR / 'mana_illu.db'}"
    # Support legacy postgres:// URLs from hosting providers if used later
    if raw_url.startswith("postgres://"):
        return raw_url.replace("postgres://", "postgresql+psycopg://", 1)
    return raw_url


class BaseConfig:
    """Shared defaults across all environments."""

    APP_NAME = "Mana Illu"
    APP_NAME_TELUGU = "మన ఇల్లు"
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-mana-illu-change-in-production")

    DATABASE_PATH = str(INSTANCE_DIR / "mana_illu.db")
    SQLALCHEMY_DATABASE_URI = _normalize_database_url(os.environ.get("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }


class DevelopmentConfig(BaseConfig):
    """Local development settings for home laptop testing."""

    DEBUG = True


class ProductionConfig(BaseConfig):
    """Production settings for permanently mounted living room host."""

    DEBUG = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}
