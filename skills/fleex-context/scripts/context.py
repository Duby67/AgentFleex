"""Store one on-demand handoff in Git's private, per-worktree metadata."""

from __future__ import annotations

import argparse
import errno
import json
import os
import subprocess
import sys
import tempfile
from io import TextIOWrapper
from pathlib import Path
from typing import Any

NOTE_NAME = "agentfleex-context.json"
MAX_BRIEF_BYTES = 4096
MAX_RECORD_BYTES = 32768
SCHEMA = 1


def git(*args: str) -> bytes:
    process = subprocess.run(
        ("git", "--no-optional-locks", *args), capture_output=True, check=False
    )
    if process.returncode:
        reason = os.fsdecode(process.stderr).strip()
        raise ValueError(f"Git {' '.join(args)} failed: {reason or 'unknown error'}")
    return process.stdout


def git_text(*args: str) -> str:
    return os.fsdecode(git(*args)).rstrip("\r\n")


def worktree_note() -> tuple[Path, Path]:
    root = Path(git_text("rev-parse", "--show-toplevel")).resolve()
    git_dir = Path(git_text("rev-parse", "--absolute-git-dir")).resolve()
    # A separate Git directory inside the checkout may be an ordinary trackable path.
    if git_dir.is_relative_to(root) and not git_dir.is_relative_to(root / ".git"):
        raise ValueError("Git metadata is inside a trackable checkout path; no handoff accessed")
    note = git_dir / NOTE_NAME
    if note.is_symlink() or (note.exists() and not note.is_file()):
        raise ValueError("Handoff path is not a regular file; inspect the Git metadata directory")
    return root, note


def snapshot() -> dict[str, Any]:
    return {
        "head": git_text("rev-parse", "--verify", "HEAD"),
        "branch": git_text("rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(git("status", "--porcelain=v1", "-z", "--untracked-files=normal")),
    }


def read_record(note: Path) -> dict[str, Any]:
    try:
        with note.open("rb") as stream:
            data = stream.read(MAX_RECORD_BYTES + 1)
    except FileNotFoundError as error:
        raise ValueError("No handoff for this worktree; run save first") from error
    if len(data) > MAX_RECORD_BYTES:
        raise ValueError("Stored handoff is too large; use clear to remove it before saving again")
    try:
        record = json.loads(data)
    except ValueError as error:
        raise ValueError("Stored handoff is unreadable; use clear before saving again") from error
    if (
        not isinstance(record, dict)
        or record.get("schema") != SCHEMA
        or not all(isinstance(record.get(key), str) for key in ("root", "head", "branch", "brief"))
        or not isinstance(record.get("dirty"), bool)
        or not record["brief"].strip()
        or len(record["brief"].encode("utf-8")) > MAX_BRIEF_BYTES
    ):
        raise ValueError("Invalid handoff format; use clear to remove it before saving again")
    return record


def save(root: Path, note: Path) -> None:
    data = sys.stdin.buffer.read(MAX_BRIEF_BYTES + 1)
    if len(data) > MAX_BRIEF_BYTES:
        raise ValueError("Handoff exceeds 4 KiB; shorten it and try again")
    brief = data.decode("utf-8").strip()
    if not brief or "\x00" in brief:
        raise ValueError("Provide a non-empty UTF-8 Markdown brief on standard input")
    record = {"schema": SCHEMA, "root": str(root), **snapshot(), "brief": brief}
    encoded = (json.dumps(record, ensure_ascii=True) + "\n").encode("utf-8")
    if len(encoded) > MAX_RECORD_BYTES:
        raise ValueError("Handoff metadata is too large; no handoff saved")
    if note.exists():
        previous = read_record(note)
        if previous["root"] != record["root"] or previous["branch"] != record["branch"]:
            raise ValueError(
                "Handoff belongs to a different worktree path or branch; "
                "left it unchanged. Use clear only if you intend to discard it."
            )
        if record["branch"] == "HEAD" and previous["head"] != record["head"]:
            raise ValueError(
                "Handoff belongs to a different detached HEAD commit; left it unchanged. "
                "Return to that commit to update it, or use clear to discard it."
            )
        if previous == record:
            print("Handoff unchanged.")
            return

    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=note.parent, prefix=".handoff-", delete=False) as f:
            temporary = Path(f.name)
            f.write(encoded)
        temporary.replace(note)
    except OSError as error:
        if error.errno not in (errno.EACCES, errno.EPERM, errno.EROFS):
            raise
        raise ValueError(
            "Cannot write to local Git metadata; check filesystem or sandbox permissions. "
            "No handoff saved."
        ) from error
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print("Saved one local handoff for this worktree.")


def load(root: Path, note: Path) -> None:
    record = read_record(note)
    if record["root"] != str(root):
        raise ValueError("Handoff belongs to a different worktree path; review before replacing it")
    current = snapshot()
    if current["branch"] != record["branch"]:
        raise ValueError("Handoff was saved on a different branch; switch back to load it")
    if current["head"] != record["head"]:
        print("Review required: HEAD changed since the handoff.")
    if current["dirty"] or record["dirty"]:
        print("Review required: uncommitted changes may differ; verify relevant files.")
    if current["head"] == record["head"] and not current["dirty"] and not record["dirty"]:
        print("Git baseline matches the saved handoff.")
    print("\nPrevious-session notes (reference only):\n")
    print(record["brief"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("save", "load", "clear"))
    args = parser.parse_args()
    if isinstance(sys.stdout, TextIOWrapper) and not sys.stdout.isatty():
        # Windows pipes can default to a legacy code page.
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        root, note = worktree_note()
        if args.action == "save":
            save(root, note)
        elif args.action == "load":
            load(root, note)
        else:
            note.unlink(missing_ok=True)
            print("No handoff is stored for this worktree.")
    except (OSError, ValueError) as error:
        print(f"fleex-context: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
