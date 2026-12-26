"""Database query and validation services for family members and tasks."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from app.database import get_db, row_to_dict

VALID_TASK_TYPES = ("shared", "personal")
VALID_PRIORITIES = ("low", "medium", "high")
VALID_STATUSES = ("pending", "completed")

_TASK_SELECT_SQL = """
    SELECT
        t.id,
        t.title,
        t.description,
        t.assigned_to,
        t.created_by,
        t.task_type,
        t.priority,
        t.status,
        t.due_date,
        t.created_at,
        t.completed_at,
        assignee.name AS assignee_name,
        assignee.name_te AS assignee_name_te,
        assignee.color AS assignee_color,
        creator.name AS creator_name,
        creator.name_te AS creator_name_te
    FROM tasks t
    LEFT JOIN family_members assignee ON t.assigned_to = assignee.id
    LEFT JOIN family_members creator ON t.created_by = creator.id
"""


class ValidationError(ValueError):
    """Raised when user-supplied task or filter input fails validation."""


def list_family_members() -> list[dict[str, Any]]:
    """Return all family member profiles ordered by ID."""
    rows = (
        get_db()
        .execute(
            """
            SELECT id, name, name_te, role, color, created_at
            FROM family_members
            ORDER BY id ASC
            """
        )
        .fetchall()
    )
    return [dict(row) for row in rows]


def member_exists(member_id: int) -> bool:
    """Return True if a family member ID exists in the database."""
    row = (
        get_db()
        .execute("SELECT 1 FROM family_members WHERE id = ?", (member_id,))
        .fetchone()
    )
    return row is not None


def _parse_optional_member_id(raw_value: Any, field_name: str) -> int | None:
    """Parse and verify an optional family member foreign key."""
    if raw_value in (None, "", "null"):
        return None
    try:
        member_id = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"చెల్లని {field_name} ఐడి — Invalid {field_name} ID.") from exc

    if member_id <= 0 or not member_exists(member_id):
        raise ValidationError(
            "ఎంచుకున్న కుటుంబ సభ్యుడు కనుగొనబడలేదు — Selected family member does not exist."
        )
    return member_id


def _parse_optional_due_date(raw_value: Any) -> str | None:
    """Validate an optional YYYY-MM-DD due date string."""
    if raw_value in (None, ""):
        return None
    value = str(raw_value).strip()
    if not value:
        return None
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise ValidationError(
            "తేదీ YYYY-MM-DD ఆకృతిలో ఉండాలి — Due date must be in YYYY-MM-DD format."
        ) from exc
    return value


def preserve_custom_task_text(raw_text: str) -> str:
    """Preserve user-entered Telugu, English, or mixed text as-is.

    Future automatic translation hooks can enrich display variants here without
    altering the user's original stored input.
    """
    return raw_text.strip()


def validate_task_payload(data: dict[str, Any], *, partial: bool = False) -> dict[str, Any]:
    """Validate and normalize incoming task creation or update fields."""
    if not isinstance(data, dict):
        raise ValidationError("చెల్లని అభ్యర్థన — Invalid request payload.")

    cleaned: dict[str, Any] = {}

    if not partial or "title" in data:
        raw_title = data.get("title")
        title = preserve_custom_task_text(str(raw_title)) if raw_title is not None else ""
        if not title:
            raise ValidationError(
                "దయచేసి పని వివరాలు రాయండి — Task description cannot be empty."
            )
        if len(title) > 200:
            raise ValidationError(
                "పని వివరాలు 200 అక్షరాలకు మించకూడదు — Task description must be 200 characters or fewer."
            )
        cleaned["title"] = title

    if not partial or "description" in data:
        raw_desc = data.get("description")
        cleaned["description"] = (
            preserve_custom_task_text(str(raw_desc)) if raw_desc is not None else ""
        )

    if not partial or "task_type" in data:
        task_type = str(data.get("task_type") or "shared").strip().lower()
        if task_type not in VALID_TASK_TYPES:
            raise ValidationError(
                "పని రకం 'shared' లేదా 'personal' అయి ఉండాలి — Task type must be 'shared' or 'personal'."
            )
        cleaned["task_type"] = task_type

    if not partial or "priority" in data:
        priority = str(data.get("priority") or "medium").strip().lower()
        if priority not in VALID_PRIORITIES:
            raise ValidationError(
                "ప్రాధాన్యత 'low', 'medium', లేదా 'high' అయి ఉండాలి — Priority must be 'low', 'medium', or 'high'."
            )
        cleaned["priority"] = priority

    if "status" in data:
        status = str(data.get("status") or "").strip().lower()
        if status not in VALID_STATUSES:
            raise ValidationError(
                "స్థితి 'pending' లేదా 'completed' అయి ఉండాలి — Status must be 'pending' or 'completed'."
            )
        cleaned["status"] = status
    elif not partial:
        cleaned["status"] = "pending"

    if not partial or "assigned_to" in data:
        cleaned["assigned_to"] = _parse_optional_member_id(
            data.get("assigned_to"), "assigned_to"
        )

    if not partial or "created_by" in data:
        cleaned["created_by"] = _parse_optional_member_id(
            data.get("created_by"), "created_by"
        )

    if not partial or "due_date" in data:
        cleaned["due_date"] = _parse_optional_due_date(data.get("due_date"))

    return cleaned


def list_tasks(
    *,
    assigned_to: str | int | None = None,
    status: str | None = None,
    task_type: str | None = None,
) -> list[dict[str, Any]]:
    """Query tasks using optional parameterized filters."""
    clauses: list[str] = []
    params: list[Any] = []

    if status not in (None, "", "all"):
        normalized_status = str(status).strip().lower()
        if normalized_status not in VALID_STATUSES:
            raise ValidationError("చెల్లని స్థితి వడపోత — Invalid status filter.")
        clauses.append("t.status = ?")
        params.append(normalized_status)

    if task_type not in (None, "", "all"):
        normalized_type = str(task_type).strip().lower()
        if normalized_type not in VALID_TASK_TYPES:
            raise ValidationError("చెల్లని పని రకం వడపోత — Invalid task type filter.")
        clauses.append("t.task_type = ?")
        params.append(normalized_type)

    if assigned_to not in (None, "", "all"):
        if str(assigned_to).strip().lower() == "unassigned":
            clauses.append("t.assigned_to IS NULL")
        else:
            try:
                member_id = int(assigned_to)
            except (TypeError, ValueError) as exc:
                raise ValidationError(
                    "చెల్లని కుటుంబ సభ్యుని వడపోత — Invalid family member filter."
                ) from exc
            clauses.append("t.assigned_to = ?")
            params.append(member_id)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_sql = """
        ORDER BY
            CASE WHEN t.status = 'pending' THEN 0 ELSE 1 END ASC,
            CASE t.priority
                WHEN 'high' THEN 0
                WHEN 'medium' THEN 1
                ELSE 2
            END ASC,
            CASE WHEN t.due_date IS NULL OR t.due_date = '' THEN 1 ELSE 0 END ASC,
            t.due_date ASC,
            t.id DESC
    """
    rows = get_db().execute(f"{_TASK_SELECT_SQL} {where_sql} {order_sql}", params).fetchall()
    return [_enrich_task(row) for row in rows]


def get_task(task_id: int) -> dict[str, Any] | None:
    """Return a single enriched task dictionary by ID, or None if missing."""
    row = (
        get_db()
        .execute(f"{_TASK_SELECT_SQL} WHERE t.id = ?", (task_id,))
        .fetchone()
    )
    task = row_to_dict(row)
    if task is not None:
        task["original_title"] = task["title"]
        task["translation_ready"] = True
    return task


def _enrich_task(row: Any) -> dict[str, Any]:
    """Attach non-breaking translation-ready metadata to a task row dictionary."""
    item = dict(row)
    item["original_title"] = item["title"]
    item["translation_ready"] = True
    return item


def create_task(data: dict[str, Any]) -> dict[str, Any]:
    """Validate and insert a new task, returning the created record."""
    cleaned = validate_task_payload(data, partial=False)
    conn = get_db()
    cursor = conn.execute(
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
        (
            cleaned["title"],
            cleaned["description"],
            cleaned["assigned_to"],
            cleaned["created_by"],
            cleaned["task_type"],
            cleaned["priority"],
            cleaned["status"],
            cleaned["due_date"],
            cleaned["status"],
        ),
    )
    conn.commit()
    created = get_task(int(cursor.lastrowid))
    assert created is not None
    return created


def update_task(task_id: int, data: dict[str, Any]) -> dict[str, Any] | None:
    """Update an existing task by ID, returning None if it does not exist."""
    existing = get_task(task_id)
    if existing is None:
        return None

    cleaned = validate_task_payload(data, partial=True)
    if not cleaned:
        return existing

    merged = {
        "title": cleaned.get("title", existing["title"]),
        "description": cleaned.get("description", existing["description"]),
        "assigned_to": cleaned.get("assigned_to", existing["assigned_to"]),
        "created_by": cleaned.get("created_by", existing["created_by"]),
        "task_type": cleaned.get("task_type", existing["task_type"]),
        "priority": cleaned.get("priority", existing["priority"]),
        "status": cleaned.get("status", existing["status"]),
        "due_date": cleaned.get("due_date", existing["due_date"]),
    }

    conn = get_db()
    conn.execute(
        """
        UPDATE tasks
        SET
            title = ?,
            description = ?,
            assigned_to = ?,
            created_by = ?,
            task_type = ?,
            priority = ?,
            status = ?,
            due_date = ?,
            completed_at = CASE
                WHEN ? = 'completed' AND completed_at IS NULL THEN CURRENT_TIMESTAMP
                WHEN ? = 'pending' THEN NULL
                ELSE completed_at
            END
        WHERE id = ?
        """,
        (
            merged["title"],
            merged["description"],
            merged["assigned_to"],
            merged["created_by"],
            merged["task_type"],
            merged["priority"],
            merged["status"],
            merged["due_date"],
            merged["status"],
            merged["status"],
            task_id,
        ),
    )
    conn.commit()
    return get_task(task_id)


def toggle_task(task_id: int) -> dict[str, Any] | None:
    """Toggle a task between pending and completed states."""
    existing = get_task(task_id)
    if existing is None:
        return None

    next_status = "completed" if existing["status"] == "pending" else "pending"
    conn = get_db()
    conn.execute(
        """
        UPDATE tasks
        SET
            status = ?,
            completed_at = CASE WHEN ? = 'completed' THEN CURRENT_TIMESTAMP ELSE NULL END
        WHERE id = ?
        """,
        (next_status, next_status, task_id),
    )
    conn.commit()
    return get_task(task_id)


def delete_task(task_id: int) -> bool:
    """Delete a task by ID. Returns True if a row was removed."""
    conn = get_db()
    cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return cursor.rowcount > 0
