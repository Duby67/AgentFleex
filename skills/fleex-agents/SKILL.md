---
name: fleex-agents
description: Create, edit, or shorten AGENTS.md and CLAUDE.md using the shared rule catalog. Preserve existing rule meaning. Skip skill files and human-facing docs.
---

# AGENTS.md

Use `AGENTS.md` as the sole source of rules. Codex reads it natively. When Claude Code is in use,
`.claude/CLAUDE.md` holds one line, `@../AGENTS.md`, so Claude Code imports the same
file. Other agents' instruction files reference `AGENTS.md` through their own import mechanism and
hold no independent rules. Claude Code is in use when it is the client you run in, `.claude/`
exists, or the user says so; otherwise create neither `.claude/` nor the file. A root `CLAUDE.md`
moves there, its rules merged into `AGENTS.md`. Ignore local agent directories in Git, except
required plugin distribution metadata.

It holds only what every task needs and the agent cannot infer: one or two sentences on what the
project is and is not, hard invariants whose violation is costly, and pointers to canonical owners
the agent would not find on its own. Skills are found by their `description`, so it never lists or
routes between them.

## Keep the owner's rules

- Shorten wording and merge duplicates. Preserve meaning, priority, conditions, exceptions,
  named paths, commands, and tools, including rules enforced by just one client.
- Keep project-specific constraints even if they resemble default advice (for example,
  "never run migrations locally"). Keep and report apparently obsolete or conflicting rules.
- Move an owner-approved procedure to a skill only with the user's consent.

## Keep task details with their owner

- When asked to read or use a file, use it for the current task. Add an enduring rule only
  when the user asks to make the behavior persistent. Extract the intended behavior without
  copying the request, excerpts from the file, or surrounding examples. Preserve any explicit
  standing requirement to read a specific section and its original trigger.
- Keep constraints that apply across tasks directly in `AGENTS.md`. For a task-specific
  procedure, state when it applies and link to the relevant section of its owning file.
  Keep the steps, examples, and long command lists there. If that section does not exist,
  propose a home for the details before moving any existing owner-approved procedure.
- Link to the narrowest verified section and make its trigger explicit. For example, link
  to the branch workflow for branch work and to the release instructions for a release or
  version bump. Include a command inline when it applies broadly, such as the required
  Python runner. Avoid blanket instructions to read all linked files at startup.

## Remove

- Generic advice and role-play, such as "write clean code" or "you are a senior engineer".
- Facts visible in manifests, the tree, or well-named files. Link to facts with a canonical
  owner and move human explanations to docs.
- Self-descriptions, tables of contents, badges, summaries, and rationale that change no action.
- Decorative emphasis, emoji, horizontal rules, and headings or tables that could be simple bullets.

## Add

Use the [rule catalog](references/rules.md) for shared rules. Add only rules that improve decisions
in this repository. Group them under Rules, Work, Language, and Report as needed. Keep concrete
choices such as the secrets provider and documentation language in the project that owns them.

## Check

Report changes to behavior, including removed constraints. Compare `wc -w AGENTS.md`
before and after. For each added or edited line, ask whether an agent would act differently without
it; if not, delete it. Check changed instruction files and their imports. Use the project's
broader checks when the task changes their inputs or reaches a required verification milestone.
