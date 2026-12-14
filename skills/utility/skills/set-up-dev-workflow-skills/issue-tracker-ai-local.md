# Issue tracker: Local Markdown (`~/studio/.ai/`)

Issues and specs for this repo live as markdown files in `~/studio/.ai/<project>/`, outside the
repo. This is the `local` artifact strategy of `/write-to-file`, so both write to one place.
`<project>` is the folder name of the main worktree, unless `CLAUDE.md` gives another name.

## Conventions

- One unit of work per folder: `~/studio/.ai/<project>/<KEY>_<slug>/`, or `<slug>/` with no key
- The spec is `spec_<KEY>.md` in that folder
- Implementation issues are `issues/<NN>-<slug>.md` in that folder, numbered from `01`
- Comments and conversation history append under a `## Comments` heading at the bottom

## When a skill says "publish to the issue tracker"

Create a new file in the unit folder. Make the folder only when no `<KEY>_*` match exists.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user normally passes the path or issue number directly.
