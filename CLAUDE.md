# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A Claude Code plugin marketplace shipping one plugin, `agent-workflows`, with three skills:

- `github-project-tracking` — track work in GitHub Issues/Projects v2 instead of status docs
- `agent-messaging` — hand work between Claude Code sessions or to a subagent
- `ux-review` — present designs and check built UI (sign-off page, canvas conventions)

All runtime code is Python 3.8+ standard library only. No pip, no build step, no package manager. The one exception is `skills/ux-review/assets/capture.mjs`, Node 22+ built-ins only (headless Chrome).

## Layout

The repo root *is* the plugin (the marketplace entry uses `"source": "./"`).

```
.claude-plugin/marketplace.json          marketplace manifest
.claude-plugin/plugin.json               plugin manifest — `version` is CI-enforced; lists every skill
hooks/hooks.json                         PostToolUse hook wiring
skills/<skill>/SKILL.md                  skill instructions (the actual deliverable)
skills/<skill>/references/*.md           detail loaded on demand from SKILL.md (progressive disclosure)
skills/<skill>/scripts/*.py              skill runtime
skills/<skill>/assets/                   skill files used as-is (ux-review: capture.mjs, signoff.*)
skills/<skill>/evals/*.json              eval definitions (not shipped behaviour)
skills/README.md                         index of the skills
scripts/                                 repo tooling (CI version check)
test-fixtures/                           fake project + canned tool output for fixture-mode evals
SCOPE.md, CONTRIBUTING.md, SECURITY.md   what's in scope, how to contribute, how to report
```

A new skill needs: its folder under `skills/`, an entry in `plugin.json`'s `skills` array, a line in `skills/README.md` and the top-level `README.md`, and a version bump. Run `claude plugin validate .` after touching either manifest.

## Commands

Run the Python self-checks directly — there is no test runner:

```bash
python3 scripts/test_check_version_bump.py
```

```bash
python3 skills/github-project-tracking/scripts/ghp.py selftest
```

```bash
python3 skills/ux-review/assets/signoff.py selftest
```

`check_version_bump.py` is invoked by CI, not normally by hand:

```bash
python3 scripts/check_version_bump.py <base-ref>
```

`ghp.py` needs `gh` >= 2.97 authed with the `project` scope (`gh auth refresh -s project`); project number comes from `$GH_PROJECT` (default 2), owner/repo from `gh repo view`.

## Version bump rule (CI-enforced)

`.github/workflows/version-check.yml` runs on any PR touching `skills/`, `hooks/` or `.claude-plugin/`. If any shipped plugin file changed vs. the PR base, `plugin.json` `version` must move forward by exactly one canonical semver step (`x.y.z` → patch `x.y.z+1`, minor `x.y+1.0`, or major `x+1.0.0`). Files under `/evals/` are excluded — churn there needs no bump. **Bump `version` in the same PR as any plugin change.**

## How the pieces fit

**The skill is the SKILL.md.** The `.py` scripts exist only to remove friction the model would otherwise hit — `ghp.py` sets Projects v2 fields by name instead of hunting opaque node IDs; `plan-hook.py` emits a non-blocking `additionalContext` nudge on `ExitPlanMode` or a plan-file `Write`. Neither script writes to a tracker on its own. When changing behaviour, the SKILL.md prose and the script have to stay in sync.

**Evals are fixture-mode, not live.** `test-fixtures/` holds a fake CLI project (`tracker-demo/`) with a pre-baked board survey and planted traps, plus canned session transcripts (`session-mocks/`). `evals.json` grades the actions an agent *proposes* (a `ghp.py batch` manifest, a decomposition, a handoff message) against that frozen input — nothing real is mutated and no GitHub account is touched. `trigger-evals.json` is separate and only drives description-triggering optimization. When you change a skill's behaviour or its planted-trap handling, update the matching fixture and eval.
