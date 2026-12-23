---
name: fleex-index
description: Find code and Markdown ranges using directory maps, outlines, or symbol search. Skip type-aware references, diagnostics, and refactoring.
---

# Index

Search directly for known names. Use outlines to locate ranges in large files.

Run this skill's `scripts/index.py` anywhere in the repository with Python 3.9+
(`python3`, or `python` on Windows). It requires only the standard library and `git`.
It reads tracked and untracked files, excluding ignored files. Input paths start at
the current directory, output paths at the repository root.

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

The first line names the parser. Code uses Universal Ctags when available and
language-specific line patterns otherwise. Require Ctags with `--backend ctags` or
skip it with `--backend patterns`. Markdown, TOML, and YAML have dedicated parsers. Treat
code ranges as hints. Verify empty or surprising results with a bounded search and read.
`refs` matches text, including comments and strings, and misses aliased imports. Use an LSP
or language tools for type-aware references.
