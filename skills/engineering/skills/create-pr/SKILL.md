---
name: create-pr
description: >
  Push the branch and open a draft PR, or rewrite the body of the open PR. Use when the user asks
  to open or update a PR, or when the push step of a plan runs.
argument-hint: "[plan path]"
---

# Create PR

Turn a reviewed branch into a draft PR. The skill pushes without asking: the user's check-in is the
review report before the push step, and the draft PR after it. A run of this skill is the request
to push.

```
read → review check → AC table → masthead → title and body → gate → push and write → read back
```

## Step 1: Read the work

1. Run `git fetch origin`. Then run these in parallel:
   - `git branch --show-current`
   - `git status --porcelain`
   - `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`
   - `gh pr view --json number,url,state,title,body`: an `OPEN` state is the open PR. If it
     exists, give its link now.
   - `gh pr list --state open --json headRefName`
2. Find the base. It is the default branch. If the head branch of another open PR is an ancestor
   of `HEAD` (`git merge-base --is-ancestor origin/<head> HEAD`), the branch stacks on that PR, and
   the base is its head branch. If `gh stack view` succeeds, the branch is in a **gh stack**.
3. Find the plan:
   - Use the path in `$ARGUMENTS`.
   - Else take the folder that the user's instructions name for plans or plans, with no ticket
     subfolder. With no such folder, take `.ai/` in the root that `/write-to-file` uses.
   - Search that folder and its subfolders for the file whose YAML header has `branch: <this
     branch>`. A sub-task plan can be in the folder of its parent ticket, so search each subfolder.
   - Two or more files: ask which one. No file: there is no plan.
4. From the plan, read the `## Acceptance criteria` section, the `## Test approach` section, the
   feature flag in its gates, the `goal` and `merge` keys of the YAML
   header, the done line of each step, and the two SHAs in the done line of the review step: the
   reviewed base and the reviewed head. If the header has a
   `spec` key, read the `## Intent` section of that spec with `/look-up`.
5. In a gh stack, or with a `merge` key, read [`references/stack.md`](references/stack.md). It
   gives the stack skill, the base in a stack, and the PR of each `merge` key.
6. With no plan, read the ticket whose key is in the branch name with `/look-up`, and take its
   ACs. With no key or no ticket, there are no ACs.
7. List the test files that `git diff --merge-base origin/<base> HEAD --name-only` names, and the
   test names that the diff adds or changes in them.
8. List the commits as the Commits rules in [`templates/body.md`](templates/body.md) say.
9. Read the PR conventions: the repo's PR template (`.github/`, `docs/`, or the root, in any case),
   the repo's contribution docs, and each git or GitHub convention skill that this session has.

**Done when:** you have the branch, the base, the open PR or none, the plan or none, the goal or
none, the Intent or none, the ACs or none, the merge order or none, the test names, and the
commits.

## Step 2: Check the review

Compare the branch with what the review read. The result is a warning for the gate. It never
blocks.

1. Take the reviewed base and the reviewed head from the review step. Else take them from the
   last `Reviewed: base <sha>, head <sha>` line in this session. With neither, the result is
   "No review is recorded."
2. If `HEAD` is the reviewed head, the result is "No change since the review at `<sha>`."
3. Else show the drift:

   ```bash
   git range-diff <reviewed base>..<reviewed head> "$(git merge-base origin/<base> HEAD)"..HEAD
   ```

   The command skips merge commits. For each merge in
   `git rev-list --merges <reviewed head>..HEAD`, run `git show --remerge-diff --format= <sha>`.
   No output means a clean merge. Output is a conflict that a person resolved, so show it.
4. If each line of the range-diff is `=` and no merge shows a conflict, the branch only moved to a
   new base. The result is "Each reviewed commit is unchanged (`=`) after a rebase onto
   `<base>`." This result is not drift.

**Done when:** you have the result: no review, no change, a rebase only, or the drift.

## Step 3: Build the AC table

With no ACs, write no table, and go to Step 4.

If the plan has no Test approach section, derive one from the ACs and the diff. Read
[`../../TEST-APPROACH.md`](../../TEST-APPROACH.md)
and follow its Steps 1 to 3. Step 9 tells the user. The body does not say it.

Fill the AC table of [`templates/body.md`](templates/body.md), as its rules say. Take the Old
behaviour and the Implementation of each row from the plan, else from the diff and the ticket.

List each planned condition at the Unit, Integration, Contract, or E2E level that has no test in
the diff, and each Manual condition whose plan step has no evidence in its done line. Each one is a
gap. A gap stops the gate
in Step 6. It never goes into the body.

**Done when:** each AC letter and each `—` row has a row, and you have the list of gaps.

## Step 4: Write the masthead and the blocks

The body uses progressive disclosure. Only the masthead is open: Summary, Why, and Details. Each
other section is a collapsed block whose `<summary>` line gives its result. A reviewer sees what
changes and how much care the review needs before opening a block. Keep prose brief. Use the terms
in the repo's `CONTEXT.md` glossary, if it has one. Follow [`templates/body.md`](templates/body.md).

