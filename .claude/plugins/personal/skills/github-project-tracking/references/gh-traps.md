# gh / Projects v2 traps

Symptom-first. You don't know the cause yet — find your symptom, then read the mechanism.

## A write succeeded but a count/summary reads back low or unset

**Read-after-write lag — the single most recurring trap, hit three times in one session.**
Both `subIssuesSummary` and `gh project item-list` serve a cache that hasn't caught up
with your write yet:

- `subIssuesSummary` under-counts right after a batch of closes (12 attached
  sub-issues reported as 10).
- `gh project item-list` silently omits just-created items (31 board items
  listed as 28).

Both look exactly like a bug in your write path. They aren't. **Sleep a few
seconds and re-query before diagnosing anything.** Never "fix" a discrepancy
you observed within seconds of writing — there is nothing to fix, and a fix
attempted against a stale read will corrupt state that was already correct.

## A field looks unset even though you just wrote it

`gh project item-list --format json` keys are the field's **display name,
lowercased, spaces intact** — `"start date"`, not `startDate`. If you query
the wrong key (e.g. camelCase, guessing at an API-style name), you get
`null`/missing, which reads exactly like an unset field — a working write
looks like a silent failure. Dump one item raw (`gh project item-list ... |
jq '.items[0]'`) and read the actual keys before trusting any bulk read or
writing a script against assumed key names.

## Renamed an issue but the list still shows the old title

The item-level `title` in `gh project item-list` JSON is a **stale cached
copy**. `content.title` is live. After renaming issues, read `content.title`,
not `title`, or you'll re-diagnose a rename that already worked.

## Backfilled iteration history but past iterations look nonexistent

Iteration fields split across two places: `configuration.iterations` (current
+ future only) and `configuration.completedIterations` (past). Querying only
`configuration.iterations` — the obvious first guess — makes every completed
iteration invisible, as if it were never created. Backfilling history needs
`completedIterations`.

## `gh` command fails or acts on the wrong repo

`gh` resolves the target repo from cwd — it must be run from inside the repo.
Write body files (`--body-file`) anywhere, including a scratch dir, but `cd`
back to the repo (or stay there) and pass the body file's **absolute path**
when invoking `gh`.

## A required field was left empty even though the issue form marks it required

Issue **forms** enforce `required` only in the web UI. `gh issue create
--body` — the path agents use — bypasses that validation entirely; it will
happily create an issue missing a "required" field with no error. Field
discipline for agent-created issues has to be a workflow rule or a lint you
run yourself, never something delegated to the form definition.

## Renamed a single-select option and other items' values changed or vanished

Renaming one option needs GraphQL `updateProjectV2Field`, and that mutation
takes the **entire option list**, not a single option — sending it with only
the renamed option present replaces the whole set, dropping the others. Safe
to do only while nothing on the board currently uses that field. If items
already use it, reconstruct the full existing option list (including
unchanged ones) in the mutation payload.

## grep says a pattern isn't in the file, but you can see it

Line-based `grep` misses JSX/prose that wraps a match across multiple lines
(e.g. a component name split across a line break). This produces a false
all-clear — "not found" reads identically to "actually absent." Pipe through
`tr '\n' ' '` before grepping prose or JSX, or use a multiline-aware search.
