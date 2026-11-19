# Scope

These skills keep a record of agent work outside the chat, so progress survives a closed window and a human can check it.

## In scope

- **Tracking work in GitHub Issues and Projects (v2)** instead of status documents (`github-project-tracking`).
- **Handing work between Claude Code sessions or to a subagent** with a message the receiver can act on (`agent-messaging`).
- **Presenting UI for sign-off and checking built UI** (`ux-review`).
- Small, standard-library scripts that remove friction a model would otherwise hit.

## Out of scope

- Other trackers (Jira, Linear, Asana). The ideas transfer, but the scripts and conventions here are GitHub-specific.
- Other agent harnesses. The skills are written and tested for Claude Code.
- Anything that needs a package install or a build step. Runtime code is Python 3.8+ standard library, plus Node 22+ built-ins for one script.
- Windows. The scripts assume a system `python3` on macOS or Linux.
- Design guidance. `ux-review` covers how a design is shown, recorded and checked, never how to design.

## The bar for a change

1. It fixes a failure you can reproduce, or removes a step that reliably goes wrong.
2. It can be checked: a self-test, or a fixture-mode eval that fails without it.
3. It does not add a second copy of state that can drift from GitHub.
