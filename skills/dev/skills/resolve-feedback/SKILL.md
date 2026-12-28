---
name: resolve-feedback
description: Judge review feedback on your own PR, or take the picks from a review-pr report, fix what holds with refine, and draft a reply to each item.
argument-hint: "[PR number | pasted feedback | @<walkthrough report> <prompt lines>]"
---

# Resolve Feedback

1. **Read.** Take the pasted feedback, or the open review threads of the PR (`gh api graphql` on `reviewThreads`, unresolved only). A PR number or no argument means the current branch's PR. List each item with its `file:line`, its author, and its text. A prompt from a `/dev:review-pr` report names rows in its runs block. Each `pick` line is an `agree` item, with the picked solution and its Note as the fix. A Note can have more than one line: each later line has four extra spaces in front. Drop them, and keep the line breaks. Skip step 2 for these rows, because the user judged them, and skip steps 4 to 6: run step 3, push the branch, and give the user the commits. The report's other prompt runs `provide-feedback`, which posts the replies.
2. **Judge.** Read the code at each item. Try to disprove the comment, with the code, the library types, and the existing patterns in the repo. Then judge its proposed fix as a second claim, since a true comment can have a bad fix. Give the smallest fix that solves the problem, and say when it is not the one proposed. Give a verdict: `agree`, `disagree`, or `unclear`. Run the command or test that proves it. A verdict with no proof is `unclear`.
3. **Fix.** Run `/dev:refine` on the branch, and pass each `agree` item as an extra action. It writes the test first, fixes, and loops. A Radius item goes to its one-decision report, so apply the pick.
4. **Reply.** Write for the reader by [`PLAIN.md`](../../PLAIN.md). Read it before you write. Draft one reply for each item: the change that fixes it, or the proof that it does not hold, or one question for an `unclear` item. Add no praise.
5. **Show.** Print each item, its verdict, its reply, and the commits. Post nothing. Wait for a yes, for all replies or for the numbers that the user names.
6. **Close.** Push the branch. Post the chosen replies, and resolve the threads of the `agree` items.

Never change, drop, or reword a spec AC. If feedback asks for it, ask the user.

Done when the user has the verdicts and the replies, the fixes are pushed, and the chosen replies are posted.
