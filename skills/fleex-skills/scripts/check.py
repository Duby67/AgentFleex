"""Validate AgentFleex skill wiring, packages, and links in the current Git repository."""

from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from install_portable import CLIENT_DIRS, PORTABLE_MARKER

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

    def instructions(self) -> None:
        root_import = self.root / "CLAUDE.md"
        claude = self.root / ".claude"
        expected = "@../AGENTS.md"
        if root_import.exists():
            self.error(root_import, f"move to .claude/CLAUDE.md containing exactly '{expected}'")
        if claude.is_dir():
            entry = claude / "CLAUDE.md"
            if not entry.is_file() or self.read(entry).rstrip("\n") != expected:
                self.error(entry, f"must contain exactly '{expected}'")
            agents = self.root / "AGENTS.md"
            if not agents.is_file():
                self.error(agents, "missing; .claude/CLAUDE.md imports it")

    def manifest_versions(self) -> None:
        versions = {}
        for client in (".claude-plugin", ".codex-plugin"):
            path = self.root / client / "plugin.json"
            if not path.exists():
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8-sig"))
            except (OSError, UnicodeError, ValueError) as error:
                self.error(path, f"cannot read JSON manifest ({error})")
                continue
            version = data.get("version") if isinstance(data, dict) else None
            if not isinstance(version, str) or not version.strip():
                self.error(path, 'manifest must be a JSON object with a nonempty string "version"')
                continue
            versions[path] = version
        if len(versions) == 2 and len(set(versions.values())) != 1:
            self.error(
                self.root / ".codex-plugin/plugin.json",
                "version must match .claude-plugin/plugin.json",
            )

    def skill_sources(self) -> set[Path]:
        expected = self.root / "skills"
        source = None
        portable = set()
        clients = {directory: client for client, directory in CLIENT_DIRS.items()}
        candidates = [expected, *sorted(self.root.glob(".*/skills"))]
        for path in candidates:
            if not path.exists() and not path.is_symlink():
                continue
            marker = path / PORTABLE_MARKER
            client = clients.get(path.parent.name)
            if client and not path.is_symlink() and (marker.exists() or marker.is_symlink()):
                if (
                    marker.is_symlink()
                    or not marker.is_file()
                    or self.read(marker).strip() != client
                ):
                    self.error(
                        marker, f"expected a regular portable installation marker for {client}"
                    )
                else:
                    portable.add(path)
                    if client == "gemini":
                        for skill in sorted(path.glob("*/SKILL.md")):
                            if fields(self.read(skill)).get("disable-model-invocation") == "true":
                                self.error(
                                    skill, "Gemini portable catalogs exclude explicit-only skills"
                                )
                continue
            if path != expected and (
                not path.is_symlink() or Path(os.readlink(path)) != Path("../skills")
            ):
                self.error(path, "must be a relative symlink '../skills' to root skills/")
            if not path.is_dir():
                self.error(path, "broken symlink" if path.is_symlink() else "expected a directory")
                continue
            target = path.resolve()
            if source is None:
                source = target
            elif target != source:
                self.error(path, "duplicate skills directory; link it to root skills/")
            if target != expected:
                self.error(path, "move project skills to skills/ and link agent paths to it")
        if source is None:
            return portable
        for agent in (".agents", ".claude", ".cursor"):
            directory = self.root / agent
            path = directory / "skills"
            if (
                directory.is_dir()
                and not (path.exists() or path.is_symlink())
                and git_paths(self.root, "--others", "--", agent)
            ):
                self.error(path, "agent is used; make it a relative symlink '../skills'")
        sources = portable | ({expected} if expected.is_dir() else set())
        if source.is_relative_to(self.root) and source != PLUGIN_SKILLS:
            sources.add(source)
        return sources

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
        if "claude" in name or "anthropic" in name:
            self.error(path, "name must not contain the reserved words 'claude' or 'anthropic'")
        description = data.get("description", "")
        if not description or description.startswith((">", "|")) or len(description) > 1024:
            self.error(path, "description must be one line of 1-1024 characters")

        metadata = directory / "agents/openai.yaml"
        gated = data.get("disable-model-invocation") == "true"
        if metadata.is_file():
            content = self.read(metadata)
            if f"${ident}" not in REFERENCE.findall(content):
                self.error(metadata, f"default_prompt must mention ${ident}")
            implicit = not re.search(
                r"^\s*allow_implicit_invocation:\s*false\b", content, re.MULTILINE
            )
            if gated and implicit:
                self.error(
                    metadata, "user-gated skill needs policy.allow_implicit_invocation: false"
                )
            elif not gated and not implicit:
                self.error(
                    path, "implicit invocation is off in Codex; set disable-model-invocation: true"
                )
        elif gated:
            policy = "policy.allow_implicit_invocation: false"
            self.error(path, f"user-gated skill needs agents/openai.yaml with {policy}")
        return True

    def validate(self) -> list[str]:
        self.instructions()
        self.manifest_versions()
        sources = self.skill_sources()
        names = {path.parent.name for path in PLUGIN_SKILLS.glob("*/SKILL.md")}
        reference_files = {self.root / "AGENTS.md"}
        for source in sorted(sources):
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
