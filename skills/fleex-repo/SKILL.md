---
name: fleex-repo
description: Explicit repository setup, modernization and cleanup reviews, GitHub setup, and release maintenance.
disable-model-invocation: true
---

# Repository

Run only when the user explicitly names or selects `fleex-repo`.

- **Repository setup or bootstrap:** start with the audit below.
- **Modernization:** follow the [read-only local review](references/modernize.md).
- **Obsolete files only:** follow the [local cleanup guide](references/cleanup.md).
- **GitHub setup or refresh:** audit the requested workflows and use the [GitHub guide](references/github.md).
- **Release maintenance:** follow the [release guide](references/release.md).
- **One area or runtime performance:** keep the narrower scope and defer to its owner.

For any audit of a local checkout, read and surface applicable
[recorded decisions](references/decisions.md). Use the [bootstrap guide](references/bootstrap.md)
for confirmed setup, refresh, or modernization gaps, within the requested scope.

## Preserve branch and version conventions

- When branches are in scope, check contribution rules, recent PR bases and branch names, and CI
  or deployment filters.
  Preserve the default branch, task naming, and release flow independently.
- Check release docs, tags, manifests, and publishing config when versions are in scope.
  Preserve the project's version scheme, tags, version source, and bump rules.
- Report conflicting or missing evidence. Use prior decisions only when current evidence supports
  them. Propose a [branch default](references/github.md#default-branch-workflow) or
  [release default](references/release.md) only for a needed workflow with no existing convention,
  and apply it after agreement. Keep intentionally unversioned projects unversioned in local reviews.

## Audit

Audit without changing files or settings. Select the assets relevant to the requested workflows
and compare their behavior with the project's files, CI, and GitHub settings. For each actionable
gap, cite the asset, show the current behavior, and explain what alignment would change.
Respect deliberate project conventions and identify settings you could not verify.

- Assess existing files against the project's needs. Report missing files only when they support
  a requested workflow or a tool the project already uses.
- Keep the project's license choice, including an intentional lack of a license. If licensing is
  in scope and a new project has no choice yet, [propose the default](references/bootstrap.md#license).
  Do not add or replace a license without the owner's approval.
- Consider `SECURITY.md` only for public repositories when the request covers public maintenance
  or vulnerability reporting. Consider `CONTRIBUTING.md` only for projects with multiple
  contributors when the request covers collaboration. These requests need not name the files.
- Configure Dependabot only when the user explicitly asks for Dependabot.
- Check workflow conventions against the [GitHub guide](references/github.md).

## Owners

- `AGENTS.md` and `.claude/CLAUDE.md`: $fleex-agents.
- Project skills and agent skills symlinks: $fleex-skills.
- Human-facing text, including changelog entries: $fleex-docs.
- Linters, formatters, pre-commit, uv, and `.editorconfig`: $fleex-hygiene.

This skill owns Git files, GitHub settings and workflow orchestration, and the release contract.
CI invokes the project's existing checks. For release validation in pre-commit, keep the release
command with the release mechanism and configure its invocation with $fleex-hygiene.

## Layout

The root keeps only files a tool requires there: `README.md`, `LICENSE`, `AGENTS.md`,
`.gitignore`, `.gitattributes`, `.editorconfig`, `.pre-commit-config.yaml`, and package manifests.
Human docs, including `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, and `TODO.md`, live in
`docs/`; GitHub-only files in `.github/`. Move an existing file only with the user's consent, and
update every link to it in the same change.

## Apply

- Show the plan (files to add or move, settings to change) and apply it after the user agrees.
- Use `assets/` or the agreed bootstrap source. Fill placeholders with verified values,
  adapt templates to project conventions, and merge with existing files or report differences.
  Preserve unrelated configuration and settings.
- Run each `gh` command that changes GitHub settings only after the user confirms it.

## Check

Run the project's relevant checks on changed inputs. Reuse results for unchanged inputs and
read back only GitHub settings that changed.
