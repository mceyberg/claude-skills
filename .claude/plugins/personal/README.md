# Personal Skills (`personal-skills`)

A plugin bundling two project skills, registered from a marketplace at the
repo root (`.claude-plugin/marketplace.json`):

- **`github-project-tracking`** — track work in GitHub Issues/Projects instead
  of status docs. See `skills/github-project-tracking/SKILL.md`.
- **`agent-messaging`** — send messages between agent sessions. See
  `skills/agent-messaging/SKILL.md`.

Also ships a `PostToolUse` hook (`hooks/hooks.json`) that nudges toward
populating tracker issues whenever a plan is finalized — native `ExitPlanMode`
approval, or a superpowers plan file being written. The hook only surfaces a
reminder; it never creates issues itself.

## Requirements

- `python3` (3.8+, standard library only — no pip installs)
- `gh` >= 2.97, authenticated with the `project` scope (`gh auth refresh -s project`)
- macOS and Linux. Windows is not supported (the scripts assume a system `python3`).

## Install

```bash
claude plugin marketplace add https://github.com/mceyberg/claude-skills
claude plugin install personal-skills@personal-skills
```

Or, from a local clone (repo root):

```bash
claude plugin marketplace add ./ --scope project
claude plugin install personal-skills@personal-skills
```

Then restart the session (or start a new one) so the plugin's skills and hook
load. Verify with:

```bash
claude plugin list
claude plugin details personal-skills@personal-skills
```
