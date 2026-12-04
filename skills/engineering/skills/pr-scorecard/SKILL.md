---
name: pr-scorecard
description: >
  Score a PR or branch low, medium, or high on three risk dimensions and three excellence
  dimensions. Write one action plan, a PR description table, and an HTML report with two radar
  charts. Use when the user says "pr scorecard" or "score this PR", or asks how much human effort
  a change needs.
argument-hint: "[@<plan path>]"
---

# PR scorecard

Score one change on six dimensions. Risk has three: Radius, Complexity, and Damage. Excellence has
three: Depth, Coupling, and Tests. The skill gives an action plan, a PR description table, and an
HTML report. It reads only the files of this module and the primitives `/write-report` and
`/write-to-file`. `$SKILL_DIR` is this skill's base directory.

Run at the `judgement` role of the `models` block in `~/.claude/AGENTS.md`. With no `models`
block, run on the session model.

## Step 1: Find the base and the head

1. Find the base branch. When the branch has an open PR, use its `baseRefName`. Else use the
   default branch.
2. Run `git fetch origin <base branch>`. Set `BASE` to
   `git merge-base origin/<base branch> HEAD`, and `HEAD` to `git rev-parse HEAD`.
3. If `git diff --name-only $BASE $HEAD` is empty, say "no changes" and stop.

**Done when:** you have `BASE` and `HEAD`, or you stopped.

## Step 2: Send the two agents

Send two agents in one message, so they run in parallel. Use the `general-purpose` agent type. Set
`model` to the `reviewer` role in the `models` block, else leave it unset.

| Agent | Brief |
| --- | --- |
| Risk | `$SKILL_DIR/RISK.md` |
| Excellence | `$SKILL_DIR/EXCELLENCE.md` |

Tell each agent the absolute path of its brief, the repo path, `BASE`, and `HEAD`. Tell it to read
its brief and follow it. Each agent sends its own three lane subagents, and returns one JSON
object. Give an agent no file of the other scorecard.

If an agent returns an `error` key or text that is not its JSON, send that agent again once. If
it fails again, report the `error` text and stop.

**Done when:** both agents have returned their JSON.

## Step 3: Make the table, the charts, and the flag

Run this command with the six scores from the two JSON objects:

```
python3 $SKILL_DIR/scripts/scorecard.py --radius <s> --complexity <s> --damage <s> --depth <s> --coupling <s> --tests <s>
```

It prints one JSON object with `table`, `risk_svg`, `excellence_svg`, and `split`. If it exits
non-zero, report its message and stop.

**Done when:** you hold the table, the two SVGs, and the split flag.

## Step 4: Join the action plans

1. Put the steps of the risk agent first, then the steps of the excellence agent. Each step keeps
   its title, body, and done line.
2. When two steps name the same change to the same code, merge them into one step.
3. When `split` is true, add one step. Its title is "Consider a separate PR". Its body asks the
   user to consider moving part of the change into a separate PR, stacked on top of this one with
   `gh stack`. Its done line says that the user decided. Create no branch and no PR.

**Done when:** you hold one list of steps.

## Step 5: Write the steps to a plan

1. Find the plan. It is the `@<plan path>` argument. With no argument, find the plan whose
   `branch` key is the current branch, in the `.ai/` folder of the current worktree.
2. With a plan, add the steps at the bottom of its `## Steps` list. Number them after the last
   step. Write each step in the plan's step layout: a checkbox line with a bold number and title,
   then a `Done:` line.
3. With no plan, write `plan_scorecard-<branch>.md` with `/write-to-file`, with `status: draft`,
   the current branch and worktree, a goal that says what the action plan does, and the steps.
4. Ask `/write-to-file` to check the plan. If the check fails, fix each line that it names, and
   check again.

With no steps in the list, write no plan. Say that no action is needed.

**Done when:** the plan holds the steps and passes its check, or the list was empty.

## Step 6: Put the table in the PR

When the branch has an open PR, put the `table` in its description under the heading
`## Scorecard`. Replace the section when it exists. Keep the rest of the description. When the
branch has no open PR, give the table in the reply.

**Done when:** the table is in the PR description or in the reply.

## Step 7: Write the report

Write the report with `/write-report`, with `skill` set to `/pr-scorecard`.

- `answer`: the risk effort and the excellence feedback, in one sentence each.
- `visuals`: one `html` visual with no `fold`. Its question is "How much effort does the risk need,
  and how well is the change made?". It holds two boxes side by side, each 50% of the column:
  `<div class="grid grid-cols-2 gap-6">`. Each box is `<figure>` with one SVG and a
  `<figcaption>` ("Risk", "Excellence"). Change each `<svg ` to `<svg class="w-full h-auto" `.
  The first box holds `risk_svg`. The second holds `excellence_svg`.
- `columns` and `rows`: one row for each dimension, with the score, the one line of evidence, and
  the action. Give the rows no ticks.

**Done when:** the report file exists and its check passes.

## Step 8: Reply

Reply with the six scores, the action plan, the plan path, and the report path. When `split` is
true, say that the plan asks about a separate PR.
