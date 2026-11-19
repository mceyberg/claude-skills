# #123 Guest Login screen

## What
Visitors cannot open a shared ledger without an account.

## Done when
`/guest` accepts a share code and display name and opens the ledger read-only, in all four states.

## Design inputs

- Sources: docs/specs/2026-11-12-guest-login.md
- 375 (phone): single column, code field first, Join pinned to the bottom
- States: empty, loading, error, denied
- Reached from: Home, link under the sign-in form
- Sign-off: owner
