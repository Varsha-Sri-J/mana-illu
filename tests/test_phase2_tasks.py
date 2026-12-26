"""Automated test suite for Phase 2: SQLite database and family task manager."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from app import create_app


class Phase2TaskManagerTests(unittest.TestCase):
    """Verify database initialization, task CRUD, filters, validation, and persistence."""

    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp_dir.name) / "test_mana_illu.db")
        self.app = create_app("development", test_config={"DATABASE_PATH": self.db_path})
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self._tmp_dir.cleanup()

    def test_app_initializes_db_and_seeds_four_family_profiles(self) -> None:
        self.assertTrue(os.path.exists(self.db_path))

        res = self.client.get("/api/family")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        members = data["family_members"]
        self.assertEqual(len(members), 4)
        self.assertEqual([m["name"] for m in members], ["Amma", "Nanna", "Akka", "Thammudu"])

    def test_dashboard_and_tasks_pages_render_successfully(self) -> None:
        for path in [
            "/",
            "/tasks",
            "/static/css/tasks.css",
            "/static/js/tasks.js",
            "/static/images/family-logo-default.svg",
        ]:
            with self.client.get(path) as res:
                self.assertEqual(res.status_code, 200, f"Expected 200 for {path}")

        dash_html = self.client.get("/").get_data(as_text=True)
        self.assertIn("ఇంటి పనులు", dash_html)
        self.assertIn("గదుల స్థితి", dash_html)
        self.assertIn("నేటి కార్యక్రమాలు", dash_html)

    def test_create_assign_shared_and_personal_tasks_and_persist_after_restart(self) -> None:
        # 1. Create a shared task assigned to member 2 (Nanna)
        res_shared = self.client.post(
            "/tasks",
            json={
                "title": "Buy fresh curry leaves from market",
                "description": "Two bunches before 6 PM",
                "assigned_to": 2,
                "created_by": 1,
                "task_type": "shared",
                "priority": "high",
                "due_date": "2026-12-27",
            },
        )
        self.assertEqual(res_shared.status_code, 201)
        shared_task = res_shared.get_json()["task"]
        self.assertEqual(shared_task["task_type"], "shared")
        self.assertEqual(shared_task["assignee_name"], "Nanna")
        self.assertEqual(shared_task["status"], "pending")

        # 2. Create a personal task assigned to member 3 (Akka)
        res_personal = self.client.post(
            "/tasks",
            json={
                "title": "Organize bookshelf",
                "assigned_to": 3,
                "created_by": 3,
                "task_type": "personal",
                "priority": "low",
            },
        )
        self.assertEqual(res_personal.status_code, 201)
        personal_task = res_personal.get_json()["task"]
        self.assertEqual(personal_task["task_type"], "personal")
        self.assertEqual(personal_task["assignee_name"], "Akka")

        # 3. Verify task appears on rendered dashboard
        dash_html = self.client.get("/").get_data(as_text=True)
        self.assertIn("Buy fresh curry leaves from market", dash_html)
        self.assertIn("Organize bookshelf", dash_html)

        # 4. Complete the shared task and verify completion persists across app restart
        toggle_res = self.client.patch(f"/tasks/{shared_task['id']}/toggle")
        self.assertEqual(toggle_res.status_code, 200)
        toggled = toggle_res.get_json()["task"]
        self.assertEqual(toggled["status"], "completed")
        self.assertIsNotNone(toggled["completed_at"])

        # Simulate restarting Flask with a fresh app instance pointing to the same SQLite DB
        restarted_app = create_app("development", test_config={"DATABASE_PATH": self.db_path})
        restarted_app.config["TESTING"] = True
        restarted_client = restarted_app.test_client()

        api_res = restarted_client.get("/api/tasks")
        self.assertEqual(api_res.status_code, 200)
        tasks_by_id = {t["id"]: t for t in api_res.get_json()["tasks"]}
        self.assertIn(shared_task["id"], tasks_by_id)
        self.assertEqual(tasks_by_id[shared_task["id"]]["status"], "completed")
        self.assertEqual(tasks_by_id[personal_task["id"]]["task_type"], "personal")

        # 5. Reopen the completed task back to pending
        reopen_res = restarted_client.patch(f"/tasks/{shared_task['id']}/toggle")
        self.assertEqual(reopen_res.status_code, 200)
        reopened = reopen_res.get_json()["task"]
        self.assertEqual(reopened["status"], "pending")
        self.assertIsNone(reopened["completed_at"])

    def test_edit_delete_and_filter_tasks(self) -> None:
        create_res = self.client.post(
            "/tasks",
            json={
                "title": "Clean verandah lamp",
                "assigned_to": 4,
                "task_type": "shared",
                "priority": "low",
            },
        )
        task_id = create_res.get_json()["task"]["id"]

        # Edit title, priority, assignee, and task_type
        edit_res = self.client.put(
            f"/tasks/{task_id}",
            json={
                "title": "Clean brass verandah lamp",
                "assigned_to": 1,
                "task_type": "personal",
                "priority": "high",
                "due_date": "2026-12-28",
            },
        )
        self.assertEqual(edit_res.status_code, 200)
        edited = edit_res.get_json()["task"]
        self.assertEqual(edited["title"], "Clean brass verandah lamp")
        self.assertEqual(edited["assignee_name"], "Amma")
        self.assertEqual(edited["task_type"], "personal")
        self.assertEqual(edited["priority"], "high")

        # Filter by family member and type
        filtered = self.client.get("/api/tasks?assigned_to=1&task_type=personal&status=pending")
        self.assertEqual(filtered.status_code, 200)
        titles = [t["title"] for t in filtered.get_json()["tasks"]]
        self.assertIn("Clean brass verandah lamp", titles)

        # Delete the task
        del_res = self.client.delete(f"/tasks/{task_id}")
        self.assertEqual(del_res.status_code, 200)
        self.assertEqual(del_res.get_json()["deleted_id"], task_id)

        # Verify deletion
        after_del = self.client.get("/api/tasks").get_json()["tasks"]
        self.assertFalse(any(t["id"] == task_id for t in after_del))

    def test_validation_and_invalid_ids_handled_safely(self) -> None:
        # Empty and whitespace-only titles rejected
        for bad_title in ["", "   ", None]:
            res = self.client.post("/tasks", json={"title": bad_title})
            self.assertEqual(res.status_code, 400)
            self.assertIn("error", res.get_json())

        # Invalid family member ID rejected
        bad_member = self.client.post(
            "/tasks",
            json={"title": "Valid title", "assigned_to": 9999},
        )
        self.assertEqual(bad_member.status_code, 400)

        # Invalid due date rejected
        bad_date = self.client.post(
            "/tasks",
            json={"title": "Valid title", "due_date": "26-12-2026"},
        )
        self.assertEqual(bad_date.status_code, 400)

        # Non-existent numeric and non-numeric task IDs return 404 JSON
        for method, path in [
            ("PUT", "/tasks/999999"),
            ("DELETE", "/tasks/999999"),
            ("PATCH", "/tasks/999999/toggle"),
            ("DELETE", "/tasks/not-an-id"),
        ]:
            res = self.client.open(path, method=method, json={"title": "Test"})
            self.assertEqual(res.status_code, 404)
            self.assertIn("error", res.get_json())

        # Form POST creation also works cleanly
        form_res = self.client.post(
            "/tasks",
            data={"title": "Form submitted task", "task_type": "shared", "priority": "medium"},
        )
        self.assertEqual(form_res.status_code, 302)


if __name__ == "__main__":
    unittest.main()
