---
name: fleex-agents
description: Review, create, or shorten AGENTS.md. Keep only rules that change Codex’s decisions in this project.
---

# AGENTS.md

For a review, explain the proposed cuts without editing. For cleanup, edit only the requested
`AGENTS.md` files. Check inherited rules and keep overrides in their original scope.

For each instruction, name the project-specific mistake its absence would cause. If none,
delete it. Remove generic advice, routine agent behavior, obvious repository facts, skill
inventories, one-off requests, and duplicates. Do not rewrite boilerplate more concisely.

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
