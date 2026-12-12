---
name: spec
description: Define what to build: a ticket or an idea becomes a confirmed spec.
argument-hint: "<ticket key | URL | idea>"
disable-model-invocation: true
---

# Spec

Define what to build before anyone plans it. Write the spec, then stop.

1. **Read.** For a ticket, run `refine-ticket` on it, then `scope`, and stop: the ticket is the spec. For an idea, read the glossary, the ADRs, and the code near the idea.
2. **Hypothesise.** Print `HYPOTHESIS:` (one sentence) and `CONFIDENCE:` (0-100%, and what is missing).
3. **Interview.** Ask one question at a time, each with `GUESS:`. Ask only decisions, never facts that you can read. Cover who gains, why now, what success looks like, and the binding limit. When an answer sounds like a slogan, ask what the user would want if they did not have to justify it. Keep asking until no gap is left and you can predict the next three answers. A gap that the user dismisses is closed: record it as a decision, not a follow-up. Write a gap that the user accepts in chat into the ticket's Decisions, since review reads Decisions, not the chat. Skip what the ticket already answers.
4. **Restate.** Print Outcome, User, Why now, Success, Constraint, and Out of scope. Wait for an explicit yes. "Sounds good" is not a yes. Fold in each correction, and restate.
5. **Size.** Run `scope` on the restatement. On SPLIT, propose its slices as separate tickets. On CLARIFY, ask its questions and restate. On a yes to a split, create them, link each to the parent as a sub-issue, and give each its own spec. Write the build order into the parent.
6. **Write.** The spec has Intent, Decisions (each with its reason), lettered ACs, and Out of scope. Write each AC as `- [ ] **A.** <action> → <expected>`. Letters start at A with no gap.

Where it goes: use the first home that the instructions name.
1. The repo tracker: `CLAUDE.md` or `AGENTS.md` says each ticket holds a Spec section, such as a GitHub issue. Write it there.
2. The work protocol: the user's instructions name a tracker such as Jira. Write it where the protocol says.
3. Else local: write `~/studio/.ai/<project>/spec_<slug>.md`. `<project>` is the folder name of the main worktree.

Read it back.

Done when the spec is stored, each AC has a letter, and no question is open. Give its location.
