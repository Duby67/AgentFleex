"""Regression coverage for local session handoffs."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/fleex-context/scripts/context.py"


class ContextTest(unittest.TestCase):
    def test_detached_save_preserves_the_note_from_another_commit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.git(directory, "init", "-q")
            self.git(directory, "config", "user.name", "Fixture")
            self.git(directory, "config", "user.email", "fixture@example.invalid")
            self.git(directory, "config", "commit.gpgsign", "false")
            self.git(directory, "commit", "-q", "--allow-empty", "-m", "first")
            first = self.git(directory, "rev-parse", "HEAD")
            self.git(directory, "commit", "-q", "--allow-empty", "-m", "second")
            second = self.git(directory, "rev-parse", "HEAD")

            self.git(directory, "checkout", "-q", "--detach", first)
            saved = self.run_context(directory, "save", "Original handoff")
            self.assertEqual(saved.returncode, 0, saved.stderr)
            # A second save at the same detached commit still works.
            updated = self.run_context(directory, "save", "Updated original handoff")
            self.assertEqual(updated.returncode, 0, updated.stderr)

            self.git(directory, "checkout", "-q", "--detach", second)
            rejected = self.run_context(directory, "save", "Other handoff")
            self.assertEqual(rejected.returncode, 1, rejected.stderr)
            self.assertIn("different detached HEAD commit", rejected.stderr)
            self.git(directory, "checkout", "-q", "--detach", first)
            loaded = self.run_context(directory, "load")
            self.assertEqual(loaded.returncode, 0, loaded.stderr)
            self.assertIn("Updated original handoff", loaded.stdout)
            self.assertNotIn("Other handoff", loaded.stdout)

    @staticmethod
    def git(directory: str, *args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=directory, encoding="utf-8").strip()

    @staticmethod
    def run_context(
        directory: str, action: str, brief: str = ""
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), action],
            cwd=directory,
            input=brief,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
