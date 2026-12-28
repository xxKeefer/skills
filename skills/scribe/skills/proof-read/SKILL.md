---
name: proof-read
description: >
  Proof-read a document against the user's voice: ISO 24495-1 plain language, Simplified Technical English, Orwell, Grice's
  Quantity, and plain English for Claudish words, in one pass with one check-in. Use when the user
  says "proof read" or "proofread", or wants a document in their voice.
---

# Proof-Read

Edit one document so that it reads in the user's voice. The voice is the output style that
`/install-agent-voice` installs. This skill makes one pass and asks one question.

Hard rules: read [`HARD-RULES.md`](../../HARD-RULES.md) before the pass, and follow every rule in
it.

## Step 1: Read

1. Find the target from the arguments: a file path, a note title to search for, or content in the
   conversation. If none fits, use **AskUserQuestion** to ask for one.
2. Read the voice from `~/.claude/output-styles/Proof-Read.md`. If the file does not exist, stop,
   and tell the user to run `/install-agent-voice`.
3. Pick the register from the voice: technical or casual. State the reader and the register.

**Done when:** you have the target, the voice, the reader, and the register.

## Step 2: Find

Read the document against each section of the voice. Number each finding, and give its section,
its location, the text, and the fix.

- A missing fact is a question for the author. Never invent the fact.
- Name each term of art that you kept, so that the user can veto it.
- List each line where a fix makes the sentence worse, as a keep under Orwell's Rule 6.

**Done when:** each line that breaks the voice has a finding or a keep.

## Step 3: Apply

Ask with one **AskUserQuestion**: apply all, pick findings by number, or stop. Apply what the user
approves.

**Done when:** each finding is applied or declined.

## Step 4: Summary

Give one row for each applied edit. Cut Before and After to the changed span:

| Section | Location | Before | After |
| --- | --- | --- | --- |

Then give one line with the count of declined findings.
