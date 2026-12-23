---
name: fleex-docs
description: Write or edit human-facing Markdown, including README and TODO, using verified project behavior. Skip AGENTS.md and skill files.
---

# Docs

1. **Identify the reader's goal.** Infer what they already know and what they need next
   from the request and surrounding text.
2. **Verify claims** against the smallest relevant source in code, tests, configuration,
   or workflows. A backlog cannot prove a feature exists.
3. **Draft around the result or next action.** Remove repeated setup, generic praise, and
   summaries that add nothing. Replace vague claims with a concrete effect only if the
   evidence supports it. Leave clear sentences alone and keep the project's terms.
4. **Read back for meaning.** Keep facts, prerequisites, exceptions, uncertainty, and
   verification status that affect the reader. A shorter sentence is worse if it changes
   the answer. Follow the [editorial guide](references/editorial.md) for a substantial
   rewrite, new document, or unclear structure; use [examples](references/examples.md)
   when a tradeoff is hard to judge.

Update each fact in its canonical document and revise affected links or summaries. Keep
enough local context for the reader's task. Document stable behavior and leave rapidly changing
internals to code and tests. Remove migration-only instructions once the cutover is confirmed.
Report code or configuration defects and fix them only within scope.
Do not copy secrets or real identifiers from private examples, keep historical drafts,
or change code to match the prose.

Follow the project's language policy. Otherwise preserve the document's language or
use the user's language for a new document. For `TODO.md`, use the
[backlog guide](references/todo.md).

## Changelog and release notes

Record only user-visible changes in a changelog by default. Describe what changed for the
reader and any action they need to take. Keep internal-only changes in commit history or PRs.
Use the project's dedicated release notes when it has them. Otherwise, use the user-visible
changelog entries for publication.

## Check

Check names, paths, links, and claims that changed. Run the project's documentation checks.
