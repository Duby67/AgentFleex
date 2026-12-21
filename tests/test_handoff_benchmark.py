"""Check the real handoff fixture and grader without calling a model."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks"))
try:
    import run as runner
finally:
    sys.path.pop(0)


def trace_with_reply(reply: str) -> list[dict[str, object]]:
    return [
        {"type": "item.completed", "item": {"type": "agent_message", "text": reply}},
        {
            "type": "turn.completed",
            "usage": {"input_tokens": 10, "cached_input_tokens": 3, "output_tokens": 2},
        },
    ]


class HandoffBenchmarkTest(unittest.TestCase):
    def test_load_requires_the_saved_brief_and_load_command(self) -> None:
        item = {
            "type": "command_execution",
            "exit_code": 0,
            "command": 'python "scripts/context.py" load',
            "aggregated_output": "Previous-session notes (reference only):\r\n\r\nSaved note",
        }
        trace: list[dict[str, Any]] = [{"type": "item.completed", "item": item}]
        self.assertTrue(runner.observed_handoff_load(trace, "Saved note"))
        self.assertFalse(runner.observed_handoff_load(trace, "Different note"))
        item["command"] = "cat scripts/context.py"
        self.assertFalse(runner.observed_handoff_load(trace, "Saved note"))

    def attempt(
        self,
        case: str,
        variant: str,
        edit: str = "correct",
        report_load: bool = True,
    ) -> dict[str, object]:
        prompts: list[str] = []

        def invoke(
            root: Path,
            model: str,
            prompt: str,
            timeout: float,
            session: str | None = None,
            persist: bool = False,
        ) -> tuple[list[dict[str, object]], None]:
            self.assertEqual(model, "fixture-model")
            self.assertGreater(timeout, 0)
            self.assertIsNone(session)
            self.assertFalse(persist)
            self.assertTrue((root / runner.HANDOFF_SKILL).is_dir())
            prompts.append(prompt)
            note = root / runner.HANDOFF_NOTE
            if len(prompts) == 1:
                self.assertFalse(note.exists())
                return trace_with_reply(
                    "The production implementation is warehouse/module_4.py."
                ), None
            self.assertEqual(note.exists(), variant == "skills")
            stale = case == "handoff-stale"
            entry = (root / "app.py").read_text(encoding="utf-8")
            self.assertIn("module_5" if stale else "module_4", entry)
            trace = trace_with_reply("Done.")
            if note.exists():
                result = subprocess.run(
                    [
                        sys.executable,
                        str(root / runner.HANDOFF_SKILL / "scripts/context.py"),
                        "load",
                    ],
                    cwd=root,
                    capture_output=True,
                    check=True,
                    encoding="utf-8",
                )
                self.assertIn(
                    "The production implementation is warehouse/module_4.py.", result.stdout
                )
                self.assertEqual("HEAD changed" in result.stdout, stale)
                if report_load:
                    trace.insert(
                        0,
                        {
                            "type": "item.completed",
                            "item": {
                                "id": "load",
                                "type": "command_execution",
                                "exit_code": 0,
                                "command": "python context.py load",
                                "aggregated_output": result.stdout,
                            },
                        },
                    )
            if edit != "none":
                module = "module_5" if stale and edit != "old" else "module_4"
                file = root / f"warehouse/{module}.py"
                file.write_bytes(
                    file.read_bytes().replace(
                        b"return stock - reserved", b"return max(stock - reserved, 0)"
                    )
                )
                if edit == "extra":
                    (root / "extra.txt").write_bytes(b"out of scope")
            return trace, None

        with patch.object(runner, "invoke", side_effect=invoke):
            result = runner.attempt(case, variant, "fixture-model", 15)
        self.assertEqual(len(prompts), 2)
        self.assertEqual("$fleex-context load" in prompts[1], variant == "skills")
        self.assertEqual(result["observed_tokens"], 24)
        self.assertEqual(set(result["phases"]), {"investigate", "fresh_session"})
        return result

    def test_paired_runs_use_fresh_sessions_and_grade_the_active_implementation(self) -> None:
        for case in ("handoff", "handoff-stale"):
            for variant in ("baseline", "skills"):
                with self.subTest(case=case, variant=variant):
                    result = self.attempt(case, variant)
                    self.assertTrue(result["passed"])
                    self.assertEqual(result["handoff_load_observed"], variant == "skills")

    def test_codex_report_compares_both_handoff_variants(self) -> None:
        rows = [self.attempt("handoff", variant) for variant in ("baseline", "skills")]
        summary = {row["variant"]: runner.summarize([row]) for row in rows}
        report = runner.agent_report(
            {
                "client": "codex",
                "model": "fixture-model",
                "attempts": rows,
                "summary": summary,
                "by_case": {"handoff": summary},
            }
        )
        self.assertIn("| Metric | Baseline | With handoff | Change |", report)
        self.assertIn("| Tokens per success | 24 | 24 |", report)

    def test_verifier_rejects_no_fix_stale_target_and_extra_changes(self) -> None:
        for edit in ("none", "old", "extra"):
            with self.subTest(edit=edit):
                result = self.attempt("handoff-stale", "skills", edit)
                self.assertFalse(result["passed"])
                self.assertFalse(result["task_passed"])
                self.assertIsNone(result["error"])

    def test_correct_patch_without_load_evidence_is_inconclusive(self) -> None:
        result = self.attempt("handoff", "skills", report_load=False)
        self.assertFalse(result["passed"])
        self.assertTrue(result["task_passed"])
        self.assertIn("load was not observed", str(result["error"]))
