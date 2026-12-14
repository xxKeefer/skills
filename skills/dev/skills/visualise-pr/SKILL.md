---
name: visualise-pr
description: Show a PR's refine scores as a walkthrough report, with a before and after picture for each problem, and a prompt that your picks and replies build.
argument-hint: "[PR | branch]"
---

# Visualise PR

A walkthrough report is a `/write-report` report in one set layout. The user decides from the pictures, so draw each point, and keep the words short.

1. **Resolve.** Run `gh pr view <n> --json number,title,url,author,headRefOid,baseRefName`, else use the branch and its base. The PR is the user's own when its author is the login from `gh api user`, or when there is no PR.
2. **Scores.** Use the `refine` scores from this session for the same head. Else run `/dev:refine` on the PR or branch for its seven scores and actions only, and fix nothing.
3. **Threads.** On the user's own PR, read the open review threads (`gh api graphql` on `reviewThreads`, unresolved only). Put each thread on the problem that it is about, as a `thread` link. A thread with no problem becomes its own problem, in the dimension that fits it.
4. **Problems.** For each dimension that is not `good`, write one row for each action or count that moves the score:
   - `section`: the dimension. `title`: the fault in under ten words.
   - `cells`: `where` (`file:line`, mono), `what` (one sentence with the count), `why` (one sentence on what breaks for a user or a reader), and `thread` (mono) when there is one.
   - `before`: one visual of the code as it is. `solutions`: one or more, the recommended one first, each with a `title`, a one-sentence `how`, and an `after` visual of the same view.
   - Each visual is the smallest of `code` (a line that starts with `+` or `-` is a diff line), `mermaid` (imports, calls, a PR stack), or `html` (inline SVG for counts or coverage). Keep it under 15 lines or 8 nodes. Draw the same nodes before and after, so that only the change moves.
5. **Controls.** Give each row two lines:
   - `{"key": "pick", "label": "Your pick", "kind": "choice", "note": "Note for this pick"}`.
   - On the user's own PR: `{"key": "reply", "label": "Your reply", "kind": "ticks", "options": ["reply", "resolve"], "note": "Reply"}`, with a `draft` reply when the row has a thread.
   - On someone else's PR: `{"key": "feedback", "label": "Your feedback", "kind": "choice", "options": ["post", "ask"], "note": "Comment"}`, with a `draft` comment: the defect, why it matters, and the fix, with no praise.
6. **Write.** Run `/write-report` with:
   - kind `walkthrough`, the title `PR #<n>: <PR title>`, and `head` the short head SHA.
   - `skill`: `/dev:resolve-feedback` on the user's own PR, else `/dev:provide-feedback`.
   - `meta`: `PR` as a link, and `Base`. `answer`: the verdict, and what to look at first, in two sentences.
   - `sections`: the seven dimensions in `refine`'s order, Radius to Performance. Each has `badge` its score, `tone` (`danger` for poor, `warning` for ok, `success` for good), and a one-sentence `summary` with the counts.
   - `visuals`: one radar with no `section`: `{"question": "How does the PR score?", "radar": {"levels": ["poor", "ok", "good"], "axes": [["Radius", "<score>"], ...]}}`.
   - `columns`: `where` (mono), `what`, `why`, and `thread` (mono). `rows`: the problems.

A re-run after fixes adds a new run to the same file, so the user can compare the two.

Done when `/write-report` returns the `file://` URL, and the user has it.
