---
name: implement
description: "Run the next step of a plan with /do-next, test-first, one commit per step. With no plan, implement a spec or tickets with /tdd at agreed seams. /build runs every step, then tests and reviews in a loop."
argument-hint: "[plan reference | spec or tickets]"
---

# Implement

Run one step of a plan, then stop. `/do-next` does the work. Each step that changes
behaviour follows `/tdd` at the seams that the step names.

Do the work at the `worker` role of the `models` block in `~/.claude/AGENTS.md`. With no `models`
block, use the session model.

To run every remaining step, then test and review in a loop until the branch is ready to ship, use
`/build` instead.

## Step 1: Find the plan

1. If `$ARGUMENTS` holds a plan reference (a file path or a ticket), use it.
2. Else look in the folder that `/write-to-file` uses for doctype `plan`, and in its subfolders,
   for the plan whose YAML header has `branch: <current branch>`. With no match, find it the way
   `/claim` Step 3 does, from the ticket key in the branch name.
3. If no file matches, and `$ARGUMENTS` or the conversation holds a spec or tickets, go to Step 3.
4. If no file matches and there is no spec, or more than one file matches, ask for the path.

**Done when:** you have one plan path, or a spec with no plan.

## Step 2: Implement one step

Run `/do-next @<plan path>`.

**Done when:** `/do-next` finished one step and updated the plan.

## Step 3: Implement a spec with no plan

Implement the work that the spec or the tickets describe.

1. Use `/tdd` where possible, at seams that the user agreed.
2. Run the typecheck and single test files often. Run the full test suite once at the end.
3. Commit the work to the current branch.

**Done when:** every acceptance criterion in the spec or the tickets holds, the typecheck passes,
and the full test suite is green.

## Step 4: Hand on

Give the next command:

- Plan steps remain: `/implement @<plan path>`, or `/build @<plan path>` to run them all
  and loop test and review.
- The build steps are done: `/build @<plan path>` to loop test and review, or `/test`, then
  `/review`.
- No plan: `/test`, then `/review`.

**Done when:** the user has the next command.
