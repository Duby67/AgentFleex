---
name: fleex-agents
description: Create, edit, or shorten AGENTS.md. Keep project-specific rules and verified commands that change what Codex does.
---

# AGENTS.md

Codex reads `AGENTS.md` directly. Work on that file only; leave other clients' files alone.
Keep what applies across tasks and cannot be inferred: project constraints, required commands,
and meaningful exceptions. Do not list installed skills.

When shortening, remove duplicate wording, generic advice, and facts visible in the tree or
manifests. Preserve the owner's rules, including their conditions and exceptions. Flag rules
that appear obsolete or contradictory instead of silently changing them.

A request to read a file once is not a standing rule. Keep task-specific procedures with their
owner and link to the narrowest verified section, stating when it applies. For example, link to
release instructions for a version bump rather than loading them at startup. Keep a required
command such as `uv run --locked` inline if it applies across tasks.
