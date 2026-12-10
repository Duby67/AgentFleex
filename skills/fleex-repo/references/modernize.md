# Local modernization review

Start read-only. Report what the project needs before proposing changes. Use this review for
legacy structure and maintainability, not runtime optimization or a migration to house defaults.

## Establish a baseline

1. Read [recorded decisions](decisions.md). Treat them as scoped project choices, not as evidence
   of current behavior or permission to apply changes.
2. Check worktree status and inventory tracked paths. Start with manifests, service files,
   entry points, build and install scripts, CI, and published interfaces. Follow relevant references
   rather than reading the entire codebase. State what was checked and what was not.
3. For each candidate, identify its actual consumers using the
   [cleanup evidence rules](cleanup.md#find-evidence). Separate unused from unverified:
   generated names, globs, conventional paths, and external users may not appear in text search.
   Leave dirty, ignored, untracked, and out-of-worktree paths alone.

## Review by responsibility

| Area | Inspect | Recommend only when supported |
| --- | --- | --- |
| Obsolete files | Verified replacements, retired generation or install paths, current consumers | Remove only with evidence of retirement and no remaining needed consumer. An unknown consumer blocks removal. |
| Layout and skills | Tool-required paths, placeholders, client discovery, manifests and packaging | Relocate to the appropriate owner. For duplicate agent skills, compare instructions, frontmatter, and relative resources; keep one canonical skill and supported client links or thin wrappers only after checking discovery and packaging. Preserve real client-specific differences. |
| Editor and local environment | Shared tasks, debugging, build or launch config, personal settings and caches | Keep shared setup. Propose ignoring only local entries; if already tracked, show an explicit untrack step that leaves the working copy intact. An ignore rule alone does not untrack files. |
| Tooling and developer quality of life | Language coverage, active rules, entry points in CI, hooks and scripts, unique checks | Consolidate tools only when coverage and invocation survive. Suggest a missing tool only for a named gap with a practical benefit; mark optional conveniences as optional. |

Use the owner's guidance for an area. Do not rewrite other skills or copy their templates into
the project simply because they exist.

## Present and apply

- Start the report with scope and applicable prior decisions, including changed assumptions.
  Then group by area: **Keep**, **Change or consolidate**, **Removal candidate**, or **Unknown**.
  Give each item a path, evidence, risk, and one verification. Separate low-risk changes from
  migrations with compatibility costs. Say what is deliberately not being touched.
- Show a short, ordered plan with exact paths and actions. Offer to record durable choices
  separately from one-off decisions. Do not use prior approvals to skip approval of current edits.
- Apply only agreed changes. For deletions follow the
  [cleanup apply rules](cleanup.md#apply-an-approved-plan); do not change GitHub settings,
  install tools, or alter release workflows as a side effect. Keep shared config when a
  personal-only rule suffices.
- Verify affected entry points on the final result: build or install references, discovery
  of the canonical skill in affected clients, editor tasks, or equivalent checks as relevant.
  Report anything that could not be verified and which decisions were actually recorded.

## Example

A former installer is documented as retired and no packaging step uses it: candidate to remove.
A similarly named script is still sourced by packaging: keep. Two agent copies use the same
instructions, but one contains a client-specific wrapper: consolidate shared content, preserve the
wrapper and verify both discovery paths. An editor folder has personal settings and a shared
debugger launch: propose ignoring the personal file only. If the owner previously chose to
keep the debugger launch, say why it remains and flag any new evidence that would change that.
