# TODO

States: `- [ ]` open, `- [-]` declined.
Tags: `#bug`, `#security`, `#reliability`, `#feature`, `#tokens`, `#ci`, `#tests`, `#docs`,
`#chore`.

## P3 — features

- [ ] Measure the read hook in agent sessions #tokens #tests
  - Use the three repositories from the [hook replay](../benchmarks/README.md#read-hook-replay).
    Compare quality, tool calls, time, and tokens with the hook enabled and disabled.
- [ ] Benchmark individual navigation commands against native search and bounded reads #tokens
  - Include fallback parsing without ctags.
- [ ] Automate skill activation tests #tests
  - Check whether `claude plugin eval` can automate representative trigger and near-miss cases.
