---
name: why
description: Answer why a line, a block, or a file is the way it is, from its commits and PR threads, with a source for each claim.
argument-hint: "<file>[:<line>[-<line>]]"
---

# Why

Read only. Write no file, and post nothing. Adapted from the pstack `why` skill.

1. **Target.** Take `<file>`, `<file>:<line>`, or `<file>:<start>-<end>`. For a pasted block, search for its file and lines. A file with no range is the whole file. Read the current lines.
2. **History.** Read these in order:
   - `git blame -w -M -C --porcelain -L <start>,<end> -- <file>` for the commit of each line.
   - `git log -L <start>,<end>:<file> --no-patch --format='%h %an %ad %s'` for the history of the range, with renames.
   - `git show --no-patch --format='%h %an%n%B' <sha>` for each commit message. Read the diff only when the message does not say why.
   - The PR of each commit: the first line of `git log --merges --ancestry-path --reverse --format='%h %s' <sha>..HEAD` is the merge that brought it in. Read the PR number from its subject, else ask the code host.
   - The description and review threads of each PR, through the code host that the user's instructions name.

   Put each source that you cannot read in Unanswered, with the reason, such as no code host, or a squashed commit with no PR number.
3. **Answer.** Write for the reader by [`PLAIN.md`](../../PLAIN.md). Read it before you write. Write three parts:
   - **Answer:** one to three sentences on why the target is this way now.
   - **History:** oldest first, one bullet for each change that matters, with what it did and why.
   - **Unanswered:** what the record does not say, and each source that you could not read.

Cite each claim with a short SHA or a PR number and its author: `(a1b2c3d, Alex)` or `(PR 42, Sam)`. A claim with no source goes in Unanswered. When the record is silent, say "the record does not say". Never guess a reason from the code. Quote a source only when its exact words matter.

Done when every commit in the range has its message read, and every PR is read or named in Unanswered.
