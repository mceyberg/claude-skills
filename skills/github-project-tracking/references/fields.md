# Field and entity conventions

Every convention below is *a* good answer, not *the* answer. What matters is
that a board has **one** answer and that you follow it.

## The rule

**Detect → adopt, or ask.** In that order, every time.

```bash
${CLAUDE_PLUGIN_ROOT}/skills/github-project-tracking/scripts/ghp.py fields                       # fields, options, iterations
${CLAUDE_PLUGIN_ROOT}/skills/github-project-tracking/scripts/ghp.py list                         # what's actually set on real items
gh api repos/{owner}/{repo}/milestones --jq '.[]|"\(.title)  \(.description)"'
gh label list --limit 50
gh issue view <n>                           # body shape, label usage
```

If a pattern is visible, follow it even where you'd have chosen differently —
consistency on a board is worth more than any individual convention, and a
second scheme makes both unreadable.

If **nothing** is set, ask rather than defaulting silently. These choices are
cheap to make once and expensive to change after fifty items exist. Ask once,
covering several fields together, then record the answers where the next session
will see them.

The failure mode is quiet: nothing errors when you invent a scheme, so a wrong
guess just spreads.

**The worked examples below are not defaults.** They exist to show what a
considered answer looks like and why, so you can reason about the tradeoff —
not to be proposed on a fresh board. On a project with no conventions, ask
first, and let the project's own shape pick the answer: a single-binary CLI
whose unit of "shipped" is a release wants version milestones, not the phase
numbering that suits a multi-service platform. Reaching for the example
because it's written down here is the same mistake as ignoring a convention
that's already on the board — both substitute this document for the project
in front of you.

---

## Issue type

**Detect:** the repo's types (usually Task, Bug, Feature, Epic):

```bash
gh api graphql -f query='{repository(owner:"{owner}",name:"{repo}"){issueTypes(first:20){nodes{name}}}}' --jq '.data.repository.issueTypes.nodes[].name'
```

Empty list (or user-owned repo without types) → fall back to labels and say so; don't invent types.

**Set it on every create and update, whenever you can tell** — it's the native
replacement for the `epic`/`bug`/`story` labels, and boards can group/filter on it:
`ghp.py new ... --type Bug`, `ghp.py set <n> --type Task`, `"type": "Bug"` in a batch spec.

| Type | Use when |
|---|---|
| Epic | Outcome with a completion condition; has sub-issues |
| Feature | New user-visible capability (a story) |
| Bug | Something that worked/should work is broken |
| Task | Everything else: chores, refactors, docs, infra |

Unsure between Feature and Task → Task. Unset only when genuinely ambiguous; on any
`set` touching an issue with no type, fill it in. Match the board if it uses other names.

---

## Epic

**Detect:** `gh issue list --label epic`. Read the titles — do they name outcomes
or areas?

**If none:** ask what the first shippable outcomes are. Steer away from domain
names; steer toward things that can finish.

**The one non-negotiable:** an epic needs a completion condition. "Backend" is a
place work happens forever. "Backend platform (MVP)" ends. If you can't state
what closes it, it's a label, not an epic.

Consequences worth stating in the body:
- **Only parent what the condition requires.** Backlog parented into an epic
  keeps it open forever. Unparented work is still on the board.
- **Epics span teams; stories usually don't.** Leave the team field unset on
  epics — see Team below.

---

## Milestone

**Detect:** the milestone list, including descriptions. Numbering, dates and
naming style are all visible there.

**If none:** ask whether milestones should track *release phases* (build order)
or *dates* (a sprint or quarter). Both are common and they don't mix.

**Worked example — `<epic>.<phase>`, `.0` reserved for the epic.** Epic 1 is
`1.0` and its phases are `1.1`, `1.2`, …; epic 2 is `2.0`. This carries build
order out of issue titles, which frees the title to describe the feature.

Two things follow from the tool's own shape rather than taste, so they transfer
even if the numbering doesn't:

- **Phases are 1-indexed**, even if a historical build called the first one
  "wave 0" — zero-indexing collides the first phase with the epic's `.0`.
  Re-index and let the old naming die with the doc you're replacing; don't
  preserve an off-by-one to honour a scheme you're deleting.
- **Put the mapping in the description** (`Epic: <name>` / `<epic> — phase N`).
  GitHub's milestone picker shows only the title, so `2.3` is otherwise opaque.

---

## Iteration

**Detect:** `ghp.py fields` shows duration and start day. Note that it splits
across current/future and *completed* iterations — see `gh-traps.md`.

**If none:** ask for length and start day. Then ask the question people forget:
does an item belong to the iteration it *started* in or *finished* in?

**Worked example — one week, starting the day the model's rate limits reset,
assigned by completion date.** Aligning the sprint boundary to the quota
boundary makes an iteration exactly one budget cycle, so velocity and spend
become the same axis. That reasoning is specific to agent-driven work paid for
by quota; a team paying salaries has no reason to adopt it. Take it or leave it
on those merits.

