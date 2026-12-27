---
name: refine-ticket
description: Close the gaps in a ticket, then write a plain summary and lettered ACs back to it after one yes.
argument-hint: "<ticket key>"
---

# Refine Ticket

Make a ticket clear enough that the next person can scope and build it with no question. Change only the summary and the ACs. Size and split belong to `scope`.

1. **Read.** Read the ticket, its comments, and its linked tickets. Note each question that a caller gives.
2. **Check.** List each check that fails:

   | Check | Passes when |
   | --- | --- |
   | User story | It names who gains, what changes, and why. |
   | ACs | Each is `- [ ] **A.** <action> → <expected>`, and a person can check it. "Tests pass" is not an AC. |
   | Summary | Two or three sentences at the top tell any reader what changes. |
   | Scope | No AC holds a vague word with no bound, such as "improve", "everywhere", or "all X". |
   | Precedent | It names the screen or flow that the new one is like, or says that none exists. |

   Close a gap from the comments or linked tickets before you list it. With no gap and no caller question, say so in one line and stop.
3. **Ask.** Ask one question at a time, caller questions first, each with your guess. A vague word becomes a bound: the list of screens, records, or cases. For a missing precedent, search the product and offer the nearest match. A gap that the user dismisses is closed.
4. **Draft.** Write for the reader by [`PLAIN.md`](../../PLAIN.md). Read it before you write. Write the ACs from the user story and the answers:
   - A kept or rewritten AC keeps its letter. Unlettered ACs get letters from A, in ticket order.
   - A new AC takes the next free letter.
   - A dropped AC stays, struck through: `- ~~**C.** <action> → <expected>~~`. Never re-letter.

   Write a summary of two or three sentences for a reader with no code knowledge. Use a name only when the reader sees it in the product.
5. **Write.** Show the change before and after. Say that the title and the rest of the description stay the same. After a yes, write it through the tracker, under the ticket's own summary and AC headings, else `## Summary` and `## Acceptance criteria`. Change no other field. Read the ticket back, and show any other difference.

Follow the tracker's writing rules when the user's instructions name them.

Done when the ticket holds the change after a yes, or the user said no, and the user or the caller has the summary and the ACs.
