"""Offline behavior checks for the creation planner and its distributed copies."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = Path(__file__).resolve().parents[1] / "scripts/plan_creation.py"
spec = importlib.util.spec_from_file_location("plan_creation", SCRIPT)
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)


def github():
    return {
        "service": "github",
        "identity": {"login": "developer", "verified": True, "assignable": True},
        "owner": {"type": "organization", "login": "team"},
        "field_owner": {"type": "organization", "login": "team"},
        "field_source": "organization",
        "start": "2026-12-18",
        "items": [{"id": "task", "hours": 8, "issue_type": "Task",
                   "fields": ["Start date", "Target date"]}],
    }


class CreationTests(unittest.TestCase):
    def test_assigns_self_to_each_item_and_preserves_template(self):
        data = github()
        data["items"][0]["assignees"] = ["reviewer", "Developer"]
        data["items"].append(dict(data["items"][0], id="other"))
        result = planner.plan(data)["items"]
        self.assertEqual(result["task"]["assignees"], ["reviewer", "Developer"])
        self.assertEqual(result["other"]["assignees"], ["reviewer", "Developer"])
        self.assertIsNone(result["task"]["write_dates"])

    def test_explicit_assignment_overrides_default(self):
        data = github()
        data["identity"]["assignable"] = False
        data["items"][0].update(assigned_to="other", assigned_to_verified=True)
        self.assertEqual(planner.plan(data)["items"]["task"]["assignees"], ["other"])
        data["items"][0]["assigned_to_verified"] = False
        with self.assertRaises(ValueError):
            planner.plan(data)

    def test_identity_failure_and_azure_upn(self):
        for identity in ({"verified": False}, {"verified": True, "login": "developer", "assignable": False}):
            data = github()
            data["identity"] = identity
            with self.assertRaises(ValueError):
                planner.plan(data)
        data = {"service": "azure", "identity": {"upn": "developer@example.com", "verified": True,
                "assignable": True}, "start": "2026-12-18",
                "items": [{"id": "task", "hours": 4, "fields": list(planner.AZURE_DATES)}]}
        task = planner.plan(data)["items"]["task"]
        self.assertEqual(task["assignees"], ["developer@example.com"])
        self.assertEqual(task["days"], 0.5)
        data["identity"]["upn"] = "developer"
        with self.assertRaises(ValueError):
            planner.plan(data)

    def test_fields_require_both_matching_owner_and_type(self):
        for change in ("owner", "type", "field", "personal"):
            data = github()
            if change == "owner":
                data["field_owner"]["login"] = "different"
            elif change == "type":
                del data["items"][0]["issue_type"]
            elif change == "field":
                data["items"][0]["fields"] = ["Start date"]
            else:
                data["owner"]["type"] = data["field_owner"]["type"] = "user"
            task = planner.plan(data)["items"]["task"]
            self.assertIsNone(task["proposed_dates"], change)
            self.assertTrue(task["warnings"], change)
        data = github()
        data["owner"] = data["field_owner"] = {"type": "user", "login": "Developer"}
        data["field_source"] = "user"
        self.assertIsNotNone(planner.plan(data)["items"]["task"]["proposed_dates"])

    def test_repository_scoped_fields_for_collaborator(self):
        data = github()
        data["owner"] = data["field_owner"] = {"type": "user", "login": "owner"}
        del data["field_source"]
        self.assertIsNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        data["field_source"] = "user"
        self.assertIsNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        data["field_source"] = "repository"
        self.assertIsNotNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        data["field_owner"] = {"type": "user", "login": "developer"}
        self.assertIsNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        data["field_source"] = "issue_ui"
        self.assertIsNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        data["field_owner"] = {"type": "user", "login": "owner"}
        self.assertIsNotNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        del data["items"][0]["issue_type"]
        self.assertIsNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        data = github()
        data["field_source"] = "user"
        self.assertIsNone(planner.plan(data)["items"]["task"]["proposed_dates"])
        data["field_source"] = "unknown"
        self.assertIsNone(planner.plan(data)["items"]["task"]["proposed_dates"])

    def test_rollup_dependencies_holidays_and_capacity(self):
        data = github()
        data.update(holidays=["2026-12-21"], hours_per_day=4)
        prototype = data["items"][0]
        data["items"] = [
            dict(prototype, id="parent", hours=0),
            dict(prototype, id="first", parent="parent", hours=4),
            dict(prototype, id="second", parent="parent", hours=6, depends_on=["first"]),
            dict(prototype, id="last", hours=2, depends_on=["parent"]),
        ]
        result = planner.plan(data)["items"]
        self.assertEqual(result["parent"]["hours"], 10)
        self.assertEqual(result["parent"]["days"], 2.5)
        self.assertEqual(result["parent"]["proposed_dates"], {"start": "2026-12-18", "target": "2026-12-23"})
        self.assertEqual(result["last"]["proposed_dates"], {"start": "2026-12-23", "target": "2026-12-23"})

    def test_cycles_and_double_counting_rejected(self):
        data = github()
        item = data["items"][0]
        for rows in ([dict(item, parent="task")],
                     [dict(item, depends_on=["other"]), dict(item, id="other", depends_on=["task"])],
                     [item, dict(item, id="child", parent="task")]):
            data["items"] = rows
            with self.assertRaises(ValueError):
                planner.plan(data)

    def test_only_approved_dates_written_and_readback_checked(self):
        data = github()
        dates = {"start": "2026-12-22", "target": "2026-12-23"}
        data["approved"] = {"task": dates}
        result = planner.plan(data)
        self.assertEqual(result["items"]["task"]["write_dates"], dates)
        observed = {"task": {"assignees": ["Developer"], **dates}}
        self.assertEqual(planner.compare(result, observed), [])
        observed["task"]["target"] = "2026-12-24"
        self.assertEqual(planner.compare(result, observed), ["task: target differs."])
        self.assertTrue(planner.compare(result, {}))
        data["items"][0]["fields"] = []
        with self.assertRaises(ValueError):
            planner.plan(data)
        data.pop("approved")
        result = planner.plan(data)
        self.assertEqual(planner.compare(result, {"task": {"assignees": ["developer"]}}), [])
        self.assertEqual(
            planner.compare(result, {"task": {"assignees": ["developer"], "start": "2026-12-18"}}),
            ["task: unapproved start is present."],
        )

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            readback = Path(directory) / "readback.json"
            source.write_text(json.dumps(github()), encoding="utf-8")
            readback.write_text("{}", encoding="utf-8")
            command = [sys.executable, str(SCRIPT), "--input", str(source)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(command + ["--readback", str(readback)], capture_output=True).returncode, 1)
            source.write_text("{}", encoding="utf-8")
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)

    def test_distributed_copies_match(self):
        for relative in ("plugins/azure-devops-toolkit/skills/azure-devops-boards/scripts",
                         ".github/skills/azure-devops-boards/scripts"):
            self.assertEqual(SCRIPT.read_bytes(), (ROOT / relative / SCRIPT.name).read_bytes())


if __name__ == "__main__":
    unittest.main()
