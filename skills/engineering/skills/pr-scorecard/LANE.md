# Lane brief

Each lane scores one dimension of a change. Give each lane subagent this brief, with the values
filled. Set `RANKS` to the absolute path of the `ranks` folder beside this file. A subagent cannot
resolve a relative path.

> You score one dimension of a change: **<DIMENSION>**. Read the rubric file `<RANKS>/<file>`. It
> holds the facts that give the score. You do not review for bugs or style.
>
> Repo: `<repo path>`. Base `<BASE>`, head `<HEAD>`. List the changed files with
> `git diff --name-only <BASE> <HEAD>`. Read a file at head with `git show <HEAD>:<path>`, and at
> base with `git show <BASE>:<path>`. Read any file at head, not only the changed files.
>
> Rules:
>
> 1. Score from the facts that the rubric names. Count each fact. Do not judge by feel. Two runs on
>    the same diff must give the same score.
> 2. The score is `poor`, `ok`, or `good`. The rubric says what each word means for this
>    dimension. `good` is always the best score.
> 3. When two scores both fit, give the worse one.
> 4. Give one line of evidence. It names a file, a count, or a command output.
> 5. Give one action. It is one imperative sentence that makes the score better. With the best
>    score, the action is `none`.
>
> Return only this JSON as your final message:
>
> ```json
> {
>   "dimension": "<DIMENSION>",
>   "score": "poor | ok | good",
>   "evidence": "One line.",
>   "action": "One sentence, or none."
> }
> ```
