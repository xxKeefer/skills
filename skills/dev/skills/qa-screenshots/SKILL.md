---
name: qa-screenshots
description: Run the manual checklist in a browser, save a screenshot for each line, and add a Manual QA section to the PR.
argument-hint: "[PR number | checklist location]"
---

# QA Screenshots

Needs a browser tool and `gh`. The repo's `CLAUDE.md` or `AGENTS.md`, or the machine's tools block, names the browser tool. If either tool is missing, stop and say which.

1. **Read.** Take the checklist, one `do X, expect Y` line for each AC, from the plan, the spec, or the last `/dev:test` run. Read the PR body with `gh pr view <n> --json body`. Mark each line that writes data, changes a feature flag, or needs data that the test account may lack.
2. **Ask once.** Name each marked line. The user says which writes and flag changes are approved. Skip the others.
3. **Capture.** For each line, drive the app to the result and wait until the page shows the result of the last action. Save a PNG in a `mktemp -d` folder as `<nn>-<slug>.png`, cropped to the content, at least 1200 px wide. Retake a smaller one.
   - Sign-in or device check: stop and tell the user. Do not go around it.
   - Flag change: record the old value, and put it back after the line.
   - Result differs from the checklist: compare it with the default branch and read the AC before you call it a fail. A fail has the AC, the cause, and the fix.
   - A line that you cannot do is skipped, with the reason.
4. **Draft.** Add one section to the end of the PR body, with one `####` heading for each line and one image under it:

   ```markdown
   <details>
   <summary>Manual QA</summary>

   #### 1. <heading>

   ![1. <heading>](./01-<slug>.png)

   </details>
   ```

   Write the old body and then this section to `body.md` beside the PNGs. Show the draft, the skips, the fails, and every write you made. Wait for a yes.
5. **Update.** If `gh pr edit --help` lists `--attach`, run `gh pr edit <n> --body-file body.md --attach './01-<slug>.png#<heading>'`, one `--attach` for each PNG. Else give each file to drag in, in heading order. Read the body back. The old body must be an unchanged prefix, and each image must appear once. Run the command again for each one that is missing.

Done when each line has an uploaded screenshot or a skip reason, and the user has the PR link.
