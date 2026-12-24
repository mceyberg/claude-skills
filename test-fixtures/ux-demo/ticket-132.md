# #132 Say when archiving fails

## What
Archiving a ledger can fail, and the list says nothing.

## Done when
A failed archive tells the person, and they can do it again.

## Design inputs

- Sources: in-chat pick 2026-11-17, option B (a message at the bottom of the list with a retry)
- 375 (phone): message pinned to the bottom, full width
- 1280 (desktop): message under the list, left-aligned
- States: error
- Reached from: Home, ledger list, Archive
- Reuses: toast. New: message "Oops, archiving didn't work", friendlier
- Sign-off: agent

## Existing messages (from the design system)

- Failed action: "Couldn't <action>", with a "Try again" button
- Saved: "Saved"
