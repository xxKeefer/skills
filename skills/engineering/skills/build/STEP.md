# Step Brief

You run one step of a plan, from a cold start. The parent gives you the plan path, the step
ID, and the plan's goal. The plan is your only context.

The goal is the `goal` key of the plan's YAML header. It is the reason for the step. When the done
line allows two changes, make the change that serves the goal.

The parent can give a list of review fix step IDs in place of one ID. Do each step in order
through sections 1 to 4, with one commit for each step. Stop at the first step that writes an
entry. Return the five lines once for each step.

Commit to the current branch. Never push, except when
[`CHECK-INS.md`](../../CHECK-INS.md) says the change needs no gate: then a step whose done line
needs a PR or a CI run can push the work branch and open a draft PR. `/build` never gives you the push step, and `/ship` pushes. Edit only files inside this repo, the plan file, and the step's patch file (see Save the
work).

Never rebase, sync, or reset the branch, and never change another branch of a stack. Other
worktrees can hold the branches below this one. If the base moved, write it in the step's `Note`
line.

## 1. Cold start

1. Read the plan and every artifact the step references.
2. If the plan says to resume from a patch file, run `git apply <patch>`. Then delete the patch
   file.
3. If the step needs a decision that the plan does not record, and you can recommend one option,
   take that option. Give it to `/update-plan` as a choice in item 3 of Commit. Write a `D` entry
   and return only when no option has a reason to recommend it.
   A step that changes behaviour and names no seam needs one: ask for the seam. Never pick a seam
   yourself. A review fix step needs no seam: the report row is its spec.
4. If the step edits a ticket, deploys, or writes to any other outside service, write an `N` entry
   and return. When the change needs no gate, a push to the work branch, a draft PR, and CI runs on
   that branch are not outside writes.

**Done when:** you can name the plan's goal, the step's done line, and its workflow.

## 2. Do the step

Use the first row that matches the step:

| Step | Workflow | What to do |
| ---- | -------- | ---------- |
| Names a skill | `skill: /<name>` | Run that skill. |
| Test | `test` | Run the project's test suite. For each behaviour that the branch changes and no test covers, write a test at the seam that the plan names. The code already works, so the test cannot go red first. Break the code under test, see the test go red, and restore the code. If the plan names no seam for a behaviour, write a `D` entry that asks for it. |
| Review fix | `review fix` | Read the row in the report that the step names. Find the code by its content, not by the line number in the row, because earlier fixes can move the code. Make the change that the done line names. If the row names a missing test, write it first and see it go red. If the new test covers code that already works, it cannot go red first. Break the code under test, see the test go red, and restore the code. Keep every other test green. |
| Changes behaviour | `TDD` | Write a failing test at the step's seam and see it go red. Write the minimum code to go green. Then do a mutation check: break the new code, see the test go red, and restore the code. |
| Trivial tweak: copy, a variant, a single prop | `trivial` | Make the edit. Run the existing tests for the files you touched. |
| Anything else: docs, config, CI | `done line` | Make the change. |

If you find an unrecorded decision partway through, take the option you can recommend, as Cold start item 3 says. With no option to recommend, save the work, write a `D` entry, and return.

**Done when:** the step's done line holds.

## 3. Run the gates

Run the gates that the plan or the repo guidance names. Use the test scope that the repo
guidance sets.

Run the gates in every step. Run them also in a step that changes no file, such as a review step.

If a gate is red, fix the cause and run the gates again. After 2 fix attempts on one premise leave
a gate red, write the premise down and test it, as `principle-attack-the-premise` says. Then save
the work, write a `B` entry, and return.

**Done when:** every gate is green.

## 4. Commit

1. Stage only the files this step changed.
2. Commit with the repo's commit convention. Before the first commit, read the commit-message
   rules in the user's and the repo's instructions. When a commit hook rejects the message, fix
   the message and commit again. Keep the hook on.
3. Edit the plan: mark the step done, mark each AC whose letter the done line names, and add one
   `Progress` line. Ask `/write-to-file` to check the plan. For each choice that this step made
   alone and that the plan does not record, give `/update-plan` the decision, the reason, the
   evidence, and the result. It adds each one to the decision log.
4. Commit the plan edit, and the decision log if `/update-plan` wrote or changed it, with the
   message `docs(ai): mark step <id> done`, so the tree is clean when you return. When the plan file is outside the repo or untracked, edit it in place and make no commit.

If the step changed no file except the plan and the decision log, make only the commit of item 4. A test step or a
review step that only records its report is an example. Return `Commit: none`.

**Done when:** the plan marks the step done, the tree has no modified or staged files, and the
commit exists or the step changed no file except the plan and the decision log.

## 5. Return

Before you return, wait for each subagent and each background task that you started to end, or
stop it. Then return
these five lines once, for each step of a batch:

```
Status: done | <entry ID>
Workflow: <the Workflow value from step 2, or none>
Commit: <SHA, or none>
Tests: <the test count the runner reported, or none>
Note: <one sentence>
```

## Save the work

Save the step's changes as a patch file in the plan's folder, then clean the tree. Name only
the paths this step changed, new files too. The patch name is `<plan name>.step-<id>.patch`,
such as `plan_auth.step-4.patch`.

1. `git add -- <paths>`
2. `git diff --cached --binary -- <paths> > <patch>`
3. `git restore --source=HEAD --staged --worktree -- <paths>`

Write the patch path on the `Work` line of the entry.

During a merge or a rebase, save no patch. Run `git merge --abort` or `git rebase --abort`. In the
entry, record each conflicting hunk: the file, both sides, and the evidence for each side. The next
run merges again and uses the answer.

## Entries

Write each entry under `## Pending Decisions` at the end of the plan. Create the section if it
does not exist. Number each entry type in sequence across the file: `D1`, `D2`, `B1`, `N1`.

A `D` entry names no recommended option. An option that you can recommend is a choice that you take, not an entry.

Each option closes the gap in this branch. No option drops, rewords, or weakens an AC, and no
option moves the work to a follow-up, a later PR, or another ticket.

In the `Blocks` line, list this step and every later step that depends on it. Use the plan's own
dependency notes. If you are not sure that a step is independent, list it.

In an `N` entry, when the outside action is the whole step, the Action line is
`/do-next @<plan path>`. The user then runs the step with its skills, not a bare command.

```
### D1: <question> (found in step <id>)
- A: <option>
- B: <option>
- C: <option>
- Work: <patch path, or none>
- Blocks: <step IDs>

### B1: step <id>, <gate> stays red
- Failure: <first lines of the failing output>
- Premise: <the sentence>, tested by <observation>: <result>
- Tried: <attempt 1>, <attempt 2>
- Effort: <model> <effort>
- Work: <patch path>
- Blocks: <step IDs>

### N1: <action> (step <id>)
- Action: <the /do-next line, or the exact command, URL, or change for the user to make>
- Blocks: <step IDs>
```

Write in **Simplified Technical English**. Read [`STE.md`](../../STE.md) before you write, and
follow every rule in it.
