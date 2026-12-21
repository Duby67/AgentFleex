"""Show a local preview only on a fresh Codex session."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

# Isolated Python omits the script directory from the module search path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from context import git_text, identity, read_preview, valid_label, worktree_note

LOAD_HINT = "Run $fleex-context load to review it."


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


if __name__ == "__main__":
    try:
        startup()
    except (OSError, ValueError) as error:
        sys.exit(f"fleex-context: {error}")
