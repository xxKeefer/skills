---
name: review-pr
description: Review someone else's PR with review and refine, and draft the review comments and a verdict. Posts nothing until you say so.
argument-hint: "<PR number | URL | branch>"
---

# Review PR

`$SKILL_DIR` is this skill's base directory.

A comment on someone else's PR names a defect inside the scope of the ticket. An improvement, a wider scope, or a preference of the user is not a comment.

1. **Resolve.** Run `gh pr view <n> --json number,title,url,state,author,headRefName,headRefOid,baseRefName`. If the state is not `OPEN`, stop. If the author is the user, say to use `/dev:refine` and stop.
2. **Check out.** Run `git fetch origin pull/<n>/head`. Make a detached worktree beside the repo: `git worktree add --detach <repo>.pr-<n> FETCH_HEAD`. Run the repo's install command there. If it fails, say that no test can run, and prove each finding by a read. Work only in the worktree, and tell each subagent to write only there. The user's folder, branch, and caches do not change.
3. **Read what was said.** Read the PR body, each commit message, the checks (`gh pr checks <n>`), and every review and thread (`gh api repos/{owner}/{repo}/pulls/<n>/reviews` and `.../comments`). Each earlier comment is a candidate finding, not a fact. This includes a comment from an AI review and a comment that the user posted.
4. **Review and refine.** In the worktree, read `$SKILL_DIR/../review/SKILL.md` in full and follow it on the PR, with the candidates from step 3. Then run `/dev:refine` on the PR for its seven scores only. The code is not the user's, so neither fixes anything. List each earlier comment by the user that the code now proves wrong.
5. **Draft.** Turn each `review` finding into one review comment: `file:line`, the AC or the defect, what is wrong, and the change that fixes it, as a suggestion block when the fix is a few lines. Link each `file:line` to the head commit: `<url of the repo>/blob/<headRefOid>/<path>#L<a>-L<b>`. Rank the comments as `review` ranks the findings. A `refine` action is not a comment. Add no praise.
6. **Decide.** Write a decision block:
   - **Verdict.** `APPROVE`, `COMMENT`, or `REQUEST_CHANGES`, with one sentence of reason.
   - **Before merging.** Each item that must be done before the merge, such as a blocking finding, a failed check, or a PR that must merge first.
   - **Fine for a ticket.** Each finding that can wait for a later ticket, with the reason.
   - **Review body.** A draft summary for the review. Label each claim in it `Verified` (a line shows it), `Ran` (a command output shows it), `Inferred` (name the assumption), or `Not checked`.
7. **Show.** Give each comment an advice: Post for a defect inside an AC, Ask for a question to the author, Skip for the rest, each with a one-line reason. Show the seven `refine` scores, the user's comments that the code proves wrong, the numbered comments with their "Wrong if" lines, and the decision block, through the report tool that the user's instructions name, else as one table in chat with the drafts in a file. Post nothing. Wait for a yes, for all the comments or for the numbers that the user names, and for a verdict.
8. **Post.** Post the chosen comments and the review body, edited as the user says, as one review through `gh api repos/{owner}/{repo}/pulls/<n>/reviews`. Use the event of the verdict that the user picks.
9. **Clean up.** Run `git worktree remove --force <repo>.pr-<n>`. Do this also when the user declines or the review finds nothing.

Done when the user has the scores, the comments, and the decision block, the chosen ones are posted, and the worktree is gone.
