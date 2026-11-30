---
name: check-dependencies
description: Check that the command-line tools that the skills use are installed, and say how to install each missing one. Use when the user says "check dependencies" or "what tools am I missing", or after a skill fails because a tool is absent.
disable-model-invocation: true
---

# Check dependencies

Find the tools that this machine lacks. [`tools.json`](tools.json) lists each tool, whether it is
hard or soft, which skills use it, and how to install it. A hard tool stops a skill. A soft tool
makes a skill fall back.

## Step 1: Run the check

```sh
python3 -I "${CLAUDE_SKILL_DIR}/scripts/check_dependencies.py"
```

Each line gives `ok` or `missing`, the kind, the tool, and the skills that use it. A missing tool
also shows its install commands. The exit code is 1 when a hard tool is missing.

## Step 2: Report

Show the missing tools, hard ones first. For each one, give the install command that fits this
machine:

- On Nix, give the package for the user's flake. Say that a rebuild is still needed.
- Else give the `other` command, or the package name for the system's package manager.

Then say which skills each missing tool affects.

## Step 3: Install on a yes

Install nothing without a yes. On Nix, add the package to the user's config, as the user's
instructions say, and do not run `nix profile` or `pip` on the host.

**Done when:** the user has the list of missing tools with an install command for each, and the
tools that the user approved are added.
