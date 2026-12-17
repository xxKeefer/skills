---
name: review-pr
description: Review a PR, yours or someone else's, as a walkthrough report of its refine scores, with a before and after picture for each problem, and prompts that your picks and replies build.
argument-hint: "[PR | branch]"
---

# Review PR

A walkthrough report is a `/write-report` report in one set layout. The user decides from the pictures, so draw each point, and keep the words short.

1. **Resolve.** Run `gh pr view <n> --json number,title,url,state,author,headRefOid,baseRefName`, else use the branch and its base. If the PR is not open, stop. The PR is the user's own when its author is the login from `gh api user`, or when there is no PR.
2. **Check out.** On someone else's PR, run `git fetch origin pull/<n>/head` and `git worktree add --detach <repo>.pr-<n> FETCH_HEAD`, and run the repo's install command there. When the repo uses its workspace libraries as built output, also build the libraries that the tests import. Work only in that worktree. On the user's own PR, work in their branch.
3. **Read what was said.** Read the PR body, the ticket that it links, the commits, `gh pr checks <n>`, and every piece of open feedback on the PR. Each earlier comment is a candidate problem, not a fact, the user's own included. Get the feedback from three places:
   - Each review thread, with `gh api graphql` on `reviewThreads(first: 100)` and its `isResolved` field. Keep each thread that is not resolved. Skip each resolved thread, and raise no row for it.
   - Each review body, with `gh api repos/{owner}/{repo}/pulls/<n>/reviews`. Keep each finding in it, such as an AI reviewer's numbered findings.
   - Each PR comment, with `gh api repos/{owner}/{repo}/issues/<n>/comments`. Keep each finding in it.

   A review-body finding or a PR comment has no resolved state. Skip it when a later reply on the PR says that it is fixed or will not change. List each candidate with its author and where it was said. Merge candidates that say the same thing. A `refine` action that matches a candidate goes on that candidate's row, so the row keeps its `source`.
4. **Scores.** Use the `refine` scores from this session for the same head. Else run `/dev:refine` on the PR or branch for its seven scores and actions only, with the candidates as extra actions, and fix nothing. Keep each action with its gain and its advice. When one score is still running after the others are done, do not wait: write the report without it, as step 7 says.
5. **Problems.** Write one row for each action on a section that is not `good`, on anyone's PR, also when the advice is to skip it. Add one row for each other count that holds such a score down, and one for each candidate from step 3, proven or not, in any dimension:
   - `section`: the dimension, which is the action's dimension when a candidate shares the row. `title`: the fault in under ten words.
   - `cells`: `status` first: `valid`, `partially valid`, or `invalid`, from a run or a `file:line`, never from feel. A row from a score is `valid`. Then `where` (`file:line`, mono), with its links as set below, `what` (one sentence with the count), `why` (one sentence on what breaks for a user or a reader, or on an `invalid` row, the proof that clears it), `repro` (folded under `why`, as set below), `advice` (on a row with an action: do it or Skip, what the action gains, and the reason), and `source` (mono): the author and the thread ID, or `review` for a review-body finding. Leave `source` empty on a row from a score.
   - The links in `where`: on the user's own PR or branch, link `file:line` to the line in the editor that the user's instructions name. When there is a PR, add ` · [PR](<url>)` after it, with the URL of that line in the PR's diff, in the form that `/write-report` gives in **Links**. For a file that the PR does not change, add ` · [GitHub](<url>)` to the line at the head commit instead. With no editor, or on someone else's PR, whose worktree step 8 removes, write `file:line` as plain text before the PR link.
   - `repro`: fill it on each `valid` or `partially valid` row that has a `source`, and leave it empty on any other row. Write numbered steps, one action per line, that a person can follow with no other context: the start state, each action, then `Expected:` and `Actual:`. For a fault that no user can see, such as a function that is too long, the steps are the command to run and the output that shows the fault. Take the steps from the run that proved the fault. When you proved it only from the code, start with `Not run. Steps come from the code.`
   - `before`: one visual of the code as it is. `solutions`: one or more, the recommended one first, each with a `title`, a one-sentence `how`, and an `after` visual of the same view.
   - Each visual is the smallest of `code` (a line that starts with `+` or `-` is a diff line), `mermaid` (imports, calls, a PR stack), or `html` (inline SVG for counts or coverage). Keep it under 15 lines or 8 nodes. Draw the same nodes before and after, so that only the change moves.
   - An `invalid` row, or a row whose advice is Skip, recommends "No change" first, with the code as it is for its `after`.
   - A row whose advice is Skip is closed by default: set the row's `fold` to `Skip: <the reason in under ten words>`. Keep the full reason in `advice`. An `invalid` row with no Skip advice stays open, so that the user sees its draft reply.
   - On someone else's PR, the advice on an action outside the ticket's scope is Skip. With no ticket, the PR body sets the scope.
   - A section that is not `good` and has no row is one where the scorer found no action. Set its `no_action` to the reason.
6. **Controls.** Give each row two lines:
   - On the user's own PR: `{"key": "pick", "label": "Your pick", "kind": "choice", "note": "Note for this pick", "skill": "/dev:resolve-feedback"}`, and `{"key": "reply", "label": "Your reply", "kind": "ticks", "options": ["reply", "resolve"], "note": "Reply", "skill": "/dev:provide-feedback"}`, with a `draft` reply when the row has a `source`. A review-body finding has no thread to resolve, so its reply control has only `reply`, and the reply goes on the PR as one comment.
   - On someone else's PR: `{"key": "pick", "label": "Your pick", "kind": "choice", "note": "Note for this pick"}`, and `{"key": "feedback", "label": "Your feedback", "kind": "choice", "options": ["post", "ask"], "note": "Comment"}`, with a `draft` comment: the defect, why it matters, and the fix, with no praise. Give no `draft` when the action is outside the ticket's scope. Both go to `/dev:provide-feedback`.
7. **Write.** Run `/write-report` with:
   - kind `walkthrough`, the title `PR #<n>: <PR title>`, `head` the short head SHA, and `skill` `/dev:provide-feedback`.
   - `meta`: `PR` as a link, and `Base`. `answer`: the verdict, and what to look at first, in two sentences.
   - `sections`: the seven dimensions in `refine`'s order, Radius to Performance. Each has `badge` its score, `tone` (`danger` for poor, `warning` for ok, `success` for good), and a one-sentence `summary` with the counts. A late score has `badge` `pending`, `tone` `info`, and a `no_action` that says the score is still running.
   - `visuals`: one radar with no `section`: `{"question": "How does the PR score?", "radar": {"levels": ["poor", "ok", "good"], "axes": [["Radius", "<score>"], ...]}}`. Leave out the axis of a `pending` score.
   - `columns`: `status`, `where` (mono), `what`, `why`, `repro` (`{"key": "repro", "label": "How to reproduce", "fold": true, "under": "why"}`), `advice`, and `source` (mono). `rows`: the problems and the candidates.

   With a `pending` section, give the user the URL now, and say which score is late. When it arrives, add its score, rows, and axis, and run `/write-report` again with `--replace-latest`, so the run keeps its number and its row IDs. Tell the user to reload the page, and that a reload clears their picks.
8. **Clean up.** Run `git worktree remove --force <repo>.pr-<n>` when you made one, after the last score arrives.

On the user's own PR, the page builds two prompts: the picks go to `resolve-feedback`, which fixes them, and the replies go to `provide-feedback`, which posts them. Run the first one first, so a reply can name the fix commit. A re-run after fixes adds a new run to the same file.

Done when no section is `pending`, and the user has the `file://` URL.
