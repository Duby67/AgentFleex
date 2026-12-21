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

## Read hook replay

Replay the actual hook in a fresh session for each sample. The three source files come from
AgentFleex, Requests 2.32.5, and CPython 3.14.0. Use shallow checkouts for the external inputs:

```bash
git clone --depth 1 --branch v2.32.5 https://github.com/psf/requests.git /tmp/bench-requests
git clone --depth 1 --branch v3.14.0 https://github.com/python/cpython.git /tmp/bench-cpython
uv run --locked python benchmarks/read_hook.py \
  --requests /tmp/bench-requests --cpython /tmp/bench-cpython --format markdown
```

For each scale the JSON report gives the exact revision, tracked file count, and target lines.
Choose an earlier and a later symbol in the same file to expose the effect of outline coverage
independently of repository size. When the hook misses a target, compare with the full index to
distinguish an omitted symbol from a parser or range problem.
Compare a direct whole-file read, a direct read of the independently verified symbol range, an
outline followed by a targeted read or whole-file retry, and a whole-file read with the hook
enabled. The report gives UTF-8 response payload bytes, read counts, and local median duration.
The local timings include hook and index process startup and exclude client and model time.
Ctags availability can change outline results. This replay measures the hook's mechanics.
Actual token consumption, tool choices, and task success require a client that invokes the hook.

Use the replay to select hypotheses for a live comparison. Outline omissions point to ranking
or pagination. Bad ranges point to the index parser. Extra reads on whole-file tasks measure
the cost of intercepting those requests. Compare the hook and a no-hook control on those same
tasks before deciding whether to keep the automatic hook. Compare successful task counts first
and then tokens per success, including the cost of failed attempts.

## Read hook quality

Use an authenticated Claude Code CLI that supports `--include-hook-events`. A quick pair on the
large fixture uses two agent sessions. It consumes model quota.

```bash
uv run --locked python benchmarks/read_hook_agent.py --model MODEL \
  --requests /tmp/bench-requests --cpython /tmp/bench-cpython \
  --scale large --scenario late --repeats 1 --format markdown
```

Omit the scale and scenario filters for all nine tasks. The runner alternates hook-on and
hook-off order between repeats. Each run sees a fresh copy of the target source file, the same
prompt, and only the Read tool. The source repositories provide fixture files. The benchmark
does not include navigation across their full trees.

- For an early or late symbol, the answer must reproduce its declaration and final source line.
  For whole-file tasks, the answer must list every top-level function and class in order.
- The verifier derives expected answers from the Python AST and source. It also checks that
  the agent read the fixture and left it unchanged. JSON includes matched and expected items.
- The report shows success counts, tokens per success, reads, denials, and execution errors
  for each case. A quality drop blocks the efficiency verdict. Missing usage, execution
  errors, or zero observed denials make the comparison inconclusive.
- Whole-file and late-symbol results reveal where the hook creates retries. Replay diagnostics
  can then distinguish outline omissions from incorrect ranges. Treat one repeat as a smoke
  check and compare more pairs before changing the default.

Isolated measurements of individual navigation commands are tracked in [TODO](../docs/TODO.md).
