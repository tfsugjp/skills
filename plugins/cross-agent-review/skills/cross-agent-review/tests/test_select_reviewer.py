"""Tests for selecting the reviewer without invoking either agent."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "select_reviewer.py"
POWERSHELL_SCRIPT = SCRIPT.with_suffix(".ps1")
PWSH = shutil.which("pwsh")
MARKER_NAMES = (
    "CLAUDECODE",
    "CODEX_THREAD_ID",
    "DOTFILES_CODEX_FROM_CLAUDE",
    "CROSS_AGENT_REVIEW_MODE",
)


class SelectReviewerTests(unittest.TestCase):
    def run_selector(
        self, markers: dict[str, str], powershell: bool = False
    ) -> subprocess.CompletedProcess[str]:
        environment = os.environ.copy()
        for key in MARKER_NAMES:
            environment.pop(key, None)
        environment.update(markers)
        return subprocess.run(
            [PWSH, "-NoProfile", "-NonInteractive", "-File", str(POWERSHELL_SCRIPT)]
            if powershell
            else [sys.executable, str(SCRIPT)],
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_selects_codex_for_claude(self):
        result = self.run_selector({"CLAUDECODE": "1"})
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "codex\n", ""))

    def test_selects_claude_for_codex(self):
        result = self.run_selector({"CODEX_THREAD_ID": "test-thread"})
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "claude\n", ""))

    def test_rejects_unknown_or_ambiguous_sessions(self):
        for markers in (
            {},
            {"CLAUDECODE": "1", "CODEX_THREAD_ID": "test-thread"},
            {"CLAUDECODE": "unexpected"},
            {"CODEX_THREAD_ID": "  "},
        ):
            with self.subTest(markers=markers):
                result = self.run_selector(markers)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("active agent" if markers.get("CLAUDECODE") else "reviewer", result.stderr)

    def test_rejects_nested_codex_review(self):
        result = self.run_selector({"CODEX_THREAD_ID": "test-thread", "DOTFILES_CODEX_FROM_CLAUDE": "1"})
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Nested reviews", result.stderr)

    def test_rejects_generic_review_session(self):
        result = self.run_selector({"CLAUDECODE": "1", "CROSS_AGENT_REVIEW_MODE": " 1 "})
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Nested reviews", result.stderr)

    @unittest.skipUnless(PWSH, "PowerShell 7 is unavailable")
    def test_powershell_matches_python(self):
        for markers in (
            {},
            {"CLAUDECODE": "1"},
            {"CODEX_THREAD_ID": "thread"},
            {"CLAUDECODE": " 1 ", "CODEX_THREAD_ID": "thread"},
            {"CLAUDECODE": "unexpected"},
            {"CODEX_THREAD_ID": "  "},
            {"CODEX_THREAD_ID": "thread", "DOTFILES_CODEX_FROM_CLAUDE": "1"},
            {"CLAUDECODE": "1", "CROSS_AGENT_REVIEW_MODE": "1"},
        ):
            with self.subTest(markers=markers):
                python = self.run_selector(markers)
                powershell = self.run_selector(markers, powershell=True)
                self.assertEqual(
                    (powershell.returncode, powershell.stdout, powershell.stderr),
                    (python.returncode, python.stdout, python.stderr),
                )


if __name__ == "__main__":
    unittest.main()
