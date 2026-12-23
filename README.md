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
| [fleex-agents](skills/fleex-agents/SKILL.md) | Review, create, or shorten `AGENTS.md`. |
| [fleex-skills](skills/fleex-skills/SKILL.md) | Configure and verify Codex skill discovery. |
| [fleex-docs](skills/fleex-docs/SKILL.md) | Write and edit human-facing docs. |
| [fleex-hygiene](skills/fleex-hygiene/SKILL.md) | Diagnose lint, formatting, and type-check failures. |
| [fleex-index](skills/fleex-index/SKILL.md) | Find files and symbols without reading whole files. |
| [fleex-context](skills/fleex-context/SKILL.md) | Save, load, or clear a local handoff on request. |
| [fleex-repo](skills/fleex-repo/SKILL.md) | Set up, review, or clean up a repository. |

To use `$fleex-repo`, name it explicitly in your request.

- **Review** — “Use `$fleex-repo` to find obsolete files.” Codex reports findings without edits.
- **Cleanup** — “Use `$fleex-repo` to clean up these paths.” Codex removes confirmed obsolete
  tracked files and updates references without asking about each path. It leaves uncertain
  files and existing user edits alone.
- **Setup** — Tell `$fleex-repo` which workflow to configure. You can supply a template directory.

## Session handoff

To continue in a new session, use the same Git worktree. You need Git, at least one commit,
and Python 3.9 or later.

| Example request | Explicit command |
| --- | --- |
| Save the current context for later. | `$fleex-context save` |
| Show me the saved context. | `$fleex-context load` |
| Clear the saved context. | `$fleex-context clear` |

Each worktree has one local handoff. Saving replaces it on the same branch or, with a
detached HEAD, at the same commit. Switch back to the original branch or detached commit
before loading. Review changes to HEAD or the working tree before continuing.

The brief and its title stay in local Git metadata and never travel with a push. Your
sandbox may require permission to save or clear them. Clearing removes both.

### Startup reminder

Open `/hooks` in the Codex CLI to review and trust the AgentFleex startup hook. It needs
`python3` on Linux or `python` on Windows. At startup it reads only the local preview and
shows the title and `$fleex-context load`. A different branch or detached commit hides
the title. Older notes without a preview get a generic reminder. The hook never sends
the brief to the model. Resume and compaction do not trigger it.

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
