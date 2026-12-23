# Contributing

## Issues

Report bugs and propose features with the issue forms. Report vulnerabilities privately as
described in [SECURITY.md](SECURITY.md), never in a public issue.

## Setup

Develop AgentFleex on Linux. The plugin supports Codex on Windows and Linux. In this repository,
skills live in `skills/`, tests in `tests/`, and benchmarks in `benchmarks/`. The manifests are
`.codex-plugin/plugin.json` (plugin) and `.agents/plugins/marketplace.json` (marketplace).

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then create the local
`.venv` from the lockfile and install the commit hook once per checkout.

```bash
uv sync --locked
uv run --locked pre-commit install
```

Use `uv add --dev` for development dependencies and `uv run --locked` for Python commands.

To try skill changes, install from this checkout instead of the remote marketplace:

```bash
codex plugin marketplace add .
codex plugin add agentfleex@agentfleex
```

Use a separate Codex profile if the remote marketplace is already installed. In a fresh
session, check that the skills are listed. Ask “Show the saved context” to check that Codex
selects `fleex-context` without naming it. Only `fleex-repo` requires explicit invocation.

## Checks

- Tests: `uv run --locked python -m unittest discover -s tests`. CI runs them on Linux and
  Windows with Python 3.9 and the latest Python. The latest Linux entry uses Universal Ctags.
- Skill validation: `uv run --locked python skills/fleex-skills/scripts/check.py`.
- Pre-commit: `uv run --locked pre-commit run --all-files`, the hooks in
  [.pre-commit-config.yaml](../.pre-commit-config.yaml): Ruff, mypy, markdownlint,
  yamllint, file hygiene, and the version check.

## Branches

- Start each change on a task branch from `develop`, the default branch, and target its PR at
  `develop`.
- Release PRs go from `develop` to `main`, where a merge commit triggers publication.
- Task branches are named `<type>/<description>`: a lowercase kebab-case description of two to
  five words, optionally starting with an issue number (`fix/42-hook-unicode-paths`). Types:

  | Type | Purpose |
  | --- | --- |
  | `feat/` | New behavior |
  | `fix/` | Bug fix |
  | `docs/` | Documentation only |
  | `refactor/` | Code change without behavior change |
  | `test/` | Tests only |
  | `ci/` | CI and release workflows |
  | `chore/` | Dependencies, tooling, and other maintenance |
  | `codex/` | Branches created by Codex in the cloud |
  | `dependabot/` | Dependency updates created by Dependabot |

## Pull requests

- Submit one change per pull request into `develop`. Choose a descriptive title because
  **Squash and merge** uses it as the commit message.
- For a new feature, explain what repeated work or context it removes and why the
  maintenance cost is worth it.
- Verify that all [checks](#checks) pass on the final commit.
- Record only user-visible changes under [Unreleased](CHANGELOG.md#unreleased).
  Describe the problem and the resulting behavior.
- Write documentation in English.

## Releases

See [Releasing AgentFleex](RELEASING.md).

## License

Contributions are licensed under [MIT + NO CLAUDE 1.0](../LICENSE).
