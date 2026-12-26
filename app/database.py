"""SQLite database connection management, schema initialization, and seed data."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from flask import Flask, current_app, g

SEED_FAMILY_MEMBERS = [
    ("Amma", "అమ్మ", "Parent", "#861e18"),
    ("Nanna", "నాన్న", "Parent", "#4b6335"),
    ("Akka", "అక్క", "Member", "#b57c29"),
    ("Thammudu", "తమ్ముడు", "Member", "#563c2a"),
]

SEED_TASKS = [
    (
        "తులసి కోట & వరండా మొక్కలకు నీరు పోయడం (Water tulsi & verandah plants)",
        "Morning care for courtyard and verandah pots.",
        1,
        1,
        "shared",
        "medium",
        "completed",
        None,
    ),
    (
        "దోసె పిండి కోసం బియ్యం, మినప్పప్పు నానబెట్టడం (Soak rice & dal for dosa)",
        "Prepare batter ingredients before afternoon.",
        1,
        2,
        "shared",
        "high",
        "pending",
        None,
    ),
    (
        "రాగి బిందెలో త్రాగునీరు నింపడం (Refill copper drinking water pot)",
        "Keep fresh filtered water ready in the kitchen.",
        4,
        1,
        "shared",
        "medium",
        "pending",
        None,
    ),
    (
        "సాయంత్రం బట్టలు మడత పెట్టడం (Fold evening laundry)",
        "Collect and fold clothes from the verandah line.",
        3,
        3,
        "personal",
        "low",
        "pending",
        None,
    ),
]


def get_db_path(app: Flask | None = None) -> str:
    """Resolve the configured SQLite database file path."""
    target_app = app or current_app
    configured = target_app.config.get("DATABASE_PATH")
    if configured:
        return str(configured)
    return str(Path(target_app.instance_path) / "mana_illu.db")


def _connect(db_path: str) -> sqlite3.Connection:
    """Open a SQLite connection with foreign keys and Row factory enabled."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db() -> sqlite3.Connection:
    """Return a per-request SQLite connection, creating it if needed."""
    if "db" not in g:
        g.db = _connect(get_db_path())
    return g.db


def close_db(_exception: BaseException | None = None) -> None:
    """Close the per-request SQLite connection at teardown."""
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db(app: Flask) -> None:
    """Ensure SQLite schema exists and seed placeholder family data on first run."""
    db_path = Path(get_db_path(app))
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = _connect(str(db_path))
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS family_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL CHECK (length(trim(name)) > 0),
                name_te TEXT NOT NULL CHECK (length(trim(name_te)) > 0),
                role TEXT NOT NULL DEFAULT 'Member',
                color TEXT NOT NULL DEFAULT '#861e18',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL CHECK (length(trim(title)) > 0),
                description TEXT NOT NULL DEFAULT '',
                assigned_to INTEGER REFERENCES family_members(id) ON DELETE SET NULL,
                created_by INTEGER REFERENCES family_members(id) ON DELETE SET NULL,
                task_type TEXT NOT NULL DEFAULT 'shared'
                    CHECK (task_type IN ('shared', 'personal')),
                priority TEXT NOT NULL DEFAULT 'medium'
                    CHECK (priority IN ('low', 'medium', 'high')),
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'completed')),
                due_date TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                completed_at TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
            CREATE INDEX IF NOT EXISTS idx_tasks_assigned_to ON tasks(assigned_to);
            """
        )

        member_count = conn.execute("SELECT COUNT(*) FROM family_members").fetchone()[0]
        if member_count == 0:
            conn.executemany(
                """
                INSERT INTO family_members (name, name_te, role, color)
                VALUES (?, ?, ?, ?)
                """,
                SEED_FAMILY_MEMBERS,
            )

            # Seed sample household tasks only on initial database setup
            conn.executemany(
                """
                INSERT INTO tasks (
                    title, description, assigned_to, created_by,
                    task_type, priority, status, due_date, completed_at
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?,
                    CASE WHEN ? = 'completed' THEN CURRENT_TIMESTAMP ELSE NULL END
                )
                """,
                [(*row, row[6]) for row in SEED_TASKS],
            )

        conn.commit()
    finally:
        conn.close()


def init_app(app: Flask) -> None:
    """Register database teardown and initialize the SQLite database."""
    app.teardown_appcontext(close_db)
    init_db(app)


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    """Convert a sqlite3.Row to a plain dictionary."""
    if row is None:
        return None
    return dict(row)
