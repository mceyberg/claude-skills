---
name: github-project-tracking
description: >-
  Track work in GitHub Issues and Projects (v2) instead of status docs — create epics and stories,
  decompose an approved plan into linked sub-issues, set board fields by name, wire up blocker
  relationships, and close issues with runnable evidence. Trigger whenever the user wants to create,
  organize, decompose, or update issues, tickets, epics, stories, milestones, or a backlog; move a
  roadmap, changelog, or stale status doc into GitHub; or get one always-current answer to "what is
  the status of X". Also trigger proactively, without being asked, right after a plan or spec breaks
  into trackable phases, before a multi-step implementation, before writing project status into a
  README or markdown file, and before creating or editing issues via gh or the API (an existing
  board's conventions are silent and easy to violate). Not for in-session TODO lists, standup
  writeups, burndown or velocity charts, board permissions or access, .github/ issue-template or
  workflow files, or reviewing a PR.
---

# GitHub project tracking

## Requirements

- `python3` (3.8+, standard library only) for `scripts/ghp.py`
- `gh` >= 2.97 (native `--parent`), authenticated with the `project` scope:
  `gh auth refresh -s project`
- macOS or Linux

## Coming from a finalized plan

If you're reading this because a plan or spec was just approved (a native
`ExitPlanMode`, or a plan file being written), the job is to turn its phases
into tracked issues **before implementation starts** — so progress is visible
without a commit, and `Fixes #N` survives the rebases that a SHA in prose would
not.

1. Survey the board first (next section) — conventions can shift mid-project.
2. Draft a `ghp.py batch` manifest from the plan's phases: one issue per phase
   or story, parented to the relevant epic, each body carrying the four parts
   under "What an item body needs". A manifest is reviewable as data before it
   becomes N irreversible creates.
3. Parent only what an epic's completion condition actually requires. Leave
   "revisit later" items unparented — still searchable, still on the board.
4. Apply the manifest, set board fields, wire any `blockedBy` the plan implies.

Then stop tracking status in the plan file. The tracker is the source of truth
now; a plan doc that also carries status is the second copy this skill exists to
eliminate.

## Why status belongs in a tracker

Three properties that prose in a repo cannot have:

- **Status changes without a commit.** In-repo status is only correct until the
  next merge, and updating it costs a commit — so it gets updated late, in
  batches, or never.
- **Issue numbers survive history rewrites.** `Fixes #N` resolves *after* a
  rebase. A SHA written into prose before integration is a ghost afterward.
- **A board is legible to someone who wasn't there.** Epics, a backlog, and a
  status column are a shared vocabulary; bespoke wave/phase prose is not.

The corollary: don't mirror the tracker back into the repo. Two copies of one
fact is the problem you're solving.

## Read the board before writing to it

This is the highest-value habit here. Boards carry conventions — milestone
numbering, what Status options mean, whether epics get a team — and those
conventions are invisible until you look. Violating one silently is worse than
asking, because nothing errors.

```bash
${CLAUDE_PLUGIN_ROOT}/skills/github-project-tracking/scripts/ghp.py projects       # which project(s) this repo is linked to
${CLAUDE_PLUGIN_ROOT}/skills/github-project-tracking/scripts/ghp.py fields          # every field, its options, its iterations
${CLAUDE_PLUGIN_ROOT}/skills/github-project-tracking/scripts/ghp.py list            # the board as a table
${CLAUDE_PLUGIN_ROOT}/skills/github-project-tracking/scripts/ghp.py deps <n>        # blockers and dependents — invisible everywhere else
gh issue view <n>              # a real item, to see body shape and labels
gh api repos/{owner}/{repo}/milestones --jq '.[]|"\(.number) \(.title)"'
```

### Which project

`ghp.py` never guesses. It operates on the GitHub project **linked to the
checked-out repo**, and resolves it in this order:

1. `--project <n>` on the command, or `$GH_PROJECT` in the environment — an
   explicit override for a one-off.
2. Otherwise, the repo's linked project — but only when there is **exactly one**.

**No linked project:** `fields`/`list`/`set`/`new`/`batch` stop with a non-zero
error. Don't create a board reflexively — ask the user whether work here should
be tracked in a project at all. If yes, create or pick one and run
`ghp.py link <n>` so it sticks.

