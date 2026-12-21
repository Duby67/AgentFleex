# Changelog

## Unreleased

## [0.7.0](https://github.com/Duby67/AgentFleex/releases/tag/0.7.0)

- `fleex-repo` reviews root and nested `AGENTS.md` files with `fleex-agents`. Reviews stay
  read-only. Requested cleanup applies verified changes within scope without per-file approval.

- `fleex-agents` removes routine advice and instructions for verified retired tools when
  shortening `AGENTS.md`. It skips rules already enforced by tools unless they affect an
  earlier decision.

- Ask Codex to save, show, or clear session context without naming the skill.

- Show a saved handoff's title at the start of a new Codex session with the trusted
  AgentFleex hook. Loading the brief remains explicit.

- Adopt MIT + NO CLAUDE 1.0 for AgentFleex and make it the default when licensing new projects
  with `fleex-repo`. Preserve existing license choices and third-party notices.
- Support Codex on Windows and Linux only. New versions no longer ship the Claude Code
  plugin, its Read hook, or the portable installer. The standalone index remains available.
- Benchmark reports now accept only Codex runs and omit the unused USD cost field.
- Manage project rules in `AGENTS.md` and validate Codex skill discovery without requiring
  or modifying other agents' configuration.
- Benchmark fresh-session handoffs with both current and stale notes. Count a load only when
  the trace shows a successful `context.py load` and the saved brief.

## [0.6.1](https://github.com/Duby67/AgentFleex/releases/tag/0.6.1)

- Fix invalid `fleex-agents` metadata and shorten skill descriptions to reduce selection context.
- Install AgentFleex skills in Gemini CLI, Qwen Code, Kimi Code CLI, and OpenCode V2
  from a single source. Gemini receives only the skills it can register for automatic use.

## [0.6.0](https://github.com/Duby67/AgentFleex/releases/tag/0.6.0)

- `fleex-repo` supplies short PR verification checklists and single-field issue forms.
- `fleex-agents` keeps one-off reading requests out of `AGENTS.md` and uses task-triggered
  links for detailed procedures.
- Repository setup and modernization reviews now propose local or bundled templates for
  confirmed gaps in the requested workflows, including in empty repositories.
- Updated `fleex-docs` to cut information readers already have while preserving conditions,
  exceptions, and verification status. Changelogs report only user-visible changes by default.
- Added the explicit `fleex-context` skill to save and load a compact handoff between
  sessions. The note stays in local Git metadata and adds no background work.
- Prevented `fleex-context save` from overwriting another branch's handoff. Clarified
  UTF-8 handling in PowerShell and what to record so the next session can resume. The same
  protection applies across different commits when HEAD is detached.
- Added a local, read-only-by-default cleanup audit to `fleex-repo`. It distinguishes
  evidenced removal candidates from files with unknown consumers.
- Added an explicit `fleex-repo` modernization review for legacy layout, duplicate skills,
  editor settings, and developer tooling. Approved project choices can be kept locally and
  are surfaced in later reviews. Branch naming and versioning follow existing project
  conventions; templates supply optional defaults only where needed.
- Validate skills on Linux, macOS, and Windows with one Python command. Manifest versions are
  compared regardless of JSON formatting, and invalid manifests identify the affected file.

## [0.5.0](https://github.com/Duby67/AgentFleex/releases/tag/0.5.0)

- Repository audits compare relevant templates with existing settings and apply agreed updates.
  Branch and release workflows are opt-in defaults. Repositories choose their own license, add
  security and contribution guides when needed, and enable Dependabot on explicit request.
- New issue and PR templates are shorter. The CI template runs pre-commit and tests on
  working-branch PRs, so those checks do not repeat after merge.
- Agent rules apply only where they help, and catalog updates preserve owner-approved rules.
  Shared skills focus on cross-client setup without a fixed length limit.
- Hygiene uses the project's configured tools and reports missing tools instead of selecting
  substitute versions. Documentation follows the project's language, with one changelog for
  release notes.
- The Claude Code read hook skips rescanning files already outlined in the session.
- Removed `fleex-vscode` and its bundled workspace presets.
- Added a Claude Code listing icon and updated both plugin descriptions.

## [0.4.1](https://github.com/Duby67/AgentFleex/releases/tag/0.4.1)

- Dependabot pull requests target `develop`: the `fleex-repo` template and this repository set
  `target-branch: develop` for every entry, so CI no longer rejects them as pull requests into
  `main`.
- `dependabot/` is an allowed branch type in `CONTRIBUTING.md` and the `fleex-repo` template, so
  Dependabot branches no longer conflict with the `<type>/<description>` naming rule.

## [0.4.0](https://github.com/Duby67/AgentFleex/releases/tag/0.4.0)

- Added the `fleex-repo` skill, invoked explicitly: it audits and sets up a GitHub repository's
  service files and settings (LICENSE, `.gitignore`, `.gitattributes`, SECURITY and CONTRIBUTING
  skeletons, issue forms and a PR template, Dependabot, CI, private vulnerability reporting) and its
  releases, from templates taken from this repository.
