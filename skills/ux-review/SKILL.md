---
name: ux-review
description: >-
  Rules for presenting UI designs to the owner and checking built UI. Use when writing a spec or
  ticket for UI, making a storyboard, iterating a small UI change in chat, briefing or reviewing a
  UI implementation, or handing a UI PR to the owner. Covers presentation and validation only,
  never how to design.
---

# UX review

Covers how a design is shown, recorded and checked. It never says how to design or what to focus on; design skills do that. Script paths are relative to this skill's base directory.

## Settings

A `## UX review` section in the project's `CLAUDE.md` overrides any row. Keys: `canvas`, `older canvases`, `artifact folders`, `screenshot widths`, `reflow width`, `tablet width`, `ui paths`, `design reviewer model`, `design inputs location`, `new messages and patterns`.

| Setting | Default |
|---|---|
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

## Three sizes

- **Storyboard**: the change adds a new page or a new multi-step flow. Owner sign-off, and a sign-off page. Read `references/storyboard-canvas.md` to make the canvas page, and `references/signoff-page.md` to build the sign-off page and to handle the owner's Submit.
- **Built sign-off**: the change adds a new section, card or state to an existing page, assembled from the kit's existing components. Show 1-3 inline mockups and let the owner pick one, as for in-chat; then build it, and the owner signs off on the built screenshots on a sign-off page (`references/signoff-page.md`). No canvas: gaps show up on the real build, not on a board.
- **In-chat**: everything else. Show 1-3 inline mockups (375 and 1280 where they differ); the owner picks one. Publish the picked mockup (a private artifact, or an image on the ticket), then record it in Design inputs in one line (`In-chat pick 2026-11-15: option B, <link>; owner: "B, but grey the row"`). Agent sign-off, no sign-off page.

The owner can move a ticket up or down a size by saying so; `Sign-off:` records the result.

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
- States: <empty, loading, error, denied, ...>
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

- Paste the ticket's Design inputs verbatim into the implementer's brief, links included. The implementer stops and asks if there is no mockup it can open, or if it needs a message or pattern the Reuses line doesn't list. It reads every source before writing UI, checks every listed state at both screenshot widths (no overlap, clipping or sideways scroll), saves one screenshot per width, runs the reflow check, runs the tablet check when it applies, and lists anything it could not verify.
- A change to text fields, focus, page height, fixed bars, or shared button and field styles also gets a pass in the iOS Simulator: read `references/ios-check.md`.
- The driver opens those screenshots itself and compares them with the linked source, not the ticket's prose. A mismatch goes back.
- One read-only reviewer on the configured model gets the screenshots, the diff and Design inputs, opens the linked source, and lists every mismatch in hierarchy, spacing, contrast, touch targets (44px) and states at both widths, and every component, message or pattern in the build that the Reuses line doesn't list.
- Anything "not verified" blocks the hand-off.

## Stop watching

Publishing or watching an artifact subscribes this session, and a comment sent to Claude wakes every session that watches it. Keep the watch while you wait for the owner: Submit and canvas comments wake you through it. Stop it only once your work on that artifact is done, so later comments don't wake you for nothing; do it silently with `ArtifactComments` `watch` with `on: false` and the artifact's URL. Setting a page up is not finishing it. This covers both artifacts this skill makes:

- **Sign-off page**: stop when every row is ✓ and the thread is resolved, or the PR merges.
- **Storyboard canvas**: stop when the round you published or watched is signed off (its sticky is green) or superseded (gray).

Only the main session holds a watch, not a subagent, so the driver does it.
