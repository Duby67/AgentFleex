# Editorial guide

Use the smallest section here that solves the writing problem. These are selection rules,
not mandatory headings or word counts.

## Decide what the reader needs

| Document | The reader needs to know | Usually omit |
| --- | --- | --- |
| README | What the project does, whether it fits, how to start, and the limitations that change that decision | A second project overview, internals, and steps already covered by a linked guide |
| Changelog | What works differently, who is affected, and whether they need to act | Refactor chronology, restated titles, and generic claims of improvement |
| PR description | Why the change is needed, what changed, and which checks ran or remain | A file-by-file inventory when the diff already answers it |
| How-to | Prerequisites, exact steps, what success looks like, and exceptions that affect recovery | Background the reader does not need to complete the task |
| Backlog | The observable problem and what would count as done | Implementation promises and duplicate history |

Assume competence, not knowledge of a project-specific quirk. A newcomer may need the first
working command, not a definition of Git. A maintainer may already know what a hook is but
still need to know why it is skipped on Windows. Do not make a procedure impossible to follow
by linking away a necessary prerequisite.

## Cut the right material

- Read the heading, nearby text, and relevant linked section. If a sentence repeats them
  without adding a condition, action, or consequence, remove it. Keep a short signpost when the
  reader needs it at that point.
- Ask whether the same sentence would fit almost any project. If so, replace it with a
  verified effect, limit, or action. If no such detail is available and the sentence adds no
  information, cut it rather than inventing specifics.
- Put the result or action early when useful. Name the actor when it matters. Use a simple verb
  and keep the project's established term. Do not force a fixed rhythm or remove useful connectors.
- Match the amount of explanation to the reader. Keep why a choice matters when it changes how
  they use or maintain the project. Preserve the existing voice when it already serves the task.

## Verify the edit

- Preserve scope, conditions, units, dates, negation, attribution, and uncertainty. Distinguish
  planned from shipped, local checks from CI, and a passing test from an unverified workflow.
- Preserve command text, paths, identifiers, and link destinations unless changing them is
  within scope and you can verify the replacements. Keep headings and anchors stable for
  ordinary edits.
- Start at the edited section and answer the reader's question. Restore anything needed to
  answer correctly. Stop once the answer is clear and the facts match.
