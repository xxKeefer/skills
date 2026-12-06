---
name: create-pr
description: Push the branch and open a draft PR, or rewrite the body of the open PR.
argument-hint: "[plan location]"
---

# Create PR

A run of this skill is the request to push. Never force-push.

1. **Read.** Run `git fetch origin`. Get the branch, `git status --porcelain`, the default branch, and the open PR from `gh pr view`. The base is the default branch. If the head branch of another open PR is an ancestor of `HEAD`, the base is that head branch. Read the ACs and the ticket key from the plan or the spec, and the repo's PR template if it has one.
2. **Write.** The title says what changes, in the form of the branch's commit messages. The body has the summary, the why, the ACs, how it was tested, and the ticket link: `Closes #<n>` for a GitHub issue, else the key and the link that the plan names. One short paragraph for each part, written for a reader who has not seen the ticket. With a PR template, fill it as briefly as it allows, drop each empty section, and tick a box only when the diff shows it is true. Name no personal skill or agent. Add no AI attribution.
3. **Push.** Run `git push -u origin <branch>`. On a failure, show the error and stop.
4. **Open or update.** With no open PR, run `gh pr create --draft --base <base> --head <branch> --title "<title>" --body-file <file>`. With an open PR, run `gh pr edit <n> --title "<title>" --body-file <file>`, and keep each part of its body that a person added, such as images or links.
5. **Read back.** Run `gh pr view <n> --json url,isDraft,title,body`. Compare it with what you sent, and show each difference. Show each file in `git status --porcelain`, since a PR holds only commits.

Done when the branch is on the remote, and the user has the PR link and whether it is a draft.
