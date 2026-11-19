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

A `## UX review` section in the project's `CLAUDE.md` overrides any row. Keys: `canvas`, `artifact folders`, `screenshot widths`, `reflow width`, `tablet width`, `ui paths`, `design reviewer model`, `design inputs location`.

| Setting | Default |
|---|---|
| canvas | created on the first storyboard: a Design canvas named `<Project> Storyboard Canvas`, set up per Canvas below; write its URL into the project's `CLAUDE.md` section |
| artifact folders | the canvas in the root folder `<Project>`; sign-off pages in `<Project> / Design Sign-offs` (see Names and folders) |
| screenshot widths | 375 (phones are 360-414) and 1280 (the narrowest common desktop) |
| reflow width | 320, no screenshot: nothing scrolls sideways or is clipped (WCAG 1.4.10) |
| tablet width | 768, only for a screen whose layout changes between phone and desktop |
| ui paths | any change to markup, components, layouts or styles |
| design reviewer model | Sonnet |
| design inputs location | a `## Design inputs` section in the ticket body, after "Done when" |

## Two sizes

- **Storyboard**: the change adds a new screen, a new layout or a new step in a flow. Owner sign-off, and a sign-off page.
- **In-chat**: everything else. Show 1-3 inline mockups (375 and 1280 where they differ); the owner picks one. Design inputs record it in one line ("In-chat pick 2026-11-15: option B, ⋯ menu row greyed with reason below"). Agent sign-off, no sign-off page.

The owner can move a ticket up or down a size by saying so; `Sign-off:` records the result.

## Names and folders

Every storyboard page and sign-off page is named `YYYY-MM-DD (#<ticket>): <Feature> <Kind>`, so a list of artifacts reads as a list of tickets: `2026-11-17 (#123): Guest Login Storyboard`, `2026-11-17 (#123): Guest Login UX Sign-off`. The date is the day it was created, the ticket is the one that owns it (the epic until a UI ticket exists), and Kind is `Storyboard` or `UX Sign-off`.

- The canvas, the parent of all storyboard pages, is `<Project> Storyboard Canvas`, in the root folder `<Project>`.
- Sign-off pages go in the folder `<Project> / Design Sign-offs`.
- Put each new artifact in its folder if the Artifact tool offers a way to (a folder parameter or action). If it doesn't, carry on and don't mention folders.

## Canvas

- **Page**: one per feature, named per Names and folders (kind `Storyboard`); page id = the spec's slug. No spec yet: the ticket is the epic's, and the page keeps its name when the spec lands.
- **Row**: one per storyboard round, a `title1` note `Storyboard #<ticket> · round <n> · <date>`.
- **Board**: `<code> · #<build ticket> · <what it shows>`. Code = a letter for the round plus a position, unique within the page. Ticket is "#?" until tickets exist; filing them updates the titles.
- **Sticky** at the end of each row: orange while the owner picks (what to pick), green once chosen (decisions and the tickets they went to), gray when a later round supersedes it.
- Every row with an option that changes layout includes 375 boards.
- New board files go in `project/<page-id>/`.

## Design inputs

```markdown
## Design inputs

- Sources: <spec file and section>; <canvas page and board codes, or the in-chat pick>. The spec wins where they differ.
- 375 (phone): <what it shows, or "out of scope (owner, date)">
- 1280 (desktop): <what it shows>
- States: <empty, loading, error, denied, ...>
- Reached from: <click path from Home>
- Sign-off: agent | owner (owner for a new screen, layout or flow step)
- Sign-off page: <artifact URL> (owner sign-off only)
```

- A UI ticket touches the `ui paths`. It needs this section. If it is missing or lacks a width, derive it from the specs and boards; if you can't, the ticket is not ready.
- Specs win over mockups.
- A spec that leaves a decided design to a later ticket names that ticket, and that ticket's Design inputs cite the spec section.

## Build and check

