# Local repository cleanup

Use this route to find obsolete tracked repository files without changing the project's behavior.
Do not install missing files, adopt house conventions, change GitHub settings, or broaden the
task to releases. Treat a request to clean up broadly as permission to audit, not permission to
delete. A request to optimize runtime code is not repository cleanup.

## Set scope

- Identify the worktree and affected paths. Run `git status --short` and use
  `git ls-files -- <scope>` for the tracked inventory. Start with named paths; if none were
  named, focus on repository service files, docs, and apparent legacy scripts or artifacts
  rather than scanning the whole codebase. State the actual scope in the report.
- Use the owner's scope for each area from the main skill. A separate request to edit docs or
  agent rules stays with that area; it does not authorize repository-wide cleanup.
- Report but leave existing staged or unstaged edits, untracked and ignored files, submodules,
  and paths outside the worktree alone. Do not follow symlinks out of the worktree or read
  ignored local artifacts to decide whether they can be deleted.

## Find evidence

For each candidate, identify its purpose, producer, replacement if any, and actual consumers.
Use targeted searches for paths and names, then read the few relevant consumers. Check config,
build and install scripts, CI, packaging manifests, globs, docs, and published interfaces as
applicable. A file can be used by convention or by an external caller without a literal
reference in the repository. State such gaps explicitly.

Look for positive evidence of obsolescence: a documented and completed migration, an old
generated artifact with a confirmed replacement, or a duplicate with a verified canonical
owner and no distinct consumer. Age, similar names, matching bytes, and zero text matches
alone do not prove a file is obsolete.

Use one result per candidate:

| Result | Evidence needed |
| --- | --- |
| Keep | Name the current consumer, requirement, or project decision. |
| Change | Explain the discrepancy and the smallest correction. |
| Remove candidate | Name the evidence it is obsolete and the checked consumers. |
| Unknown | Name the unverified consumer or fact; leave it alone. |

Give the path, evidence location, risk, and proposed verification for each change or removal.
If nothing can be removed safely, say so. If no caller can be found for a documented legacy
entry point but external consumers cannot be checked, report it as unknown.

## Apply an approved plan

Stop after presenting the audit unless the user has approved the exact paths and actions.
Before applying, recheck status and relevant evidence; leave new edits and changed candidates
untouched and report them. Use scoped edits, never `git clean`, recursive blanket deletion,
reset, or unrelated formatting. Update broken references in the same agreed change; if the fix
requires edits outside the agreed scope, stop and show the extra paths first. Do not commit,
push, publish, or change remote settings as part of this route.

After applying, review the diff and run the project's smallest relevant verification for
affected consumers. Rerun the same scoped audit to catch missed references and confirm it
does not propose the same change again. Report what actually changed and what could not be
verified. Do not treat a text-only search as verification of an external or dynamic consumer.

## Examples

- **Audit only:** “What old installer files can go?” Inventory the installer paths and report
  evidence; do not make a change when the ask only seeks findings.
- **Two similar scripts:** A migration note retires `scripts/legacy-setup.sh`, the current
  entry point is verified, and the old file has no users in the checked install and packaging
  paths: removal candidate. `scripts/setup-old.sh` is still sourced by packaging: keep.
- **Minimal project:** “Prepare only the necessary files for this Shell project” is setup, not
  deletion. Use the existing setup route and the requested workflow; do not add release
  files or assume that absent files are missing requirements.
