---
name: fleex-agents
description: Create, edit, or optimize AGENTS.md and CLAUDE.md: add missing rules from the shared catalog, tighten existing rules without changing their meaning, and remove default agent behavior, facade, and decoration. Use when creating, editing, shortening, or cleaning up AGENTS.md or CLAUDE.md. Do not use for skill files or human-facing documentation.
---

# AGENTS.md

`AGENTS.md` is paid for on every model request; each line must change what the agent does. It is
the single rules file and the only entry point for agents: Codex reads it natively, and when Claude
Code is in use, `.claude/CLAUDE.md` holds one line, `@../AGENTS.md`, so Claude Code imports the same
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

The repository owner's rules are decisions, not drafts. Change their form, never their meaning:

- shorten wording, merge duplicates, and turn prose into one imperative line, keeping every
  condition, exception, and named path, command, or tool;
- never weaken, widen, or reorder priorities of a rule, and never invent rationale for it;
- when a rule looks wrong, obsolete, or contradicts code or another rule, keep it and report it;
- move a long task-specific procedure to a skill only with the user's consent.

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

- Default agent behavior: "write clean code", "follow best practices", "read code before changing
  it", "write tests", "think step by step", "be careful", "don't make things up", role-play ("you
  are a senior engineer").
- Facts the agent infers cheaply from the repository: the language or framework visible in manifests,
  the directory tree, what a well-named file contains.
- Copies of facts owned elsewhere (link instead) and explanations for humans (move to docs).
- Facade: a line about the file itself, even inside a rule ("this file is loaded on every request"),
  a table of contents, badges, a closing summary, restated headings, rationale and history that
  change no behavior.
- Decoration: emoji, bold or ALL-CAPS emphasis, "IMPORTANT"/"CRITICAL"/"MUST" markers, horizontal
  rules, nested headings over one bullet, tables that are lists. Strong emphasis makes current models
  overapply a rule; plain imperative wording is enough.

## Add

Use the [rule catalog](references/rules.md) for shared rules. Add only rules that improve decisions
in this repository. Group them under Rules, Work, Language, and Report as needed. Keep concrete
choices such as the secrets provider and documentation language in the project that owns them.
Preserve existing owner-approved rules when the catalog changes. Change their meaning or remove
them only at the owner's direction.

## Gotchas

- A rule that looks like default behavior may encode a past incident ("never run migrations
  locally"); if it names something specific to the repository, it stays.
- Rules that only one client honors are still rules; do not drop them for portability.

## Check

Report changes to behavior, including removed constraints. Compare `wc -w AGENTS.md`
before and after. For each added or edited line, ask whether an agent would act differently without
it; if not, delete it. Check changed instruction files and their imports. Use the project's
broader checks when the task changes their inputs or reaches a required verification milestone.
