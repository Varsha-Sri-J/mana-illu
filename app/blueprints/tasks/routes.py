"""HTTP and JSON API routes for Mana Illu family task management."""

from __future__ import annotations

from flask import jsonify, redirect, render_template, request, url_for

from app.blueprints.tasks import tasks_bp
from app.blueprints.tasks.services import (
    ValidationError,
    create_task,
    delete_task,
    list_family_members,
    list_tasks,
    toggle_task,
    update_task,
)


def _wants_json() -> bool:
    """Return True if the request expects a JSON response."""
    if request.is_json:
        return True
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return True
    best = request.accept_mimetypes.best_match(["application/json", "text/html"])
    return best == "application/json" and (
        request.accept_mimetypes["application/json"]
        > request.accept_mimetypes["text/html"]
    )


def _extract_payload() -> dict:
    """Read JSON body or HTML form data as a plain dictionary."""
    if request.is_json:
        payload = request.get_json(silent=True)
        return payload if isinstance(payload, dict) else {}
    return request.form.to_dict()


@tasks_bp.route("/tasks", methods=["GET"])
def index():
    """Render the dedicated Family Task Manager page with optional filters."""
    status_filter = request.args.get("status", "all")
    assigned_filter = request.args.get("assigned_to", "all")
    type_filter = request.args.get("task_type", "all")

    try:
        tasks = list_tasks(
            assigned_to=assigned_filter,
            status=status_filter,
            task_type=type_filter,
        )
    except ValidationError:
        tasks = list_tasks()
        status_filter = "all"
        assigned_filter = "all"
        type_filter = "all"

    family_members = list_family_members()
    return render_template(
        "tasks/index.html",
        tasks=tasks,
        family_members=family_members,
        filters={
            "status": status_filter,
            "assigned_to": assigned_filter,
            "task_type": type_filter,
        },
    )


@tasks_bp.route("/tasks", methods=["POST"])
def create():
    """Create a new shared or personal family task."""
    payload = _extract_payload()
    try:
        task = create_task(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400

    if _wants_json():
        return jsonify({"task": task}), 201
    return redirect(url_for("tasks.index"))


@tasks_bp.route("/tasks/<int:task_id>", methods=["PUT"])
def edit(task_id: int):
    """Update an existing task's details."""
    payload = _extract_payload()
    try:
        updated = update_task(task_id, payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400

    if updated is None:
        return jsonify({"error": "పని కనుగొనబడలేదు — Task not found."}), 404
    return jsonify({"task": updated}), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def remove(task_id: int):
    """Delete a task permanently."""
    deleted = delete_task(task_id)
    if not deleted:
        return jsonify({"error": "పని కనుగొనబడలేదు — Task not found."}), 404
    return jsonify({"deleted_id": task_id}), 200


@tasks_bp.route("/tasks/<int:task_id>/toggle", methods=["PATCH"])
def toggle(task_id: int):
    """Toggle a task between pending and completed states."""
    updated = toggle_task(task_id)
    if updated is None:
        return jsonify({"error": "పని కనుగొనబడలేదు — Task not found."}), 404
    return jsonify({"task": updated}), 200


@tasks_bp.route("/api/tasks", methods=["GET"])
def api_list_tasks():
    """Return filtered tasks as JSON."""
    try:
        tasks = list_tasks(
            assigned_to=request.args.get("assigned_to"),
            status=request.args.get("status"),
            task_type=request.args.get("task_type"),
        )
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"tasks": tasks, "count": len(tasks)}), 200


@tasks_bp.route("/api/family", methods=["GET"])
def api_list_family():
    """Return all family member profiles as JSON."""
    members = list_family_members()
    return jsonify({"family_members": members, "count": len(members)}), 200
