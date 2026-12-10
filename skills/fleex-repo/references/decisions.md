# Local review decisions

Keep a small record of the user's lasting repository choices, not transcripts, audit dumps, or
instructions that override the current task. This record serves only explicitly invoked
repository audits; it is separate from session handoffs.

## Read and report

- Resolve the repository's common Git directory using
  `git rev-parse --path-format=absolute --git-common-dir` from the target worktree. Read only
  `agentfleex-repo-decisions.md` in that directory. This is local to the clone, shared by
  linked worktrees, and does not travel through Git. If the file is absent, review normally.
- Resolve real paths before access. If the Git directory sits inside an ordinarily trackable
  path, or the note is a symlink or is not a regular file, do not access it. If access is blocked,
  report it; do not silently put the record in the checkout or another location.
- At the top of each review, state the applicable decisions and why they matter. Example:
  “Keeping the tracked editor launch config, as previously agreed, because it defines the team's
  debug entry point.” Do not silently omit a relevant exception or recite unrelated ones.
- Recheck assumptions against current files and consumers. Call out stale, conflicting, or now
  unverified decisions and their impact, and ask before replacing them. Decisions from another
  branch apply only when the stated scope matches. Never treat a saved decision as consent to
  delete, untrack, or otherwise modify a path in the current review.

## Record after an approved review

- Record choices agreed as project defaults during the review. Do not save proposals,
  assumptions, sensitive values, approvals for one-off changes, or choices the user declined to
  remember. If duration is unclear, surface it as a choice in the approval plan rather than
  inferring a default.
- In one Markdown entry per decision, include the path or tool, scope (including branch if
  limited), choice, reason, and a condition that would make it worth reconsidering. Keep only the
  latest approved version of each decision; do not append an audit history.
- Read the current record before updating, preserve unrelated decisions, and leave the file alone
  if nothing changed. Replace atomically using a temporary file in the same Git directory.
  On access errors, report what was not saved and do not write to the worktree as a fallback.
  Summarize the choices saved in the final report so the user can correct them.
