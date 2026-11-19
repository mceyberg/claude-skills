# Storyboard canvas

- **Page**: one per feature, named per Names and folders in SKILL.md (kind `Storyboard`); page id = the spec's slug. No spec yet: the ticket is the epic's, and the page keeps its name when the spec lands.
- **Row**: one per storyboard round, a `title1` note `Storyboard #<ticket> · round <n> · <date>`.
- **Board**: `<code> · #<build ticket> · <what it shows>`. Code = a letter for the round plus a position, unique within the page. Ticket is "#?" until tickets exist; filing them updates the titles.
- **Sticky** at the end of each row: orange while the owner picks (what to pick), green once chosen (decisions and the tickets they went to), gray when a later round supersedes it.
- Every row with an option that changes layout includes 375 boards.
- New board files go in `project/<page-id>/`.
