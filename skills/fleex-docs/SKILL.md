---
name: fleex-docs
description: Maintain human-facing Markdown using verified project behavior. Use for README, TODO, and other human documentation. Do not use for AGENTS.md or skills.
---

# Docs

Write for the reader's task. Keep one canonical place for each fact, and keep enough local
context for this document to be useful on its own.

1. **Identify the reader and their goal.** Infer both from the request and surrounding text.
   Separate what this reader already knows from what they need to understand or do next.
2. **Verify the content.** Use the smallest source that proves the claim: code, tests,
   configuration, or workflows. A backlog is not evidence that behavior exists.
3. **Draft around the result or next action.** Remove repeated setup, generic praise, and
   summaries that add nothing. Replace vague claims with a concrete effect only if the
   evidence supports it. Leave clear sentences alone and keep the project's terms.
4. **Read back for meaning.** Keep facts, prerequisites, exceptions, uncertainty, and
   verification status that affect the reader. A shorter sentence is worse if it changes
   the answer. Follow the [editorial guide](references/editorial.md) for a substantial
   rewrite, new document, or unclear structure; use [examples](references/examples.md)
   when a tradeoff is hard to judge.

Update the canonical owner and only the links or summaries that need to change. Document
stable behavior; leave rapidly changing internals to code and tests. Remove migration-only
instructions once the cutover is confirmed. If the text exposes a defect in code or
configuration, report it and fix it only within scope. Do not copy secrets or real identifiers
from private examples, keep historical drafts, or change code to match the prose.

Use the project's documented language, the existing document's language, or the user's
language for a new document, in that order. For `TODO.md`, use the
[backlog guide](references/todo.md).

## Changelog and release notes

Record only user-visible changes in a changelog by default. Describe what changed for the
reader and any action they need to take. Keep internal-only changes in commit history or PRs.
Use the project's dedicated release notes when it has them. Otherwise, use the user-visible
changelog entries for publication.

## Check

Check names, paths, links, and claims that changed. Run the project's documentation checks.
Do not start a separate rewrite pass for an edit that already reads clearly.
