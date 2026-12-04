---
name: create-pr
description: >
  Push the branch and open a draft PR, or rewrite the body of the open PR. Use when the user asks
  to open or update a PR, or when the push step of a plan runs.
argument-hint: "[plan path]"
---

# Create PR

Turn a reviewed branch into a draft PR with a short body. The skill pushes without asking: the
user's check-in is the review report before the push step, and the draft PR after it. A run of
this skill is the request to push.

```
read → review check → gap check → title and body → stop or push → read back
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
   - Else take the folder that the user's instructions name for plans, with no ticket subfolder.
     With no such folder, take `.ai/` in the root that `/write-to-file` uses.
   - Search that folder and its subfolders for the file whose YAML header has `branch: <this
     branch>`.
   - Two or more files: ask which one. No file: there is no plan.
4. From the plan, read the `goal` and `merge` keys of the YAML header, the `## Test approach`
   section, the done line of each step, and the two SHAs in the done line of the review step: the
   reviewed base and the reviewed head.
5. In a gh stack, or with a `merge` key, read [`references/stack.md`](references/stack.md).
6. Read the ticket whose key is in the branch name with `/look-up`, for its title and its link.
7. Read the PR conventions: the repo's PR template (`.github/`, `docs/`, or the root, in any case),
   and each git or GitHub convention skill that this session has.

**Done when:** you have the branch, the base, the open PR or none, the plan or none, and the
ticket or none.

## Step 2: Check the review

Compare the branch with what the review read. The result never blocks alone. Drift stops Step 5.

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
   new base. This result is not drift.

**Done when:** you have the result: no review, no change, a rebase only, or the drift.

## Step 3: Check for gaps

With no Test approach in the plan, there are no gaps. Go to Step 4.

List each planned condition at the Unit, Integration, Contract, or E2E level that has no test in
the diff (`git diff --merge-base origin/<base> HEAD`). Also list each Manual condition whose plan
step has no evidence in its done line. Each one is a gap. A gap stops Step 5. It never goes into
the body.

**Done when:** you have the list of gaps, or there are none.

## Step 4: Write the title and the body

1. Write the title in the form that the Step 1 conventions give. Else use the form of the branch's
   commit messages. Say what changes in plain words.
2. Write the body as [`templates/body.md`](templates/body.md) says, with its visual from `/show-me`.
3. With a PR template, fill it as briefly as it allows. Put the sentence in its description
   section. Remove each section that has nothing to say. Keep each checkbox. Tick a box only when
   the diff shows that it is true. Leave each box about the author's own action for the user,
   unless the open PR's body already ticks it.
4. For an open PR, keep each part of its body that a person added, such as images or links. Replace
   the rest.
5. Name no personal skill, agent, or review tool. Add no AI attribution.
6. Scan the title and the body as [`DRAFT-SCAN.md`](../../DRAFT-SCAN.md) says.

**Done when:** the body fits the shape in `templates/body.md`, has one visual, and the scan finds
nothing.

## Step 5: Stop or push

Show, in this order:

1. The link to the open PR, if there is one.
2. The base, and the Step 2 result.
3. Each file in `git status --porcelain`. The PR holds only commits, so these files are not in it.
4. The title and the body. For an open PR, show the current ones first, then the new ones.
5. Each Step 3 gap.

Then push. Stop and change nothing only when one of these is true:

- The Step 2 result shows drift since the review. To review again, the user runs the review.
- A Step 3 gap remains. Give the fix: add the test with `/tdd`, or run `/build @<plan path>`.
  For a Manual gap, the fix is to run the manual check and write its evidence in the done line of
  its plan step. Never offer to drop the condition, to change an AC, or to move the work to a
  follow-up.

**Done when:** you pushed, or you stopped on drift or a gap.

## Step 6: Push and write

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

## Step 7: Read back and return

Run `gh pr view <number> --json url,isDraft,title,body`. Compare its words with the title and the
body that you sent, and show the user each difference. Give the PR link, whether it is a draft,
and the result of the bot review request.

**Done when:** the user has the PR link, and has seen each difference.
