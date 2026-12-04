# Dev

Eight commands from idea to PR. Each one stands alone.

- A command calls no other skill and reads no shared file. Copy a rule in, or leave it out.
- A command holds at most 60 lines. Over the limit, cut steps until it fits.
- A command asks the user at most once at the end, unless it needs a decision that only they can make.
- Every command is user-invoked: `disable-model-invocation: true`.
- Where a document lives comes from the repo's `CLAUDE.md` or `AGENTS.md`. A command never assumes a tracker.
