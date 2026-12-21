---
name: fleex-agents
description: Create, edit, or shorten AGENTS.md. Keep only rules that change Codex’s decisions in this project.
---

# AGENTS.md

What would Codex do differently without this line? Keep project constraints, required commands,
and meaningful exceptions with their exact triggers. Drop “Run tests carefully” but keep
“Use `uv run --locked` even for a single test.”

When asked to shorten, edit only `AGENTS.md` directly. Delete duplicates, generic advice,
reminders of built-in behavior, skill lists, one-off requests, and obvious repository facts.
Omit rules already enforced by configuration or tools unless Codex needs them to make a
decision before the check runs.
Replace repeated procedures with a trigger and a verified link to the current source.

Remove obsolete rules when a completed migration or active replacement confirms retirement.
Check relevant consumers, including CI and deployment. Keep uncertain rules and report why.
Flag contradictions.