**Several linked projects:** it stops and lists them (`number  title`). Show
that list to the user, ask which board this work belongs on, then
`ghp.py link <n>` the chosen one (or unlink the others) — don't just pass
`--project` every call and leave the ambiguity for the next session.

**How the choice persists:** the repo→project link lives on GitHub, not in a
local file. Once the repo has exactly one linked project, every later
session — on any machine — autodetects it with nothing to configure. That's
why `link` is the fix and a dotfile isn't: a second copy of "which board" that
can disagree with GitHub's actual links is the exact failure this skill exists
to prevent. `--project` / `$GH_PROJECT` are session-scoped and deliberately
don't persist.

`deps`, `block`, and `milestone` act on issues and REST, not the board, so they
run without any project resolution.

**Everywhere below, `ghp.py` is shorthand for the full path above**
(`${CLAUDE_PLUGIN_ROOT}/skills/github-project-tracking/scripts/ghp.py`) — a
bare `scripts/ghp.py` or `ghp.py` only resolves if you happen to be `cd`'d
into the skill's own directory, which you never are; run the full path, not
the shorthand, from wherever the actual work is.

**`deps` is not optional during a survey.** Dependencies do not appear in
`gh issue list`, `gh issue view --json`, or `project item-list`, and none of
those error or hint that the dimension exists. A board with dependencies set
looks identical to one without — so a survey that skips this concludes they
aren't tracked and files a duplicate blocker.

**`deps` only reports wired-up dependencies — not sequencing stated only in
prose.** An issue's body can say "sequenced after X" or "blocked on a
decision" without that ever becoming a `blockedBy` edge, and `deps` has no
way to flag the gap — it returns a clean "(none)" whether there truly is no
constraint or there's a real one nobody linked. Read the body for sequencing
language before trusting a `deps` all-clear, especially on anything you're
about to start work on. **If you find a real one, wire it up on the spot:**
`ghp.py block <blocked> --by <blocker>` — that's what turns it into
something `deps` (and the next reader) will actually see, instead of leaving
it as prose for the next survey to rediscover.

**Adopt what you find. Ask when you find nothing.** A board already numbering
milestones by quarter wants quarters, not your default. See
`references/fields.md` for the per-field version of this, including what to ask
when a convention genuinely doesn't exist yet.

## What an item body needs

Four parts, in this order:

1. **What** — one or two sentences on the problem, not the solution.
2. **Done when** — the completion condition, stated so someone else could judge it.
3. **Evidence as a runnable command** — a grep, a query, a test invocation.
4. **Known residue** — what this deliberately doesn't cover.

The third is the one that decays if you skip it. A command re-verifies itself
whenever anyone runs it; an assertion is only as fresh as the day it was typed.
Where a claim genuinely can't be a command — a vendor's pricing, a product
decision — say so explicitly rather than dressing it up as one.

**Never write a commit SHA into a body.** Cite a path, a command, or an issue
number.

**Cross-reference other work by issue number, never by milestone number.**
`epic #71`, not `epic 8.0`.

## Always set the issue type

Every issue you create or update gets a native **Issue Type** (Epic, Feature, Bug,
Task) when you can tell which — `--type` on `ghp.py new`/`set`, `"type"` in batch
specs. Detect the repo's available types first; if it has none, use labels. See
`references/fields.md` → Issue type.

## Epics need a completion condition

An epic is an outcome that can finish. Domains and teams can't: "backend" is
never done, "Backend platform (MVP)" is. If you can't say what would close it,
it isn't an epic.

This has a consequence that's easy to get wrong: **only parent work the
completion condition actually requires.** Filing "revisit once we have usage
data" under an MVP epic means the epic can never close. Backlog that isn't
required stays unparented until someone commits to it — an unparented issue is
still searchable, labelled, and on the board.

The same restraint applies to milestones. A milestone is a dated, shippable
outcome; putting a just-discovered edge-case bug or a "someday" item into the
current one makes that milestone's scope a fiction and its burndown lie. Work
nobody has scheduled gets **no milestone** — not the nearest one — until
someone decides it ships in that release.

