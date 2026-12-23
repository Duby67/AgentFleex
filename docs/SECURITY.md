# Security policy

## Supported versions

Only the latest release gets security fixes.

## Reporting a vulnerability

On GitHub, open the repository’s **Security** tab and choose **Report a vulnerability**.
Keep vulnerability reports out of public issues, pull requests, and discussions.

Include the following details in your private report.

- AgentFleex version, Codex version, and operating system
- Steps to reproduce the problem or a minimal repository
- Impact and, if you can verify it, whether the latest release is affected

## Scope

Report unexpected execution of repository code or downloaded tools, command injection
through file names or configuration, and unauthorized access to local plugin data.

- The index script runs Git and, when available, Universal Ctags.
- The handoff skill stores the brief and preview in local Git metadata. The startup hook
  uses Python and Git to display a reminder. Keep sensitive data out of titles because
  they can appear in the Codex UI and event stream.
- Skill scripts call Git and print check commands without running them. The agent runs
  linters and type checkers only when requested by the user or required by the task.

This policy excludes Codex itself and the behavior of linters once they start.
