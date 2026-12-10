# AgentFleex in other coding clients

These clients load portable `SKILL.md` packages. The selected model does not determine where
the files go. This installation includes skills and their resources; it does not install
AgentFleex hooks, register a marketplace plugin, or configure model providers.

## Install into one repository

Clone AgentFleex, then run one command from that clone. Replace the client and destination:

```bash
uv run --locked python skills/fleex-skills/scripts/install_portable.py qwen /path/to/project
```

Pass the root of an existing Git worktree. The installer copies each package from AgentFleex's
`skills/` into the selected client's directory. It refuses to overwrite a package or write through
a symlink. If an install fails while copying, it removes the packages created by that attempt.
Keep the generated packages and their `.agentfleex-portable` marker local. The installer leaves
`.gitignore` and client settings alone. To upgrade, move only the installed `fleex-*` directories
out of the discovery path, then rerun the installer from an updated AgentFleex checkout.

All four clients can also discover `.agents/skills/`. Use the client-specific directories below
to preserve each client's invocation policy. The installer checks for AgentFleex packages in the
worktree's `.agents/skills/` and, for OpenCode, `.claude/skills/`. Check user and parent discovery
paths for duplicates before installing.

| Installer client | Project skill directory | Verify or select a skill |
| --- | --- | --- |
| `gemini` | `.gemini/skills/` | Run `/skills list`; ask Gemini to use a listed skill |
| `qwen` | `.qwen/skills/` | Open `/skills`; select `fleex-docs` or explicitly invoke a manual skill |
| `kimi` | `.kimi-code/skills/` | Use `/skill:fleex-docs` (current Kimi Code CLI) |
| `opencode` | `.opencode/skills/` | Select `@fleex-docs` (OpenCode V2) |

## Manual-only skills and project instructions

- **[Gemini CLI skills](https://geminicli.com/docs/cli/skills/):** The portable installer does not
  register `fleex-repo` or `fleex-context`. The documented skills interface does not provide
  a manual-only registration equivalent. Do not expose these skills via Gemini's shared
  `.agents/skills/` alias either. If a separate setup already exposes them, remove that
  registration or disable them for this workspace. Keep existing
  [context settings](https://geminicli.com/docs/cli/gemini-md/); if needed, configure
  `context.fileName` to read `AGENTS.md` or import it from an existing `GEMINI.md`, not both.
- **[Qwen Code skills](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/):**
  The existing `disable-model-invocation` keeps these two skills user-invoked.
  [Qwen reads `AGENTS.md`](https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/);
  keep existing context configuration and do not duplicate rules in `QWEN.md`.
- **[Kimi Code CLI skills](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills):**
  Kimi accepts the existing `disable-model-invocation: true`. Invoke manual-only skills with
  `/skill:fleex-repo` or `/skill:fleex-context`. Kimi can use the existing project `AGENTS.md`.
- **[OpenCode skills](https://opencode.ai/docs/skills/):** OpenCode V2 honors
  `disable-model-invocation` unless an overriding `opencode/autoinvoke` is set. Use
  `@fleex-repo` or `@fleex-context` explicitly. OpenCode reads the project's
  [`AGENTS.md`](https://opencode.ai/docs/instructions/). Select DeepSeek through
  [OpenCode's provider configuration](https://opencode.ai/docs/providers/), not through AgentFleex.

After installation, verify discovery and a read-only documentation task. On clients that support
manual-only skills, verify both an explicit invocation and that a generic request does not
auto-activate the skill. Each client's trust settings and tool permissions still apply.
