# #123 Guest Login screen

## What
Visitors cannot open a shared ledger without an account.

## Done when
`/guest` accepts a share code and display name and opens the ledger read-only, in all four states.

## Design inputs

- Sources: docs/specs/2026-11-12-guest-login.md; https://claude.ai/artifact/CANVAS0001, page `guest-login`, boards A1 (375) and A3 (1280); owner, 2026-11-18: "A1 for phone, A3 for desktop. Error state goes above the code field, not inline."
- Reuses: text field, primary button, error banner; "Couldn't open" message with its reason (not found, expired) and an optional link; full-page form pattern. New: none
- 375 (phone): single column, code field first, Join pinned to the bottom
- States: empty, loading, error, denied
- Reached from: Home, link under the sign-in form
- Sign-off: owner
