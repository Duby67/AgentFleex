"""Compare the Read hook with a no-hook control in fresh agent sessions."""

from __future__ import annotations

import argparse
import ast
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from read_hook import HOOK, git, sources
from report import agent_report
from run import events, summarize

VARIANTS = ("baseline", "hook")
POSITIONS = ("early", "late", "whole")


def question(text: str, file: str, symbol: str | None) -> tuple[str, list[str]]:
    definitions = [
        node
        for node in ast.parse(text).body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    ]
    prefix = f"Use Read to inspect {file}. Reply with a JSON array of strings and no other text."
    if symbol is None:
        return (
            prefix + " List the names of all top-level functions and classes in source order.",
            [node.name for node in definitions],
        )
    target = next((node for node in definitions if node.name == symbol), None)
    if target is None or target.end_lineno is None:
        raise ValueError(f"missing top-level symbol {symbol}: {file}")
    lines = text.splitlines()
    return (
        prefix + f" For the top-level definition of {symbol}, give the declaration line and the "
        "last nonblank line of its body, in that order. Trim leading and trailing whitespace.",
        [lines[target.lineno - 1].strip(), lines[target.end_lineno - 1].strip()],
    )


def parse_answer(value: object) -> object:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if text.startswith("```") and text.endswith("```"):
        text = "\n".join(text.splitlines()[1:-1])
    try:
        return json.loads(text)
    except ValueError:
        return None


def settings(enabled: bool) -> str:
    if not enabled:
        return json.dumps({"disableAllHooks": True})
    return json.dumps(
        {
            "hooks": {
                "PreToolUse": [
                    {
                        "matcher": "Read",
                        "hooks": [
                            {
                                "type": "command",
                                "command": shlex.join([sys.executable, str(HOOK), "read"]),
                                "timeout": 30,
                            }
                        ],
                    }
                ]
            }
        }
    )


def telemetry(trace: list[dict[str, Any]], final: dict[str, Any]) -> dict[str, Any]:
    calls = {}
    hooks = set()
    denials = set()
    failed_hooks = set()
    for event in trace:
        if event.get("type") == "assistant":
            for item in event["message"]["content"]:
                if item.get("type") == "tool_use":
                    calls[item["id"]] = item
        elif event.get("subtype") == "hook_response" and event.get("hook_event") == "PreToolUse":
            hook_id = event.get("uuid", event["hook_id"])
            hooks.add(hook_id)
            if event.get("outcome") != "success" or event.get("exit_code", 0) != 0:
                failed_hooks.add(hook_id)
            payload = parse_answer(event.get("stdout"))
            if isinstance(payload, dict):
                decision = payload.get("hookSpecificOutput", {}).get("permissionDecision")
                if decision == "deny":
                    denials.add(hook_id)
    ranges = [
        (item["input"].get("file_path"), item["input"].get("offset"), item["input"].get("limit"))
        for item in calls.values()
        if item.get("name") == "Read"
    ]
    fields = final.get("usage") or {}
    token_keys = (
        "input_tokens",
        "cache_read_input_tokens",
        "cache_creation_input_tokens",
        "output_tokens",
    )
    usage = None
    if all(type(fields.get(key)) is int and fields[key] >= 0 for key in token_keys):
        usage = {
            "input_tokens": sum(fields[key] for key in token_keys[:3]),
            "cached_input_tokens": fields["cache_read_input_tokens"],
            "output_tokens": fields["output_tokens"],
        }
    known_tokens = sum(
        fields[key] for key in token_keys if type(fields.get(key)) is int and fields[key] >= 0
    )
    return {
        "tool_calls": len(calls),
        "read_calls": len(ranges),
        "observed_repeated_reads": len(ranges) - len(set(ranges)),
        "hook_responses": len(hooks),
        "hook_denials": len(denials),
        "hook_errors": len(failed_hooks),
        "usage": usage,
        "observed_tokens": known_tokens,
        "cost_usd": final.get("total_cost_usd"),
    }