Work that belongs to no layer is the work most likely to go untracked. When
decomposing, look for it deliberately.

## Composition is not sequencing

GitHub has both natively, and they answer different questions:

- **Sub-issue** (`--parent`) — *belongs to*. Drives the progress rollup.
- **`blockedBy`** — *can't start until*. Usually points at a different epic, and
  often a different team.

`blockedBy` is the native replacement for a hand-maintained dependency table,
and it beats one: bidirectional, readable with `ghp.py deps <n>`, and it can't
drift from itself.

Two things it does **not** do, both of which have burned people:

- **Closing a blocker does not remove the link.** It persists, with that
  blocker now `closed`. Anything deciding "is this ready to start" must count
  **open** blockers — count entries and a freed item stays blocked forever.
- **Nothing updates prose.** A dependent whose body opens with `## Blocked`,
  or carries a `# expect:` check that the blocker's landing just inverted,
  keeps saying the old thing. `ghp.py deps` flags those lines; fixing them is
  on you.

## Verify before you file

Migrating or restating a claim without checking it launders a falsehood into a
tracked work item — now with an issue number, which reads as authority.

Two failure modes worth naming, both common:

- **The claim is already false.** Prose describing a defect often outlives the
  fix. Run the check first; a `needs-verification` label on something you could
  have disproved in one grep is just slower deletion.
- **The work is already done.** "Blocked, no plan written" can describe
  something that shipped weeks ago. Check before filing it as open — if it
  shipped, it's a closed record, which is still worth having.

**Pick a check that could come back false.** Before running one, name the
output that would refute the claim. A claim like "X happens in one place, and
callers don't repeat it" is two assertions; grepping the one place confirms the
half you already believed and says nothing about the half that's wrong. Confirm
the negative where the claim locates it, or you've verified nothing and now
have a command in the issue body implying otherwise.

Reserve `needs-verification` for what a cheap check genuinely can't settle.

## Scripts

`scripts/ghp.py` addresses Projects v2 fields **by name**. Every field, option,
and iteration otherwise has an opaque node ID (`PVTSSF_…`), a wrong one fails
silently, and each lookup is a GraphQL round-trip. Build or bring this before
touching a new board.

| Command | Purpose |
|---|---|
| `ghp.py projects` | Projects linked to this repo (what autodetection sees) |
| `ghp.py link <n>` | Link project `<n>` to the repo so future runs autodetect it |
| `ghp.py fields` | Every field with its valid options and iterations |
| `ghp.py list [--columns A,B]` | The board as a table |
| `ghp.py set <n> Status=Todo Priority=P1` | Set fields by name |
| `ghp.py set <n> --milestone 1.2 --parent 2 --title "..."` | Milestone, parent, title |
| `ghp.py new "<title>" --body-file b.md --type Feature --parent 2 Team=web` | Create + place |
| `ghp.py batch manifest.json` | Bulk create, auto-creating missing milestones; `"parent_ref": i` parents a spec to the i-th (0-based, earlier) spec in the same file, so epic + children is one manifest |
| `ghp.py block 29 --by 32` | Set `blockedBy` |
| `ghp.py deps 29` | Read both directions, and flag dependents whose prose went stale |
| `ghp.py milestone 2.3 --description "..."` | Idempotent milestone create |

`set ... Status="In progress"` also stamps `Start date` and the current `Iteration`
(see `references/fields.md` → Dates); pass either explicitly to override.

It fails loudly with the valid set listed rather than writing nothing.

**Prefer `batch` for anything bulk.** A JSON manifest is reviewable as data
before it becomes N irreversible `gh issue create` calls — generate it, read it,
then apply.

## References

- `references/fields.md` — per-field conventions: how to detect an existing one,
  what to ask when there isn't one, and worked examples.
- `references/workflows.md` — end-to-end loops: feature delivery, defect triage,
  out-of-scope discovery, blockers, milestone close-out.
- `references/gh-traps.md` — `gh` and Projects v2 behaviours that produce
  confident wrong conclusions. Read before debugging anything that looks like a
  failed write.
- `references/migrating-docs.md` — the one-time playbook for moving existing
  status prose into the tracker.
