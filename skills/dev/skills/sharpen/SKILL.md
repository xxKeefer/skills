---
name: sharpen
description: Deep dive one topic or one axis of a report that an agent wrote, so the user can decide what to do about it. Applies no fix. Use when the user says "sharpen", or when a finding is too shallow to act on, or its score and its advice disagree.
argument-hint: "[topic | @<report> <axis or row ID>]"
---

# Sharpen

Go deeper on one piece of feedback, not wider. Add no new topic. Adapted from the pstack `sharpen` skill.

1. **Target.** Take one of these:
   - A report and an axis, such as `Complexity`, or a row ID, such as `r1.2`. In a `/write-report` file, read the JSON in `<script id="runs">`, and find the target: for an axis, the section with that name in the latest run, and its rows. For a row ID, that row in the run that holds it. Also read each folded row.
   - A topic, or pasted feedback.
   - No argument: the last finding in the conversation.

   With a report and no axis, ask which axis, and put first the one whose score and advice disagree. When the report has a `head` and the branch has moved past it, say which commits are new, and work on the current code.
2. **Sharpen the question.** Answer four questions about the target, each in one line:
   - What would a top professional check here that the feedback did not?
   - What is the rawest material: the full code, the tool's raw output, the history, a production log?
   - Which method or tool settles it?
   - What outside the agent and the user would show that the answer is right?

   Then write the one question that the user must decide. Print the four answers and the question, and continue with no stop.
3. **Dig.** Answer that question from the raw material, not from the report.
   - Run each measurement again, on the base and on the head. Give what the change caused apart from what was there before.
   - Read the whole of each function or file that the feedback names, its callers, and its history. Count how often it changes, since code that nobody touches costs little.
   - When an experiment can settle a choice, prototype it in a throwaway worktree, run the tests, measure again, and remove the worktree. With no prototype, call the gain an estimate.
   - Try to disprove the feedback, and then try to disprove its advice.
4. **Judge.** Give one verdict on each of the three, with its proof:
   - **The finding:** is it true?
   - **The measure:** does the score count the thing that hurts a reader or a user? A `poor` score with the advice to do nothing means that the measure or the advice is wrong. Say which one, or both.
   - **The advice:** does it hold after the dig?
5. **Report.** Write for the reader by [`PLAIN.md`](../../PLAIN.md). Read it before you write. Print this in the chat:
   - **Answer:** what to do, in two sentences.
   - **What is going on:** the finding in plain words, with one small picture or code block, and a `file:line` or a command for each claim.
   - **Options:** a table with `#`, `Option`, `Gain`, `Cost`, and `Where`. `Where` is this PR, a follow-up, the measure, or nowhere. The recommended option is first. Always include "do nothing", with what it costs later.
   - **Not known:** what you could not prove, and what would prove it.
   - **Next:** one prompt in a code block for the recommended option, ready to paste, such as a `/dev:resolve-feedback` line or a `/dev:refine <target> <dimension>` line. Leave a product or preference choice to the user.

Change no code, no report, and no skill, and post nothing. The user picks first.

Done when each of the three verdicts has a proof or is in Not known, and the user has the options and a prompt.
