# Local repository cleanup

Keep a review read-only. A request to clean up authorizes scoped changes without a second
approval for each path. For instructions alone, use $fleex-agents and stay within the
requested `AGENTS.md` files.

## Set scope

Check `git status --short` and `git ls-files -- <scope>`. Start with named paths. For a general
cleanup, focus on repository tooling, documentation, and legacy artifacts. Leave staged and
unstaged user edits, untracked and ignored files, submodules, and unrelated settings alone.
Do not follow symlinks outside the worktree.

## Find evidence

Identify each candidate's purpose, producer, replacement, and consumers. Check relevant CI,
build, installation, packaging, deployment, documentation, globs, and conventional paths.
Require a completed migration, a verified replacement in use, or a duplicate with a confirmed
canonical copy and no distinct consumer. Age and zero search hits prove nothing.

For example, remove a retired installer and fix its documentation when the replacement is
active and callers have migrated. Keep a script still invoked by deployment. If external use
is uncertain, keep that file, explain the uncertainty, and continue with verified changes.

## Apply

For an audit, report findings and stop. For a requested cleanup, recheck affected paths,
remove only verified obsolete tracked files, and update affected references together.
Avoid blanket deletion, resets, and unrelated formatting. If a necessary edit falls outside
scope, leave that candidate intact and explain the dependency.

Review the diff, check remaining references and affected consumers, and run relevant project
checks. Report changes, uncertainties, and checks actually run. Follow local commit rules.
Push or publish only with separate authorization.
