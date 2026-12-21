---
name: fleex-skills
description: Wire and validate Codex skill discovery when adding, moving, or removing project skills.
---

# Codex skill discovery

Keep one copy of each project skill. For the shared layout, put project skills in `skills/`
and link `.agents/skills` to it with a relative `../skills` symlink. Keep local wiring out of
Git; preserve tracked plugin distribution metadata. If symlinks are unavailable, a single
native `.agents/skills/` directory works too. Do not keep both. Leave other client files alone.

Shared `fleex-*` skills come from the plugin. When moving a project skill, update references
and discovery together. Set `policy.allow_implicit_invocation: false` in `agents/openai.yaml`
for explicit-only skills.

Run `scripts/check.py` with Python 3.9+ from the target repository root. When discovery or
invocation changes, verify representative requests and near misses in Codex.
