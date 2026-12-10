"""Replay the Read hook on one real source file from each of three repositories."""

from __future__ import annotations

import argparse
import ast
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from itertools import islice
from pathlib import Path

from report import hook_report

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks/agentfleex.py"
INDEX = ROOT / "skills/fleex-index/scripts/index.py"
REPETITIONS = 7


def sources(requests: Path, cpython: Path) -> tuple[tuple[str, Path, str, str, str], ...]:
    return (
        ("small", ROOT, "skills/fleex-index/scripts/index.py", "pattern_symbols", "cmd_refs"),
        ("medium", requests, "src/requests/models.py", "RequestEncodingMixin", "Response"),
        ("large", cpython, "Lib/argparse.py", "HelpFormatter", "ArgumentParser"),
    )


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args])


def invoke(repo: Path, data: Path, session: str, file: str, **read_range: int) -> str:
    event = {
        "cwd": str(repo),
        "session_id": session,
        "tool_input": {"file_path": file, **read_range},
    }
    result = subprocess.run(
        [sys.executable, str(HOOK), "read"],
        input=json.dumps(event),
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, "CLAUDE_PLUGIN_DATA": str(data)},
        timeout=30,
        check=False,
    )
    if result.returncode:
        raise ValueError(f"hook failed for {file}: {result.stderr.strip()}")
    output = json.loads(result.stdout).get("hookSpecificOutput", {})
    if output.get("permissionDecision") == "deny":
        return str(output["permissionDecisionReason"])
    return ""


def outline_range(outline: str, symbol: str) -> tuple[int, int] | None:
    for line in outline.splitlines():
        fields = line.split(maxsplit=2)
        if len(fields) == 3 and fields[-1] == symbol:
            start, end = fields[0].split("-", maxsplit=1)
            return int(start), int(end)
    return None


def read_lines(path: Path, start: int, end: int) -> str:
    with path.open(encoding="utf-8") as stream:
        return "".join(islice(stream, start - 1, end))


def outline_diagnosis(path: Path, symbol: str, start: int, end: int) -> str:
    result = subprocess.check_output(
        [
            sys.executable,
            str(INDEX),
            "outline",
            str(path),
            "--root",
            str(path.parent),
            "--limit",
            "1000000",
        ],
        encoding="utf-8",
        timeout=30,
    )
    bounds = outline_range(result, symbol)
    if bounds is None:
        return "Symbol absent even in the full index"
    if bounds[0] > start or bounds[1] < end:
        return "Indexed range does not cover the symbol"
    return "Symbol omitted from the hook outline"


def measure(
    repo: Path,
    file: str,
    symbol: str,
    repetitions: int,
    data: Path,
    label: str,
    position: str,
) -> dict[str, object]:
    path = repo / file
    text = path.read_text(encoding="utf-8")
    target = next(
        (
            node
            for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and node.name == symbol
        ),
        None,
    )
    if target is None:
        raise ValueError(f"missing top-level symbol {symbol}: {file}")
    start, end = target.lineno, target.end_lineno
    if end is None:
        raise ValueError(f"could not determine the bounds of {symbol}")

    timings: dict[str, list[float]] = {
        "whole": [],
        "known_range": [],
        "hook": [],
        "whole_with_hook": [],
    }
    outcome = None
    with path.open(encoding="utf-8") as stream:
        lines = stream.readlines()
    expected = "".join(lines[start - 1 : end])

    for repeat in range(repetitions):
        began = time.perf_counter()
        path.read_bytes()
        timings["whole"].append(time.perf_counter() - began)

        began = time.perf_counter()
        known_range = read_lines(path, start, end)
        timings["known_range"].append(time.perf_counter() - began)
        if known_range != expected:
            raise ValueError(f"known range changed during replay: {file}")

        began = time.perf_counter()
        session = f"{label}-{position}-{repeat}"
        outline = invoke(repo, data, session, file)
        bounds = outline_range(outline, symbol)
        covers_symbol = bounds is not None and bounds[0] <= start and end <= bounds[1]
        if outline and bounds is not None and covers_symbol:
            first, last = bounds
            retry = invoke(repo, data, session, file, offset=first, limit=last - first + 1)
            payload = read_lines(path, first, last)
        else:
            retry = invoke(repo, data, session, file) if outline else ""
            payload = path.read_text(encoding="utf-8")
        if retry or expected not in payload:
            raise ValueError(f"hook replay did not deliver the target symbol: {file}")
        timings["hook"].append(time.perf_counter() - began)

        began = time.perf_counter()
        whole_session = f"{session}-whole"
        whole_outline = invoke(repo, data, whole_session, file)
        if whole_outline and invoke(repo, data, whole_session, file):
            raise ValueError(f"hook denied the repeated whole read: {file}")
        whole_payload = path.read_text(encoding="utf-8")
        timings["whole_with_hook"].append(time.perf_counter() - began)
        observation = {
            "hook_outline_bytes": len(outline.encode("utf-8")),
            "hook_payload_bytes": len((outline + payload).encode("utf-8")),
            "hook_read_calls": 2 if outline else 1,
            "outline_covers_symbol": covers_symbol,
            "whole_with_hook_bytes": len((whole_outline + whole_payload).encode("utf-8")),
            "whole_with_hook_calls": 2 if whole_outline else 1,
        }
        if outcome is not None and outcome != observation:
            raise ValueError(f"hook output changed between repetitions: {file}")
        outcome = observation

    assert outcome is not None
    diagnosis = "Outline covers symbol"
    if not outcome["outline_covers_symbol"]:
        diagnosis = (
            outline_diagnosis(path, symbol, start, end)
            if outcome["hook_outline_bytes"]
            else "Hook produced no outline"
        )
    return {
        "scale": label,
        "position": position,
        "revision": git(repo, "rev-parse", "HEAD").decode().strip(),
        "tracked_files": len(git(repo, "ls-tree", "-rz", "--name-only", "HEAD").split(b"\0")) - 1,
        "file": file,
        "file_lines": len(lines),
        "symbol": symbol,
        "symbol_line": start,
        "diagnosis": diagnosis,
        "whole_bytes": len(text.encode("utf-8")),
        "known_range_bytes": len(expected.encode("utf-8")),
        "median_seconds": {
            name: round(statistics.median(values), 6) for name, values in timings.items()
        },
        **outcome,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=Path, required=True, help="Requests source checkout")
    parser.add_argument("--cpython", type=Path, required=True, help="CPython source checkout")
    parser.add_argument("--repeats", type=int, default=REPETITIONS)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    cases = sources(args.requests, args.cpython)
    with tempfile.TemporaryDirectory(prefix="agentfleex-read-hook-") as directory:
        rows = [
            measure(repo.resolve(), file, symbol, args.repeats, Path(directory), scale, position)
            for scale, repo, file, early, late in cases
            for position, symbol in (("early", early), ("late", late))
        ]
    result = {"repeats": args.repeats, "cases": rows}
    print(hook_report(result) if args.format == "markdown" else json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
