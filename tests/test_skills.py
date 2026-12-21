"""Always-loaded context budget and skill validation on small repositories."""

from __future__ import annotations

import json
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
    "AGENTS.md": "# Project\n\nUse $fleex-nope for nothing.\n",
    "README.md": "# Readme\n\nSee [the guide](docs/missing.md).\n",
    "skills/good/SKILL.md": "---\nname: good\ndescription: Does one thing well.\n---\n\n# Good\n",
    "skills/wrong/SKILL.md": "---\nname: other\ndescription: Name differs.\n---\n\n# Wrong\n",
    "skills/good/agents/openai.yaml": 'interface:\n  default_prompt: "Use this."\n',
}


def description(skill: Path) -> str:
    for line in skill.read_text(encoding="utf-8").splitlines()[1:]:
        if line == "---":
            break
        if line.startswith("description: "):
            return line.removeprefix("description: ")
    return ""


def is_explicit(skill: Path) -> bool:
    metadata = skill.parent / "agents/openai.yaml"
    return metadata.is_file() and "  allow_implicit_invocation: false" in (
        metadata.read_text(encoding="utf-8").splitlines()
    )


class PluginTest(unittest.TestCase):
    def test_codex_package_and_manual_skills(self) -> None:
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_bytes())
        plugin_root = ROOT / marketplace["plugins"][0]["source"]["path"]
        manifest = json.loads((plugin_root / ".codex-plugin/plugin.json").read_bytes())
        catalog = plugin_root / manifest["skills"]
        skills = {path.parent.name: path for path in catalog.glob("*/SKILL.md")}
        self.assertEqual(len(skills), 7)
        self.assertEqual(
            {name for name, path in skills.items() if is_explicit(path)},
            {"fleex-context", "fleex-repo"},
        )
        self.assertNotIn("hooks", manifest)
        self.assertFalse((plugin_root / "hooks/hooks.json").exists())


class BudgetTest(unittest.TestCase):
    def test_always_loaded_context_stays_within_budget(self) -> None:
        agents = len((ROOT / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertLessEqual(agents, AGENTS_BUDGET, "AGENTS.md grew past its budget")
        loaded = [
            skill
            for skill in sorted((ROOT / "skills").glob("*/SKILL.md"))
            if not is_explicit(skill)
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

    def test_other_clients_are_not_validated_or_modified(self) -> None:
        files = {
            "CLAUDE.md": "Existing instructions.\n",
            ".claude/settings.json": "{}",
            ".claude/skills/another/SKILL.md": "Other client skill.\n",
            ".claude-plugin/plugin.json": "not a Codex manifest",
        }
        root = self.repository(files | {"skills/good/SKILL.md": BROKEN["skills/good/SKILL.md"]})
        self.assertEqual(self.run_check(root), (0, "check: ok", []))
        for name, contents in files.items():
            self.assertEqual((root / name).read_text(encoding="utf-8"), contents)

    def test_native_codex_skill_directory_is_supported(self) -> None:
        content = BROKEN["skills/good/SKILL.md"]
        root = self.repository({".agents/skills/good/SKILL.md": content})
        self.assertEqual(self.run_check(root), (0, "check: ok", []))
        (root / "skills").mkdir()
        self.assertEqual(
            self.run_check(root),
            (1, "", [".agents/skills: duplicate skills directory; link it to root skills/"]),
        )

    def test_relative_codex_symlink(self) -> None:
        root = self.repository({"skills/good/SKILL.md": BROKEN["skills/good/SKILL.md"]})
        (root / ".agents").mkdir()
        link = root / ".agents/skills"
        try:
            link.symlink_to(Path("..") / "skills", target_is_directory=True)
        except OSError as error:
            self.skipTest(f"cannot create directory symlink: {error}")
        self.assertEqual(self.run_check(root), (0, "check: ok", []))
        link.unlink()
        link.symlink_to(root / "skills", target_is_directory=True)
        self.assertEqual(
            self.run_check(root),
            (1, "", [".agents/skills: must be a relative symlink '../skills' to root skills/"]),
        )

    def test_reports_each_error(self) -> None:
        code, _, errors = self.run_check(self.repository(BROKEN))
        self.assertEqual(code, 1)
        expected = [
            "AGENTS.md: unknown skill reference $fleex-nope",
            "README.md: broken link docs/missing.md",
            "skills/good/agents/openai.yaml: default_prompt must mention $good",
            "skills/wrong/SKILL.md: name 'other' must match directory 'wrong'",
        ]
        self.assertEqual(errors, expected)
        clean = {name: text for name, text in BROKEN.items() if name == "skills/good/SKILL.md"}
        self.assertEqual(self.run_check(self.repository(clean)), (0, "check: ok", []))

    def test_compact_codex_manifest_is_valid(self) -> None:
        root = self.repository({".codex-plugin/plugin.json": '{"version":"2.0.0","name":"test"}'})
        self.assertEqual(self.run_check(root), (0, "check: ok", []))

    def test_invalid_manifest_reports_path(self) -> None:
        for contents, message in (
            ("{", "cannot read JSON manifest"),
            ("[]", "manifest must be a JSON object with a nonempty string"),
            ('{"version":42}', "manifest must be a JSON object with a nonempty string"),
            ("{}", "manifest must be a JSON object with a nonempty string"),
        ):
            with self.subTest(contents=contents):
                root = self.repository({".codex-plugin/plugin.json": contents})
                code, stdout, errors = self.run_check(root)
                self.assertEqual((code, stdout, len(errors)), (1, "", 1))
                self.assertTrue(errors[0].startswith(f".codex-plugin/plugin.json: {message}"))

    def test_checks_links_in_non_ascii_filenames(self) -> None:
        root = self.repository({"docs/справка.md": "[Guide](missing.md)"})
        self.assertEqual(
            self.run_check(root),
            (1, "", ["docs/справка.md: broken link missing.md"]),
        )


if __name__ == "__main__":
    unittest.main()
