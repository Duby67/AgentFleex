# AgentFleex

<!-- markdownlint-disable-next-line MD033 -->
<img src=".claude-plugin/icon.png" alt="AgentFleex bot" width="128">

AgentFleex helps Claude Code and Codex agents navigate code and maintain repository rules, skills,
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

| Area | Role |
| --- | --- |
| Project | The repository's own rules, configuration, and documentation, including `AGENTS.md`, `README.md`, and `docs/`. |
| Tests and benchmarks | Tests in `tests/` verify behavior. Future benchmarks will measure how features affect agent work, including token consumption and action counts. |
| Plugin | The repository's main product for Claude Code and Codex, with its skills in `skills/`, hooks in `hooks/`, and client distribution metadata. |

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

## Skills

Invoke the repository setup skill with `$fleex-repo` in Codex or `/fleex-repo` in Claude Code.

| Skill | Owns | Invocation |
| --- | --- | --- |
| [fleex-agents](./skills/fleex-agents/SKILL.md) | Repository instructions for agents | automatic |
| [fleex-skills](./skills/fleex-skills/SKILL.md) | Shared skill discovery and wiring across clients | automatic |
| [fleex-docs](./skills/fleex-docs/SKILL.md) | Human-facing documentation | automatic |
| [fleex-hygiene](./skills/fleex-hygiene/SKILL.md) | Diagnose and fix lint, formatting, and type-check failures | automatic, on request or before a commit or PR |
| [fleex-index](./skills/fleex-index/SKILL.md) | Code and Markdown navigation | automatic |
| [fleex-repo](./skills/fleex-repo/SKILL.md) | Audit and setup of Git and GitHub files and settings, and the release mechanism | explicit |

## Hooks

On the first whole-file read of a text file over 400 lines, Claude Code's `Read` hook returns an
outline when one is available. Repeat the read to get the whole file. The hook needs Python on
`PATH` and a private plugin data directory supplied by the client.

## Contributing

- [Development setup, checks, and pull requests](docs/CONTRIBUTING.md)
- [Release process](docs/RELEASING.md)
- [Security reporting](docs/SECURITY.md)
- [MIT license](LICENSE)

## References

- [AGENTS.md](https://agents.md), [Codex: AGENTS.md](https://developers.openai.com/codex/guides/agents-md),
  [Claude Code: memory](https://docs.claude.com/en/docs/claude-code/memory)
- [Claude Code best practices](https://www.anthropic.com/engineering/claude-code-best-practices),
  [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Skills: [specification](https://agentskills.io/specification),
  [best practices](https://agentskills.io/skill-creation/best-practices),
  [Anthropic examples](https://github.com/anthropics/skills), [OpenAI examples](https://github.com/openai/skills)
