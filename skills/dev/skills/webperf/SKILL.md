---
name: webperf
description: Measure a page, fix one bottleneck, measure again, keep or revert.
argument-hint: "<URL> [page or flow]"
disable-model-invocation: true
---

# Webperf

Make a page faster with evidence. This does not apply to an app with no URL.

1. **Measure.** Use the project's performance tool, else Lighthouse if installed, else ask before you install one. Run it at least five times under the same conditions. Record the median and the range of LCP (limit 2.5 s), INP (200 ms), CLS (0.1), bytes shipped, and main-thread time. Say what limits the run: CPU, network, or the tool.
2. **Find the cause** of the worst metric. Trace it to a file and line: a large bundle, a blocking resource, an unsized image, a slow request chain, a long task, or a layout shift. Read the code before you name it. Show the user the number, the cause, and one proposed fix.
3. **Fix.** After a yes, make the fix and run the tests. Measure the fixed page and the baseline in turn, five runs each.
4. **Judge.** Keep the fix only if the median improves by more than the range of the baseline and no other metric gets worse. Otherwise revert it and say why. If the result is unclear, close the gap once and measure again, or revert and ask the user.
5. Commit a kept fix with the before and after numbers in the message. Go to the next worst metric until each is inside its limit, open, or the user stops.

Never change a spec AC. Done when the user has a table of each metric before and after, and each fix is kept with its numbers or reverted.