1. **Summary.** Write one sentence on what changes. Then run `/show-me` on the diff from
   `git diff --merge-base origin/<base> HEAD`. Use a text view or Mermaid. Take no HTML file. One
   view is usual. Use two only when one hides the point.
2. **Why.** Write the reason for the change from the plan's `goal`. With a spec, add the Intent's
   `User` and `Why now` lines when the spec has them, in the reader's words. With no plan, take the
   reason from the ticket. With no goal and no ticket, remove the section. Do not invent a reason.
3. **Details.** Write the bullets as the Details rules say: the merge order, the FF, the
   user-facing change, and the functional change.
4. **Merge danger.** Name the door and the blast radius, as the merge danger rules say.
5. **Evidence.** Show that the change works, before and after:
   - A screenshot is best, when the change is visual and the environment can take one.
   - Else name the test that failed before the change and passes after it, as pseudocode or as
     the test name, or show the command output.
   - With no evidence, remove the block. Do not invent output.
6. **Related tickets.** Link the ticket, each ticket that it fixes, the PR or ticket below it in a
   stack or a `merge` key, each ticket that it unblocks, and the epic, as the rules say.
7. **Commits.** List the Step 1 commits.

**Done when:** the Summary has a visual, the Why gives the goal or is removed, the Details have
their bullets, each block has its `<summary>` result, and no block invents content.

## Step 5: Write the title and the body

1. Write the title in the form that the Step 1 conventions give. Else use the form of the branch's
   commit messages.
2. With a PR template, fill it, then fold each of its sections into a collapsed block:
   - Replace each instruction and placeholder with content.
   - Keep each checkbox. Tick a box only when the diff shows that it is true. Leave each box about
     the author's own action, such as a self-review, for the user, unless the open PR's body
     already ticks it.
   - Put the template's testing section and its checklist in the Testing block, after the testing
     notes. Put its description in the Description block. Each other section gets its own block.
   - Remove a section that has nothing to say, such as screenshots when there are none.
   - Drop a template section that repeats a Step 4 section, such as a summary.
3. With no template, write the Description block as one bullet for each area of the change.
4. Put the Step 3 AC table in its block. Order the body as the template says: the masthead, then
   the blocks.
5. For an open PR, start from its current body. Keep each part that this skill did not write, such
   as images or links that a person added. Rewrite each part that is out of date.
6. Apply the PR rules:
   - Describe the change, not how you made it. After feedback or a red build, rewrite the affected
     section so it reads as always correct.
   - Cut anything that would not change a reviewer's decision.
   - Name no personal skill, agent, or review tool. Add no AI attribution.
7. Scan the title and the body as [`DRAFT-SCAN.md`](../../DRAFT-SCAN.md) says. The `—` row
   marker in the AC table stays.
   - A placeholder or an instruction from the template.

**Done when:** the scan finds nothing.

## Step 6: The gate

Show, in this order:

1. The link to the open PR, if there is one.
2. The base.
3. The Step 2 result. To review again, the user stops here and runs the review.
4. Each file in `git status --porcelain`. The PR holds only commits, so these files are not in it.
5. The title and the body. For an open PR, show the current title and body first, then the new
   ones.
6. Each Step 3 gap.
7. The door. Mark a one-way door in bold, so the user reads it before the PR goes out.

Then push. Stop and change nothing only when one of these is true:

- The Step 2 result shows drift since the review.
- A Step 3 gap remains. Give the fix: add the test with `/tdd`, or run `/build @<plan path>`.
  For a Manual gap, the fix is to run the manual check and write its evidence in the done line of
  its plan step.
  Never offer to drop the condition, to change an AC, or to move the work to a follow-up.

**Done when:** the summary is shown, and you went on to Step 7 or stopped on drift or a gap.

## Step 7: Push and write

In a gh stack, push and open the PR as `references/stack.md` says.

1. Run `git push -u origin <branch>`. If the push fails, show the error and stop. Never force a
   push with `git push --force`.
2. Write the body to a file from `mktemp`.
3. With no open PR, open the draft, then request the bot review:

   ```bash
   gh pr create --draft --base <base> --head <branch> --title "<title>" --body-file <file>
   gh api -X POST "repos/{owner}/{repo}/pulls/<number>/requested_reviewers" \
     -f 'reviewers[]=copilot-pull-request-reviewer[bot]'
   ```

   The `--reviewer` flag rejects a bot, so the request goes through the API. If GitHub rejects
   the request, the repo has no bot review. Say so in one line, and continue.
4. With an open PR, run `gh pr edit <number> --title "<title>" --body-file <file>`. Request no
   review.

**Done when:** the branch is on the remote, and the PR has the title and the body.

## Step 8: Read back

Run `gh pr view <number> --json url,isDraft,title,body`. Compare its words with the title and the
body that you sent. Show the user each difference.

**Done when:** the PR holds the words that you sent, or the user has seen each difference.

## Step 9: Return

Give the PR link, whether it is a draft, and the result of the bot review request. If Step 3
derived the Test approach, say that no plan-time test approach existed.

**Done when:** the user has the PR link.
