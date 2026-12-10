# Editorial examples

These examples show how to improve a document without adding facts. Use them as examples of
judgment, not templates.

## README: cut what the reader already knows

**Before:** The plugin is the repository's main product for Claude Code and Codex, with its
skills in `skills/`, hooks in `hooks/`, and client distribution metadata.

**After:** Skills live in `skills/` and hooks live in `hooks/`.

The README introduction already names the plugin and its clients. The section gives people
a place to start. Mention distribution metadata when describing how to package the plugin.

## Changelog: name the observable effect

**Before:** Improved the resilience of context persistence across repository states.

**After:** In detached HEAD, `save` won't overwrite a note from another commit.

Keep the detached HEAD condition. The shorter “`save` won't overwrite a note” would be wrong:
updating a note at the same detached commit still works.

## PR: say what is still unknown

**Before:** Validation completed successfully across the workflow.

**After:** The unit tests passed locally. GitHub CI is still running.

This pair assumes these are the actual results. Keep the difference between a check that passed
and one that has not finished. Do not invent results to make the description more specific.

## How-to: leave a useful sentence alone

**Keep:** Use `clear` to remove the handoff.

In a section about session handoffs, the sentence gives a complete, actionable answer.
Adding an introduction or changing the wording would not help.

## Compare two revisions

Give both editors the same task, facts, and target reader. Hide which revision is which when
reviewing them. For a README, changelog, PR, and how-to, ask a concrete reader question and
record which version answers it more directly. Reject any revision that loses a required fact,
condition, next step, or verification status. Compare input and output tokens when the runner
reports them; a lower word count alone is not a win.
