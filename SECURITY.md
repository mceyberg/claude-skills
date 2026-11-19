# Security policy

## Reporting a vulnerability

Please report security issues privately through GitHub's
[private vulnerability reporting](https://github.com/mceyberg/claude-skills/security/advisories/new)
instead of opening a public issue. Expect an acknowledgement within a week.

## Scope

This repo ships Claude Code skills plus small standard-library Python and Node
scripts. They run `gh` (GitHub CLI) with your own credentials and write only to
GitHub Issues/Projects you point them at. Reports about unintended writes,
command injection through issue or file content, or credential exposure are in
scope. The scripts never read or store tokens themselves.