- Paste the ticket's Design inputs verbatim into the implementer's brief. It reads every source before writing UI, checks every listed state at both screenshot widths (no overlap, clipping or sideways scroll), saves one screenshot per width, runs the reflow check, runs the tablet check when it applies, and lists anything it could not verify.
- The driver opens those screenshots itself and compares them with the Design inputs. A mismatch goes back.
- One read-only reviewer on the configured model gets the screenshots and Design inputs and lists every mismatch in hierarchy, spacing, contrast, touch targets (44px) and states at both widths.
- Anything "not verified" blocks the hand-off.

## Sign-off page

One page per owner-signed UI ticket. The spec author creates it when filing the ticket and links it in Design inputs. A run that picks up an owner-signed ticket without one creates it from the Design inputs sources and says so on the ticket.

- Name it per Names and folders. Set `meta.feature`, `meta.ticket` and optionally `meta.date` (default today) in the manifest; `python3 assets/signoff.py title <manifest.json>` prints the name, and `python3 assets/signoff.py page <manifest.json> <out.html>` writes a copy of `signoff.html` with that name as its `<title>`.
- Publish that copy first (not the template), as a private Artifact with `capabilities: {db: {}, assets: {}, comments: {}}`; uploads need its url. Later sides write to its database, never rebuild it.
- Storyboard images: `node assets/capture.mjs <board.dc.html> <width> <height> <out.png> [x,y ...]` (Node 22+, Google Chrome or `$CHROME`; clicks reach the state to show). The board's folder needs `support.js` = the canvas type's `artifact-type/dc-runtime.js` (read both with the Artifact tool). It exits 1 and writes no file if the board doesn't render or throws; then leave `spec` empty and set `board` to its code.
- Upload images with the Artifact tool (`asset: true`, `file_paths`). Write a manifest (`python3 assets/signoff.py` with no args prints its shape); `batch` derives `meta.title` from `feature`, `ticket` and `date`. `signoff.py uploads <manifest.json>` lists the files to upload; `signoff.py batch <manifest.json> <urls.json> [<versions.json>]` prints the `writes` for one `ArtifactData` `batch`. `urls.json` maps each local path to the `url` its upload returned, exactly as given.
- The page shows each screenshot as a thumbnail; clicking one opens it enlarged, and a click or Esc closes it.
- Spec side (spec author): `meta/page`, and per state `order`, `name`, `check`, `asks`, `spec` or `board`. Built side (implementer's driver): `b375`, `b1280`, and `pr`/`preview` in `meta/page`. `ok`, `note`, `at` belong to the owner and are rejected.
- Before a built-side batch, run `ArtifactData list` on `states` and `get` on `meta/page`, and put each existing doc's version in `versions.json` (`"states/<id>"`, `"meta/page"`); an unlisted doc is written with `set`, which fails if it exists. Re-running any side (e.g. after a partial failure) needs it too.
- Submit stays disabled ("Nothing built yet") until a row has `b375` or `b1280`. With no agent watching, it posts a plain comment saying no agent was woken.

## After Submit

- **Hand-off (driver):** upload built screenshots, write `b375`/`b1280` and the PR and preview URLs, link the page from the PR, then republish `assets/signoff.html` to the page URL. That makes your session the page's watcher, so Submit wakes it.
- **Submit arrives:** reply in the thread with what you will do. Each ✗ becomes a fix on the same PR, re-checked at both widths, with that row's built images replaced. All ✓: reply that the PR waits for the owner's merge. Resolve the thread when done.
- **Nobody watching:** the next run reads unresolved threads (`ArtifactComments read`) and `states`, and acts the same way.
- The merge stays the sign-off. Submit never approves or merges.

## Stop watching

Publishing or watching an artifact subscribes this session, and a comment sent to Claude wakes every session that watches it. When your work on an artifact is done, stop watching it, without announcing it: `ArtifactComments` `watch` with `on: false` and the artifact's URL. This covers both artifacts this skill makes:

- **Sign-off page**: stop when every row is ✓ and the thread is resolved, or the PR merges.
- **Storyboard canvas**: stop when the round you published or watched is signed off (its sticky is green) or superseded (gray).

Only the main session holds a watch, not a subagent, so the driver does it.
