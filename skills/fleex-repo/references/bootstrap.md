# Repository bootstrap

Use these steps within setup, refresh, or modernization after the
[repository audit](../SKILL.md#audit) or [modernization review](modernize.md) identifies
gaps. Audit even an empty directory or a Git repository without a first commit.

1. Establish which workflows the user wants. Inspect the worktree, including relevant untracked
   files, for existing docs, configuration, commands, and equivalent files in alternative
   locations. Check Git branches and tags when present, and GitHub settings when in scope.
2. Report what is already covered, what is missing, and what cannot be verified. Preserve
   existing conventions and deliberate omissions. If an area is partly configured, identify
   the missing piece and its expected integration with the existing setup. Resolve conflicting
   evidence before proposing a change to that area.
3. For each confirmed gap, select a relevant template from the local directory supplied by the
   user. If that directory is unavailable, report the access problem. If the directory is
   available but lacks a relevant template, identify any suitable bundled asset as an option
   in the plan. When no directory was supplied, use relevant bundled assets. In an empty
   repository, consider the complete set of requested workflows for this plan. When a PR
   template is needed, use the [bundled checklist](../assets/github/pull_request_template.md)
   if no user template covers it. Keep only verification items the target project runs and
   match their names to its checks.
4. Show the source and destination for each proposed addition, any changes to existing files,
   unresolved template values, and any GitHub settings to confirm. Apply the agreed plan
   through the [repository apply and check steps](../SKILL.md#apply). Recheck the relevant
   entry points, including existing commands or settings that the new files depend on.

## License

When authorized to add a license to a new project, use the owner's choice or default to
[MIT + NO CLAUDE 1.0](https://github.com/the-shop/mitnc/blob/c60939f0d38bcd3368c16680de33d2cf96adb87a/LICENSE).
Explain that MITNC excludes Anthropic and other parties defined in Section 2 and requires
redistributors to preserve that exclusion.

Copy the pinned text to `LICENSE`, replacing only the copyright line with the project's
verified year and holder. Ask for missing details. Use `LicenseRef-MITNC-1.0` where custom
identifiers are accepted. Never label MITNC as MIT. Preserve third-party notices.
