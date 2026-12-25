---
name: ux-review
description: >-
  Rules for presenting UI designs to the owner and checking built UI. Use when writing a spec or
  ticket for UI, making a storyboard, iterating a small UI change in chat, briefing or reviewing a
  UI implementation, or handing a UI PR to the owner. Covers presentation and validation only,
  never how to design.
---

# UX review

Covers how a design is shown, recorded and checked. It never says how to design: the project's rules page and design skills do that. Script paths are relative to this skill's base directory.

**First, every time:** read the project's `ux rules` page in full, and give its path to every implementer and reviewer you brief. If the page is named but missing, stop and say so. If the project has none, say so and offer to start one from the design rules in its `CLAUDE.md`, design docs and your own memory.

## Settings

A `## UX review` section in the project's `CLAUDE.md` overrides any row. Keys: `canvas`, `older canvases`, `artifact folders`, `screenshot widths`, `reflow width`, `tablet width`, `ui paths`, `design reviewer model`, `design inputs location`, `new messages and patterns`, `ux rules`, `boards`.

| Setting | Default |
|---|---|
| ux rules | none. The one page with the project's rules for words, buttons, notifications, states and look, and the owner's design decisions |
| boards | none. The command that draws boards from the project's own components, and where its files go. Without one, draw boards with the project's real stylesheet and copied component markup, and say so on the board |
| canvas | the active canvas's URL. Created on the first storyboard: a Design canvas named `<Project> Storyboard Canvas`, set up per `references/storyboard-canvas.md`; write its URL into the project's `CLAUDE.md` section |
| older canvases | none; filled in when a new canvas takes over |
| artifact folders | canvases in the root folder `<Project>`; sign-off pages in `<Project> / Design Sign-offs` (see Names and folders) |
| screenshot widths | 375 (phones are 360-414) and 1280 (the narrowest common desktop) |
| reflow width | 320, no screenshot: nothing scrolls sideways or is clipped (WCAG 1.4.10) |
| tablet width | 768, only for a screen whose layout changes between phone and desktop |
| ui paths | any change to markup, components, layouts or styles |
| design reviewer model | Sonnet |
| design inputs location | a `## Design inputs` section in the ticket body, after "Done when" |
| new messages and patterns | `owner`: the owner picks each one before it is built. `agent`: the agent decides and gives the reason |

## Rounds

Settle the cheapest thing first. Each round opens only its own questions; an answer that changes an earlier round goes back to that round's file or table, not to a patch on the picture.

1. **States table** (chat, no pictures). One row per state: what it shows with the exact words, the existing component, message or pattern it reuses, and what is new and why nothing fits. Take the states from the rules page; failed, empty, refused, sent and undone are rows even when the answer is "nothing shown". Read the screens and components around the change before writing it, so every row names a real piece. Product questions whose answer changes a row go under the table. Add a row for each inconsistency you find on the screens around the change. The owner corrects text here.
2. **Pieces** (chat). For each piece still open, 1-3 options drawn by the `boards` command, at 375 with their real surroundings, and at 1280 where they differ. Ask for all open picks in one message. A label or shape change is one edit and one run of the command. "Everywhere" means this design; list the shipped screens that also say it and ask.
3. **Storyboard** (canvas). The same files, stitched into whole screens at both widths. Only flow, order and layout are open. A new piece or word found here is settled in the table or in chat first, then the boards are drawn again; it is not a new storyboard round.

Before the owner sees round 2 or 3:

- The `boards` command runs without errors. Never draw a control by hand that the project has; a piece it lacks is marked new on the board, with the reason.
- For round 3, one fresh read-only reviewer (the design reviewer model) gets the boards, the states table and the rules page. It lists every state without a board, every word that differs from the table, and every rule broken. Fix those first.

**Keep it cheap.** Every step re-reads the whole conversation, so run the rounds in a session of their own, started from the ticket, and end it when Design inputs is written. Publish files from disk rather than retyping them, and republish only the boards that changed. Batch small changes.

**Learn from it.** When the owner decides something that applies beyond this feature, add it to the rules page with its date, in the pull request of this work, or one of its own if there is none yet. Not to your memory: the next agent can't read it.

## Three sizes

- **Storyboard**: a new page, a new multi-step flow (add, confirm and verify are steps), or a screen with several states or messages that are new. All three rounds, owner sign-off, and a sign-off page. Read `references/storyboard-canvas.md` to make the canvas page, and `references/signoff-page.md` to build the sign-off page and to handle the owner's Submit.
- **Built sign-off**: a new section, card or state on an existing page, assembled from the kit's existing components. Rounds 1 and 2, then build it, and the owner signs off on the built screenshots on a sign-off page (`references/signoff-page.md`). No canvas.
- **In-chat**: everything else. Rounds 1 and 2, where the table may be a line or two. Publish the picked mockup (a private artifact, or an image on the ticket), then record it in Design inputs in one line (`In-chat pick 2026-11-15: option B, <link>; owner: "B, but grey the row"`). Agent sign-off, no sign-off page.

