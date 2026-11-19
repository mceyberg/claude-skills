# Contributing

Read [SCOPE.md](SCOPE.md) first: every issue is judged against it.

## Where requests go

| You have | Go to |
|---|---|
| A bug in a skill or script | [Bug issue](../../issues/new?template=bug.yml) |
| A change to an existing skill | [Idea issue](../../issues/new?template=idea.yml) |
| A question | [Discussions](../../discussions), if enabled, otherwise an issue |

Pull requests are open to collaborators only. If you want a fix to land, describe it in an issue.

## For collaborators

No dependencies and no build step. Run these before opening a PR:

```bash
python3 scripts/test_check_version_bump.py
python3 skills/github-project-tracking/scripts/ghp.py selftest
python3 skills/ux-review/assets/signoff.py selftest
claude plugin validate .
```

CI runs the Python checks (`.github/workflows/checks.yml`).

- **Version bump.** Any change under `skills/`, `hooks/` or `.claude-plugin/plugin.json` (except `evals/`) must bump `version` in `.claude-plugin/plugin.json` by exactly one semver step. CI enforces it (`scripts/check_version_bump.py`). Add a line to [CHANGELOG.md](CHANGELOG.md) in the same PR.
- **Keep skills and scripts in sync.** `SKILL.md` is the deliverable; scripts only remove friction. When behaviour changes, update the prose, the script, and the matching fixture and eval under `test-fixtures/` and `skills/<skill>/evals/` together. See [CLAUDE.md](CLAUDE.md).
- **Commits** follow [Conventional Commits](https://www.conventionalcommits.org/): `type(scope): summary`.

## Issues written with AI

Agents are welcome to help, but you post the issue, so you own it:

- One problem per issue.
- Short. If it doesn't fit on one screen, cut it.
- Repro first: the steps that show the problem come before any analysis.
- No pasted specs, plans, or rewritten `SKILL.md` files. Describe the problem; the fix is for the maintainer to design.

`claude plugin validate .` warns that the root `CLAUDE.md` isn't loaded as plugin context. That's expected: it's guidance for contributors, not shipped behaviour.