- `fleex-repo` ships `release.py` for any repository: the version comes from `pyproject.toml`,
  `package.json`, or `VERSION`, `--manifest` files stay in sync, and CI rejects a pull request into
  `main` from any branch but the release source, then tags each merge into `main` and publishes it
  with notes from `docs/CHANGELOG.md`.
- Fewer skill descriptions load into every request: translations and the `TODO.md` backlog became
  `fleex-docs` references, replacing `fleex-i18n` and `fleex-todo`, and `fleex-vscode` runs only
  when invoked explicitly. Tests cap the size of `AGENTS.md` and of the automatic descriptions.
- `fleex-hygiene` loads automatically but runs only on request or before a PR or merge; automatic
  stop-time checks and consent prompts are gone. Its setup guide is a reference with templates for
  `.editorconfig` and a base pre-commit configuration.
- markdownlint and yamllint joined Ruff, mypy, and ShellCheck as hygiene defaults, and default tools
  run through `uvx` or `npx` at pinned versions, so results no longer drift with new releases.
- `fleex-hygiene` no longer runs Poetry, which can install plugins the repository declares, to find
  the project environment, and fails with an actionable error instead of printing a command whose
  path contains `%`, which cmd expands on Windows.
- Python repositories default to uv with a committed `uv.lock` and an ignored `.venv`; VS Code's
  Python settings point to `.venv`.
- The branch model adds `staging` only for repositories that deploy to a test server, and task
  branches are named `<type>/<kebab-description>`.
- Human docs other than the README live in `docs/` (`CHANGELOG.md`, `CONTRIBUTING.md`,
  `SECURITY.md`, `TODO.md`), each translated to Russian; new backlogs are created as
  `docs/TODO.md`.
- The Read hook counts lines in bounded buffers and keeps atomic per-file markers in private plugin
  data, so concurrent reads no longer lose state or deny the same file twice.

## [0.3.3](https://github.com/Duby67/AgentFleex/releases/tag/0.3.3)

- Fixed release notes failing on Cyrillic text on Windows by writing UTF-8 output.
- Release notes now describe solved problems and resulting behavior without task-list bookkeeping.
- Added the `fleex-vscode` skill: VS Code extension recommendations and settings by set, merged
  into the project's ignored `.vscode/`; it may suggest other extensions, never suggests removing
  installed ones, and on request syncs installed extensions with the sets, uninstalling extras as a
  separate confirmed step.
- Stopped tracking `.vscode/settings.json`; `.vscode/` is ignored.
- Added a branch model to the `AGENTS.md` rule catalog: `develop` for work, `staging` for
  testing, `main` for releases.
- Development moved to `develop`: a push to it runs the tests and pre-commit, a pull request into
  `main` adds the release check, and a push to `main` releases.
- Ruff, mypy, ShellCheck, and file checks run as pre-commit hooks; `fleex-hygiene` makes pre-commit
  the hygiene runner of every repository and checks a tool it lists only through it.
- Every merge into `main` is a release: CI fails a version that is not above the latest tag, and
  `.github/scripts/release.py` holds the version and changelog checks for CI and pre-commit.

## [0.3.2](https://github.com/Duby67/AgentFleex/releases/tag/0.3.2)

- Added the `fleex-todo` skill for the `TODO.md` backlog.
- Added `CHANGELOG.md`, `.github/SECURITY.md`, and `.gitattributes`.
- Replaced `VERSION` and `version.py` with a pre-commit check of the manifest versions.
- CI releases a manifest version that has no GitHub release yet, with notes from `CHANGELOG.md`;
  changes wait under `## Unreleased` until the release, and translations are collapsed under their
  language names.
- Fixed the skill check failing on a clean clone because of committed plugin metadata in
  `.agents/`, and on macOS, where bash 3.2 matched `./skills` as an agent skills path.

## [0.3.1](https://github.com/Duby67/AgentFleex/releases/tag/0.3.1)

- Added root `VERSION` and a script that synchronized the manifest versions.
- Moved project skills to the top-level `skills/`, with symlinks for agents.

## [0.3.0](https://github.com/Duby67/AgentFleex/releases/tag/0.3.0)

- Added the `fleex-i18n` skill.
- Added hooks: style checks before the agent stops and outlines for long reads.
- Added CI on Linux, macOS, and Windows, and Dependabot.

## [0.2.0](https://github.com/Duby67/AgentFleex/releases/tag/0.2.0)

- Added the `fleex-index` and `fleex-hygiene` skills.
- Renamed `fleex-agents-md` to `fleex-agents`.

## [0.1.0](https://github.com/Duby67/AgentFleex/releases/tag/0.1.0)

- Created the plugin with the `fleex-agents-md`, `fleex-docs`, and `fleex-skills` skills.
