---
name: fleex-skills
description: Wire and validate Codex skill discovery when adding, moving, or removing project skills.
---

# Codex skill discovery

Keep one copy of each project skill in `skills/` and link `.agents/skills` to `../skills`
with a relative symlink. If symlinks are unavailable, use only `.agents/skills/`.
Keep local wiring out of Git. Preserve tracked plugin metadata and other client files.

Shared `fleex-*` skills come from the plugin. When moving a project skill, update references
and discovery together. Set `policy.allow_implicit_invocation: false` in `agents/openai.yaml`
for explicit-only skills.

Run `scripts/check.py` with Python 3.9+ from the target repository root. When discovery or
invocation changes, verify representative requests and near misses in Codex.
