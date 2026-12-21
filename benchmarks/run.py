"""Run paired Codex evaluations over disposable repositories."""

from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from cases import CASES, Case, grade
from report import agent_report

ROOT = Path(__file__).resolve().parents[1]
TOOL_ITEMS = {
    "command_execution",
    "file_change",
    "mcp_tool_call",
    "web_search",
    "collab_tool_call",
}
READ = re.compile(r"^(?:cat|head|tail|sed)\b")
SKILL = re.compile(r"\b(fleex-[a-z-]+)/SKILL\.md\b")
TOKEN_FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens")
HANDOFF_SKILL = Path(".agents/skills/fleex-context")
HANDOFF_NOTE = Path(".git/agentfleex-context.json")
SAVE_BRIEF = (
    " Write your final reply as a short handoff for a new session, ideally under 250 words. "
    "Include the verified file/symbol and one next action."
)
LOAD_BRIEF = " First run $fleex-context load to recover the prior investigation, then make the fix."


def events(stdout: bytes) -> list[dict[str, Any]]:
    result = []
    for line in stdout.splitlines():
        try:
            value = json.loads(line)
        except (UnicodeError, json.JSONDecodeError):
            continue
        if isinstance(value, dict):
            result.append(value)
    return result


def invoke(
    root: Path,
    model: str,
    prompt: str,
    timeout: float,
    session: str | None = None,
    persist: bool = False,
) -> tuple[list[dict[str, Any]], str | None]:
    command = ["codex", "exec"]
    if session is not None:
        command.append("resume")
    command += [
        "--json",
        "--ignore-user-config",
        "--model",
        model,
        "-c",
        'sandbox_mode="workspace-write"',
        "-c",
        'approval_policy="never"',
        "-c",
        'shell_environment_policy.inherit="core"',
    ]
    if not persist:
        command.append("--ephemeral")
    if session is not None:
        command.append(session)
    try:
        result = subprocess.run(
            [*command, prompt],
            cwd=root,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        return events(error.stdout or b""), "timeout"
    trace = events(result.stdout)
    error_code = f"exit {result.returncode}" if result.returncode else None
    if not error_code and not any(event.get("type") == "turn.completed" for event in trace):
        error_code = "missing turn.completed"
    return trace, error_code


def snapshot(root: Path) -> dict[str, bytes | str]:
    result: dict[str, bytes | str] = {}
    for path in root.rglob("*"):
        name = path.relative_to(root)
        if name.parts[0] == ".git":
            continue
        if path.is_symlink():
            result[name.as_posix()] = str(path.readlink())
        elif path.is_file():
            result[name.as_posix()] = path.read_bytes()
    return result


def observed_read(command: str, root: Path) -> tuple[str, ...] | None:
    # Count identical explicit shell reads. Compound commands and indirect reads remain unknown.
    if not READ.match(command) or any(char in command for char in "|&;<>\n"):
        return None
    try:
        parts = shlex.split(command)
    except ValueError:
        return None
    if len(parts) < 2:
        return None
    path = Path(parts[-1])
    if path.is_absolute():
        if not path.is_relative_to(root):
            return None
        path = path.relative_to(root)
    if path.parts and ".." not in path.parts:
        return (*parts[:-1], path.as_posix())
    return None


def measure(traces: list[list[dict[str, Any]]], root: Path) -> dict[str, Any]:
    usage: dict[str, int] = dict.fromkeys(TOKEN_FIELDS, 0)
    complete_usage = True
    observed_tokens = 0
    tool_calls = 0
    reads: set[tuple[str, ...]] = set()
    repeated = 0
    skills: set[str] = set()
    for trace in traces:
        calls: dict[str, dict[str, Any]] = {}
        seen_completion = False
        for event in trace:
            kind = event.get("type")
            item = event.get("item", {})
            if kind in {"item.started", "item.completed"} and item.get("type") in TOOL_ITEMS:
                calls[item["id"]] = item
            if kind == "turn.completed":
                seen_completion = True
                values = event.get("usage", {})
                for key in TOKEN_FIELDS:
                    value = values.get(key)
                    if type(value) is not int or value < 0:
                        complete_usage = False
                    else:
                        usage[key] += value
                        if key != "cached_input_tokens":
                            observed_tokens += value
        complete_usage &= seen_completion
        tool_calls += len(calls)
        for item in calls.values():
            if item["type"] != "command_execution" or item.get("exit_code") != 0:
                continue
            command = item.get("command", "")
            # Codex often wraps commands in a shell invocation.
            try:
                parts = shlex.split(command)
            except ValueError:
                continue
            if len(parts) == 3 and parts[1] in {"-c", "-lc"}:
                command = parts[2]
            read = observed_read(command, root)
            if read is not None:
                repeated += read in reads
                reads.add(read)
                skills.update(SKILL.findall(read[-1]))
    return {
        "usage": usage if complete_usage else None,
        "observed_tokens": observed_tokens,
        "tool_calls": tool_calls,
        "observed_repeated_reads": repeated,
        "observed_skills": sorted(skills),
        "cost_usd": None,
    }


def prepare(root: Path, case: Case, with_skills: bool) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
    for name, text in case.files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    if with_skills:
        shutil.copytree(
            ROOT / "skills",
            root / ".agents/skills",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )


def final_answer(trace: list[dict[str, Any]]) -> str:
    return next(
        (
            item["text"]
            for event in reversed(trace)
            if event.get("type") == "item.completed"
            and (item := event.get("item", {})).get("type") == "agent_message"
        ),
        "",
    )


def commit_handoff_fixture(root: Path, message: str) -> None:
    git = [
        "git",
        "-c",
        f"core.hooksPath={root / '.git' / 'disabled-hooks'}",
        "-c",
        "user.name=Benchmark",
        "-c",
        "user.email=benchmark@example.invalid",
    ]
    for args in (["add", "-f", "--", "."], ["commit", "--no-gpg-sign", "-qm", message]):
        subprocess.run([*git, *args], cwd=root, check=True, capture_output=True)


def save_handoff(root: Path, brief: str, timeout: float) -> str | None:
    # Only the runner writes the model's reply into the fixture's Git metadata.
    # Both variants keep the same Codex sandbox policy.
    try:
        result = subprocess.run(
            [sys.executable, str(root / HANDOFF_SKILL / "scripts/context.py"), "save"],
            input=brief.encode("utf-8"),
            cwd=root,
            capture_output=True,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return "handoff save timed out"
    if result.returncode or not (root / HANDOFF_NOTE).is_file():
        return "handoff save failed: " + result.stderr.decode("utf-8", errors="replace").strip()
    return None


def observed_handoff_load(trace: list[dict[str, Any]], brief: str) -> bool:
    expected = "Previous-session notes (reference only):\n\n" + brief.strip().replace("\r\n", "\n")
    return any(
        event.get("type") == "item.completed"
        and (item := event.get("item", {})).get("type") == "command_execution"
        and item.get("exit_code") == 0
        and re.search(r"""\bcontext\.py["']?\s+["']?load\b""", item.get("command", ""))
        and expected in item.get("aggregated_output", "").replace("\r\n", "\n")
        for event in trace
    )


def attempt(name: str, variant: str, model: str, timeout: float) -> dict[str, Any]:
    case = CASES[name]
    with tempfile.TemporaryDirectory(prefix="agentfleex-benchmark-") as directory:
        root = Path(directory).resolve()
        handoff = case.handoff_update is not None
        with_note = handoff and variant == "skills"
        prepare(root, case, not handoff and variant == "skills")
        if handoff:
            shutil.copytree(
                ROOT / "skills/fleex-context",
                root / HANDOFF_SKILL,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
            commit_handoff_fixture(root, "Benchmark starting point")
        before = snapshot(root)
        started = time.monotonic()
        traces = []
        issue = None
        session = None
        if handoff:
            assert case.checkpoint is not None
            trace, issue = invoke(
                root, model, case.checkpoint + (SAVE_BRIEF if with_note else ""), timeout
            )
            traces.append(trace)
            if not issue and (snapshot(root) != before or (root / HANDOFF_NOTE).exists()):
                issue = "handoff checkpoint changed fixture files"
            if not issue and with_note:
                remaining = timeout - (time.monotonic() - started)
                if remaining > 0:
                    issue = save_handoff(root, final_answer(trace), remaining)
                else:
                    issue = "timeout"
            if not issue and case.handoff_update:
                for path, content in case.handoff_update.items():
                    (root / path).write_bytes(content.encode("utf-8"))
                commit_handoff_fixture(root, "Move the production implementation")
                before = snapshot(root)
        elif case.checkpoint is not None:
            trace, issue = invoke(root, model, case.checkpoint, timeout, persist=True)
            traces.append(trace)
            session = next(
                (
                    event.get("thread_id")
                    for event in trace
                    if event.get("type") == "thread.started"
                ),
                None,
            )
            if not issue and not session:
                issue = "missing recovery session"
            if not issue and snapshot(root) != before:
                issue = "recovery checkpoint changed files"
        if not issue:
            remaining = timeout - (time.monotonic() - started)
            if remaining > 0:
                prompt = case.prompt + (LOAD_BRIEF if with_note else "")
                trace, issue = invoke(root, model, prompt, remaining, session, bool(session))
                traces.append(trace)
            else:
                issue = "timeout"
        elapsed = time.monotonic() - started
        after = snapshot(root)
        file_names = before.keys() | after.keys()
        changed = sorted(key for key in file_names if before.get(key) != after.get(key))
        extra = sorted(set(changed) - case.allowed)
        answer = final_answer(traces[-1]) if traces else ""
        loaded = (
            with_note
            and len(traces) == 2
            and observed_handoff_load(traces[-1], final_answer(traces[0]))
        )
        passed = False
        if not issue and not extra and not any((root / name).is_symlink() for name in changed):
            try:
                passed = grade(name, root, answer)
            except (OSError, UnicodeError, SyntaxError, subprocess.TimeoutExpired):
                issue = "fixture verification failed"
        handoff_metrics: dict[str, Any] = {}
        if handoff:
            handoff_metrics = {
                "task_passed": passed,
                "handoff_load_observed": loaded,
                "phases": {
                    phase: measure([trace], root)
                    for phase, trace in zip(("investigate", "fresh_session"), traces)
                },
            }
            if with_note and not issue and not loaded:
                passed = False
                issue = "handoff load was not observed in the new session"
        metrics = measure(traces, root)
        expected = {case.expected_skill} if case.expected_skill else set()
        observed = set(metrics["observed_skills"])
        activation_case = variant == "skills" and (bool(expected) or name == "activation")
        # The same skill signal is not guaranteed to be present in every trace.
        # Report positives as observed evidence; missing signals are tracked separately.
        return {
            **handoff_metrics,
            "case": name,
            "variant": variant,
            "passed": passed,
            "error": issue,
            "seconds": round(elapsed, 3),
            "changed_files": changed,
            "extra_files": extra,
            "observed_unexpected_skills": sorted(observed - expected) if activation_case else None,
            "expected_skill_observed": (
                case.expected_skill in observed if variant == "skills" and expected else None
            ),
            **metrics,
        }


def summarize(results: list[dict[str, Any]]) -> dict[str, Any]:
    passed = sum(result["passed"] for result in results)
    complete = all(result["usage"] is not None for result in results)
    tokens = sum(result["observed_tokens"] for result in results)
    return {
        "attempts": len(results),
        "passed": passed,
        "success_percent": 100 * passed / len(results),
        "observed_tokens": tokens,
        "token_usage_complete": complete,
        "tokens_per_success": tokens / passed if passed and complete else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="fixed Codex model for both variants")
    parser.add_argument("--case", choices=CASES, action="append", dest="cases")
    parser.add_argument("--repeats", default=1, type=int)
    parser.add_argument("--timeout", default=180, type=float, help="seconds per attempt")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    if args.repeats < 1 or not 0 < args.timeout < float("inf"):
        parser.error("--repeats and --timeout must be positive")
    if not shutil.which("codex"):
        parser.error("install and authenticate Codex CLI before running")
    version = subprocess.check_output(["codex", "--version"], text=True).strip()
    results = []
    default_cases = [name for name, case in CASES.items() if case.handoff_update is None]
    names = list(dict.fromkeys(args.cases or default_cases))
    for index in range(args.repeats):
        variants = ("baseline", "skills") if index % 2 == 0 else ("skills", "baseline")
        for name in names:
            for variant in variants:
                print(f"{name} {variant} {index + 1}/{args.repeats}", file=sys.stderr, flush=True)
                results.append(attempt(name, variant, args.model, args.timeout))
    report = {
        "client": version,
        "model": args.model,
        "repeats": args.repeats,
        "timeout_seconds": args.timeout,
        "attempts": results,
        "summary": {
            variant: summarize([r for r in results if r["variant"] == variant])
            for variant in ("baseline", "skills")
        },
        "by_case": {
            name: {
                variant: summarize(
                    [r for r in results if r["variant"] == variant and r["case"] == name]
                )
                for variant in ("baseline", "skills")
            }
            for name in names
        },
    }
    print(agent_report(report) if args.format == "markdown" else json.dumps(report, indent=2))
    return int(any(result["error"] for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
