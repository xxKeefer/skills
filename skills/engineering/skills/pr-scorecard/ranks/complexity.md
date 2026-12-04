# Complexity

Dimension: Complexity. How hard is the changed code to read and to run in the head? Low is better.

## Run the tool

Run the tool only when the `Complexity` role in `## Tools on this machine` is `lizard`. With no
`Complexity` role, or the role `none`, go to the `rubric-only` path below.

List the files with `git diff --name-only --diff-filter=AM <BASE> <HEAD>`, and keep only source
files. Run `lizard --csv <those files at head>`. Write each file out first with
`git show <HEAD>:<path>` into a new empty temp folder, and give lizard those paths. The columns
are NLOC, CCN, tokens, parameters, length, location, file, function.

Compare with base the same way, for the paths that exist at base. A function is new when base has
no function of that name in that file, or the file is new.

With `lizard` missing, or the role not `lizard`, the evidence starts with `rubric-only`, and the
evidence gives the install line: `pipx install lizard`, or `pkgs.python3Packages.lizard` in a Nix
config. Score with the rubric facts alone.

## Facts

From lizard, over the changed and new functions at head:

1. Worst CCN.
2. Worst NLOC of one function.
3. Worst parameter count.
4. Total CCN at head minus total CCN at base, over the changed files.

Rubric-only facts, with or without lizard:

5. Deepest nesting of blocks in a changed function.
6. A changed function that mixes two jobs, such as parsing and writing.

## Score

- `low`: worst CCN 10 or less, worst NLOC 60 or less, worst parameters 5 or less, total CCN rise
  10 or less, and nesting 3 or less.
- `high`: worst CCN above 15, or worst NLOC above 100, or worst parameters above 7, or total CCN
  rise above 30, or nesting above 5.
- `medium`: anything else.

With `rubric-only`, use facts 5 and 6 and count branches by eye: `low` when nesting is 3 or less
and no function mixes jobs, `high` when nesting is above 5 or three functions mix jobs, else
`medium`.

## Evidence

Cite the lizard row that decided the score: function, CCN, NLOC. Or write `rubric-only` with the
install line.

## Action

- Name the one function with the worst CCN. Say to split it at the seam of its two jobs, or to
  flatten its deepest block with an early return.
- For `high`, add a second sentence: consider a separate PR for that cut.
- For `low`, the action is `none`.
