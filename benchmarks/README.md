# AgentFleex benchmarks

These benchmarks are experimental and under active development. The runner measures agent
performance on disposable repositories using the authenticated Codex CLI.

## Run

From the repository root, with Python 3.9+, Git, uv, and Codex CLI available:

```bash
uv run --locked python benchmarks/run.py --model MODEL --case navigation --case activation \
  --repeats 3 --format markdown
```

Replace `MODEL` with a model available to your account. Omitting `--case` runs the nine default cases:
navigation, bugfix, refactoring, repository setup, instructions, documentation, hygiene,
activation, and recovery. Each repeat runs each case twice, alternating the order of the variants.
`--timeout` covers the entire attempt, including both phases of recovery and handoff cases.
Live runs use model quota.

Use a dedicated CLI profile with no globally installed AgentFleex skills. The runner disables
user configuration and creates fresh workspaces. For the nine default cases, the baseline
contains only the task fixture. The skills variant adds the current packages to
`.agents/skills/` for Codex discovery under the same model and tool policy.
The runner uses workspace-write sandboxing and does not grant approval for escalated commands.
Run it in a disposable environment when evaluating untrusted changes, since the bugfix and
refactoring graders import the code the agent wrote.

## Interpret the report

Use `--format markdown` for a comparison in the terminal, or keep the default JSON for each
attempt and render it later:

```bash
uv run --locked python benchmarks/report.py /path/to/results.json
```

The Markdown comparison shows success and tokens per
success by case, plus resource deltas. If any case loses success, the report flags that result
before interpreting efficiency. Retain JSON for inspecting individual attempts and their
telemetry. Pass `-` to read JSON from standard input.

- Compare success rates first. Each task has an independent fixture check and a list of allowed
  edits. The report lists unexpected final file changes, including added and deleted files.
- `tokens_per_success` divides total input plus output across all attempts by the number of
  successful attempts. Failed attempts contribute their tokens. The value is null if any attempt
  lacks usage telemetry or if none pass. The report still shows the total known token usage.
- Cached input is already included in input totals. The runner reports the subset separately.
- Tool calls count observed command, edit, and external tool items, deduplicated by item ID per
  invocation. Repeated reads count identical, recognizable shell reads in the trace. Reads in
  scripts, pipes, and other compound commands are outside this metric.
- Skill evidence comes from observed successful shell reads of `fleex-*/SKILL.md`. The report
  lists unexpected observed skills and whether an expected skill was seen. A missing signal
  cannot establish that a skill was never activated. The activation case gives a negative
  control and writing tasks such as documentation provide positive controls.
- Recovery closes the CLI after a planning turn and resumes its saved session to implement the
  fix. It measures session continuation at a turn boundary. Both turns count toward the result.

## Fresh-session handoff

```bash
uv run --locked python benchmarks/run.py --model MODEL --case handoff --case handoff-stale --repeats 3 --format markdown
```

Both variants use the same committed fixture, Codex model, tools, and `fleex-context` installation.
The first session investigates a production bug without changing files. In the handoff variant,
its final reply is a short brief; the runner writes the brief with the real save helper. This
deliberate distinction avoids granting the agent additional access to Git metadata. The second
session starts fresh in both variants, without passing a session ID or transcript. It gets the
same fix request, plus an explicit load request in the handoff variant.

- **handoff:** the production entry point stays in place.
- **handoff-stale:** an intervening commit moves the active implementation while leaving the old
  one in place. The same change is applied to both variants after the investigation.

An independent check tests behavior and rejects changes outside the active implementation.
JSON reports patch correctness separately from observed note loading. Tokens and tool calls
include both sessions, with a per-session breakdown under `phases`. Wall time also includes
the local save and fixture update. Compare success before costs; one pair is a smoke test,
not evidence of savings. This does not measure native resume, automatic startup notices,
or whether the live agent can write to Git metadata.

Isolated measurements of individual navigation commands are tracked in [TODO](../docs/TODO.md).
