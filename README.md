# AgentFleex

<!-- markdownlint-disable-next-line MD033 -->
<img src="docs/assets/mascot.png" alt="AgentFleex bot" width="128">

AgentFleex helps Codex navigate code and maintain repository rules, skills,
documentation, checks, and release workflows.

[![Latest release][release-badge]](https://github.com/Duby67/AgentFleex/releases/latest)
[![CI status][ci-badge]](https://github.com/Duby67/AgentFleex/actions/workflows/ci.yml)
[![Codex for Windows and Linux][platform-badge]](#installation)
[![MITNC-1.0 license][license-badge]](LICENSE)

## Installation

AgentFleex supports Codex on Windows and Linux.

```bash
codex plugin marketplace add Duby67/AgentFleex
codex plugin add agentfleex@agentfleex
```

## Skills

| Skill | Use it to |
| --- | --- |
| [fleex-agents](skills/fleex-agents/SKILL.md) | Review or shorten `AGENTS.md`. |
| [fleex-skills](skills/fleex-skills/SKILL.md) | Wire and validate Codex skill discovery. |
| [fleex-docs](skills/fleex-docs/SKILL.md) | Write and edit human-facing docs. |
| [fleex-hygiene](skills/fleex-hygiene/SKILL.md) | Diagnose lint, formatting, and type-check failures. |
| [fleex-index](skills/fleex-index/SKILL.md) | Find files and symbols without reading whole files. |
| [fleex-context](skills/fleex-context/SKILL.md) | Save, load, or clear a local handoff on request. |
| [fleex-repo](skills/fleex-repo/SKILL.md) | Set up, review, or clean up a repository. Invoke it explicitly. |

Ask “Use `$fleex-repo` to review this repository for obsolete files” for findings without edits.
Ask “Use `$fleex-repo` to clean up these paths” to remove confirmed obsolete tracked files and
update references without approving each path. The skill leaves uncertain files and existing user
edits alone. To configure a workflow, tell it what to set up and optionally give it a template
directory.

## Session handoff

The skill supports exactly three actions. Ask Codex in your own words or use a command.
Use the same Git worktree across sessions. You need Git, a committed HEAD, and Python 3.9+.

| Example request | Explicit command |
| --- | --- |
| Save the current context for later. | `$fleex-context save` |
| Show me the saved context. | `$fleex-context load` |
| Clear the saved context. | `$fleex-context clear` |

Codex writes a short title with the brief during the usual save. In the Codex CLI, open
`/hooks` after installation and review the AgentFleex startup hook. Once trusted, it shows
the title and `$fleex-context load` automatically on new sessions. It needs `python3` on
Linux or `python` on Windows. Older notes without a preview get a generic reminder.

Git keeps each worktree's handoff and preview in its own metadata directory, outside tracked
files. They stay local when you commit or push. Sandboxes may require permission to save or
clear them.

The hook reads only local preview metadata in the current Git worktree. It never loads the
brief or sends it to the model. Resume and compaction do not trigger it. A different branch
or detached commit hides the title. Switch back before loading. Review any changes to HEAD
or the working tree before continuing. Clearing the handoff also removes its preview.

## Project layout

In repositories configured by AgentFleex, root `AGENTS.md` holds shared Codex rules.
Nested files keep local exceptions. When a project has its own skills, link
`.agents/skills` to `../skills`; if symlinks are unavailable, keep a single copy under
`.agents/skills/` instead. Keep local Codex files out of Git without ignoring tracked plugin
metadata. The shared `fleex-*` skills come from the plugin.

When asked to license a new project without a specified license, `fleex-repo` defaults to
[MITNC-1.0](LICENSE). See the [setup rules](skills/fleex-repo/SKILL.md#audit) for when to add
contributing or security guides.

## Contributing

- [Development setup, checks, and pull requests](docs/CONTRIBUTING.md)
- [Codex benchmarks](benchmarks/README.md)
- [Release process](docs/RELEASING.md)
- [Security reporting](docs/SECURITY.md)
- [MIT + NO CLAUDE 1.0](LICENSE)

## References

- [AGENTS.md](https://agents.md) and [Codex: AGENTS.md](https://developers.openai.com/codex/guides/agents-md)
- Skills: [specification](https://agentskills.io/specification),
  [best practices](https://agentskills.io/skill-creation/best-practices),
  [OpenAI examples](https://github.com/openai/skills)

[release-badge]: https://img.shields.io/github/v/release/Duby67/AgentFleex?style=flat-square&label=release&color=2563eb
[ci-badge]: https://img.shields.io/github/actions/workflow/status/Duby67/AgentFleex/ci.yml?style=flat-square&label=CI
[platform-badge]: https://img.shields.io/badge/Codex-Windows%20%2F%20Linux-0f766e?style=flat-square
[license-badge]: https://img.shields.io/badge/license-MITNC--1.0-7c3aed?style=flat-square
