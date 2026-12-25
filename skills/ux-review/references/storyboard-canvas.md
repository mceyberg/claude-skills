# Storyboard canvas

- **Active canvas**: a project has one, and new storyboards are pages on it. A canvas gets costlier to read as it grows, so when the active one already holds 10 storyboard pages, the next storyboard starts a new canvas, which becomes the active one. Later rounds of an existing storyboard stay on the canvas they started on.
- **Settings**: `canvas` in the project's `CLAUDE.md` always holds the active canvas's URL, with older ones listed after it as `older canvases`. Starting a new canvas includes updating it.
- **Older canvases** are kept as they are: never deleted, moved or copied to the new one. Tickets and specs keep linking to them.
- **Comments**: when you have a thread id, read that thread instead of listing every thread.
- **Page**: one per feature, named per Names and folders in SKILL.md (kind `Storyboard`); page id = the spec's slug. No spec yet: the ticket is the epic's, and the page keeps its name when the spec lands.
- **Row**: one per storyboard round, a `title1` note `Storyboard #<ticket> · round <n> · <date>`.
- **Board**: `<code> · #<build ticket> · <what it shows>`. Code = a letter for the round plus a position, unique within the page. Ticket is "#?" until tickets exist; filing them updates the titles.
- **Sticky** at the end of each row: orange while the owner picks (what to pick), green once chosen (decisions and the tickets they went to), gray when a later round supersedes it.
- Every row with an option that changes layout includes 375 boards.
- New board files go in `project/<page-id>/`.
- Boards come from the project's `boards` command where there is one: publish its files from disk at the size it prints, and never edit a published board by hand. Change the source and run it again.
