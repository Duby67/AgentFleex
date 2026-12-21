# TODO

States: `- [ ]` open, `- [-]` declined.
Tags: `#bug`, `#security`, `#reliability`, `#feature`, `#tokens`, `#ci`, `#tests`, `#docs`,
`#chore`.

## P3 — features

- [ ] Run the [handoff benchmark](../benchmarks/README.md#fresh-session-handoff) #tokens #tests
  - Compare successful fixes and combined costs in Codex with current and stale handoffs.

- [ ] Run the [Read hook quality benchmark](../benchmarks/README.md#read-hook-quality) #tokens #tests
  - Compare enough paired agent sessions to decide whether to keep the default hook.
- [ ] Benchmark individual navigation commands against native search and bounded reads #tokens
  - Include fallback parsing without ctags.
- [ ] Automate skill activation tests #tests
  - Check whether `claude plugin eval` can automate representative trigger and near-miss cases.
