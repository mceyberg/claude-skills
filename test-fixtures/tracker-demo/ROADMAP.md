# Ledger Roadmap

Nobody's touched this in a while. The status line on each phase is whatever it
was when someone last remembered to edit the file.

## Phase 1 — CSV import

Status: **shipped** (SHA 4c1a9f2)

- Parse the two date formats our banks use
- Per-bank column-mapping profile
- Amount sign normalization (debits negative)

## Phase 2 — Reconciliation

Status: **in progress** (SHA b7e0d31)

- Match by amount + date window
- Report matched / unmatched / ambiguous
- Non-zero exit on any unmatched

## Phase 3 — Multi-account

Status: **not started**

- One ledger, several bank accounts
- Per-account opening balances

## LIVE DEFECT

When a statement CSV overlaps a previous import (same rows re-exported),
transactions get imported twice and reconciliation then double-counts them.
No dedupe on import. Mentioned in standup, never filed.

## Backlog (no owner, unordered)

- OFX/QFX import in addition to CSV
- A `ledger balance --as-of DATE` query
- Colorized diff output for `reconcile`
