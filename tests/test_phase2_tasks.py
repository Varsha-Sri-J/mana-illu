"""Automated test suite for Phase 2: SQLite database and simplified family task noticeboard."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from app import create_app


class Phase2TaskManagerTests(unittest.TestCase):
    """Verify database initialization, simplified UI, CRUD, and persistence."""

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
        members = res.get_json()["family_members"]
        self.assertEqual(len(members), 4)
        self.assertEqual([m["name"] for m in members], ["Amma", "Nanna", "Akka", "Thammudu"])

    def test_dashboard_and_tasks_pages_use_simplified_noticeboard_ui(self) -> None:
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
        self.assertIn("నేటి మంచి మాట", dash_html)
        self.assertIn("నేటి కార్యక్రమాలు", dash_html)
        self.assertIn("ఇంటి పనులు", dash_html)
        self.assertIn("కుటుంబ ప్రకటనలు", dash_html)
        self.assertIn("col-schedule", dash_html)
        self.assertIn("col-tasks", dash_html)
        self.assertIn("col-notices", dash_html)
        # Sidebar Groceries link preserved, Grocery Reminders dashboard panel removed
        self.assertIn("కిరాణా జాబితా", dash_html)
        self.assertNotIn("Grocery Reminders", dash_html)
        self.assertNotIn("grocery-list", dash_html)
        self.assertNotIn("grocery-row", dash_html)
        self.assertNotIn("ESP32 నమూనా", dash_html)
        self.assertNotIn("rooms-grid", dash_html)
        self.assertNotIn("room-card", dash_html)
        self.assertNotIn("Master Bedroom", dash_html)
        self.assertNotIn("Puja Room", dash_html)

        for page_path in ["/", "/tasks"]:
            html = self.client.get(page_path).get_data(as_text=True)
            self.assertIn("ఏమి చేయాలి? — What needs to be done?", html)
            self.assertIn("+ కొత్త పని — Add Task", html)
            self.assertIn("js-task-menu-btn", html)
            self.assertIn("js-task-menu-dropdown", html)
            self.assertIn("సవరించు — Edit", html)
            self.assertIn("తొలగించు — Delete", html)
            self.assertIn("పనిని తొలగించాలా?", html)

        with self.client.get("/static/css/tasks.css") as css_res:
            css_text = css_res.get_data(as_text=True)
            self.assertIn("min-width: 0;", css_text)
            self.assertIn("word-break: normal;", css_text)
            self.assertIn("overflow-wrap: break-word;", css_text)
            self.assertNotIn("line-through", css_text)

            # Removed complicated controls must not appear on the visible UI
            self.assertNotIn("మరిన్ని ఎంపికలు", html)
            self.assertNotIn("More Options", html)
            self.assertNotIn("js-filter-member", html)
            self.assertNotIn("js-filter-status", html)
            self.assertNotIn("js-filter-type", html)
            self.assertNotIn("js-active-profile", html)
            self.assertNotIn('name="assigned_to"', html)
            self.assertNotIn('name="priority"', html)
            self.assertNotIn('name="due_date"', html)
            self.assertNotIn('name="task_type"', html)
            self.assertNotIn("ఉమ్మడి — Shared", html)
            self.assertNotIn("వ్యక్తిగత — Personal", html)

    def test_title_only_task_creation_uses_silent_defaults_and_persists(self) -> None:
        # 1. Create a task with ONLY its title
        res_en = self.client.post("/tasks", json={"title": "Get me some water."})
        self.assertEqual(res_en.status_code, 201)
        task_en = res_en.get_json()["task"]
        self.assertEqual(task_en["title"], "Get me some water.")
        self.assertEqual(task_en["original_title"], "Get me some water.")
        self.assertIsNone(task_en["assigned_to"])
        self.assertEqual(task_en["task_type"], "shared")
        self.assertEqual(task_en["priority"], "medium")
        self.assertEqual(task_en["status"], "pending")
        self.assertIsNone(task_en["due_date"])
        self.assertEqual(task_en["description"], "")

        # 2. Create short & long Telugu, English, and mixed tasks with ONLY title
        sample_titles = [
            "సాయంత్రం దీపం వెలిగించండి",
            "Pick up fresh coriander, curry leaves, and bananas from the evening market before dinner.",
            "వరండా మరియు తులసి కోట దగ్గర మొక్కలకు నీరు పోసి దీపం వెలిగించి ప్రసాదం సిద్ధం చేయండి.",
            "రాగి బిందె నింపడం — Refill the copper water pot and check the RO filter before bedtime.",
        ]
        for title in sample_titles:
            res = self.client.post("/tasks", json={"title": title})
            self.assertEqual(res.status_code, 201)
            self.assertEqual(res.get_json()["task"]["title"], title)

        # 3. Verify all short & long descriptions appear intact on / and /tasks
        for path in ["/", "/tasks"]:
            html = self.client.get(path).get_data(as_text=True)
            self.assertIn("Get me some water.", html)
            for title in sample_titles:
                self.assertIn(title, html)

        # 4. Complete a task and verify completion persists across app restart
        toggle_res = self.client.patch(f"/tasks/{task_en['id']}/toggle")
        self.assertEqual(toggle_res.status_code, 200)
        self.assertEqual(toggle_res.get_json()["task"]["status"], "completed")
        self.assertIsNotNone(toggle_res.get_json()["task"]["completed_at"])

        restarted_app = create_app("development", test_config={"DATABASE_PATH": self.db_path})
        restarted_app.config["TESTING"] = True
        restarted_client = restarted_app.test_client()

        api_res = restarted_client.get("/api/tasks")
        self.assertEqual(api_res.status_code, 200)
        tasks_by_id = {t["id"]: t for t in api_res.get_json()["tasks"]}
        self.assertIn(task_en["id"], tasks_by_id)
        self.assertEqual(tasks_by_id[task_en["id"]]["status"], "completed")

        # 5. Reopen task back to pending
        reopen_res = restarted_client.patch(f"/tasks/{task_en['id']}/toggle")
        self.assertEqual(reopen_res.status_code, 200)
        self.assertEqual(reopen_res.get_json()["task"]["status"], "pending")
        self.assertIsNone(reopen_res.get_json()["task"]["completed_at"])

    def test_edit_and_delete_task_preserve_backend_integrity(self) -> None:
        create_res = self.client.post("/tasks", json={"title": "Clean verandah lamp"})
        task_id = create_res.get_json()["task"]["id"]

        edit_res = self.client.put(
            f"/tasks/{task_id}",
            json={"title": "Clean brass verandah lamp"},
        )
        self.assertEqual(edit_res.status_code, 200)
        edited = edit_res.get_json()["task"]
        self.assertEqual(edited["title"], "Clean brass verandah lamp")
        self.assertEqual(edited["task_type"], "shared")
        self.assertEqual(edited["priority"], "medium")

        del_res = self.client.delete(f"/tasks/{task_id}")
        self.assertEqual(del_res.status_code, 200)
        self.assertEqual(del_res.get_json()["deleted_id"], task_id)

        after_del = self.client.get("/api/tasks").get_json()["tasks"]
        self.assertFalse(any(t["id"] == task_id for t in after_del))

    def test_validation_and_invalid_ids_handled_safely(self) -> None:
        for bad_title in ["", "   ", None]:
            res = self.client.post("/tasks", json={"title": bad_title})
            self.assertEqual(res.status_code, 400)
            self.assertIn("error", res.get_json())

        for method, path in [
            ("PUT", "/tasks/999999"),
            ("DELETE", "/tasks/999999"),
            ("PATCH", "/tasks/999999/toggle"),
            ("DELETE", "/tasks/not-an-id"),
        ]:
            res = self.client.open(path, method=method, json={"title": "Test"})
            self.assertEqual(res.status_code, 404)
            self.assertIn("error", res.get_json())

        form_res = self.client.post("/tasks", data={"title": "Form submitted task"})
        self.assertEqual(form_res.status_code, 302)


if __name__ == "__main__":
    unittest.main()
