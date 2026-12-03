---
name: refine-stack
description: >
  Judge the whole changeset of a stack against its base in five dimensions, then build and commit
  a refactor of each red dimension on the top branch, with no stop. A single PR is a stack of one.
  Use when the user says "refine stack" or "refactor the stack", or when the /work-on map playbook
  runs it after the map is done.
argument-hint: "[@<plan path>]"
---

# Refine stack

A stack first makes a feature work, one PR at a time. A review of one PR cannot see the PRs below
it. This skill judges the whole change, from the base of the bottom PR to the top `HEAD`, in the
five dimensions of [`DIMENSIONS.md`](../../DIMENSIONS.md). For each red dimension, it adds refactor
steps to the top branch's plan, and `/build` runs them. It adds no stop and writes no report.

Run at the `judgement` role of the `models` block in `~/.claude/AGENTS.md`. With no `models` block,
run on the session model.

## Step 1: Find the plan and the base

1. The plan is the `@<plan path>` argument. With no argument, find the plan whose `branch` key is
   the current branch, as `/claim` Step 3 finds a plan. With no plan, write
   `plan_refine-<branch>.md` with `/write-to-file`, with `status: approved`, the current branch
   and worktree, and only a push step. Step 3 adds the other steps.
2. Find the base branch. When `gh stack view --json` exits 0, it is the stack's `trunk`. Else,
   when the branch has an open PR, start at its `baseRefName`. While that base is not the default
   branch and has its own open PR from this repo, move to the base of that PR. Find it with
   `gh pr list --head <base> --json baseRefName,isCrossRepository`, and ignore each PR whose
   `isCrossRepository` is true. Use the first base that is the default branch or has no such PR. This gives the bottom of a stack that `gh stack` did not make, and the own
   base of a single PR. With no PR, or with no `gh`, it is the default branch.
3. Run `git fetch origin <base branch>`. Set `BASE` to `git merge-base origin/<base branch> HEAD`,
   and `HEAD` to `git rev-parse HEAD`. If `git diff --name-only $BASE $HEAD` is empty, say "no
   changes" and stop.

**Done when:** you have the plan path, `BASE`, and `HEAD`, or you stopped.

## Step 2: Send one lane for each dimension

Launch five subagents in one message, one for each dimension of `DIMENSIONS.md`, so that they run
in parallel. Use the `general-purpose` agent type. Set `model` to the `reviewer` role in the
`models` block, else leave it unset. Give each subagent the brief in [`BRIEF.md`](BRIEF.md).

**Done when:** each lane has returned its JSON. Write nothing while one still runs.

## Step 3: Add the steps of each red lane

A lane is red when its `verdict` is `worse` or `mixed`. If no lane is red, say "all five
dimensions are green", give each lane's `reason`, and stop. Add no step and run no `/build`.

Else, before you edit the plan, compare the steps of the red lanes:

1. When two or more steps name one problem, the same refactor of the same code, merge them into
   one step. The merged step names each dimension that raised it.
2. When two steps conflict, because one undoes or contradicts the other, keep the step of the
   first dimension in the yardstick order. For example, one step keeps a signature and one step
   changes it. With `/update-plan`, record the other step as a decision: the dropped step, the
   reason, and the dimension that kept its step.

Then, with `/update-plan`, add the steps before the push step, under `### Refine stack`:

1. One group for each red lane, in the yardstick order. A merged step goes in the group of its
   first dimension. Write each step in the plan's step layout, with its done line.
2. One `Test.` step and one `Review.` step after the groups, in the text of `/build` Step 1 item 7.
3. Number the new steps after the last step before the push step, and number the push step after
   them.

Ask `/write-to-file` to check the plan. If the check fails, fix each line that it names, and check
again.

**Done when:** the plan holds the steps of each red lane, and the plan check passes. Or you said
that all five dimensions are green.

## Step 4: Build

Run `/build @<plan path>`. It runs each step as a commit on the top branch, and loops test and
review. Push nothing: `/ship` pushes.

**Done when:** `/build` has returned. Give its report.
