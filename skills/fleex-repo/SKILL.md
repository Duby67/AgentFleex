---
name: fleex-repo
description: Explicit repository setup, modernization and cleanup reviews, GitHub setup, and release maintenance.
disable-model-invocation: true
---

# Repository

Apply shared organization principles to the repository's actual needs and existing conventions.

## Choose a route

Run only when the user explicitly names or selects `fleex-repo`. Never invoke it automatically.

- **Set up a new or partially configured repository:** start with the audit below.
- **Modernize an old repository:** use the [local modernization review](references/modernize.md).
  An explicit request to review and modernize the repository selects this route without a
  special command. Review first; do not write files, install templates, or change GitHub settings.
- **Only find obsolete files:** use the [local cleanup guide](references/cleanup.md).
- **Set up or refresh GitHub workflows and settings:** use the remaining sections below. Do not
  turn a local review into GitHub setup or a release.
- **One area or runtime performance:** keep the narrower scope and defer to the relevant owner.

For any audit of an existing local checkout, read and surface applicable
[recorded decisions](references/decisions.md) before recommending changes.

During setup, refresh, or modernization, use the [bootstrap guide](references/bootstrap.md)
automatically for confirmed gaps in the requested workflows. A request using the word
`bootstrap` follows the same setup cycle. Keep cleanup-only and review-only work within
the requested scope.

## Preserve branch and version conventions

When the task touches branches or versions, identify the project's existing practice first:

- **Branches:** consult contribution rules, recent PR bases and branch names, and CI or
  deployment filters. Preserve the default branch, task naming, and release flow independently.
- **Versions:** consult release docs, recent tags, manifests, and publishing config. Preserve the
  version scheme, tag format, version source, and bump rules that the project uses.
- If evidence conflicts or is unavailable, state what is uncertain instead of assuming the
  project has no convention. Use an applicable prior decision only while it fits current evidence.
- If the project has no convention for a needed workflow, propose an optional default from the
  [GitHub guide](references/github.md#default-branch-workflow) or
  [release guide](references/release.md). Apply it only after agreement. Do not propose
  adding release versioning to an intentionally unversioned project as part of a local review.

## Audit

Audit without changing files or settings. Select the assets relevant to the requested workflows
and compare their behavior with the project's files, CI, and GitHub settings. For each actionable
gap, cite the asset, show the current behavior, and explain what alignment would change.
Respect deliberate project conventions and identify settings you could not verify.

- Assess existing files against the project's needs. Report missing files only when they support
  a requested workflow or a tool the project already uses.
- Keep the project's license choice. A private project may have no license file.
- Consider `SECURITY.md` only for public repositories when the request covers public maintenance
  or vulnerability reporting. Consider `CONTRIBUTING.md` only for projects with multiple
  contributors when the request covers collaboration. These requests need not name the files.
- Configure Dependabot only when the user explicitly asks for Dependabot.
- Conventions: actions pinned by full commit SHA with a version comment, top-level
  `permissions: contents: read`, and the repository's established branch workflow.

## Owners

Each area has one owner; follow it instead of repeating it here:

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
- Select templates for the agreed workflows from `assets/` or the agreed bootstrap source.
  Replace each placeholder with a
  verified project value. Merge with existing files or report differences.
- When refreshing an existing repository, apply the agreed audit findings and preserve
  unrelated configuration and project-specific settings.
- Adapt templates to the verified conventions. A template's branch names, version rules, or
  merge settings are not evidence that the project should change them.
- GitHub files and settings: [the GitHub guide](references/github.md). Versions, changelog, and
  releases: [the release guide](references/release.md); skip them for a repository with no
  releases.
- Changing GitHub settings is outward-facing: run each `gh` command that changes them only after
  the user confirms it.

## Check

Run the project's relevant checks on changed inputs. Reuse results for unchanged inputs and
read back only GitHub settings that changed.
