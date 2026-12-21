# Security policy

## Supported versions

Only the latest release gets security fixes.

## Reporting a vulnerability

Report privately through GitHub: open the repository's **Security** tab and choose **Report a
vulnerability**. Do not open a public issue, pull request, or discussion for a vulnerability.

Include the affected plugin version, the Codex version and operating system,
the steps or a minimal repository that reproduces the problem, and its impact. If possible,
check whether the issue also occurs in the latest release.

## Scope

AgentFleex starts other programs from inside your agent session:

- the index script calls `git` and, when installed, Universal Ctags;
- the session handoff skill stores its brief and preview in the worktree's local Git metadata.
  The startup hook runs Python and Git to display a reminder. Keep sensitive data out of
  titles, which can appear in the Codex UI and event stream.
- skill scripts call `git` and print check commands without running them; the agent runs the
  repository's linters and type checkers only when a task or the user asks for them.

In scope, for example: a script running repository code or a downloaded tool on its own,
command injection through file names or configuration, and plugin data that another local user can
read or change. Out of scope: what a linter does once it runs, and the behavior of Codex itself.
