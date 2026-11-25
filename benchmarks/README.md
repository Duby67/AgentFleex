# AgentFleex benchmarks

The runner measures agent performance on disposable repositories. It is development tooling.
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

Both runners support these formats. The Markdown comparison shows success and tokens per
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

## Read hook replay

Replay the actual hook in a fresh session for each sample. The three source files come from
AgentFleex, Requests 2.32.5, and CPython 3.14.0. Use shallow checkouts for the external inputs:

```bash
git clone --depth 1 --branch v2.32.5 https://github.com/psf/requests.git /tmp/bench-requests
git clone --depth 1 --branch v3.14.0 https://github.com/python/cpython.git /tmp/bench-cpython
uv run --locked python benchmarks/read_hook.py \
  --requests /tmp/bench-requests --cpython /tmp/bench-cpython --format markdown
```

For each scale the report gives the exact revision, tracked file count, and target symbol.
Compare a direct whole-file read, a direct read of the independently verified symbol range, an
outline followed by a targeted read or whole-file retry, and a whole-file read with the hook
enabled. The report gives UTF-8 response payload bytes, read counts, and local median duration.
The local timings include hook and index process startup and exclude client and model time.
Ctags availability can change outline results. This replay measures the hook's mechanics.
Actual token consumption, tool choices, and task success require a client that invokes the hook.

Isolated measurements of individual navigation commands are tracked in [TODO](../docs/TODO.md).
