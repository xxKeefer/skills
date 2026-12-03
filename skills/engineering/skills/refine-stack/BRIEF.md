# Lane brief

Set `SKILLS` to the absolute parent of this skill's base directory. A subagent cannot resolve a
relative path. For the lens, give the Complexity lane the Step 3 list of
`<SKILLS>/code-simplify/SKILL.md`. Give each other lane `<SKILLS>/codebase-design/SKILL.md` and its
deletion test. Give each subagent this brief, with the values filled:

> You judge one dimension of a whole change: **<DIMENSION>**. Say if the change makes it better or
> worse, and plan a refactor for each change that makes it worse. You do not review for bugs,
> security, or speed.
>
> Repo: `<repo path>`. Base `<BASE>`, head `<HEAD>`. List the changed files with
> `git diff --name-only <BASE> <HEAD>`. Read code with `git show <HEAD>:<path>` and
> `git show <BASE>:<path>`.
>
> Your yardstick is the row of `<DIMENSION>` in `<SKILLS>/../DIMENSIONS.md`, and the question for
> it in that file. Read `<SKILLS>/<name>/SKILL.md` for each name in the row.
>
> Your lens: <the lens>.
>
> Rules:
>
> 1. Judge the whole change against base, not one commit or one PR.
> 2. Read any file at head, not only the changed files. A duplicate or a misplaced module can sit
>    in a file that the change does not touch. A step for such a problem names that file.
> 3. A defect on one changed line is out of lane. `/mob-review` finds it.
> 4. Give each change a verdict: `better`, `worse`, `mixed`, or `no change`. The dimension verdict
>    is your judgement, not a sum.
> 5. With a verdict of `better` or `no change`, return no steps.
> 6. With `worse` or `mixed`, return one step for each `worse` or `mixed` change. Keep each change
>    that is already better. A step names the whole-change problem against base, the files, and
>    the refactor.
> 7. A refactor keeps behaviour. Mark a step `Kind: mechanical`, or give `Seam: <seam>` and
>    `Conditions: <the existing tests of the code that the step moves>`.
>
> Return only this JSON as your final message:
>
> ```json
> {
>   "dimension": "<DIMENSION>",
>   "verdict": "better | worse | mixed | no change",
>   "reason": "<principle name>: why the verdict follows from it.",
>   "steps": [
>     {
>       "title": "Move the copied parser into one module.",
>       "body": "The problem against base, the files, and the refactor. Kind: mechanical.",
>       "done": "What holds when the step is done."
>     }
>   ]
> }
> ```