Assign by completion rather than start, so an iteration reads as *what landed*.

**Backfilling history:** derive dates from git rather than inventing them, or
the velocity signal is fiction.

```bash
git log --reverse --format='%cs' -- <path> | head -1   # first touch
git show -s --format=%cs <sha>                          # completion
```

---

## Priority

**Detect:** the option names, and what real P0 items look like. Priority
vocabulary is nearly always already set — its *meaning* is what drifts.

**If none:** ask what distinguishes the top level from the rest, and resist
having more than three or four levels. Unused levels make the field noise.

**Worked example — P0 critical / P1 must implement / P2 nice to have.** Planned
phase work is P1 by default. **P0 means it preempts phased work**, so reserve it
for things blocking the core value proposition — otherwise everything becomes P0
and the field stops sorting anything.

One heuristic worth carrying: **anything built but never verified working is a
P0 candidate**, regardless of how finished the code looks. Unrun code is not
evidence of anything.

Priority and severity are different axes. How bad it is when it happens is not
whether you act now.

**Readiness is a third axis, and it's the one boards usually omit.** Priority
says how much something matters; it says nothing about whether it can be
started. A board where every top-priority item is waiting on a decision, a
credential, or another issue answers "what matters most" and not "what do I
pick up now" — and the second is the question people actually arrive with.

The data already exists as open `blocked_by` entries (`ghp.py deps <n>`), it
just isn't a field, so no view can filter on it. Options, cheapest first: read
blockers before trusting the priority sort; keep blocked items out of the top
priority tier and say so in the body; or add an explicit status/field for it.
Whichever you pick, an item that cannot be started should not look identical to
one that can.

---

## Team / domain

**Detect:** whether existing epics have it set, and whether stories do.

**If none:** ask what the natural split is — deployable surfaces usually work
better than org chart.

**Set on stories, not epics.** Projects v2 single-select holds one value and has
no multi-select type, so an epic spanning backend and web can only be given a
misleading answer. Leave it blank there; the stories carry it.

For genuinely split work — a module in one app plus a package in another —
assign the domain that **owns the deliverable**, not the one with the most
files touched.

---

## Status

**Detect:** the option list, and whether items actually move through it.

**If none:** the default Todo / In progress / Done is nearly always fine. Add
columns only when a real handoff exists that people are tracking by hand.

The rule that matters isn't the columns, it's the timing: **status moves when
the work moves.** A board updated in a batch at the end has the same staleness
problem as the doc it replaced.

**`Status=Done` and the issue's open/closed state are two separate axes.**
`Status` is a Projects v2 field you set by hand (`ghp.py set <n>
Status="Done"`) the moment verification passes. Open/closed is the issue's
own GitHub state, flipped only by GitHub itself — a merged PR with `Fixes #N`,
or an explicit `gh issue close`. Setting one never sets the other; see
workflows.md workflow 1, steps 7 and 9.

**A PR being open is not a fourth state.** The default `[Todo, In progress,
Done]` has no "in review" option, and adding one is usually not worth it —
`Done` already means "verified," not "merged." Stay at `In progress` for the
whole PR-open window; move to `Done` only once it merges (the same trigger
that closes the issue — workflow 1, steps 7 and 9). If a board's review load
genuinely needs its own column, that's a real per-board convention decision
(same as any other field) — ask, don't default to inventing one.

---

## Dates

**Detect:** whether existing items have them set at all. Many boards ignore them.

**If none:** ask whether dates are wanted before populating them — a half-filled
date field is worse than an empty one, because it looks like data.

**Automatic on start:** `ghp.py set <n> Status="In progress"` also sets `Start date`
(today) and `Iteration` (the one containing today) when the board has those fields,
you didn't pass them, and the item doesn't already have a value. Move status through
`ghp.py`, not the UI, or this doesn't fire.

**Worked example — start date is the first commit touching the deliverable's
path.** Cheap, honest, derivable, and it beats a guess:

```bash
git log --reverse --format='%cs' -- <path> | head -1
```

---

## Labels

**Detect:** `gh label list`, and which ones are actually in use — most repos
carry unused defaults.

**If none:** keep the set small. Labels answer "what kind of thing is this" and
"what's unusual about it"; anything else is a field.

A minimal set that has earned its place: `epic`, `story`, `bug`, `dependency`,
`needs-verification`. Add `needs-decision` when work is blocked on a human
choice rather than engineering — that distinction routes the item to a
different person entirely.

**`needs-verification` marks a claim carried from elsewhere and not yet checked
against code.** It exists so a migration doesn't stall on a verification sweep
nobody runs. It is not a substitute for checking when checking is cheap — see
the verification section in SKILL.md.

---

## Recording the answers

Once conventions are settled, put them where the next session will find them
without asking again — the project README, a repo agent file, or this reference.
Re-deriving them from the board works but costs a round-trip every time, and a
board mid-migration may not yet show a consistent pattern to derive from.
