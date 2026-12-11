---
name: review-pr
description: Review someone else's PR with review and refine, and draft the review comments. Posts nothing until you say so.
argument-hint: "<PR number | URL | branch>"
---

# Review PR

`$SKILL_DIR` is this skill's base directory.

A comment on someone else's PR names a defect inside the scope of the ticket. An improvement, a wider scope, or a preference of the user is not a comment.

1. **Resolve.** Run `gh pr view <n> --json number,title,url,state,author,headRefName,baseRefName`. If the state is not `OPEN`, stop. If the author is the user, say to use `/dev:refine` and stop.
2. **Check out.** Run `git fetch origin pull/<n>/head`. Make a detached worktree beside the repo: `git worktree add --detach <repo>.pr-<n> FETCH_HEAD`. Run the repo's install command there. If it fails, say that no test can run, and prove each finding by a read. Work only in the worktree, and tell each subagent to write only there. The user's folder, branch, and caches do not change.
3. **Review and refine.** In the worktree, read `$SKILL_DIR/../review/SKILL.md` in full and follow it on the PR. Then run `/dev:refine` on the PR for its seven scores only. The code is not the user's, so neither fixes anything.
4. **Draft.** Turn each `review` finding into one review comment: `file:line`, the AC or the defect, what is wrong, and the change that fixes it, as a suggestion block when the fix is a few lines. A `refine` action is not a comment. Add no praise.
5. **Show.** Give each comment an advice: Post for a defect inside an AC, Ask for a question to the author, Skip for the rest, each with a one-line reason. Show the scores and the comments through the report tool that the user's instructions name, else as one table in chat with the drafts in a file. Post nothing. Wait for a yes, for all of them or for the numbers that the user names.
6. **Post.** Post the chosen comments as one review with the event `COMMENT`, through `gh api repos/{owner}/{repo}/pulls/<n>/reviews`. Use `APPROVE` or `REQUEST_CHANGES` only when the user says so.
7. **Clean up.** Run `git worktree remove --force <repo>.pr-<n>`. Do this also when the user declines or the review finds nothing.

Done when the user has the scores and the comments, the chosen ones are posted, and the worktree is gone.
