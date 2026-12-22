---
name: eval-skill
description: >
  Run a blind A/B trial of two versions of one skill, and report a winner or "no difference". Use
  when the user says "eval skill" or asks if a skill change helps, or when /retro offers it.
---

# Eval Skill

Adapted from the eval playbook of pstack. `$SKILL_DIR` is the folder of this skill. The `$ARGUMENTS`
value is the skill to trial, and can name two versions. It can also name a case file, such as
`<skill>/evals/<case>.md`. The skill is then the one whose folder holds the case. A case is a saved
trial with five sections: Source, Prompt, Files, Expected, and Rule.

## Rules for blinding

- A candidate sees no word from `$SKILL_DIR/scripts/leak_check.py`, in any folder name, file name, or prompt.
- The copied skill folder, `.claude/skills/<name>/`, is exempt from the leak check, because the trial must not change the skill. The leak check skips each path under `.claude/skills/`, except the skill's `evals/` folder. That folder holds the answers, so it is never copied.
- No candidate sees the Source, Expected, or Rule section of a case.
- The prompt reads like a request from a user. It states the goal, never the purpose of the run.
- The prompt never asks which skills, rules, or files the candidate used.
- No candidate learns that another candidate exists.
- The judge sees the outputs under neutral labels only, never the version that made them.

## Step 1: Frame

Name the skill and its two versions. Version A defaults to the last commit that changed the skill
before the edit. A commit that changed only its `evals/` folder does not count. Version B defaults
to the working tree. Write what success looks like, and a rubric of 3 to 6 concrete criteria. Only
the judge sees the rubric.

With a case, do not write your own. The success line is its Expected section, and the rubric is the
criteria in its Rule section.

**Done when:** the versions, the success line, and the rubric are written.

## Step 2: Set up

Make four folders with project-shaped names under the temp folder: two for each version. In each,
copy the version's `SKILL.md` and its sibling files to `.claude/skills/<name>/`, but leave out the
`evals/` folder. Add any project files that an organic task needs. With a case, write each block in
its Files section to the path above the block, and add no other file.

**Done when:** each folder holds its version of the skill, its project files, and no `evals/` folder.

## Step 3: Write the prompt

Write one organic prompt to a file. Run `python3 $SKILL_DIR/scripts/leak_check.py <folder>
<prompt file>` on each folder. Fix each word it lists, then run it again.

With a case, write the text of its Prompt section to the file, and do not change it. If the check
lists a word from the case, correct the case file, then do step 2 again.

**Done when:** the check prints nothing for all four folders.

## Step 4: Run the candidates

Run four subagents in parallel, all on one model and with the same brief: the folder path, the
prompt, and "the skills of this project are in `.claude/skills/`". Use the subagent model that the
caller names, else the session model.

**Done when:** each subagent returned its output.

## Step 5: Run the judge

Run one fresh subagent on a different model. Give it the rubric and the four outputs under the
labels `P`, `Q`, `R`, and `S`, in a shuffled order. It scores each criterion for each output in
one pass, on one scale. With a case, give it the Expected and Rule sections too, and ask for a pass
or a fail for each output by the rule.

**Done when:** the judge returned a score for each criterion and output, and a pass or a fail for
each output of a case.

## Step 6: Read the outputs

Read every output yourself, end to end. Where you disagree with the judge, the cause is bias or an
unclear criterion. Say where.

**Done when:** each output has a note.

## Step 7: Report

Reply with the versions, the rubric, the total for each output by version, the verdict, and your
read. The verdict is a winner when both runs of one version beat both runs of the other on the
judge's total. Else it is "no difference". With a case, put the pass or fail of each output beside
the verdict. If you read the rule differently from the judge, show both. Delete the four folders.

**Done when:** the user has the report and the folders are gone.
