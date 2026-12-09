---
name: install-mods
description: Install the mods from the xxkeefer-skills marketplace, each one its own plugin, after the user picks which ones. Use when the user says "install mods" or names a mod to install.
disable-model-invocation: true
---

# Install mods

A mod is a plugin of JavaScript or TypeScript hooks that runs inside Claude Code. Each mod in this
marketplace is its own plugin under `mods/`, so the user can turn each one on or off. This skill
installs the mods that the user picks.

## Step 1: Check the version

Run `claude --version`. Mods need v2.1.287 or later.

- If the version is older, tell the user to update Claude Code, and stop.

**Done when:** the version is v2.1.287 or later.

## Step 2: List the mods

Run this command. It lists each mod in the marketplace that is not installed yet:

```sh
claude plugin list --available --json | jq -r '.available[]
  | select(.marketplaceName == "xxkeefer-skills" and (.source | startswith("./mods/")))
  | "\(.name)\t\(.description)"'
```

- If the list is empty, tell the user that no mod is left to install, and stop.

**Done when:** you have each mod that is not installed, with its description.

## Step 3: Ask which mods to install

Use **AskUserQuestion** with `multiSelect: true`. Give one option for each mod, with its
description. With more than four mods, ask in more than one question.

**Done when:** the user picked one or more mods.

## Step 4: Install each mod

For each mod that the user picked, run `claude plugin install <name>@xxkeefer-skills`.

- If an install fails, show its error, and go on to the next mod.

**Done when:** each picked mod is installed, or its error is shown.

## Step 5: Confirm

Tell the user these things:

- Run `/reload-plugins` in each open session, or start a new session.
- `/plugin` shows a line such as `1 mod active · stack` under its tabs.
- Each mod's `README.md` in `mods/<name>/` names the tools that it needs.

**Done when:** the user knows how to load the mods and where each mod's needs are listed.