Count the states and steps before choosing; in doubt, take the larger size. The owner can move a ticket up or down a size by saying so; `Sign-off:` records the result.

## Names and folders

Every storyboard page and sign-off page is named `YYYY-MM-DD (#<ticket>): <Feature> <Kind>`, so a list of artifacts reads as a list of tickets: `2026-11-17 (#123): Guest Login Storyboard`, `2026-11-17 (#123): Guest Login UX Sign-off`. The date is the day it was created, the ticket is the one that owns it (the epic until a UI ticket exists), and Kind is `Storyboard` or `UX Sign-off`.

- Canvases, the parents of storyboard pages, are `<Project> Storyboard Canvas`, then `<Project> Storyboard Canvas 2`, `3` and so on, in the root folder `<Project>`. One is active at a time (`references/storyboard-canvas.md`).
- Sign-off pages go in the folder `<Project> / Design Sign-offs`.
- Put each new artifact in its folder if the Artifact tool offers a way to (a folder parameter or action). If it doesn't, carry on and don't mention folders.

## Design inputs

```markdown
## Design inputs

- Sources: <spec file and section>; <link to the mockup, or its image; board codes if it is on a canvas>; <the owner's words, quoted>. The spec wins where they differ.
- Reuses: <existing components, messages and patterns used>. New: <each one, why nothing existing fits, and the owner's pick; or "none">
- 375 (phone): <what it shows, or "out of scope (owner, date)">
- 1280 (desktop): <what it shows>
- States: <the states table: state, exact words, piece>
- Reached from: <click path from Home>
- Sign-off: agent | owner (owner for a storyboard or a built sign-off)
- Sign-off page: <artifact URL> (owner sign-off only)
```

- A UI ticket touches the `ui paths`. It needs this section. If it is missing or lacks a width, derive it from the specs and boards; if you can't, the ticket is not ready.
- Someone who wasn't in the conversation must be able to open every source. Any link or image that shows the mockup will do, and the owner's words are verbatim. With only a paraphrase, or only "in-chat pick <date>", the ticket is not ready: recover the mockup and the words from the conversation, or ask the owner.
- Look for an existing component, message and pattern first, in the project's design system and code, and extend one before adding another. A message is the wording for a common situation (failed, saved, signed out, confirm); a pattern is a way of interacting. One feature's own labels aren't new messages.
- Show the owner each new message or pattern beside the closest existing one. Without the owner's pick the ticket is not ready, unless `new messages and patterns` is `agent`. A new component needs only its reason.
- Specs win over mockups.
- A spec that leaves a decided design to a later ticket names that ticket, and that ticket's Design inputs cite the spec section.

## Build and check

- Paste the ticket's Design inputs verbatim into the implementer's brief, links included. The implementer stops and asks if there is no mockup it can open, or if it needs a message or pattern the Reuses line doesn't list. It reads the rules page and every source before writing UI, starts from the board files where there are any, checks every listed state at both screenshot widths (no overlap, clipping or sideways scroll), saves one screenshot per width, runs the reflow check, runs the tablet check when it applies, and lists anything it could not verify.
- A change to text fields, focus, page height, fixed bars, or shared button and field styles also gets a pass in the iOS Simulator: read `references/ios-check.md`.
- The driver opens those screenshots itself and compares them with the linked source, not the ticket's prose. A mismatch goes back.
- One read-only reviewer on the configured model gets the screenshots, the diff, the rules page and Design inputs, opens the linked source, and lists every mismatch in hierarchy, spacing, contrast, touch targets (44px) and states at both widths, and every component, message or pattern in the build that the Reuses line doesn't list, and every rule broken. For a page the owner signs off, it also says for each state whether the build matches its board, and what differs.
- Anything "not verified" blocks the hand-off.

## Stop watching

Publishing or watching an artifact subscribes this session, and a comment sent to Claude wakes every session that watches it. Keep the watch while you wait for the owner: Submit and canvas comments wake you through it. Stop it only once your work on that artifact is done, so later comments don't wake you for nothing; do it silently with `ArtifactComments` `watch` with `on: false` and the artifact's URL. Setting a page up is not finishing it. This covers both artifacts this skill makes:

- **Sign-off page**: stop when every row is ✓ and the thread is resolved, or the PR merges.
- **Storyboard canvas**: stop when the round you published or watched is signed off (its sticky is green) or superseded (gray).

Only the main session holds a watch, not a subagent, so the driver does it.
