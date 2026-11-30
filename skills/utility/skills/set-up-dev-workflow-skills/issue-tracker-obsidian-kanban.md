# Issue tracker: Obsidian Kanban

Issues for this repo live as cards on a per-project kanban board in the user's Obsidian vault
(obsidian-kanban plugin format). Setup fills in the paths below -- never guess them.

A board is a markdown file in obsidian-kanban format: headings are columns, checkboxes are cards. Add or
move one card and leave the rest alone. Never reorder other cards, and never touch the settings block.
This file covers what is specific to using that board as a tracker.

## Locations

- **Project workspace**: `<vault>/<projects-dir>/<project-slug>/` — the projects directory is
  found by scanning the vault for a `*projects` directory (e.g. `04-projects/`)
- **Board**: `<workspace>/<project-slug>.kanban.md`
- **Task notes**: `<workspace>/tasks/`

## When a skill says "publish to the issue tracker"

Append a `- [ ]` card to `Backlog` (or the column the user names), and never
reorder the other cards. If the content is more than one line, write a task note, and
make the card a wikilink to it.

## When a skill says "fetch the relevant ticket"

Find the card by name on the board; if it's a wikilink, read the task note it points to. Prefer a
block link (`[[<board>#^<blockid>]]`, from obsidian-kanban's "Copy link to card") if the user gives
one -- unambiguous.
