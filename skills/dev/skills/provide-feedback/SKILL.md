---
name: provide-feedback
description: Post what you chose on a review-pr walkthrough report, after a yes. On someone else's PR, one review with your comments. On your own PR, your replies, and the threads you resolve.
argument-hint: "@<walkthrough report> <lines from its prompt>"
---

# Provide Feedback

The prompt comes from a `/dev:review-pr` report. It lists the rows and the controls that the user set. A Note can have more than one line: each later line has four extra spaces in front. Drop them, and keep the line breaks.

1. **Read.** Read the runs block of the report. For each row in the prompt, get its `where`, `title`, `source` (in older runs, `thread`), solutions, and the run that holds it. Get the PR from the run `meta`, and the head commit from the run `head`.
2. **Check.** Run `gh pr view <n> --json state,author,headRefOid`. If the PR is not open, stop. If the head moved since the run, say so, and check that each `where` still points at the same code. Name each line that moved.
3. **Draft.**
   - A `feedback` line makes one review comment. The body is its Note, as the user wrote it. `ask` makes the body one question to the author. When the row also has a `pick` line, add `Suggested fix: <title>. <how>`, and a suggestion block when the fix is a few lines. Place it at the row's `where`. A row with no line goes in the review body.
   - A `reply` line with `reply` makes one reply, with its Note as the body. Name the fix commit when the branch has one for the row. When the `source` names a thread ID, the reply goes on that thread, and with `resolve`, the thread is resolved after the reply. When the `source` names a review-body finding, the reply goes in one PR comment with the other review-body replies, each under a line that quotes the author and the finding's title.
4. **Verdict.** Only with `feedback` lines: propose `COMMENT`, `REQUEST_CHANGES` when a comment names a defect that must be fixed before the merge, or `APPROVE` when no comment does. Give one sentence of reason, and a short review body.
5. **Show.** Show each comment and reply with its place, each thread to resolve, and the verdict. Post nothing. Wait for a yes, for all of them or for the ones that the user names, and for the verdict.
6. **Post.** Post the chosen comments and the body as one review through `gh api repos/{owner}/{repo}/pulls/<n>/reviews`, with the event that the user picked. Post each chosen thread reply to its thread, then resolve each chosen thread with the `resolveReviewThread` mutation. Post the review-body replies as one comment through `gh pr comment <n>`.

Add no praise, and post nothing that the user did not choose.

Done when the user said yes and the chosen items are posted, or said no and nothing is posted.
