---
name: visualise-pr
description: Show a PR's refine scores as a walkthrough page, with a before and after picture for each problem and a prompt that the user's picks build.
argument-hint: "[PR | branch]"
---

# Visualise PR

Turn `refine` scores into one HTML page that reads like a walkthrough post. The user decides from the pictures, so draw each point, and keep the words short. `$SKILL_DIR` is this skill's base directory.

1. **Scores.** Use the `refine` scores from this session for the same head. Else run `/dev:refine` on the PR, or the branch against its base, for its seven scores and actions only, and fix nothing.
2. **Problems.** For each dimension that is not `good`, write one problem for each action or count that moves the score. A `good` dimension can have none. Each problem has:
   - `title`: the fault in under ten words.
   - `what`: one sentence with the count or the `file:line`.
   - `why`: one sentence on what breaks for a user or a reader.
   - `where`: the `file:line`, when there is one.
   - `before`: one visual of the code as it is.
   - `solutions`: one or more, the recommended one first. Each has a `title`, a one-sentence `how`, and an `after` visual of the same view as `before`, so the two compare side by side.
3. **Visuals.** Each visual is exactly one of these. Pick the smallest one that makes the point:
   - `code`: a short excerpt. Start a line with `+` or `-` to colour it as a diff.
   - `mermaid`: a graph or a flow, such as imports, calls, or a PR stack.
   - `html`: inline SVG for counts, sizes, or coverage, such as two bars.

   Keep each visual under 15 lines of code or 8 nodes. Draw the same nodes in the before and the after, so that only the change moves.
4. **Write.** Write this JSON to a temp file. Keep the seven dimensions in `refine`'s order, Radius to Performance:

   ```json
   {"title": "PR #212: cart totals", "target": "<PR URL or branch>", "head": "<short sha>",
    "lede": "<one or two sentences: the verdict, and what to look at first>",
    "axes": [{"name": "Radius", "score": "ok", "summary": "<one sentence with the counts>", "problems": []}]}
   ```

   Run `python3 $SKILL_DIR/scripts/render.py <page> <json>`. The page is `walkthrough_<key>.html` in the folder that the user's or the repo's instructions name for reports, else `.ai/`. The key is the ticket key, else `pr-<n>`, else the branch with each `/` changed to `-`. On exit 1, fix each line that it prints and run it again.

The page has a hero with a radial chart of the seven scores, one section for each dimension, and a timeline on the left that jumps to each section and marks the one in view. Each problem has a pick of its solutions or Skip, and a note. The picks build a `/dev:refine` prompt at the bottom, which passes each pick as an extra action.

Done when `render.py` exits 0, and the user has the `file://` URL that it printed.
