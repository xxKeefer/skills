# 0020 Mods live outside skills, one plugin each

**Status:** Accepted, 2026-12-09.

## Context

Claude Code mods are plugins of JavaScript or TypeScript hooks that run inside Claude Code. A mod
can draw a pane, add a command that runs with no Claude turn, and hold a tool call for a yes. The
first mod, `stack`, shows a `gh stack` with CI and review state, and holds a rebase until the user
sees the real stack order.

A domain is one plugin. Each domain holds skills, which are markdown and everything-agnostic. A
mod is code with tests, and it names tools such as `gh`.

## Decision

- Mods live in `mods/<name>/` at the repo root, outside `skills/`.
- Each mod is its own plugin, with its own marketplace entry and its own version.
- `/install-mods` in `utility` lists the mods that are not installed and installs the ones that
  the user picks.
- A mod may name a tool. Its `README.md` lists the tools it needs.

Options not chosen:

- A `mods` domain under `skills/`. Every mod would then load and unload together.
- Mods inside the domain they serve. A domain would then hold code and name tools, against the
  north star.

## Consequences

- Each new mod costs one marketplace entry.
- `claude plugin test mods/<name>` runs a mod's tests. No repo-wide runner covers mods yet.
- A mod needs Claude Code v2.1.287 or later.
