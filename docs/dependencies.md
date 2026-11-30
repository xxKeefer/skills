# External dependencies

The skills are plain markdown. Some of them run a tool that this repo does not ship. This page lists
each tool, which skills need it, and what happens when it is missing.

- **Hard:** the skill cannot do its job without the tool.
- **Soft:** the skill checks for the tool and falls back, or the tool is one choice for a role.

## Tool roles

A skill that needs a kind of tool names a role, not a product. The user's `## Tools on this machine`
block in `~/.claude/AGENTS.md` maps each role to a tool. `/install-agents-md` writes that block. See
[`HYDRATE.md`](../skills/utility/skills/install-agents-md/HYDRATE.md) for the keys.

| Role | Read by | Example tool |
|---|---|---|
| Tracker | `/gazette`, `/pick-next-task`, `/stand-up`, `/diagnose` | An issue tracker MCP server |
| Code host | `/why`, the PR skills | `gh` |
| Browser | `/qa-screenshots` | A browser that the agent drives |
| Notifier | `/babysit` | `notify-send` |
| Web reader | `/look-up` | `defuddle parse <url> --md` |
| Editor | `/visualise-pr` | Zed, `zed://file/<abs path>:<line>` |
| Complexity | `/visualise-pr` | `lizard --csv` |

A role that says `none` makes the skill skip the step and say so. [ADR 0018](adr/0018-named-cli-tools-through-tool-roles.md) sets this rule: a skill depends on a named CLI tool only through a role.

## Command-line tools

Run `/check-dependencies` to see which of these tools this machine lacks. It reads
[`tools.json`](../skills/utility/skills/check-dependencies/tools.json) and gives an install command for each missing tool.

| Tool | Kind | Needed by | Without it |
|---|---|---|---|
| `git` | Hard | Every engineering skill | The skill stops |
| `python3` | Hard | The skill scripts and their checks | A script step fails. An import scan found only the standard library and local modules |
| `gh` | Hard | `/create-pr`, `/post-review-comments`, `/apply-review`, `/review-pr` | No PR is opened or read |
| `gh stack` | Soft | `/create-pr`, `/apply-review`, `/claim`, `/happy-path` | The skill treats the branch as a plain branch |
| `jq` | Hard where used | `/create-pr`, `/post-review-comments`, `/apply-review`, `/mob-review` | The step that builds JSON for the code host fails |
| `wt` (worktrunk) | Hard for `/claim`, soft elsewhere | `/claim`, `/squash-bugs`, `/stand-up`, `/install-agents-md` | `/claim` stops. The others skip the worktree view |
| `lizard` | Soft | `/visualise-pr`, through the Complexity role | The report labels each complexity value as an estimate and gives the install command |
| `defuddle` | Soft | `/look-up`, through the Web reader role | `/look-up` uses the agent's own fetch tool |
| `notify-send` or a like tool | Soft | `/babysit`, through the Notifier role | No alert shows |

## Obsidian

Obsidian is not required. Every vault skill reads and writes plain markdown files.

| Item | Kind | Needed by | Without it |
|---|---|---|---|
| The Kanban plugin | Soft | `/new-project`, `/promote-card` | The board is still a markdown file. It does not render as a board |
| Templater | Soft | The compiled scripts in `scripts/obsidian/` | The journal skills write the same files with no template |

The journal skills do not need Dataview.

## Network at view time

The report, the gazette, and the broadsheet templates load Tailwind from `cdn.tailwindcss.com`, Mermaid from
`cdn.jsdelivr.net`, and fonts from `fonts.googleapis.com`. A report opened with no network shows
without that styling and without Mermaid diagrams.

## Plugins

Every domain needs the `primitives` plugin. `nix-manager` needs a machine with Nix.

## Add a dependency

1. Name a role when the tool has more than one choice. Add the role to
   [`sections/tools.md`](../skills/utility/skills/install-agents-md/sections/tools.md) and its keys
   to `HYDRATE.md`.
2. Say in the skill what it does when the tool is missing.
3. Add a row to the table here.
4. Add an entry to `tools.json`, so `/check-dependencies` finds it.
