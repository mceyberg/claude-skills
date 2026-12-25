# Sign-off page

One page per owner-signed UI ticket. The spec author creates it when filing the ticket and links it in Design inputs. A run that picks up an owner-signed ticket without one creates it from the Design inputs sources and says so on the ticket.

- Name it per Names and folders in SKILL.md. Set `meta.feature`, `meta.ticket` and optionally `meta.date` (default today) in the manifest; `python3 assets/signoff.py title <manifest.json>` prints the name, and `python3 assets/signoff.py page <manifest.json> <out.html>` writes a copy of `signoff.html` with that name as its `<title>`.
- Publish that copy first (not the template), as a private Artifact with `capabilities: {db: {}, assets: {}, comments: {}}`; uploads need its url. Later sides write to its database, never rebuild it.
- Storyboard images: `node assets/capture.mjs <board.dc.html> <width> <height> <out.png> [x,y ...]` (Node 22+, Google Chrome or `$CHROME`; clicks reach the state to show). The board's folder needs `support.js` = the canvas type's `artifact-type/dc-runtime.js` (read both with the Artifact tool). It exits 1 and writes no file if the board doesn't render or throws; then leave `spec` empty and set `board` to its code.
- Upload images with the Artifact tool (`asset: true`, `file_paths`). Write a manifest (`python3 assets/signoff.py` with no args prints its shape); `batch` derives `meta.title` from `feature`, `ticket` and `date`. `signoff.py uploads <manifest.json>` lists the files to upload; `signoff.py batch <manifest.json> <urls.json> [<versions.json>]` prints the `writes` for one `ArtifactData` `batch`. `urls.json` maps each local path to the `url` its upload returned, exactly as given.
- States with `match: true` are folded into one "Matches its board" list, already ticked, so the owner reads the differences first; opening it shows their pictures, and the owner can untick any. Submit marks the ones they left alone `(reviewer's check)`. Never set it yourself: it is the reviewer's verdict. A state with no board has none.
- The page shows each screenshot as a thumbnail; clicking one opens it enlarged, and a click or Esc closes it.
- Spec side (spec author): `meta/page`, and per state `order`, `name`, `check`, `asks`, `spec` or `board`. Built side (implementer's driver): `b375`, `b1280`, `match`, `diff`, and `pr`/`preview` in `meta/page`. `ok`, `note`, `at` belong to the owner and are rejected.
- Before a built-side batch, run `ArtifactData list` on `states` and `get` on `meta/page`, and put each existing doc's version in `versions.json` (`"states/<id>"`, `"meta/page"`); an unlisted doc is written with `set`, which fails if it exists. Re-running any side (e.g. after a partial failure) needs it too.
- Submit stays disabled ("Nothing built yet") until a row has `b375` or `b1280`. With no agent watching, it posts a plain comment saying no agent was woken.

## After Submit

- **Hand-off (driver):** upload built screenshots, write `b375`/`b1280`, the reviewer's verdict (`match`: `true`, or `false` with `diff`, one line saying what differs from the board) and the PR and preview URLs, link the page from the PR, then republish `assets/signoff.html` to the page URL. That makes your session the page's watcher, so Submit wakes it.
- **Submit arrives:** reply in the thread with what you will do. Each ✗ becomes a fix on the same PR, re-checked at both widths, with that row's built images replaced. All ✓: reply that the PR waits for the owner's merge. Resolve the thread when done.
- **Nobody watching:** the next run reads unresolved threads (`ArtifactComments read`) and `states`, and acts the same way.
- The merge stays the sign-off. Submit never approves or merges.
