"""Render an AgentFleex benchmark JSON result as a Markdown comparison."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any

Row = dict[str, Any]


def percent_change(before: float, after: float) -> str:
    return f"{(after - before) / before:+.1%}" if before else "—"


def display(value: float | None) -> str:
    return f"{value:,.2f}".rstrip("0").rstrip(".") if value is not None else "—"


def comparison(before: float | None, after: float | None) -> list[str]:
    delta = percent_change(before, after) if before is not None and after is not None else "—"
    return [display(before), display(after), delta]


def table(headers: list[str], rows: list[list[str]]) -> str:
    def line(cells: list[str]) -> str:
        escaped = (cell.replace("|", r"\|").replace("\n", " ") for cell in cells)
        return "| " + " | ".join(escaped) + " |"

    return "\n".join([line(headers), line(["---"] * len(headers)), *(line(row) for row in rows)])


def total_metric(attempts: list[Row], key: str) -> float | None:
    if any(attempt["usage"] is None for attempt in attempts):
        return None
    return sum(attempt["usage"][key] for attempt in attempts)


def success(summary: Row) -> str:
    return f"{summary['passed']}/{summary['attempts']} ({summary['success_percent']:.1f}%)"


def agent_report(result: Row) -> str:
    cases = result["by_case"]
    is_handoff = set(cases) <= {"handoff", "handoff-stale"}
    treatment_label = "With handoff" if is_handoff else "With skills"
    variants = ("baseline", "skills")
    attempts = {
        variant: [row for row in result["attempts"] if row["variant"] == variant]
        for variant in variants
    }
    if not cases or not all(attempts.values()):
        raise ValueError("agent report requires cases and attempts for both variants")
    baseline, candidate = (result["summary"][variant] for variant in variants)
    before = baseline["tokens_per_success"]
    after = candidate["tokens_per_success"]
    regressions = [
        name
        for name, pair in cases.items()
        if pair["skills"]["success_percent"] < pair["baseline"]["success_percent"]
    ]
    unmatched = any(
        pair["skills"]["attempts"] != pair["baseline"]["attempts"] for pair in cases.values()
    )
    if unmatched:
        verdict = "Samples have different attempt counts. Treat the totals as descriptive."
    elif is_handoff and any(row["error"] for row in result["attempts"]):
        verdict = "Handoff benefit is inconclusive. At least one attempt had an execution error."
    elif regressions:
        verdict = f"Success fell in {', '.join(regressions)}. Efficiency does not offset that drop."
    elif before is None or after is None:
        verdict = "Tokens per success are unavailable for at least one variant."
    else:
        change = percent_change(before, after)
        verdict = f"No case lost success in this sample. Tokens per success changed by {change}."

    metrics = [
        ["Success", success(baseline), success(candidate), "—"],
        ["Tokens per success", *comparison(before, after)],
    ]
    for label, values in (
        ("Input tokens", [total_metric(rows, "input_tokens") for rows in attempts.values()]),
        (
            "Cached input tokens",
            [total_metric(rows, "cached_input_tokens") for rows in attempts.values()],
        ),
        ("Output tokens", [total_metric(rows, "output_tokens") for rows in attempts.values()]),
        (
            "Median attempt seconds",
            [statistics.median(row["seconds"] for row in rows) for rows in attempts.values()],
        ),
        ("Tool calls", [sum(row["tool_calls"] for row in rows) for rows in attempts.values()]),
        (
            "Observed repeated reads",
            [sum(row["observed_repeated_reads"] for row in rows) for rows in attempts.values()],
        ),
        (
            "Extra file changes",
            [sum(len(row["extra_files"]) for row in rows) for rows in attempts.values()],
        ),
    ):
        metrics.append([label, *comparison(*values)])

    case_rows = []
    headers = [
        "Case",
        "Baseline success",
        f"{treatment_label} success",
        "Baseline E",
        "E",
        "E change",
    ]
    for name, pair in cases.items():
        row = [
            name,
            success(pair["baseline"]),
            success(pair["skills"]),
            *comparison(
                pair["baseline"]["tokens_per_success"], pair["skills"]["tokens_per_success"]
            ),
        ]
        case_rows.append(row)
    return "\n\n".join(
        [
            "# Agent benchmark",
            f"Client: {result['client']}. Model: {result['model']}.",
            verdict,
            table(["Metric", "Baseline", treatment_label, "Change"], metrics),
            "## Per case",
            table(headers, case_rows),
            "E is tokens per success across all attempts, including failures. "
            "A dash means unavailable or a percentage with a zero baseline. "
            "Observed reads cover recognizable tool events only. Results are descriptive.",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", help="JSON results file, or - for standard input")
    args = parser.parse_args()
    try:
        data = (
            sys.stdin.read()
            if args.result == "-"
            else Path(args.result).read_text(encoding="utf-8")
        )
        result = json.loads(data)
        if not isinstance(result, dict):
            raise ValueError("expected a JSON result object")
        if "attempts" not in result:
            raise ValueError("expected Codex benchmark output from run.py")
        report = agent_report(result)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(2, f"report: {error}\n")
    print(report)


if __name__ == "__main__":
    main()
