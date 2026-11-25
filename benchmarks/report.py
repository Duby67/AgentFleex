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


def hook_report(result: Row) -> str:
    cases = result["cases"]
    if not cases:
        raise ValueError("hook replay contains no cases")
    rows = []
    whole_rows = []
    for case in cases:
        timings = case["median_seconds"]
        whole = case["whole_bytes"]
        with_hook = case["hook_payload_bytes"]
        direct_range = case["known_range_bytes"]
        covered = case["outline_covers_symbol"]
        rows.append(
            [
                case["scale"],
                str(case["tracked_files"]),
                str(case["file_lines"]),
                case["symbol"],
                *comparison(whole, with_hook),
                display(direct_range),
                "Yes" if covered else "No",
                str(case["hook_read_calls"]),
                display(timings["hook"] * 1000),
            ]
        )
        whole_rows.append(
            [
                case["scale"],
                *comparison(whole, case["whole_with_hook_bytes"]),
                str(case["whole_with_hook_calls"]),
                display(timings["whole"] * 1000),
                display(timings["whole_with_hook"] * 1000),
            ]
        )
    covered_count = sum(case["outline_covers_symbol"] for case in cases)
    savings = sum(case["hook_payload_bytes"] < case["whole_bytes"] for case in cases)
    return "\n\n".join(
        [
            "# Read hook replay",
            f"{result['repeats']} repeats per case. The outline covered the target in "
            f"**{covered_count}/{len(cases)}** cases and reduced payload in "
            f"**{savings}/{len(cases)}** cases.",
            "## Locate a symbol",
            table(
                [
                    "Scale",
                    "Repo files",
                    "Lines",
                    "Symbol",
                    "Whole bytes",
                    "Hook bytes",
                    "Change",
                    "Known range bytes",
                    "Covered",
                    "Hook reads",
                    "Hook median ms",
                ],
                rows,
            ),
            "## Read the entire file",
            table(
                [
                    "Scale",
                    "Direct bytes",
                    "Hook bytes",
                    "Change",
                    "Hook reads",
                    "Direct median ms",
                    "Hook median ms",
                ],
                whole_rows,
            ),
            "A direct read uses one call. Payload excludes client framing and is measured in UTF-8 "
            "bytes. Timings describe local replay. Agent tokens and task success are unmeasured.",
        ]
    )


def total_metric(attempts: list[Row], key: str) -> float | None:
    if any(attempt["usage"] is None for attempt in attempts):
        return None
    return sum(attempt["usage"][key] for attempt in attempts)


def total_optional(attempts: list[Row], key: str) -> float | None:
    if any(attempt.get(key) is None for attempt in attempts):
        return None
    return sum(attempt[key] for attempt in attempts)


def success(summary: Row) -> str:
    return f"{summary['passed']}/{summary['attempts']} ({summary['success_percent']:.1f}%)"


def agent_report(result: Row) -> str:
    cases = result["by_case"]
    variants = ("baseline", "skills")
    attempts = {
        variant: [row for row in result["attempts"] if row["variant"] == variant]
        for variant in variants
    }
    if not cases or not all(attempts.values()):
        raise ValueError("agent report requires cases and attempts for both variants")
    baseline, skills = (result["summary"][variant] for variant in variants)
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
    elif regressions:
        verdict = f"Success fell in {', '.join(regressions)}. Efficiency does not offset that drop."
    elif baseline["tokens_per_success"] is None or skills["tokens_per_success"] is None:
        verdict = "Tokens per success are unavailable for at least one variant."
    else:
        change = percent_change(baseline["tokens_per_success"], skills["tokens_per_success"])
        verdict = f"No case lost success in this sample. Tokens per success changed by {change}."

    metrics = [["Success", success(baseline), success(skills), "—"]]
    metrics.append(
        [
            "Tokens per success",
            *comparison(baseline["tokens_per_success"], skills["tokens_per_success"]),
        ]
    )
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
        ("Cost (USD)", [total_optional(rows, "cost_usd") for rows in attempts.values()]),
    ):
        metrics.append([label, *comparison(*values)])

    case_rows = [
        [
            name,
            success(pair["baseline"]),
            success(pair["skills"]),
            *comparison(
                pair["baseline"]["tokens_per_success"], pair["skills"]["tokens_per_success"]
            ),
        ]
        for name, pair in cases.items()
    ]
    return "\n\n".join(
        [
            "# Agent benchmark",
            f"Client: {result['client']}. Model: {result['model']}.",
            verdict,
            table(["Metric", "Baseline", "With skills", "Change"], metrics),
            "## Per case",
            table(
                [
                    "Case",
                    "Baseline success",
                    "Skills success",
                    "Baseline E",
                    "Skills E",
                    "E change",
                ],
                case_rows,
            ),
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
        if "attempts" in result:
            report = agent_report(result)
        elif "cases" in result:
            report = hook_report(result)
        else:
            raise ValueError("expected output from run.py or read_hook.py")
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(2, f"report: {error}\n")
    print(report)


if __name__ == "__main__":
    main()
