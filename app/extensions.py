"""Flask extensions initialized without binding to a specific app instance."""

from flask_sqlalchemy import SQLAlchemy

# Shared SQLAlchemy instance for Phase 2+ models (SQLite now, PostgreSQL later)
db = SQLAlchemy()
