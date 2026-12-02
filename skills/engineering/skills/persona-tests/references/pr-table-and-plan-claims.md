# PR table and plan claims

**The author's rating.** Use the author's rating when the test approach has one. Argue with it only when the diff clearly contradicts it (the plan said `L, copy only` and the diff changes a price). That disagreement is itself a finding.

2. **The PR body**, if a PR exists: `gh pr view --json body -q .body`. You need its AC table (`Risk`, `Tested by`, `Conditions`). **No such table** (the PR predates the template, or uses another one) → rules 3 and 5 don't apply. A missing table is not a finding: `persona-ac-check` and the template own the PR body.

3. **"Tested by" claim no test backs (Change Requested).** The PR's AC table names a spec or test that doesn't exist, doesn't exercise that AC, or asserts something else (it renders the component and asserts nothing about the AC's outcome). Also a **Conditions** cell listing a condition no test proves. The table is what QA and reviewers trust. A false entry is worse than an empty one.
4. **Planned condition dropped (Change Requested for H, Nit for M).** The test approach in the plan or ticket planned a condition, and the branch delivers no test for it. The fix is the test. Never suggest moving the condition to *Not testing* or to a follow-up.
5. **Risk rated too low without a reason (Nit).** The plan or the PR's **Risk** column rates a behaviour below its impact tier (money, auth, provisioning, one-way, a staff tool that changes customer money, or a file with a history of fixes), and gives no reason, or a reason the diff contradicts ("one-line change" on a diff that adds a branch). There is no floor, so a low rating with a reason that holds up is fine. Name the impact tier, the depth it would require, and what the reason gets wrong.
