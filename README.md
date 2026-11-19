# claude-skills

Skills for [Claude Code](https://docs.claude.com/en/docs/claude-code) that keep a record of agent work outside the chat: issues that stay current, handoffs another session can act on, and UI sign-off a human can check.

Status in a markdown file goes stale on the next merge. These skills move it somewhere that doesn't: GitHub Issues and Projects, a message written for the receiver, a sign-off page.

## Skills

- [**`github-project-tracking`**](skills/github-project-tracking/SKILL.md): track work in GitHub Issues and Projects instead of status docs. Create epics and stories, decompose a plan into sub-issues, set board fields by name, wire up `blockedBy` dependencies, set native issue types, and close items with runnable evidence.
- [**`agent-messaging`**](skills/agent-messaging/SKILL.md): hand work between Claude Code sessions or to a spawned subagent, with a checklist for a handoff the receiver can act on without a round-trip.
- [**`ux-review`**](skills/ux-review/SKILL.md): present designs to the owner and check built UI. A canvas page per feature, design inputs on tickets, 375/1280 screenshots, and a sign-off page with Submit. Read-only; projects override defaults in `CLAUDE.md`.

All three ship as one plugin, `agent-workflows`, which also adds a hook that nudges you to file tracker issues when a plan is approved. The hook only reminds; it never creates anything.

## Install

```bash
claude plugin marketplace add mceyberg/claude-skills
claude plugin install agent-workflows@mceyberg
```

Restart the session so the skills and hook load, then check:

```bash
claude plugin list
```

From a clone, for development:

```bash
claude plugin marketplace add ./ --scope project
claude plugin install agent-workflows@mceyberg
```

## Requirements

- `python3` 3.8+ (standard library only, no pip installs)
- `gh` 2.97 or later, authenticated with the `project` scope: `gh auth refresh -s project`
- Node 22+ and Google Chrome, for `ux-review` screenshots only
- macOS or Linux. Windows isn't supported.

## Contributing

Read [SCOPE.md](SCOPE.md) and [CONTRIBUTING.md](CONTRIBUTING.md). Pull requests are open to collaborators only; file an issue for anything else. Security reports go through [SECURITY.md](SECURITY.md).

## License

MIT, see [LICENSE](LICENSE).
