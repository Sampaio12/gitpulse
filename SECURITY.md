# Security Policy

GitPulse is a read-only, local analytics tool:

- It runs `git log` in the directory you point it at and reads working-tree
  files to count lines. It never modifies a repository.
- It makes no network requests and collects no telemetry.
- Reports can reveal author names/e-mails already present in your Git
  history — review a report before sharing it outside your team.

Report vulnerabilities via a GitHub issue marked `security` or privately to
the maintainer. Supported version: the latest `main`.
