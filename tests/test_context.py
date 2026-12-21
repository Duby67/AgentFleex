"""Regression coverage for local session handoffs."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/fleex-context/scripts/context.py"


class ContextTest(unittest.TestCase):
    def test_only_three_actions_are_exposed(self) -> None:
        result = self.run_context(str(SCRIPT.parent), "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("{save,load,clear}", result.stdout)

    def reminder(self, directory: str, **fields: str) -> str:
        event = {"hook_event_name": "SessionStart", "source": "startup", "cwd": directory}
        plugin = SCRIPT.parents[3]
        hooks = json.loads((plugin / "hooks/hooks.json").read_bytes())["hooks"]
        handler = hooks["SessionStart"][0]["hooks"][0]
        key = "commandWindows" if os.name == "nt" else "command"
        command = shlex.split(handler[key])
        command[0] = sys.executable
        run = subprocess.run(
            [arg.replace("$PLUGIN_ROOT", str(plugin)) for arg in command],
            env={**os.environ, "PLUGIN_ROOT": str(plugin)},
            input=json.dumps(event | fields),
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        if not run.stdout:
            return ""
        result = json.loads(run.stdout)
        self.assertEqual(list(result), ["systemMessage"])
        self.assertNotIn("PRIVATE", run.stdout)
        return result["systemMessage"]

    def test_startup_is_local_read_only_and_only_for_new_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(self.reminder(directory), "")
            self.git(directory, "init", "-q")
            self.assertEqual(self.reminder(directory), "")
            self.git(
                directory,
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@example.org",
                "commit",
                "--no-gpg-sign",
                "-qm",
                "base",
                "--allow-empty",
            )
            run = self.run_context(directory, "save", "Label: Новая задача\nPRIVATE")
            self.assertEqual(run.returncode, 0, run.stderr)
            for source in ("resume", "compact", "fork", "clear"):
                self.assertEqual(self.reminder(directory, source=source), "")
            self.assertEqual(self.reminder(directory, agent_id="child"), "")
            self.assertEqual(self.reminder(directory, hook_event_name="SubagentStart"), "")
            note = Path(directory) / ".git/agentfleex-context.json"
            preview = note.with_suffix(".preview.json")
            before = (note.stat().st_mtime_ns, preview.stat().st_mtime_ns)
            message = self.reminder(directory)
            self.assertIn("Новая задача", message)
            self.assertIn("$fleex-context load", message)
            self.assertEqual(before, (note.stat().st_mtime_ns, preview.stat().st_mtime_ns))
            linked = str(Path(directory) / "linked")
            self.git(directory, "worktree", "add", "-q", "--detach", linked)
            self.assertEqual(self.reminder(linked), "")
            self.git(directory, "checkout", "-qb", "another")
            self.assertIn("another checkout", self.reminder(directory))
            self.assertNotIn("Новая задача", self.reminder(directory))
            self.assertNotEqual(self.run_context(directory, "load").returncode, 0)
            self.git(directory, "checkout", "-q", "-")
            # A replaced note must invalidate its predecessor's preview, even for broken JSON.
            note.write_bytes(b"PRIVATE")
            for data in (None, b"{", b"x" * 8193):
                if data is not None:
                    preview.write_bytes(data)
                self.assertEqual(
                    self.reminder(directory),
                    "Saved handoff available. Run $fleex-context load to review it.",
                )
            preview.unlink()
            self.assertIn("$fleex-context load", self.reminder(directory))
            self.assertEqual(self.run_context(directory, "clear").returncode, 0)
            self.assertEqual(self.reminder(directory), "")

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
            updated = self.run_context(directory, "save", "Label: Topic\nUpdated original handoff")
            self.assertEqual(updated.returncode, 0, updated.stderr)

            self.git(directory, "checkout", "-q", "--detach", second)
            self.assertIn("another checkout", self.reminder(directory))
            self.assertNotIn("Topic", self.reminder(directory))
            rejected = self.run_context(directory, "save", "Other handoff")
            self.assertEqual(rejected.returncode, 1, rejected.stderr)
            self.assertIn("different detached HEAD commit", rejected.stderr)
            self.git(directory, "checkout", "-q", "--detach", first)
            loaded = self.run_context(directory, "load")
            self.assertEqual(loaded.returncode, 0, loaded.stderr)
            self.assertIn("Updated original handoff", loaded.stdout)
            self.assertNotIn("Other handoff", loaded.stdout)
            self.assertEqual(self.run_context(directory, "clear").returncode, 0)
            self.assertFalse((Path(directory) / ".git/agentfleex-context.preview.json").exists())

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
