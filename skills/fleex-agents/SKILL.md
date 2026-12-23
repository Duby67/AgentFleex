---
name: fleex-agents
description: Review, create, or shorten AGENTS.md. Keep only rules that change Codex’s decisions in this project.
---

# AGENTS.md

Review without editing and explain proposed cuts. For cleanup, edit only the requested
`AGENTS.md` files. Check inherited rules and preserve each override's scope.

Keep a rule only if you can name the project-specific mistake it prevents.
Delete generic advice, routine behavior, obvious facts, skill inventories, one-off
requests, and duplicates instead of shortening them.

- Strip generic wording from mixed rules. “Read the code carefully and run all checks before
  a PR” becomes “Run all checks before a PR.” Keep exact commands, triggers, and exceptions.
- Drop rules enforced by tools unless they affect an earlier decision, such as selecting
  `uv run --locked`. Replace repeated procedures with a trigger and a verified link.
- Retire old workarounds after verifying the replacement covers the original failure.
  Check relevant consumers such as CI and deployment. Keep uncertain project constraints,
  explain the uncertainty, and flag contradictions.

Use the project's language. Group what survives under **Rules** for hard constraints,
**Development** for workflows, and **Architecture** for boundaries the tree cannot explain.
Omit empty sections. Never invent rules to fill them.
