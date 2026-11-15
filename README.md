# claude-skills

A [Claude Code](https://docs.claude.com/en/docs/claude-code) plugin marketplace
with three skills for keeping project state out of your repo, moving work
between agent sessions and reviewing UI.

- **`github-project-tracking`** — track work in GitHub Issues and Projects
  instead of status docs: create epics and stories, decompose a plan into
  sub-issues, set board fields by name, wire up `blockedBy` dependencies, and
  close items with runnable evidence.
- **`agent-messaging`** — hand work between Claude Code sessions or to a spawned
  subagent, with a checklist for writing a handoff the receiver can act on
  without a round-trip.
- **`ux-review`** — present designs to the owner and check built UI: a canvas page
  per feature, Design inputs on tickets, 375/1280 screenshots, and a sign-off
  page with Submit. Read-only; projects override defaults in `CLAUDE.md`.

All three ship in a single plugin, `personal-skills`.

## Install

```bash
claude plugin marketplace add https://github.com/mceyberg/claude-skills
claude plugin install personal-skills@personal-skills
```

Restart the session so the skills and the plan-tracking hook load. Verify:

```bash
claude plugin list
```

### Local development

From a clone:

```bash
claude plugin marketplace add ./ --scope project
claude plugin install personal-skills@personal-skills
```

## Requirements

- `python3` (3.8+, standard library only — no pip installs)
- `gh` >= 2.97, authenticated with the `project` scope (`gh auth refresh -s project`)
- macOS and Linux. Windows is not supported (the scripts assume a system `python3`).

## License

MIT — see [LICENSE](LICENSE).
