---
name: fleex-hygiene
description: Run or fix configured lint, formatting, and type checks for diagnostics or before a commit or PR. Set up checks on request.
---

# Hygiene

Follow the repository's commands and CI configuration. Reproduce failures with the fastest
applicable check, fix the cause, and rerun it. Before a commit or PR and after substantial
changes, run the checks required at that stage. Reuse results for unchanged inputs.

- Prefer existing pre-commit hooks or tasks that run the check.
- Use formatters and safe autofixes. Keep existing rules and report unrelated failures.
- If the commands are unclear, run `scripts/checks.py` with Python 3.9+ from the repository. It
  lists configured checks and CI commands. Replace `{files}` with relevant changed files.
  Report missing tools or use the project's documented setup when authorized.
- For requested tooling setup, follow [the setup guide](references/setup.md).
