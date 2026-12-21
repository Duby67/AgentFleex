# AgentFleex benchmarks

These benchmarks are experimental and under active development. The runner measures agent
performance on disposable repositories.
The current adapter uses the authenticated Codex CLI.

## Run

From the repository root, with Python 3.9+, Git, uv, and Codex CLI available:

```bash
uv run --locked python benchmarks/run.py --model MODEL --case navigation --case activation \
  --repeats 3 --format markdown
```

Replace `MODEL` with a model available to your account. Omitting `--case` runs all nine cases:
navigation, bugfix, refactoring, repository setup, instructions, documentation, hygiene,
activation, and recovery. Each repeat runs each case twice, alternating the order of the variants.
`--timeout` caps each attempt including both turns of recovery. Live runs use model quota.

Use a dedicated CLI profile with no globally installed AgentFleex skills. The runner disables
user configuration and creates fresh workspaces. The baseline contains only the task fixture.
The skills variant also contains the current skill packages in the client's project discovery
path. This measures the skills, including discovery, under the same model and tool policy.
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
  USD is null because this adapter does not receive billing data.
- Tool calls count observed command, edit, and external tool items, deduplicated by item ID per
  invocation. Repeated reads count identical, recognizable shell reads in the trace. Reads in
  scripts, pipes, and other compound commands are outside this metric.
- Skill evidence comes from observed successful shell reads of `fleex-*/SKILL.md`. The report
  lists unexpected observed skills and whether an expected skill was seen. A missing signal
  cannot establish that a skill was never activated. The activation case gives a negative
  control and writing tasks such as documentation provide positive controls.
- Recovery closes the CLI after a planning turn and resumes its saved session to implement the
  fix. It measures session continuation at a turn boundary. Both turns count toward the result.

Isolated measurements of individual navigation commands are tracked in [TODO](../docs/TODO.md).
