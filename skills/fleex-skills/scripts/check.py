"""Validate AgentFleex skill wiring, packages, and links in the current Git repository."""

from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

PLUGIN_SKILLS = Path(__file__).resolve().parents[2]
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REFERENCE = re.compile(r"\$[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
LINK = re.compile(r"\]\(([^)#\s]+)")


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)
    if result.returncode:
        raise ValueError(f"git {' '.join(args)}: {os.fsdecode(result.stderr).strip()}")
    return result.stdout


def git_paths(root: Path, *args: str) -> list[Path]:
    return [
        root / os.fsdecode(name) for name in git(root, "ls-files", "-z", *args).split(b"\0") if name
    ]


def fields(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return {}
    result: dict[str, str] = {}
    for line in lines[1 : lines.index("---", 1)]:
        name, separator, value = line.partition(":")
        if separator:
            value = value.strip()
            if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
                value = value[1:-1]
            result.setdefault(name, value)
    return result


def markdown_links(text: str) -> set[str]:
    links: set[str] = set()
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced:
            links.update(
                target for target in LINK.findall(re.sub(r"`[^`]*`", "", line)) if ":" not in target
            )
    return links


class Validator:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.errors: list[str] = []

    def error(self, path: Path, message: str) -> None:
        self.errors.append(f"{path.relative_to(self.root).as_posix()}: {message}")

    def read(self, path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            self.error(path, f"cannot read UTF-8 text ({error})")
            return ""

    def manifest(self) -> None:
        path = self.root / ".codex-plugin/plugin.json"
        if not path.exists():
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, ValueError) as error:
            self.error(path, f"cannot read JSON manifest ({error})")
            return
        version = data.get("version") if isinstance(data, dict) else None
        if not isinstance(version, str) or not version.strip():
            self.error(path, 'manifest must be a JSON object with a nonempty string "version"')

    def skill_source(self) -> Path | None:
        shared = self.root / "skills"
        codex = self.root / ".agents/skills"
        if codex.is_symlink():
            if Path(os.readlink(codex)) != Path("../skills"):
                self.error(codex, "must be a relative symlink '../skills' to root skills/")
            elif not codex.is_dir():
                self.error(codex, "broken symlink")
        elif codex.exists():
            if not codex.is_dir():
                self.error(codex, "expected a directory or a relative symlink '../skills'")
            elif shared.is_dir():
                self.error(codex, "duplicate skills directory; link it to root skills/")
            else:
                return codex
        return shared if shared.is_dir() else None

    def skill_package(self, directory: Path) -> bool:
        ident = directory.name
        path = directory / "SKILL.md"
        if not path.is_file():
            self.error(directory, "missing SKILL.md")
            return False
        data = fields(self.read(path))
        if not data:
            self.error(path, "must start with YAML frontmatter")
        name = data.get("name", "")
        if name != ident:
            self.error(path, f"name '{name}' must match directory '{ident}'")
        if len(name) > 64 or not NAME.fullmatch(name):
            self.error(path, "name must be 1-64 characters of a-z, 0-9, and single inner hyphens")
        description = data.get("description", "")
        if not description or description.startswith((">", "|")) or len(description) > 1024:
            self.error(path, "description must be one line of 1-1024 characters")

        metadata = directory / "agents/openai.yaml"
        if metadata.is_file() and f"${ident}" not in REFERENCE.findall(self.read(metadata)):
            self.error(metadata, f"default_prompt must mention ${ident}")
        return True

    def validate(self) -> list[str]:
        self.manifest()
        source = self.skill_source()
        names = {path.parent.name for path in PLUGIN_SKILLS.glob("*/SKILL.md")}
        reference_files = {self.root / "AGENTS.md"}
        if source is not None:
            for directory in sorted(path for path in source.iterdir() if path.is_dir()):
                if self.skill_package(directory):
                    names.add(directory.name)
            reference_files.update(
                path for path in source.rglob("*") if path.suffix in {".md", ".yaml"}
            )
        for path in sorted(reference_files):
            if path.is_file():
                for reference in sorted(set(REFERENCE.findall(self.read(path)))):
                    if reference[1:] not in names:
                        self.error(path, f"unknown skill reference {reference}")
        for path in sorted(set(git_paths(self.root, "-co", "--exclude-standard", "--", "*.md"))):
            if path.is_file():
                for target in sorted(markdown_links(self.read(path))):
                    link = (
                        self.root / target[1:] if target.startswith("/") else path.parent / target
                    )
                    if not link.exists():
                        self.error(path, f"broken link {target}")
        return self.errors


def main() -> int:
    if isinstance(sys.stderr, io.TextIOWrapper):
        sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        root = Path(
            os.fsdecode(git(Path.cwd(), "rev-parse", "--show-toplevel")).rstrip("\r\n")
        ).resolve()
        errors = Validator(root).validate()
    except (OSError, RuntimeError, ValueError) as error:
        print(f"check: {error}", file=sys.stderr)
        return 2
    if errors:
        print("\n".join(sorted(errors)), file=sys.stderr)
        return 1
    print("check: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
