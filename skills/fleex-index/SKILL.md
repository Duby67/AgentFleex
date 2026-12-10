---
name: fleex-index
description: Find code and Markdown ranges using directory maps, outlines, or symbol search. Skip type-aware references, diagnostics, and refactoring.
---

# Index

Start with targeted search when you already know the name. If Claude Code's `Read` hook provides
an outline, use its ranges directly. Repeat the read only when the whole file is needed.

Run `scripts/index.py` (relative to this skill's directory) from anywhere in the repository with
Python 3.9+ (`python3`, or `python` on Windows). It needs only the standard library and `git`, and
reads tracked and untracked, non-ignored files. Path arguments are relative to the current
directory; output paths are relative to the repository root.

- `map [path] [--depth N]`: files and line counts per directory; start here in an unfamiliar
  repository.
- `outline <file>`: nested symbols or Markdown headings as `start-end kind name`.
- `show <file> <name> [--line N]`: the text of one symbol or section, with its decorators and doc
  comments; `name` may be qualified (`Class.method`, `Section.Subsection`).
- `find <name> [paths...]`: definitions of a symbol across the repository.
- `refs <name> [paths...]`: files that mention a whole word, most hits first, with line numbers.

Every command takes `--limit` (default 60 rows) and `--offset`; a trailer names the next offset.

## Requirements

If `python3` (`python` on Windows) or `git` is missing, tell the user what to install and use
bounded searches meanwhile. When the first output line reads `# patterns (ctags not found; ...)`,
the user can install Universal Ctags for exact symbols; tell them once per session, with the command
the line gives for their system.

## Accuracy

Code symbols come from Universal Ctags when it is installed, otherwise from per-language line
patterns. The first output line identifies the parser. Use `--backend ctags` to require Universal
Ctags or `--backend patterns` to skip it. Markdown, TOML, and YAML use their own parsers. Treat
code ranges as hints. Verify empty or surprising results with a bounded search and read.
`refs` matches text, including comments and strings, and misses aliased imports. Use an LSP
or language tools for type-aware references.
