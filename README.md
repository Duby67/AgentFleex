# AgentFleex

<!-- markdownlint-disable-next-line MD033 -->
<img src="docs/assets/mascot.png" alt="AgentFleex bot" width="128">

AgentFleex helps Codex navigate code and maintain repository rules, skills,
documentation, checks, and release workflows.

## Philosophy

Review every existing and proposed feature against five criteria:

- Does it reduce token consumption?
- Does it reduce the number of actions an agent takes?
- Does it prevent repeated work?
- Does it simplify repository organization?
- Is the effort to maintain it proportionate to its benefits?

Use the answers to decide what to add, keep, simplify, or remove. Share organization principles
across projects and choose files and workflows for each project's needs.

## AgentFleex repository

Skills live in `skills/` and tests in `tests/`. Project rules are in
[`AGENTS.md`](AGENTS.md); other project docs are in `docs/`. The
[experimental benchmarks](benchmarks/README.md) measure agent performance.

## Installation

AgentFleex supports Codex on Windows and Linux.

```bash
codex plugin marketplace add Duby67/AgentFleex
codex plugin add agentfleex@agentfleex
```

## Skills

Invoke the repository setup skill with `$fleex-repo`.

| Skill | Owns | Invocation |
| --- | --- | --- |
| [fleex-agents](./skills/fleex-agents/SKILL.md) | Repository instructions for agents | automatic |
| [fleex-skills](./skills/fleex-skills/SKILL.md) | Codex skill discovery and wiring | automatic |
| [fleex-docs](./skills/fleex-docs/SKILL.md) | Human-facing documentation | automatic |
| [fleex-hygiene](./skills/fleex-hygiene/SKILL.md) | Diagnose and fix lint, formatting, and type-check failures | automatic, on request or before a commit or PR |
| [fleex-index](./skills/fleex-index/SKILL.md) | A dependency-free navigation script: map, outline, show, find, refs | automatic |
| [fleex-context](./skills/fleex-context/SKILL.md) | Compact local handoff between sessions in one Git worktree | automatic, on request |
| [fleex-repo](./skills/fleex-repo/SKILL.md) | Repository review and cleanup, GitHub setup, and release workflows | explicit |

Use the project's configured checks at the pre-commit and CI checkpoints.

For setup or modernization, tell `$fleex-repo` what you want to configure and optionally give
it a local template directory. It reviews the repository first and proposes templates for
confirmed gaps in the requested workflows.

For a read-only review, ask “Use `$fleex-repo` to review the repository's `AGENTS.md` files.”
To apply edits, ask “Use `$fleex-repo` to clean up the `AGENTS.md` files.” Codex groups
project-specific instructions under Rules, Development, and Architecture where useful.
Nested exceptions stay local.

For broader cleanup, name the paths to clean. Codex removes verified obsolete tracked files
and updates affected references without asking about each path. It leaves uncertain files
and existing user edits alone.

For a broader review, say: “Use `$fleex-repo` to review this legacy repository and propose a
modernization plan.” It reviews obsolete files, duplicated skills, editor settings, and developer
tooling before proposing changes. The first pass is read-only.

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

## Layout for repositories configured by AgentFleex

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | The single rules file and the only entry point; Codex reads it natively |
| `skills/` | Project skills, when they exist; link `.agents/skills` to it with a relative symlink |
| Repository root | Keep tool-required files at the root. When asked to license a new project, `fleex-repo` defaults to [MITNC-1.0](LICENSE) unless the owner chooses otherwise. |
| `docs/` | Human documentation, with security and contributing guides as needed. |
| `.github/` | GitHub workflows and concise issue and PR templates tailored to the project. |

Keep local Codex files out of Git without ignoring tracked plugin distribution metadata. If
symlinks are unavailable, keep a single copy of project skills under `.agents/skills/` instead.
Shared `fleex-*` skills come from the plugin and are not copied into the repository.

Write documentation in English. Add a security policy for a public project when the request covers
public maintenance or vulnerability reporting. Add a contributing guide when the request covers
collaboration by multiple contributors. Configure Dependabot only by explicit request.

## Branches and releases

AgentFleex uses `develop` as the working branch and `main` for releases. Pull requests into
`develop` are squash-merged. Pre-commit gates the test matrix on these pull requests.
Releases merge from `develop` into `main` with a merge commit.

Every merge into `main` is a release with a new Semantic Versioning version: CI checks the version
and changelogs, tags the version, and publishes a GitHub release with notes from
`docs/CHANGELOG.md`.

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
