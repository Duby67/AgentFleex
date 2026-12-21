"""Store one on-demand handoff in Git's private, per-worktree metadata."""

from __future__ import annotations

import argparse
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
MAX_PREVIEW_BYTES = 8192
LOAD_HINT = "Run $fleex-context load to review it."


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


def worktree_note(root: Path) -> Path:
    git_dir = Path(git_text("rev-parse", "--absolute-git-dir")).resolve()
    # A separate Git directory inside the checkout may be an ordinary trackable path.
    if git_dir.is_relative_to(root) and not git_dir.is_relative_to(root / ".git"):
        raise ValueError("Git metadata is inside a trackable checkout path; no handoff accessed")
    note = git_dir / NOTE_NAME
    if note.is_symlink() or (note.exists() and not note.is_file()):
        raise ValueError("Handoff path is not a regular file; inspect the Git metadata directory")
    return note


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


def identity(path: Path) -> list[int]:
    info = path.stat()
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]


def valid_label(value: Any) -> bool:
    return isinstance(value, str) and 0 < len(value) <= 80 and value.isprintable()


def read_preview(note: Path) -> dict[str, Any]:
    preview = note.with_suffix(".preview.json")
    if preview.is_symlink() or not preview.is_file() or preview.samefile(note):
        return {}
    with preview.open("rb") as stream:
        raw = stream.read(MAX_PREVIEW_BYTES + 1)
    if len(raw) > MAX_PREVIEW_BYTES:
        return {}
    try:
        meta = json.loads(raw)
    except (ValueError, RecursionError):
        return {}
    return meta if isinstance(meta, dict) else {}


def notice(root: Path, note: Path) -> str:
    generic = f"Saved handoff available. {LOAD_HINT}"
    stamp = identity(note)
    meta = read_preview(note)
    if meta.get("file") != stamp:
        return generic
    head, branch = git_text("rev-parse", "HEAD", "--abbrev-ref", "HEAD").splitlines()
    if (
        meta.get("root") != str(root)
        or meta.get("branch") != branch
        or (branch == "HEAD" and meta.get("head") != head)
    ):
        return "Saved handoff belongs to another checkout. Switch back before $fleex-context load."
    label = meta.get("label")
    if not valid_label(label) or identity(note) != stamp:
        return generic
    return f"Saved handoff: {label}. {LOAD_HINT}"


def startup() -> None:
    event = json.load(sys.stdin.buffer)
    if (
        event.get("hook_event_name") != "SessionStart"
        or event.get("source") != "startup"
        or event.get("agent_id")
    ):
        return
    os.chdir(event["cwd"])
    result = subprocess.run(
        ["git", "--no-optional-locks", "rev-parse", "--show-toplevel"],
        capture_output=True,
        env={**os.environ, "LC_ALL": "C"},
        check=False,
    )
    if result.returncode:
        if (
            b"not a git repository" in result.stderr
            or b"must be run in a work tree" in result.stderr
        ):
            return
        raise ValueError(os.fsdecode(result.stderr).strip())
    root = Path(os.fsdecode(result.stdout).rstrip("\r\n")).resolve()
    note = worktree_note(root)
    if note.is_file():
        print(json.dumps({"systemMessage": notice(root, note)}))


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
    previous = None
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

    first = brief.splitlines()[0]
    label = first.removeprefix("Label: ").strip() if first.startswith("Label: ") else ""
    meta = {key: record[key] for key in ("root", "branch", "head")}
    meta["label"] = label if valid_label(label) else ""
    if len(json.dumps(meta)) + 256 > MAX_PREVIEW_BYTES:
        raise ValueError("Handoff preview metadata is too large; no handoff saved")
    if previous == record and read_preview(note) == {**meta, "file": identity(note)}:
        print("Handoff unchanged.")
        return
    try:
        meta["file"] = replace_file(note, encoded)
    except PermissionError as error:
        raise ValueError("Cannot write to local Git metadata. No handoff saved.") from error
    try:
        replace_file(note.with_suffix(".preview.json"), json.dumps(meta).encode())
    except OSError as error:
        raise ValueError(f"Handoff saved but preview write failed: {error}") from error
    print("Saved one local handoff for this worktree.")


def replace_file(note: Path, encoded: bytes) -> list[int]:
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=note.parent, prefix=".handoff-", delete=False) as f:
            temporary = Path(f.name)
            f.write(encoded)
        stamp = identity(temporary)
        temporary.replace(note)
        return stamp
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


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
    parser.add_argument("action", choices=("save", "load", "clear", "startup"))
    args = parser.parse_args()
    if isinstance(sys.stdout, TextIOWrapper) and not sys.stdout.isatty():
        # Windows pipes can default to a legacy code page.
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.action == "startup":
            startup()
            return 0
        root = Path(git_text("rev-parse", "--show-toplevel")).resolve()
        note = worktree_note(root)
        if args.action == "save":
            save(root, note)
        elif args.action == "load":
            load(root, note)
        else:
            note.with_suffix(".preview.json").unlink(missing_ok=True)
            note.unlink(missing_ok=True)
            print("No handoff is stored for this worktree.")
    except (OSError, ValueError) as error:
        print(f"fleex-context: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
