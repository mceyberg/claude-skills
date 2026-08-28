# Ledger

A command-line tool that reconciles exported bank-statement CSVs against a
plaintext double-entry ledger file. You keep your books in `ledger.dat`; `ledger
import` turns a bank's CSV into entries using a per-bank column-mapping profile,
and `ledger reconcile` matches imported transactions against what you already
recorded and reports anything that doesn't line up (non-zero exit on a
mismatch, so it can gate a commit hook).

## Status

`import` works for two banks. `reconcile` matches on amount and a date window
but the matching is still naive. Config profiles live in `~/.config/ledger/`.

## Known issue

`reconile` crashes with a stack trace on an empty ledger file instead of
reporting "0 entries, nothing to reconcile". Not tracked anywhere yet.
