# AgentFleex

## Rules

Stop and report violations.

- No silent fallbacks. Fail with an actionable error.
- Read secrets from the environment. Never commit or log them.
- Start additional agents only with user permission.
- Stop on contradictions between documentation, configuration, code, and tests.

## Development

- Follow the [branch workflow](docs/CONTRIBUTING.md#branches).
- Commit verified changes before reporting completion.
- Run Python with `uv run --locked`.
- Use targeted checks for routine changes. Run all [checks](docs/CONTRIBUTING.md#checks)
  before a PR, after substantial feature changes, or on request.
- Write documentation in English.
- Record only user-visible changes under `## Unreleased` in
  [CHANGELOG.md](docs/CHANGELOG.md).
- Follow [RELEASING.md](docs/RELEASING.md) for releases and version bumps.

## Architecture

- Reserve the repository root for tool-required files.
- Keep skills in `skills/` with a relative symlink for Codex discovery.
- Limit `fleex-context` to save, load, and clear. The startup hook only announces
  saved context. Add no actions or aliases without an explicit user request.
