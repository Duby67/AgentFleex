# Local modernization

Review the requested areas against current usage and [recorded decisions](decisions.md).
Use the [cleanup scope and evidence checks](cleanup.md) for tracked files. Follow actual
consumers from entry points, manifests, CI, and deployment. Keep runtime optimization separate.

- **Agent instructions.** Use $fleex-agents on each in-scope `AGENTS.md`. Compare nested
  instructions with inherited rules. Preserve local exceptions and verify commands and links
  from the directory where they apply.
- **Obsolete files.** Check migrations and replacements against the
  [evidence requirements](cleanup.md#find-evidence).
- **Layout and skills.** Verify discovery, relative resources, and packaging before consolidating
  duplicates. Preserve intentional differences.
- **Editor settings.** Keep shared tasks and launch configurations. Distinguish personal
  preferences from team requirements. Ignoring a file does not untrack it.
- **Tooling.** Check which rules each tool enforces and where it runs. Consolidate only when
  those checks remain covered.

For a review, report actionable findings with paths, evidence, and uncertainties. For a
requested cleanup, [apply verified changes](cleanup.md#apply) within scope. Leave unrelated
tool installation, release workflows, and remote settings alone. Verify affected entry points.
