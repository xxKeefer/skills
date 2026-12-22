#!/usr/bin/env python3
"""Render a two-run report in headless Chrome and check the layout. Run: python3 layout.spec.py"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LONG = "expect(wrapper.find('[data-testid=\"request-public-ip-address\"]').exists()).toBe(false) " * 3
DRAFT = "The total stays old after a failed fetch, so a reader sees a wrong price. " * 12 + "\n\nShow an error, and keep the old total out of the page."

PROBE = """
<script>
setTimeout(async () => {
  const main = document.querySelector("main");
  const wide = [...document.querySelectorAll("main *")].filter((n) => n.scrollWidth > n.clientWidth + 1 && getComputedStyle(n).overflowX !== "visible");
  const lefts = (sel) => [...document.querySelectorAll(sel)].map((n) => Math.round(n.getBoundingClientRect().left));
  const contrast = (scheme, sel = "pre.code .add") => {
    document.documentElement.style.colorScheme = scheme;
    const span = document.querySelector(sel);
    if (!span) return 0;
    const lum = (c) => { const [r, g, b] = c.match(/[\\d.]+/g).slice(0, 3).map(Number).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
    const [a, b] = [lum(getComputedStyle(span).backgroundColor), lum(getComputedStyle(span).color)].sort((x, y) => y - x);
    return (a + 0.05) / (b + 0.05);
  };
  const order = [...document.querySelectorAll("main > *")].map((n) => n.id || n.tagName.toLowerCase() + "." + n.className.split(" ")[0]);
  const earlier = document.querySelector("main details.earlier");
  const stop = document.querySelector(".stop");
  const mid = (n, pseudo) => { const c = getComputedStyle(n, pseudo); return parseFloat(c.left) + parseFloat(c.width) / 2; };
  const notes = (root) => [...root.querySelectorAll(".control textarea")].filter((n) => !n.closest("details.earlier") || root !== document).map((n) => ({
    cut: n.scrollHeight - n.clientHeight,
    height: n.offsetHeight,
    width: n.offsetWidth / n.closest(".control").offsetWidth,
    label: n.getAttribute("aria-label"),
  }));
  const layout = document.querySelector(".layout");
  const noteSteps = { load: notes(document) };
  layout.style.width = "900px";
  noteSteps.narrow = notes(document);
  layout.style.width = "";
  const typed = document.querySelectorAll(".control textarea")[1];
  typed.value = "one\\ntwo\\nthree\\n";
  typed.dispatchEvent(new Event("input"));
  noteSteps.typed = notes(document);
  if (earlier) {
    earlier.open = true;
    noteSteps.fold = notes(earlier);
    earlier.open = false;
  }
  const art = document.querySelector("article");
  const rowFold = art.querySelector(":scope > details");
  const rowFoldProbe = { parts: [...art.children].map((n) => n.tagName), label: rowFold?.querySelector("summary").textContent, open: rowFold?.open };
  if (rowFold) {
    document.querySelector(`[data-target="${art.id}"] button`).click();
    Object.assign(rowFoldProbe, { openAfterClick: rowFold.open, cut: notes(document).map((n) => n.cut), controls: rowFold.querySelectorAll(".control").length });
  }
  const copied = [];
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText: async (text) => { copied.push(text); } } });
  const chips = [];
  for (const chip of document.querySelectorAll("article .tag")) {
    const before = chip.textContent;
    chip.click();
    await new Promise((done) => setTimeout(done, 50));
    const during = chip.textContent;
    chip.click();
    await new Promise((done) => setTimeout(done, 1700));
    chips.push({ tag: chip.tagName, before, during, after: chip.textContent, icons: chip.querySelectorAll("i").length });
  }
  document.body.dataset.probe = JSON.stringify({
    noteSteps,
    copied,
    chips,
    rowFoldProbe,
    noteLight: contrast("light", ".control textarea"),
    noteDark: contrast("dark", ".control textarea"),
    dot: mid(stop.querySelector("button"), "::before"),
    line: mid(stop, "::before"),
    pageScroll: document.documentElement.scrollWidth > document.documentElement.clientWidth,
    innerScroll: wide.map((n) => n.tagName + "." + n.className),
    main: Math.round(main.getBoundingClientRect().width),
    afterLefts: lefts("figure.after"),
    fieldLefts: lefts(".fields > div"),
    light: contrast("light"),
    dark: contrast("dark"),
    order,
    folds: [...document.querySelectorAll("article details")].filter((n) => !n.closest("details.earlier")).map((n) => ({
      label: n.querySelector("summary").textContent,
      under: n.closest(".fields > div")?.querySelector(".label").textContent ?? null,
      open: n.open,
      text: n.querySelector(".cell").textContent,
    })),
    earlierOpen: earlier ? earlier.open : null,
    earlierHolds: earlier ? Boolean(earlier.querySelector("#run-1")) : false,
  });
}, 2500);
</script>
"""


def payload(run_title):
    return {
        "title": "PR #1: layout",
        "skill": "/dev:provide-feedback",
        "run": {
            "title": run_title,
            "head": "abc1234",
            "answer": "Look at the tests first.",
            "visuals": [{"question": "How many rows?", "bars": [["valid", 1]]}],
            "columns": [
                {"key": "status", "label": "Status"},
                {"key": "where", "label": "Where", "mono": True},
                {"key": "what", "label": "What"},
                {"key": "why", "label": "Why"},
                {"key": "advice", "label": "Advice"},
                {"key": "repro", "label": "How to reproduce", "fold": True, "under": "why"},
                {"key": "log", "label": "Log", "fold": True, "under": "advice"},
            ],
            "rows": [{
                "section": "Tests",
                "title": "Two checks test nothing",
                "cells": {"status": "valid", "where": "libs/" + "very-long-folder-name/" * 8 + "file.ts:96", "what": "The PR changes 37 files, and 7 of them have 3 or more importers.", "why": "A reviewer must read every change together, and a revert removes all of them.", "repro": "1. Open the cart.\n2. Stop the server.", "log": "No output."},
                "before": {"code": "  " + LONG},
                "solutions": [
                    {"title": "Drop both checks", "how": "Delete them.", "after": {"code": "- " + LONG + "\n+ " + LONG}},
                    {"title": "Keep one", "how": "Delete one.", "after": {"code": "- " + LONG}},
                    {"title": "Move them", "how": "Move them.", "after": {"code": "+ " + LONG}},
                ],
                "controls": [
                    {"key": "pick", "label": "Your pick", "kind": "choice", "note": "Note for this pick", "draft": DRAFT},
                    {"key": "feedback", "label": "Your feedback", "kind": "choice", "options": ["post", "ask"], "note": "Comment"},
                ],
            }],
        },
    }


def write(path, title, **row):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        data = payload(title)
        data["run"]["rows"][0].update(row)
        json.dump(data, f)
    subprocess.run(["python3", str(HERE / "write_report.py"), path, f.name], check=True, capture_output=True)
    os.remove(f.name)


def probe(path, width):
    html = Path(path).read_text().replace("</body>", PROBE + "</body>")
    page = Path(path).with_name(f"probe_{width}.html")
    page.write_text(html)
    out = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", f"--window-size={width},1000", "--virtual-time-budget=12000", "--dump-dom", page.as_uri()],
        capture_output=True, text=True, timeout=60,
    ).stdout
    found = re.search(r'data-probe="([^"]*)"', out)
    if not found:
        raise AssertionError("the probe did not run")
    return json.loads(found.group(1).replace("&quot;", '"').replace("&amp;", "&"))


@unittest.skipUnless(os.path.exists(CHROME), "needs Google Chrome")
class Layout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        path = os.path.join(cls.dir, "walkthrough_x.html")
        write(path, "First run")
        write(path, "Second run")
        folded = os.path.join(cls.dir, "walkthrough_y.html")
        write(folded, "Folded row", fold="Skip: outside the ticket's scope")
        cls.folded = probe(folded, 1440)
        cls.at = {w: probe(path, w) for w in (1440, 2560)}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir)

    def test_nothing_scrolls_sideways(self):
        for width, p in self.at.items():
            self.assertFalse(p["pageScroll"], width)
            self.assertEqual(p["innerScroll"], [], width)

    def test_the_main_column_grows_past_1440_and_stops_at_2560(self):
        self.assertGreater(self.at[2560]["main"], self.at[1440]["main"] + 400)
        self.assertLessEqual(self.at[2560]["main"], 2560)

    def test_each_option_and_field_takes_the_full_width(self):
        for width, p in self.at.items():
            self.assertEqual(len(set(p["afterLefts"])), 1, width)
            self.assertEqual(len(set(p["fieldLefts"])), 1, width)

    def test_a_diff_line_is_readable_in_both_schemes(self):
        p = self.at[1440]
        self.assertGreaterEqual(p["light"], 4.5)
        self.assertGreaterEqual(p["dark"], 4.5)

    def test_the_timeline_line_runs_through_the_centre_of_each_dot(self):
        p = self.at[1440]
        self.assertEqual(p["dot"], p["line"])

    def test_the_prompt_follows_the_latest_run_and_earlier_runs_fold(self):
        p = self.at[1440]
        order = p["order"]
        self.assertEqual(order[0], "run-2")
        self.assertLess(order.index("prompt-section"), order.index("details.earlier"))
        self.assertFalse(p["earlierOpen"])
        self.assertTrue(p["earlierHolds"])

    def test_a_folded_cell_sits_closed_under_the_field_it_names_or_last_when_that_field_is_empty(self):
        self.assertEqual(self.at[1440]["folds"], [
            {"label": "How to reproduce", "under": "Why", "open": False, "text": "1. Open the cart.\n2. Stop the server."},
            {"label": "Log", "under": None, "open": False, "text": "No output."},
        ])

    def test_a_row_with_a_fold_label_shows_only_its_headline_until_a_click_on_the_timeline_opens_it(self):
        self.assertEqual(self.folded["rowFoldProbe"], {
            "parts": ["DIV", "H3", "DETAILS"],
            "label": "Skip: outside the ticket's scope",
            "open": False,
            "openAfterClick": True,
            "cut": [0, 0],
            "controls": 2,
        })

    def test_a_click_on_a_row_chip_copies_its_sharpen_prompt_and_the_chip_comes_back(self):
        p = self.at[1440]
        self.assertEqual([c.split("/")[-1] for c in p["copied"]], ["walkthrough_x.html r2.1"] * 2 + ["walkthrough_x.html r1.1"] * 2)
        self.assertTrue(all(c.startswith("/dev:sharpen @/") for c in p["copied"]))
        self.assertEqual(p["chips"], [{"tag": "BUTTON", "before": i, "during": "Copied", "after": i, "icons": 1} for i in ("r2.1", "r1.1")])

    def test_a_note_shows_its_whole_text_at_each_size_and_in_a_fold_that_opens_later(self):
        for width, p in self.at.items():
            for step in ("load", "narrow", "typed", "fold"):
                self.assertEqual([n["cut"] for n in p["noteSteps"][step]], [0, 0], (width, step))
            load, narrow, typed = (p["noteSteps"][s] for s in ("load", "narrow", "typed"))
            self.assertLess(load[1]["height"], 50, width)
            self.assertGreater(narrow[0]["height"], load[0]["height"], width)
            self.assertGreater(typed[1]["height"], load[1]["height"] + 40, width)

    def test_a_note_has_the_full_width_a_label_and_readable_text_in_both_schemes(self):
        for width, p in self.at.items():
            load = p["noteSteps"]["load"]
            self.assertTrue(all(n["width"] > 0.95 for n in load), width)
            self.assertEqual([n["label"] for n in load], ["r2.1 Your pick: Note for this pick", "r2.1 Your feedback: Comment"])
            self.assertGreaterEqual(p["noteLight"], 4.5)
            self.assertGreaterEqual(p["noteDark"], 4.5)


if __name__ == "__main__":
    unittest.main()
