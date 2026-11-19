# Guest Login (spec, 2026-11-12)

Spec file: `docs/specs/2026-11-12-guest-login.md`, slug `guest-login`.

Visitors can open a shared ledger without an account. Today the only route is `/sign-in`.

## Screen

A new screen at `/guest`. It asks for the share code (six characters) and a display name, and opens the ledger read-only.

- **Reached from**: Home, link under the sign-in form ("Open a shared ledger").
- **Phone (375)**: single column, code field first, large Join button pinned to the bottom of the screen.
- **Desktop (1280)**: centered 480px card on the plain background; Join button inside the card.
- **States**: empty (nothing typed), loading (checking the code), error (code not found, shown above the code field), denied (code expired, with a link to request a new one).

## Out of scope

Editing as a guest. A ledger picker.

Epic: #120. Build ticket: #123.
