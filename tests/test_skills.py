"""Always-loaded context budget and skill validation on small repositories."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills/fleex-skills/scripts"
# Characters loaded into every request; raise a limit only on purpose, so growth is a decision.
AGENTS_BUDGET = 3300
DESCRIPTIONS_BUDGET = 2100

# A repository with one error of each kind the scripts report.
BROKEN = {
    "CLAUDE.md": "@AGENTS.md\n",
    "AGENTS.md": "# Project\n\nUse $fleex-nope for nothing.\n",
    "README.md": "# Readme\n\nSee [the guide](docs/missing.md).\n",
    "skills/good/SKILL.md": "---\nname: good\ndescription: Does one thing well.\n---\n\n# Good\n",
    "skills/wrong/SKILL.md": "---\nname: other\ndescription: Name differs.\n---\n\n# Wrong\n",
    "skills/gated/SKILL.md": (
        "---\nname: gated\ndescription: User-gated without Codex policy.\n"
        "disable-model-invocation: true\n---\n\n# Gated\n"
    ),
}


def description(skill: Path) -> str:
    for line in skill.read_text(encoding="utf-8").splitlines()[1:]:
        if line == "---":
            break
        if line.startswith("description: "):
            return line.removeprefix("description: ")
    return ""


class BudgetTest(unittest.TestCase):
    def test_always_loaded_context_stays_within_budget(self) -> None:
        agents = len((ROOT / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertLessEqual(agents, AGENTS_BUDGET, "AGENTS.md grew past its budget")
        loaded = [
            skill
            for skill in sorted((ROOT / "skills").glob("*/SKILL.md"))
            if "\ndisable-model-invocation: true\n" not in skill.read_text(encoding="utf-8")
        ]
        total = sum(len(description(skill)) for skill in loaded)
        self.assertLessEqual(
            total, DESCRIPTIONS_BUDGET, "skill descriptions grew past their budget"
        )


class ValidatorTest(unittest.TestCase):
    def repository(self, files: dict[str, str]) -> Path:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        for name, text in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(textwrap.dedent(text).encode("utf-8"))
        return root

    def run_check(self, root: Path) -> tuple[int, str, list[str]]:
        run = subprocess.run(
            [sys.executable, str(SCRIPTS / "check.py")],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        return run.returncode, run.stdout.strip(), sorted(run.stderr.splitlines())

    def install_portable(self, root: Path, client: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "install_portable.py"), client, str(root)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_portable_client_catalogs_pass_validation(self) -> None:
        for client, directory in (
            ("gemini", ".gemini"),
            ("qwen", ".qwen"),
            ("kimi", ".kimi-code"),
            ("opencode", ".opencode"),
        ):
            with self.subTest(client=client):
                root = self.repository({})
                target = root / directory / "skills"
                installed = self.install_portable(root, client)
                self.assertEqual(installed.returncode, 0, installed.stderr)
                for source in (ROOT / "skills").glob("*/SKILL.md"):
                    installed_skill = target / source.parent.name / "SKILL.md"
                    if client == "gemini" and source.parent.name in {"fleex-context", "fleex-repo"}:
                        self.assertFalse(installed_skill.exists())
                    else:
                        self.assertEqual(
                            installed_skill.read_text(encoding="utf-8"),
                            source.read_text(encoding="utf-8"),
                        )
                self.assertEqual(self.run_check(root), (0, "check: ok", []))
                retry = self.install_portable(root, client)
                self.assertEqual(retry.returncode, 1)
                self.assertIn("already exists", retry.stderr)

    def test_gemini_rejects_shared_manual_skill_before_installation(self) -> None:
        root = self.repository(
            {".agents/skills/fleex-context/SKILL.md": "# Existing shared skill\n"}
        )
        result = self.install_portable(root, "gemini")
        self.assertEqual(result.returncode, 1)
        self.assertIn("already discoverable", result.stderr)
        self.assertFalse((root / ".gemini").exists())

    def test_reports_each_error(self) -> None:
        code, _, errors = self.run_check(self.repository(BROKEN))
        self.assertEqual(code, 1)
        expected = [
            "AGENTS.md: unknown skill reference $fleex-nope",
            "CLAUDE.md: move to .claude/CLAUDE.md containing exactly '@../AGENTS.md'",
            "README.md: broken link docs/missing.md",
            "skills/gated/SKILL.md: user-gated skill needs agents/openai.yaml with "
            "policy.allow_implicit_invocation: false",
            "skills/wrong/SKILL.md: name 'other' must match directory 'wrong'",
        ]
        self.assertEqual(errors, expected)
        clean = {name: text for name, text in BROKEN.items() if name.startswith("skills/good/")}
        self.assertEqual(self.run_check(self.repository(clean)), (0, "check: ok", []))

    def test_compact_json_manifest_versions_must_match(self) -> None:
        root = self.repository(
            {
                ".claude-plugin/plugin.json": '{"name":"test","version":"1.0.0"}',
                ".codex-plugin/plugin.json": '{"version":"2.0.0","name":"test"}',
            }
        )
        self.assertEqual(
            self.run_check(root),
            (1, "", [".codex-plugin/plugin.json: version must match .claude-plugin/plugin.json"]),
        )
        (root / ".codex-plugin/plugin.json").write_text('{"version":"1.0.0"}', encoding="utf-8")
        self.assertEqual(self.run_check(root), (0, "check: ok", []))

    def test_invalid_manifest_reports_path(self) -> None:
        for contents, message in (
            ("{", "cannot read JSON manifest"),
            ("[]", "manifest must be a JSON object with a nonempty string"),
            ('{"version":42}', "manifest must be a JSON object with a nonempty string"),
            ("{}", "manifest must be a JSON object with a nonempty string"),
        ):
            with self.subTest(contents=contents):
                root = self.repository({".claude-plugin/plugin.json": contents})
                code, stdout, errors = self.run_check(root)
                self.assertEqual((code, stdout, len(errors)), (1, "", 1))
                self.assertTrue(errors[0].startswith(f".claude-plugin/plugin.json: {message}"))

    def test_checks_links_in_non_ascii_filenames(self) -> None:
        root = self.repository({"docs/справка.md": "[Guide](missing.md)"})
        self.assertEqual(
            self.run_check(root),
            (1, "", ["docs/справка.md: broken link missing.md"]),
        )


if __name__ == "__main__":
    unittest.main()
