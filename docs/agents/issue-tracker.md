# Issue tracker: Obsidian Kanban

Issues for this repo live as cards on the `agentic-skills` kanban board in the user's Obsidian
vault (obsidian-kanban plugin format).

A board is a markdown file in obsidian-kanban format: headings are columns, checkboxes are cards. Add or
move one card and leave the rest alone. Never reorder other cards, and never touch the settings block.
This file covers what is specific to using that board as this repo's
tracker.

## Locations

- **Vault**: `~/studio/notes/`
- **Project workspace**: `~/studio/notes/05-projects/agentic-skills/`
- **Board**: `~/studio/notes/05-projects/agentic-skills/agentic-skills.kanban.md`
- **Task notes**: `~/studio/notes/05-projects/agentic-skills/tasks/`

## When a skill says "publish to the issue tracker"

Append a `- [ ]` card to `Backlog` (or the column the user names), and never
reorder the other cards. If the content is more than one line, write a task note, and
make the card a wikilink to it.

## When a skill says "fetch the relevant ticket"

Find the card by name on the board; if it's a wikilink, read the task note it points to. Prefer a
block link (`[[agentic-skills.kanban#^<blockid>]]`, from obsidian-kanban's "Copy link to card") if
the user gives one -- unambiguous.
