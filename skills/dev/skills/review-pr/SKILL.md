---
name: review-pr
description: Review someone else's PR with refine, and draft the review comments. Posts nothing until you say so.
argument-hint: "<PR number | URL | branch>"
---

# Review PR

1. **Resolve.** Run `gh pr view <n> --json number,title,url,state,author,headRefName,baseRefName`. If the state is not `OPEN`, stop. If the author is the user, say to use `/dev:refine` and stop.
2. **Check out.** Run `git fetch origin pull/<n>/head`. Make a detached worktree beside the repo: `git worktree add --detach <repo>.pr-<n> FETCH_HEAD`. Work only there. The user's folder and branch do not change.
3. **Refine.** Run `/dev:refine` on the PR in the worktree. The code is not the user's, so it fixes nothing and returns each action as it stands.
4. **Draft.** Turn each action into one review comment: `file:line`, what is wrong, and the change that fixes it, as a suggestion block when the fix is a few lines. Rank by severity. A Radius action is one top-level comment that offers a split into stacked PRs or a scope cut. Add no praise.
5. **Show.** Print the six scores and the numbered comments. Post nothing. Wait for a yes, for all of them or for the numbers that the user names.
6. **Post.** Post the chosen comments as one review with the event `COMMENT`, through `gh api repos/{owner}/{repo}/pulls/<n>/reviews`. Use `APPROVE` or `REQUEST_CHANGES` only when the user says so.
7. **Clean up.** Run `git worktree remove --force <repo>.pr-<n>`. Do this also when the user declines or the review finds nothing.

Done when the user has the scores and the comments, the chosen ones are posted, and the worktree is gone.
