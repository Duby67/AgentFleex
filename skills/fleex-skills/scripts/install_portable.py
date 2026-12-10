"""Install generated AgentFleex skill packages into one client's workspace."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CLIENT_DIRS = {
    "gemini": ".gemini",
    "qwen": ".qwen",
    "kimi": ".kimi-code",
    "opencode": ".opencode",
}
SKILLS = Path(__file__).resolve().parents[2]
PORTABLE_MARKER = ".agentfleex-portable"
MANUAL = re.compile(r"^disable-model-invocation:\s*true\s*$", re.MULTILINE)


def is_explicit_only(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    opening, boundary, remainder = text.partition("\n")
    header, closing, _ = remainder.partition("\n---\n")
    if opening != "---" or not boundary or not closing:
        raise ValueError(f"{path}: missing SKILL.md frontmatter")
    return bool(MANUAL.search(header))


def install(workspace: Path, client: str) -> None:
    if not workspace.is_dir():
        raise ValueError("Pass the root of an existing Git worktree")
    root = subprocess.run(
        ["git", "-C", str(workspace), "rev-parse", "--show-toplevel"],
        capture_output=True,
        check=False,
    )
    if root.returncode or Path(os.fsdecode(root.stdout).rstrip("\r\n")).resolve() != workspace:
        raise ValueError("Pass the root of an existing Git worktree")
    client_dir = workspace / CLIENT_DIRS[client]
    target = client_dir / "skills"
    for path in (client_dir, target):
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise ValueError(f"Will not write through an existing link or file: {path}")

    marker = target / PORTABLE_MARKER
    if marker.is_symlink() or (marker.exists() and not marker.is_file()):
        raise ValueError(f"Expected a regular portable installation marker: {marker}")
    if marker.exists() and marker.read_text(encoding="utf-8").strip() != client:
        raise ValueError(f"Portable installation marker does not match {client}: {marker}")

    packages = []
    skipped = []
    shared = [workspace / ".agents" / "skills"]
    if client == "opencode":
        shared.append(workspace / ".claude" / "skills")
    for path in sorted(SKILLS.glob("fleex-*/SKILL.md")):
        source = path.parent
        for directory in shared:
            if (directory / source.name / "SKILL.md").is_file():
                raise ValueError(
                    f"{source.name} is already discoverable in {directory}; move it first"
                )
        dest = target / source.name
        if dest.exists() or dest.is_symlink():
            raise ValueError(f"Skill already exists; left all packages untouched: {dest}")
        explicit_only = is_explicit_only(path)
        if client == "gemini" and explicit_only:
            skipped.append(source.name)
        else:
            packages.append(source)
    if not packages:
        raise ValueError("No AgentFleex packages found next to the installer")

    target.mkdir(parents=True, exist_ok=True)
    created = []
    created_marker = False
    try:
        for source in packages:
            dest = target / source.name
            dest.mkdir()
            created.append(dest)
            shutil.copytree(
                source,
                dest,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
        if not marker.exists():
            with marker.open("x", encoding="utf-8") as stream:
                created_marker = True
                stream.write(f"{client}\n")
    except OSError:
        if created_marker:
            marker.unlink()
        for dest in reversed(created):
            shutil.rmtree(dest)
        raise
    for dest in created:
        print(f"Installed {dest.relative_to(workspace).as_posix()}")
    if skipped:
        print(f"Not registered in Gemini (manual-only): {', '.join(skipped)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=CLIENT_DIRS)
    parser.add_argument("workspace", type=Path, help="root of the destination Git worktree")
    args = parser.parse_args()
    try:
        install(args.workspace.resolve(), args.client)
    except (OSError, ValueError) as error:
        print(f"AgentFleex: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
