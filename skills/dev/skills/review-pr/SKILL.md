---
name: review-pr
description: Review someone else's PR with review and refine, and draft the review comments. Posts nothing until you say so.
argument-hint: "<PR number | URL | branch>"
---

# Review PR

`$SKILL_DIR` is this skill's base directory.

1. **Resolve.** Run `gh pr view <n> --json number,title,url,state,author,headRefName,baseRefName`. If the state is not `OPEN`, stop. If the author is the user, say to use `/dev:refine` and stop.
2. **Check out.** Run `git fetch origin pull/<n>/head`. Make a detached worktree beside the repo: `git worktree add --detach <repo>.pr-<n> FETCH_HEAD`. Work only there. The user's folder and branch do not change.
3. **Review and refine.** In the worktree, read `$SKILL_DIR/../review/SKILL.md` in full and follow it on the PR. Then run `/dev:refine` on the PR. The code is not the user's, so neither fixes anything.
4. **Draft.** Turn each `review` finding and each `refine` action into one review comment: `file:line`, what is wrong, and the change that fixes it, as a suggestion block when the fix is a few lines. Put the findings first, ranked as `review` ranks them, then the actions. A Radius action is one top-level comment that offers a split into stacked PRs or a scope cut. Add no praise.
5. **Show.** Print the seven `refine` scores and the numbered comments. Post nothing. Wait for a yes, for all of them or for the numbers that the user names.
6. **Post.** Post the chosen comments as one review with the event `COMMENT`, through `gh api repos/{owner}/{repo}/pulls/<n>/reviews`. Use `APPROVE` or `REQUEST_CHANGES` only when the user says so.
7. **Clean up.** Run `git worktree remove --force <repo>.pr-<n>`. Do this also when the user declines or the review finds nothing.

Done when the user has the scores and the comments, the chosen ones are posted, and the worktree is gone.
