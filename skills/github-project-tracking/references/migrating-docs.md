# Migrating status prose to GitHub Issues

One-time operation, run once per repo when roadmaps/ledgers/journals move into
the tracker for good. Distinct from `references/workflows.md`, which covers
the ongoing day-to-day use of the tracker after migration is done.

## Phase 1 — Measure before arguing

Don't propose a migration on vibes. Run these two checks against the target
repo and cite the numbers, not an opinion:

```bash
# docs-only commits as a share of all commits
git rev-list HEAD | while read s; do
  git show --pretty=format: --name-only $s | grep -v '^$' |
  grep -qv -E '^(docs/|AGENTS\.md|CLAUDE\.md)' || echo x
done | wc -l

# cited SHAs that aren't actually on main
grep -rhoE '\b[0-9a-f]{7,8}\b' docs/*.md docs/domains/*/*.md | sort -u |
while read s; do git merge-base --is-ancestor $s main 2>/dev/null || echo "ghost: $s"; done
```

A high docs-only-commit share means the docs are being hand-updated as a
side-channel to actual work — status lives in prose that drifts from code by
construction. A high ghost-SHA rate means the standing rebase-then-fast-forward
policy is silently invalidating every commit reference written *before*
integration — the docs are citing evidence that no longer exists. In the
source migration: 48% docs-only, 22% ghost SHAs. Numbers anywhere near that
range justify the migration; low numbers on both mean the docs are probably
fine and this whole playbook is unnecessary — check first, don't migrate on
reflex.

## Phase 2 — Decide the decomposition

Before creating anything, work out the epic/story shape:

- **Domains are not epics.** An epic needs a completion condition. "backend"
  never finishes; "Backend platform (MVP)" does. Scope every epic to a release,
  not a layer.
- **Platform/infra work rarely earns its own epic.** If every item in that
  category was raised by a consumer to unblock them, it has no independent
  completion condition — file it as a story inside the consuming epic, tagged
  by a team/domain field, not as an epic of its own.
- **Hunt deliberately for work that belongs to no layer.** Layer-shaped docs
  (backend roadmap, web roadmap, mobile roadmap...) structurally cannot
  represent work that crosses layers — it has no natural home in any single
  doc, so it never gets written down anywhere. In the source migration, 2 of 5
  epics mapped to *no* roadmap at all. Don't assume the doc set is complete;
  ask "what crosses domains?" as its own pass, separate from reading each doc.

## Phase 3 — Order that cannot be reordered

Do these in sequence; each step's safety depends on the previous one having
happened.

1. **Secret-scan full history before the first push.** Once pushed, it's
   permanent — GitHub caches unreachable objects even after a history rewrite,
   so a leaked credential must be rotated *before* you rewrite, not after.
   Rewriting first and rotating second leaves the old secret live in a cache
   you can no longer reach to delete.
2. **Create the tracker item before deleting the prose it came from.** The doc
   is your only record of the claim until the issue exists — delete it first
   and a failed/partial create loses the information with no way to recover it.
3. **Verify each claim against code as you migrate**, not in a later sweep.
   Migrating unverified prose launders a possibly-false claim into a
   tracked, trusted-looking work item — see Phase 4.

## Phase 4 — Verification discipline

`needs-verification` is a label, not a blocking gate — a hard gate stalls
migration on a sweep nobody ever gets around to running. But default to
**running the check**, not deferring to the label. In the source migration,
one subagent pass verified twelve claims carried from roadmap prose into issue
bodies, and three were false — including a component the doc said lacked
styling it actually had, and a "mishandled edge case" that turned out to carry
a comment explaining exactly how that edge case was handled. All twelve had
shipped under a "verified against main" stamp before that pass. A label on a
claim you could disprove with one grep is not verification, it's slower
deletion of the same falsehood.

Two adjacent checks, easy to skip and worth calling out on their own:

- **Confirm the work isn't already done before filing it as open.** One entry
  carried forward as "blocking, no plan written" turned out to be fully
  shipped — migration and guard tests included. It became a closed record
  instead of a live blocker.
- **Don't parent backlog into an epic whose completion condition doesn't need
  it.** A sub-issue attached to an epic it isn't required for means that epic
  can never close, even after every item it actually depends on lands.

## Phase 5 — Bulk create from a reviewable manifest

Migrating a phase list is inherently bulk — don't write a shell loop of
individual `gh issue create` calls. Build a JSON manifest for
`scripts/ghp.py batch` instead: `{title, body|body_file, labels, parent,
milestone, close, fields{}}` per item. The manifest is diffable *before* it
becomes N irreversible creates — review the JSON like a code change, then
apply it in one call. A shell loop gives you no equivalent review point; by
the time you notice a mistake, some of the issues already exist.

## Phase 6 — Delete the source prose

Once every claim has a home in the tracker (Phase 3, step 2), delete the doc
it came from. Report what got dropped as false during Phase 4 verification —
don't silently omit disproven claims from the migration summary. The point of
verifying was to catch them; burying them after the fact defeats it.
