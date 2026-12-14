---
name: review-pr
description: Review a PR, yours or someone else's, as a walkthrough report of its refine scores, with a before and after picture for each problem, and prompts that your picks and replies build.
argument-hint: "[PR | branch]"
---

# Review PR

A walkthrough report is a `/write-report` report in one set layout. The user decides from the pictures, so draw each point, and keep the words short.

1. **Resolve.** Run `gh pr view <n> --json number,title,url,state,author,headRefOid,baseRefName`, else use the branch and its base. If the PR is not open, stop. The PR is the user's own when its author is the login from `gh api user`, or when there is no PR.
2. **Check out.** On someone else's PR, run `git fetch origin pull/<n>/head` and `git worktree add --detach <repo>.pr-<n> FETCH_HEAD`, and run the repo's install command there. Work only in that worktree. On the user's own PR, work in their branch.
3. **Read what was said.** Read the PR body, the commits, `gh pr checks <n>`, and every piece of open feedback on the PR. Each earlier comment is a candidate problem, not a fact, the user's own included. Get the feedback from three places:
   - Each review thread, with `gh api graphql` on `reviewThreads(first: 100)` and its `isResolved` field. Keep each thread that is not resolved. Skip each resolved thread, and raise no row for it.
   - Each review body, with `gh api repos/{owner}/{repo}/pulls/<n>/reviews`. Keep each finding in it, such as an AI reviewer's numbered findings.
   - Each PR comment, with `gh api repos/{owner}/{repo}/issues/<n>/comments`. Keep each finding in it.

   A review-body finding or a PR comment has no resolved state. Skip it when a later reply on the PR says that it is fixed or will not change. List each candidate with its author and where it was said. Merge candidates that say the same thing. A `refine` action that matches a candidate goes on that candidate's row, so the row keeps its `source`.
4. **Scores.** Use the `refine` scores from this session for the same head. Else run `/dev:refine` on the PR or branch for its seven scores and actions only, with the candidates as extra actions, and fix nothing.
5. **Problems.** Write one row for each action or count that moves a score that is not `good`, and one row for each candidate from step 3, proven or not, in any dimension:
   - `section`: the dimension. `title`: the fault in under ten words.
   - `cells`: `status` first: `valid`, `partially valid`, or `invalid`, from a run or a `file:line`, never from feel. A row from a score is `valid`. Then `where` (`file:line`, mono). On the user's own PR, link it to the line in the editor that the user's instructions name, else to the head commit, `what` (one sentence with the count), `why` (one sentence on what breaks for a user or a reader, or on an `invalid` row, the proof that clears it), and `source` (mono): the author and the thread ID, or `review` for a review-body finding. Leave `source` empty on a row from a score.
   - `before`: one visual of the code as it is. `solutions`: one or more, the recommended one first, each with a `title`, a one-sentence `how`, and an `after` visual of the same view.
   - Each visual is the smallest of `code` (a line that starts with `+` or `-` is a diff line), `mermaid` (imports, calls, a PR stack), or `html` (inline SVG for counts or coverage). Keep it under 15 lines or 8 nodes. Draw the same nodes before and after, so that only the change moves.
   - An `invalid` row recommends "No change" first, with the code as it is for its `after`.
6. **Controls.** Give each row two lines:
   - On the user's own PR: `{"key": "pick", "label": "Your pick", "kind": "choice", "note": "Note for this pick", "skill": "/dev:resolve-feedback"}`, and `{"key": "reply", "label": "Your reply", "kind": "ticks", "options": ["reply", "resolve"], "note": "Reply", "skill": "/dev:provide-feedback"}`, with a `draft` reply when the row has a `source`. A review-body finding has no thread to resolve, so its reply control has only `reply`, and the reply goes on the PR as one comment.
   - On someone else's PR: `{"key": "pick", "label": "Your pick", "kind": "choice", "note": "Note for this pick"}`, and `{"key": "feedback", "label": "Your feedback", "kind": "choice", "options": ["post", "ask"], "note": "Comment"}`, with a `draft` comment: the defect, why it matters, and the fix, with no praise. Both go to `/dev:provide-feedback`.
7. **Write.** Run `/write-report` with:
   - kind `walkthrough`, the title `PR #<n>: <PR title>`, `head` the short head SHA, and `skill` `/dev:provide-feedback`.
   - `meta`: `PR` as a link, and `Base`. `answer`: the verdict, and what to look at first, in two sentences.
   - `sections`: the seven dimensions in `refine`'s order, Radius to Performance. Each has `badge` its score, `tone` (`danger` for poor, `warning` for ok, `success` for good), and a one-sentence `summary` with the counts.
   - `visuals`: one radar with no `section`: `{"question": "How does the PR score?", "radar": {"levels": ["poor", "ok", "good"], "axes": [["Radius", "<score>"], ...]}}`.
   - `columns`: `status`, `where` (mono), `what`, `why`, and `source` (mono). `rows`: the problems and the candidates.
8. **Clean up.** Run `git worktree remove --force <repo>.pr-<n>` when you made one.

On the user's own PR, the page builds two prompts: the picks go to `resolve-feedback`, which fixes them, and the replies go to `provide-feedback`, which posts them. Run the first one first, so a reply can name the fix commit. A re-run after fixes adds a new run to the same file.

Done when `/write-report` returns the `file://` URL, and the user has it.
