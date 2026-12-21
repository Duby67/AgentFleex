# AgentFleex

Agent plugin whose skills keep AGENTS.md, repository skills, and docs
minimal. The repository root is the plugin root, and skills live in `skills/`.

## Rules

Hard rules; stop and report instead of working around them.

- No silent fallback: fail with an actionable error.
- Secrets come from the environment; never commit or log them.
- Start another agent only with the user's permission.
- When docs, config, code, and tests disagree, report the contradiction instead of choosing.

## Work

- Follow the project's [branch workflow](docs/CONTRIBUTING.md#branches).
- Commit your verified changes before reporting completion. Keep unrelated changes out of the commit.
- Keep agent rules in `AGENTS.md`.
- Limit `fleex-context` to save, load, and clear. The startup hook only announces an available
  handoff. Do not add actions or aliases unless the user explicitly requests them.
- Keep skills in `skills/` and link Codex discovery with a relative symlink. Ignore local
  agent directories except for `.agents/plugins/marketplace.json`.
- Add files to existing or tool-specific directories. Use the root only when a tool requires it.
- Run Python commands, including tests, with `uv run --locked`. See
  [Setup](docs/CONTRIBUTING.md#setup) for environment and dependency commands.
- Run targeted checks or a quick functional check for routine changes. Run the full
  [checks](docs/CONTRIBUTING.md#checks) on request, before a PR, or after substantial feature
  changes. Report results for the state actually checked.
- Record only user-visible changes under `## Unreleased` in [the changelog](docs/CHANGELOG.md).
- Read [the release instructions](docs/RELEASING.md) when preparing a release or a version bump.

## Language

Documentation in English.

## Report

Briefly report completed work, outcomes of checks actually run, and concrete risks.
Omit actions you did not take.
