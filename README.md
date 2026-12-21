# AgentFleex

<!-- markdownlint-disable-next-line MD033 -->
<img src=".claude-plugin/icon.png" alt="AgentFleex bot" width="128">

AgentFleex helps agents navigate code and maintain repository rules, skills,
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

Skills live in `skills/`, hooks in `hooks/`, and tests in `tests/`. Project rules are in
[`AGENTS.md`](AGENTS.md); other project docs are in `docs/`. The
[experimental benchmarks](benchmarks/README.md) measure agent performance.

## Installation

Claude Code:

```bash
claude plugin marketplace add Duby67/AgentFleex
claude plugin install agentfleex@agentfleex
```

Codex:

```bash
codex plugin marketplace add Duby67/AgentFleex
codex plugin add agentfleex@agentfleex
```

For Gemini CLI, Qwen Code, Kimi Code CLI, and OpenCode V2, see
[portable skill installation](docs/CLIENTS.md).

## Skills

Invoke the repository setup skill with `$fleex-repo` in Codex or
`/agentfleex:fleex-repo` in Claude Code.

| Skill | Owns | Invocation |
| --- | --- | --- |
| [fleex-agents](./skills/fleex-agents/SKILL.md) | Repository instructions for agents | automatic |
| [fleex-skills](./skills/fleex-skills/SKILL.md) | Shared skill discovery and wiring across clients | automatic |
| [fleex-docs](./skills/fleex-docs/SKILL.md) | Human-facing documentation | automatic |
| [fleex-hygiene](./skills/fleex-hygiene/SKILL.md) | Diagnose and fix lint, formatting, and type-check failures | automatic, on request or before a commit or PR |
| [fleex-index](./skills/fleex-index/SKILL.md) | A dependency-free navigation script: map, outline, show, find, refs | automatic |
| [fleex-context](./skills/fleex-context/SKILL.md) | Compact local handoff between sessions in one Git worktree | explicit |
| [fleex-repo](./skills/fleex-repo/SKILL.md) | Local modernization and cleanup reviews, GitHub setup, and release workflows | explicit |

Use the project's configured checks at the pre-commit and CI checkpoints.

For setup or modernization, tell `$fleex-repo` what you want to configure and optionally give
it a local template directory. It reviews the repository first and proposes templates for
confirmed gaps in the requested workflows.

For a local cleanup audit, invoke `fleex-repo` with `cleanup` (for example,
`$fleex-repo cleanup` in Codex). It proposes changes without applying them.

For a broader review, say: “Use `$fleex-repo` to review this legacy repository and propose a
modernization plan.” It reviews obsolete files, duplicated skills, editor settings, and developer
tooling before proposing changes. The first pass is read-only.

## Session handoff

Use a handoff when the next session will lack the original conversation. Run the commands
from the same Git worktree. The skill needs Git, a committed HEAD, and Python 3.9 or later.

| Action | Codex | Claude Code |
| --- | --- | --- |
| Save a handoff | `$fleex-context save` | `/agentfleex:fleex-context save` |
| Load it in the next session | `$fleex-context load` | `/agentfleex:fleex-context load` |
| Remove it | `$fleex-context clear` | `/agentfleex:fleex-context clear` |

Each worktree has one brief in its local Git metadata, not in the tracked tree. No Git
ignore rule, hook, or transcript scan is needed. A different branch cannot load the note;
a different HEAD or dirty worktree requires a targeted review before continuing.

## Layout for repositories configured by AgentFleex

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | The single rules file and the only entry point; Codex reads it natively |
| `.claude/CLAUDE.md` | Claude Code only: one line, `@../AGENTS.md`, imports the same file |
| `skills/` | Project skills, when they exist; `.agents/skills` and `.claude/skills` are relative symlinks to it, only for agents in use |
| Repository root | Keep tool-required files at the root. Choose a license if the project needs one. |
| `docs/` | Human documentation, with security and contributing guides as needed. |
| `.github/` | GitHub workflows and concise issue and PR templates tailored to the project. |

Agent directories (`.claude/`, `.cursor/`) are created only for agents in use and ignored by Git;
required plugin distribution metadata stays tracked through an explicit exception. Shared `fleex-*`
skills come from the plugin and are not copied into the repository.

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

## Hooks

When an outline is available, the Claude Code `Read` hook denies the first whole-file read of
a text file over 400 lines and includes the outline in the denial message. This happens once
per file per session. Use `offset` and `limit` to read a range, or repeat the request to read
the whole file.

The hook requires Python 3.9 or later and Git on `PATH`, a file inside a Git repository, and
a private plugin data directory supplied by the client.

## Contributing

- [Development setup, checks, and pull requests](docs/CONTRIBUTING.md)
- [Agent and Read hook benchmarks](benchmarks/README.md)
- [Release process](docs/RELEASING.md)
- [Security reporting](docs/SECURITY.md)
- [MIT + NO CLAUDE 1.0](LICENSE)

## References

- [AGENTS.md](https://agents.md), [Codex: AGENTS.md](https://developers.openai.com/codex/guides/agents-md),
  [Claude Code: memory](https://docs.claude.com/en/docs/claude-code/memory)
- [Claude Code best practices](https://www.anthropic.com/engineering/claude-code-best-practices),
  [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Skills: [specification](https://agentskills.io/specification),
  [best practices](https://agentskills.io/skill-creation/best-practices),
  [Anthropic examples](https://github.com/anthropics/skills), [OpenAI examples](https://github.com/openai/skills)
