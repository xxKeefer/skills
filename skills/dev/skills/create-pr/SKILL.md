---
name: create-pr
description: Push the branch and open a draft PR, or rewrite the body of the open PR.
argument-hint: "[plan location]"
---

# Create PR

A run of this skill is the request to push. Never force-push.

1. **Read.** Run `git fetch origin`. Get the branch, `git status --porcelain`, the default branch, and the open PR from `gh pr view`. The base is the default branch. If the head branch of another open PR is an ancestor of `HEAD`, the base is that head branch. Read the ACs and the ticket key from the plan or the spec, and the repo's PR template if it has one.
2. **Write.** The title says what changes, in the form of the branch's commit messages. The body says only what the diff, the ticket, and CI do not:

   ```markdown
   <what changes and why, in one or two sentences>

   <one visual>

   <ticket link>
   ```

   - **Sentence:** what changes, then why, in a teammate's words. Take the why from the plan's goal, else the ticket. With neither, say only what changes.
   - **Visual:** one text or Mermaid view of the shape of the change in a few lines, not each line of the diff.
   - **Ticket link:** `Closes #<n>` for a GitHub issue, else `[<KEY>](<url>)` from the plan. With no ticket, leave it out.
   - Add each of these only when it is true. `Merge after #<n>.` when the base is another PR's branch. `**Hard to roll back:** <why>.` for a data migration or delete, a message that leaves the system, a change to a published contract such as an API or an event shape, or a change to a secret, a permission, or billing. A before and after screenshot for a visual change.
   - Never add a heading, a second visual, a list of files, tests, or commits, a test count, a verification line, or an AC table.
   - With a PR template, put the body in its description section, drop each section with nothing to say, and keep each checkbox. Tick a box only when the diff shows it is true. Leave a box about the author's own action for the user.
   - Scan the title and the body, and fix each hit: a line that repeats the diff, the ticket, or CI, an agent word such as gate, lane, slice, seam, or surface, an em or en dash used as a connector, `e.g.`, `i.e.`, `etc.`, `vs.`, or `via`, a list of three or more with no Oxford comma, the name of a personal skill, an agent, or a review tool, and AI attribution.

   The hard-to-roll-back list comes from Matt Pocock's `pr` skill.
3. **Commits.** When the branch is not on the remote yet, regroup its commits so that a reviewer can read the PR one commit at a time:
   - Sort the changes into themes, the goals that a reviewer can read apart. In each theme, make one commit for the change, then one for the mechanical update that it forces (imports, renames, call sites, lint or codemod output), then one for the cleanup. Leave out an empty one.
   - Fold each fix-up, such as a review fix, a removed import, or a `wip:` commit, into its theme.
   - Record the head, run `git reset --soft <merge base>`, and commit each group in order with `git add <paths>`, in the repo's commit format. A file with lines in two groups goes in the first one.
   - Check that `git diff <old head> HEAD` prints nothing, then run the plan's checks on the head.

   Never rewrite a branch that is on the remote. A later change, such as feedback, is a new commit on top.
4. **Push.** Run `git push -u origin <branch>`. On a failure, show the error and stop.
5. **Open or update.** With no open PR, run `gh pr create --draft --base <base> --head <branch> --title "<title>" --body-file <file>`. With an open PR, run `gh pr edit <n> --title "<title>" --body-file <file>`, and keep each part of its body that a person added, such as images or links.
6. **Link the stack.** When the base is another open PR's head branch, run `gh stack link <PR numbers, bottom to top>` once the PRs exist. Chained bases alone do not make a stack, and this links PRs only: it does not push or rewrite branches.
7. **Read back.** Run `gh pr view <n> --json url,isDraft,title,body`. Compare it with what you sent, and show each difference. Show each file in `git status --porcelain`, since a PR holds only commits.

Done when the branch is on the remote, and the user has the PR link and whether it is a draft.
