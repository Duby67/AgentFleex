# Releasing AgentFleex

Versions follow [Semantic Versioning](https://semver.org/). While the version is `0.x`, the minor
number marks changed or removed behavior of skills and hooks, and the patch number marks fixes and
additions. Installed plugins update only when the version is raised. `develop` has no version of
its own; it carries the last released one until a release raises it.

## Preparing a release

A request to prepare a release or a release PR authorizes a version bump. If the need for a
bump comes from your own assessment, ask the user before changing the version.

Every merge into `main` is a release:

1. Create a task branch from `develop` following the [branch workflow](CONTRIBUTING.md#branches).
   Raise `project.version` in `pyproject.toml` above the latest tag, then run `uv lock` and the
   sync command to update both plugin manifests:

   ```bash
   uv run --locked python skills/fleex-repo/scripts/release.py \
     --manifest .claude-plugin/plugin.json --manifest .codex-plugin/plugin.json sync
   ```

2. Review `## Unreleased` for user-visible changes only. This section becomes the published
   release notes. Rename it to `## [x.y.z](https://github.com/Duby67/AgentFleex/releases/tag/x.y.z)`
   in the changelog and leave an empty `## Unreleased` above it.
3. Run the [local checks](CONTRIBUTING.md#checks), then open a pull request from the task branch
   into `develop`. Squash-merge it after checks pass.
4. Open a release pull request from `develop` into `main`. CI checks the source branch.
   The [release script](../skills/fleex-repo/scripts/release.py) checks that the version is above
   the latest tag, both manifests match, the new version has notes, and no entries remain
   under `## Unreleased`.
5. Merge with **Create a merge commit**. Squash and rebase merges rewrite the commits, so `main` and
   `develop` diverge.
6. On the push to `main`, CI reruns the release script's checks, then creates the tag and publishes
   the latest GitHub release with the version's notes.

A bug in a release is fixed on `develop` and shipped with the next patch version.
