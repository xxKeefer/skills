---
name: constraints
description: Write the project's quality bar with a command behind each rule, or check a branch against it.
argument-hint: "[path to check, default the branch diff]"
disable-model-invocation: true
---

# Constraints

No `CONSTRAINTS.md` at the repo root: set it up. It exists: check the branch.

## Set up

1. **Detect.** Find the language, test runner, linters, type checker, coverage output, CI, and agent files. Report it in two lines.
2. **Ask four questions**, one at a time, each with a default. (a) Which extra dimensions to enforce: coverage of changed lines, security scans, performance, accessibility, architecture. (b) Block or warn on a failure. Default: block on the floor, warn on the rest. (c) Target numbers, or hold today's values. Default: hold. (d) The slowest check that may run before work goes back. Default: 90 seconds.
3. **Write** `CONSTRAINTS.md`: Floor (the rules below), Enforced (Dimension, Rule, Command, Runs at), Measured (metric, value, direction), Exceptions (rule, path, reason, owner, expiry). A rule with no command is not a constraint, so leave it out. Wire each command into the project's own scripts.
4. **Prove** each enforced row: run it on a planted violation and on clean code. It must fail, then pass. Remove the violation.
5. Offer the line "Read CONSTRAINTS.md before you write code. Do not weaken it to make a change pass" for the agent file. Add it after a yes.

## Check

Read the diff. Report each place that lowers the bar, as rule, file and line, and what to do:

- Floor: a new suppression (`@ts-ignore`, `eslint-disable`, `# noqa`), a skipped, deleted, or emptied test, a removed assertion, a "not implemented" stub, an empty catch, a secret in source, an edit that weakens a check or `CONSTRAINTS.md`.
- Enforced: run each command. Measured: compare with the held value. Exceptions: flag each one past its expiry.

Done when the user has every finding, or one line that says the branch keeps the bar.
