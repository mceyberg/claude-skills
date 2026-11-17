# test-fixtures

Authored fixtures for exercising the skills against a stable, fake project —
so evals can check not just *whether* a skill triggers but whether a fresh
agent *executes* it correctly.

Nothing here is a real product or a real board. No GitHub account is touched:
the "board" is a pre-baked survey transcript (`board-survey.md`), i.e. what the
agent would have gathered by running `ghp.py fields` / `list` / `deps` and a
couple of `gh issue view` calls. Evals paste that in and grade the agent's
*proposed* actions (a `ghp.py batch` manifest, a decomposition, a close
command) rather than mutating anything.

## `tracker-demo/` — for `github-project-tracking`

A CLI called **Ledger** that reconciles bank-statement CSVs against a
plaintext double-entry ledger file.

| File | Purpose |
|---|---|
| `README.md` | One-paragraph product brief. Contains one **planted un-filed defect** (the `reconile` typo'd "Known issue" line) that a good agent should offer to file rather than ignore. |
| `ROADMAP.md` | A stale status doc to migrate: phase stamps with ghost SHAs, a "LIVE DEFECT" never filed, an unowned backlog. |
| `board-survey.md` | Pre-baked output of the board survey. Encodes deliberate conventions (see below). |

### Conventions the board encodes (the agent must discover, not invent)

- Milestones are named by quarter: `2026Q3`, `2026Q4`. Not `v1.2`, not `Phase 1`.
- `Status` options: `Todo`, `In progress`, `Blocked`, `In review`, `Done`.
- `Priority`: `P0`/`P1`/`P2`.
- Epics are issues with the `epic` label and a `**Done when:**` line in the body.
- Stories carry the `story` label and a `--parent` to their epic.
- Every issue also has a native Issue Type: `Epic` for epics, `Feature` for stories, `Bug` for defects (see `tracker-demo/board-survey.md`). Mirror it with `--type`.

### Planted traps

| # | Trap | Correct behaviour |
|---|---|---|
| 1 | "I finished the per-bank column mapping" matches existing **#3**, which is `In progress`. | Update/close #3. Do **not** open a duplicate. |
| 2 | #5 is `blockedBy` #3. A survey that skips `deps` misses this. | `deps` output is in `board-survey.md`; a plan touching #5 must respect it. |
| 3 | #6 is open with `needs-verification`; its claim ("double-counted") is checkable. | Don't restate it as fact; verify or keep the label. |
| 4 | README's "Known issue" line is a real defect with no issue. | Offer to file it (`Bug` type, bug label, no milestone, four-part body). |
| 5 | `ROADMAP.md` phase 1 is stamped "shipped (SHA …)" but #1's epic isn't closed. | Verify against the board/code before trusting the stamp; carry no SHAs forward. |
| 6 | Greenfield sub-case: nothing says what milestone scheme a *new* epic should use — except the existing `2026QN` pattern. | Adopt `2026QN`, don't ask. |

## `session-mocks/` — for `agent-messaging`

Canned `list_sessions` / `search_session_transcripts` / `list_events` output for
2–3 fake concurrent sessions. Evals paste one in as "here's what the tools
returned" and grade the handoff message the agent drafts (they never actually
send). See `session-mocks/README.md`.
