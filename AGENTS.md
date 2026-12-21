# AgentFleex

This checkout is the Codex plugin root.

## Rules

- Fail with an actionable error; no silent fallbacks.
- Read secrets from the environment. Never commit or log them.
- Start another agent only with user permission.
- Stop and report contradictions between docs, configuration, code, and tests.

## Development

- Follow the [branch workflow](docs/CONTRIBUTING.md#branches). Commit verified changes before
  reporting.
- Run Python with `uv run --locked`. Run all [checks](docs/CONTRIBUTING.md#checks) before a PR,
  after substantial feature changes, or on request. Otherwise use targeted checks.
- Write docs in English. Record only user-visible changes under
  [Unreleased](docs/CHANGELOG.md#unreleased). Follow the [release process](docs/RELEASING.md)
  for releases or version bumps.

## Architecture

- Reserve the root for tool-required files. Keep skills in `skills/` with relative links for
  Codex discovery.
- `fleex-context` supports save, load, and clear. Add actions or aliases only on explicit request.
  The startup hook only announces saved context.
