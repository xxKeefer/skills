---
name: provide-feedback
description: Post the feedback that you picked on a walkthrough report as one review on someone else's PR, after a yes.
argument-hint: "@<walkthrough report> <lines from its prompt>"
---

# Provide Feedback

The prompt comes from a `/dev:visualise-pr` report on someone else's PR. It lists the rows and the controls that the user set.

1. **Read.** Read the runs block of the report. For each row in the prompt, get its `where`, its `title`, its solutions, and the run that holds it. Get the PR from the run `meta`, and the head commit from the run `head`.
2. **Check.** Run `gh pr view <n> --json state,headRefOid`. If the PR is not open, stop. If the head moved since the run, say so, and check that each `where` still points at the same code. Name each line that moved.
3. **Draft.** Make one comment for each `feedback` line:
   - The body is the Note of that line, as the user wrote it.
   - `ask` makes the body one question to the author.
   - When the row also has a `pick` line, add `Suggested fix: <title>. <how>`, and a suggestion block when the fix is a few lines.
   - Place it at the row's `where`. A row with no line goes in the review body.
4. **Verdict.** Propose `COMMENT`, `REQUEST_CHANGES` when a comment names a defect that must be fixed before the merge, or `APPROVE` when no comment does. Give one sentence of reason, and a short review body.
5. **Show.** Show each comment with its place, and the verdict. Post nothing. Wait for a yes, for all the comments or for the ones that the user names, and for the verdict.
6. **Post.** Post the chosen comments and the body as one review through `gh api repos/{owner}/{repo}/pulls/<n>/reviews`, with the event that the user picked.

Add no praise, and no comment that the user did not pick.

Done when the user said yes and the review is posted, or said no and nothing is posted.
