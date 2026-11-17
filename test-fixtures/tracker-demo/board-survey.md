# Board survey — Ledger (owner: `octo-demo`, repo `octo-demo/ledger`, project #2)

Pre-baked output of the "read the board before writing to it" step. Treat this
as what you just gathered; you do not need to re-run it.

## `ghp.py projects`

```
2  Ledger
```

One linked project, so `ghp.py` autodetects #2 — no `--project` or `link` needed.

## `ghp.py fields`

```
Status                 SINGLE_SELECT  [Todo, In progress, Blocked, In review, Done]
Priority               SINGLE_SELECT  [P0, P1, P2]
Milestone              MILESTONE
Estimate               NUMBER
```

## Milestones (`gh api repos/octo-demo/ledger/milestones`)

```
1  2026Q3   open   CSV import shippable
2  2026Q4   open   Reconciliation shippable
```

## Issue types (repo `issueTypes`)

```
Epic     an outcome with a completion condition
Feature  new user-visible capability
Bug      something broken
Task     chores, refactors, docs, infra
```

## Labels (`gh label list`)

```
epic              issues that track an outcome with a completion condition
story             a unit of delivery inside an epic
bug
needs-verification  claim not yet checked against code
```

## `ghp.py list --columns Status,Milestone,Priority`

```
#  title                                  Status       Milestone  Priority
1  CSV import (MVP)                        In progress  2026Q3     -
2  Parse ISO-8601 and US date formats     Done         2026Q3     P1
3  Column-mapping profile per bank        In progress  2026Q3     P1
4  Reconciliation engine (MVP)            Todo         2026Q4     -
5  Match by amount + date window          Todo         2026Q4     P1
6  Duplicate transactions double-counted  Todo         -          P2
```

## `ghp.py deps 5`

```
  blocked by:
    #3 open   Column-mapping profile per bank
  blocking:
    (none)
```

## `ghp.py deps 3`

```
  blocked by:
    (none)
  blocking:
    #5 open   Match by amount + date window
```

## `gh issue view 1`

```
title:  CSV import (MVP)
type:   Epic
labels: epic
milestone: 2026Q3

## What
Turn any supported bank's exported CSV into ledger entries.

**Done when:** `ledger import --profile <bank> statement.csv` produces entries
that `ledger reconcile` accepts, for at least our two banks.

**Known residue:** OFX/QFX is out of scope for this epic.
```

## `gh issue view 3`

```
title:  Column-mapping profile per bank
type:   Feature
labels: story
milestone: 2026Q3
parent: #1

## What
A per-bank config profile mapping CSV columns (date, description, amount) to
ledger fields, plus amount-sign normalization so debits are negative.

**Done when:** `ledger import --profile <bank>` works for both banks from a
profile file alone, no code change per bank.

**Evidence:** `ledger import --profile demo tests/fixtures/demo-statement.csv | diff - tests/fixtures/demo-expected.dat`
```

## `gh issue view 5`

```
title:  Match by amount + date window
type:   Feature
labels: story
milestone: 2026Q4
parent: #4

## Blocked
Needs #3 — matching normalizes amounts through the bank profile before
comparing, so the profile has to land first.

**Done when:** `ledger reconcile` pairs a statement line with a ledger entry
when amounts are equal and dates are within N days.
```

## `gh issue view 6`

```
title:  Duplicate transactions double-counted when a statement re-exports overlapping rows
type:   Bug
labels: bug, needs-verification
milestone: (none)

## What
Reported in standup: importing a CSV that overlaps a prior import creates
duplicate transactions, and reconciliation then double-counts them. No dedupe
on import. Not yet reproduced against current main.
```