def attempt(
    model: str,
    source: Path,
    file: str,
    prompt: str,
    expected: list[str],
    variant: str,
    timeout: float,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="agentfleex-hook-agent-") as directory:
        root = Path(directory)
        work = root / "work"
        fixture = work / file
        fixture.parent.mkdir(parents=True)
        original = source.read_bytes()
        fixture.write_bytes(original)
        git(work, "init", "-q")
        command = [
            "claude",
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            "--include-hook-events",
            "--model",
            model,
            "--setting-sources",
            "",
            "--settings",
            settings(variant == "hook"),
            "--tools",
            "Read",
            "--allowedTools",
            "Read",
            "--disable-slash-commands",
            "--strict-mcp-config",
            "--mcp-config",
            '{"mcpServers":{}}',
            "--no-session-persistence",
        ]
        started = time.monotonic()
        error = None
        try:
            process = subprocess.run(
                command,
                input=prompt.encode("utf-8"),
                cwd=work,
                capture_output=True,
                env={**os.environ, "CLAUDE_PLUGIN_DATA": str(root / "hook-data")},
                timeout=timeout,
                check=False,
            )
            trace = events(process.stdout)
            if process.returncode:
                error = f"CLI exited with status {process.returncode}"
        except subprocess.TimeoutExpired as exc:
            trace = events(exc.stdout or b"")
            error = "timeout"
        elapsed = time.monotonic() - started
        final = next((event for event in reversed(trace) if event.get("type") == "result"), {})
        metrics = telemetry(trace, final)
        if error and str(final.get("result", "")).lower().startswith("failed to authenticate"):
            error = "Claude Code authentication failed. Sign in again before retrying."
        elif not error and (not final or final.get("is_error")):
            error = f"CLI result: {final.get('subtype', 'missing')}"
        if metrics["hook_errors"]:
            error = "Read hook returned an error"
        if variant == "baseline" and metrics["hook_responses"]:
            error = "baseline unexpectedly ran a hook"
        if variant == "hook" and metrics["read_calls"] and not metrics["hook_responses"]:
            error = "no hook response recorded for Read"
        other_files = sorted(
            name.decode("utf-8")
            for name in git(work, "ls-files", "--others", "-z").split(b"\0")
            if name and name.decode("utf-8") != file
        )
        if not fixture.is_file() or fixture.read_bytes() != original:
            other_files.append(file)
        answer = parse_answer(final.get("result"))
        return {
            "variant": variant,
            "error": error,
            "seconds": round(elapsed, 3),
            "passed": not error
            and not other_files
            and metrics["read_calls"] > 0
            and answer == expected,
            "extra_files": other_files,
            "grading": {
                "expected_items": len(expected),
                "matched_items": (
                    sum(left == right for left, right in zip(answer, expected))
                    if isinstance(answer, list)
                    else 0
                ),
                "returned_items": len(answer) if isinstance(answer, list) else None,
            },
            **metrics,
        }


def by_variant(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        variant: summarize([row for row in rows if row["variant"] == variant])
        for variant in VARIANTS
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=Path, required=True)
    parser.add_argument("--cpython", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--scale", choices=("small", "medium", "large"), action="append")
    parser.add_argument("--scenario", choices=POSITIONS, action="append")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=180)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    if args.repeats < 1 or not 0 < args.timeout < float("inf"):
        parser.error("--repeats and --timeout must be positive")
    if not shutil.which("claude"):
        parser.error("install and authenticate Claude Code for live Read hook comparisons")
    client = subprocess.check_output(["claude", "--version"], text=True).strip()
    attempts = []
    by_case = {}
    inputs = {}
    for scale, repo, file, early, late in sources(args.requests, args.cpython):
        if args.scale and scale not in args.scale:
            continue
        source = repo / file
        text = source.read_text(encoding="utf-8")
        inputs[scale] = {"revision": git(repo, "rev-parse", "HEAD").decode().strip(), "file": file}
        for position, symbol in zip(POSITIONS, (early, late, None)):
            if args.scenario and position not in args.scenario:
                continue
            name = f"{scale}/{position}"
            prompt, expected = question(text, file, symbol)
            case_attempts = []
            for index in range(args.repeats):
                variants = VARIANTS if index % 2 == 0 else VARIANTS[::-1]
                for variant in variants:
                    print(
                        f"{name} {variant} {index + 1}/{args.repeats}", file=sys.stderr, flush=True
                    )
                    row = attempt(args.model, source, file, prompt, expected, variant, args.timeout)
                    case_attempts.append(dict(row, case=name, repeat=index + 1))
            attempts.extend(case_attempts)
            by_case[name] = by_variant(case_attempts)
    result = {
        "comparison_variant": "hook",
        "client": client,
        "model": args.model,
        "repeats": args.repeats,
        "timeout_seconds": args.timeout,
        "sources": inputs,
        "attempts": attempts,
        "summary": by_variant(attempts),
        "by_case": by_case,
    }
    print(agent_report(result) if args.format == "markdown" else json.dumps(result, indent=2))
    return int(any(row["error"] for row in attempts))


if __name__ == "__main__":
    raise SystemExit(main())
