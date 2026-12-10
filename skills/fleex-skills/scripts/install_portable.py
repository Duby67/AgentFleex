"""Install generated AgentFleex skill packages into one client's workspace."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

CLIENT_DIRS = {
    "gemini": ".gemini",
    "qwen": ".qwen",
    "kimi": ".kimi-code",
    "opencode": ".opencode",
}
SKILLS = Path(__file__).resolve().parents[2]
MANUAL = re.compile(r"^disable-model-invocation:\s*true\s*$", re.MULTILINE)


def skill_layout(source: Path, client: str) -> str | None:
    text = (source / "SKILL.md").read_text(encoding="utf-8")
    opening, boundary, remainder = text.partition("\n")
    header, closing, body = remainder.partition("\n---\n")
    if opening != "---" or not boundary or not closing:
        raise ValueError(f"{source.name}: missing SKILL.md frontmatter")
    if not MANUAL.search(header):
        return text
    if client == "gemini":
        # Gemini's documented skill discovery does not offer a manual-only registration.
        return None
    if client == "kimi":
        header = MANUAL.sub("disable-model-invocation: true\ndisableModelInvocation: true", header)
    return f"---\n{header}\n---\n{body}"


def install(workspace: Path, client: str) -> None:
    if not workspace.is_dir() or not (workspace / ".git").exists():
        raise ValueError("Pass the root of an existing Git worktree")
    client_dir = workspace / CLIENT_DIRS[client]
    target = client_dir / "skills"
    for path in (client_dir, target):
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise ValueError(f"Will not write through an existing link or file: {path}")

    packages = []
    skipped = []
    for path in sorted(SKILLS.glob("fleex-*/SKILL.md")):
        source = path.parent
        text = skill_layout(source, client)
        if text is None:
            skipped.append(source.name)
        else:
            packages.append((source, text))
    if not packages:
        raise ValueError("No AgentFleex packages found next to the installer")

    # Check every collision before copying anything. Do not edit an existing skill.
    for source, _ in packages:
        dest = target / source.name
        if dest.exists() or dest.is_symlink():
            raise ValueError(f"Skill already exists; left all packages untouched: {dest}")

    for source, text in packages:
        dest = target / source.name
        shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (dest / "SKILL.md").write_text(text, encoding="utf-8")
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
