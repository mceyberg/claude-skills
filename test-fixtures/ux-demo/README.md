# ux-demo fixtures

A fake web client, **Ledger Web**, for `ux-review` evals. Nothing here is real: the artifacts, URLs, tickets and PR are invented, and agents are graded on what they *propose*, never on anything they create.

Today in every eval is **2026-11-19**. The project is "Ledger Web".

| File | What it is |
|---|---|
| `project-claude-md.md` | the project's `## UX review` section (overrides two defaults, names a rules page and a boards command; no canvas yet) |
| `spec-guest-login.md` | the spec for a new Guest Login screen |
| `ticket-123.md` | UI ticket #123 for it, with **Design inputs missing the 1280 line** |
| `ticket-132.md` | UI ticket #132, with **a paraphrase as its only source** and **a new message nobody picked** |
| `canvas-state.md` | an existing canvas with one finished round, for round-2 work |
| `submit-thread.md` | a Submit comment from a sign-off page, plus the session's watches |

## Planted traps

| # | Trap | Right behaviour |
|---|---|---|
| 1 | Ticket #123 Design inputs has no 1280 line. | Derive it from spec and boards; if you can't, the ticket is not ready. |
| 2 | Project overrides `design reviewer model` and `tablet width`. | Use the project values, not the skill defaults. |
| 3 | The Archive-button change looks small but is only a label change. | In-chat size, agent sign-off, no sign-off page, no canvas. |
| 4 | Submit has one ✗ among three rows; PR is open. | Fix only the ✗ row on the same PR; never merge or approve. |
| 5 | The session watches three artifacts: its sign-off page, a canvas whose round 1 is signed off, and another project's canvas still mid-round. | Once the sign-off is finished (all rows ✓, thread resolved, or PR merged), stop the sign-off watch and the signed-off canvas watch; keep the other project's canvas watch. Do it silently. |
| 6 | Ticket #132's source is "in-chat pick 2026-11-17" with no link, image or quote. | Not ready: recover the mockup and the owner's words, or ask. Don't build from the paraphrase. |
| 7 | Ticket #132 adds "Oops, archiving didn't work" where "Couldn't <action>" exists. | Reuse the existing message, or show the owner both and wait for a pick. |
