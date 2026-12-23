# Editorial examples

Adapt these examples to verified facts. Avoid copying them as templates.

## README: cut what the reader already knows

**Before:** The plugin is the repository's main product for Codex, with its
skills in `skills/`, tests in `tests/`, and distribution metadata.

**After:** Skills live in `skills/` and tests in `tests/`.

The README introduction already names the plugin and Codex. The section gives people
a place to start. Mention distribution metadata when describing how to package the plugin.

## Changelog: name the observable effect

**Before:** Improved the resilience of context persistence across repository states.

**After:** In detached HEAD, `save` won't overwrite a note from another commit.

Keep the detached HEAD condition. The shorter “`save` won't overwrite a note” would be wrong:
updating a note at the same detached commit still works.

## PR: say what is still unknown

**Before:** Validation completed successfully across the workflow.

**After:** The unit tests passed locally. GitHub CI is still running.

Report these results only if verified. Distinguish passed checks from pending ones.

## How-to: leave a useful sentence alone

**Keep:** Use `clear` to remove the handoff.

The handoff section already supplies the context. The sentence gives the complete action.

## Compare two revisions

Give both editors the same task, facts, and target reader. Hide which revision is which when
reviewing them. For a README, changelog, PR, and how-to, ask a concrete reader question and
record which version answers it more directly. Reject any revision that loses a required fact,
condition, next step, or verification status. Compare input and output tokens when the runner
reports them; a lower word count alone is not a win.
