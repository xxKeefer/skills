#!/usr/bin/env python3
"""Check the runs block of an HTML report. Usage: check_report.py <report path>"""
import argparse
import collections
import json
import re
import sys

BLOCK = re.compile(r'(<script type="application/json" id="runs">)(.*?)(</script>)', re.S)


TYPES = ("mermaid", "bars", "table", "html", "radar", "code")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from texts(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in ("mermaid", "html", "radar", "code"):
                yield from texts(item)


def check_links(run, label):
    return [
        (f"{label}: link `{match.group(0)}` has no web URL", "start the URL with `https://` or `zed://file/`, or write the text with no link")
        for text in texts(run)
        for match in LINK.finditer(text)
        if not match.group(2).startswith(("https://", "http://", "zed://file/"))
    ]


def check_visuals(visuals, label):
    if visuals is None:
        return []
    if not isinstance(visuals, list):
        return [(f"{label} has bad `visuals`", "make `visuals` a list of objects")]
    found = []
    for v in visuals:
        if not isinstance(v, dict):
            found.append((f"{label} has a visual that is not an object", "make each visual an object"))
            continue
        if not isinstance(v.get("question"), str):
            found.append((f"{label} has a visual with no string `question`", "set `question` to the question that the visual answers"))
        if sum(key in v for key in TYPES) != 1:
            found.append((f"{label} has a visual without exactly one of `mermaid`, `bars`, `table`, `html`, `radar`, `code`", "give each visual one type"))
        elif "radar" in v:
            found.extend(check_radar(v["radar"], label))
    return found


def check_radar(radar, label):
    levels = radar.get("levels") if isinstance(radar, dict) else None
    axes = radar.get("axes") if isinstance(radar, dict) else None
    if not (isinstance(levels, list) and len(levels) >= 2 and isinstance(axes, list) and axes):
        return [(f"{label} has a radar with no `levels` or `axes`", "give `levels`, low to high, and `axes` as `[name, level]` pairs")]
    return [
        (f"{label}: radar axis `{axis[0] if isinstance(axis, list) and axis else axis}` has a level that is not in `levels`", "use one of the `levels` for each axis")
        for axis in axes
        if not (isinstance(axis, list) and len(axis) == 2 and axis[1] in levels)
    ]


def check_controls(row, label):
    controls = row.get("controls")
    if controls is None:
        return []
    if not isinstance(controls, list):
        return [(f"{label} has bad `controls`", "make `controls` a list of objects")]
    found = []
    for c in controls:
        if not isinstance(c, dict):
            found.append((f"{label} has a control that is not an object", "make each control an object"))
            continue
        for key in ("key", "label"):
            if not isinstance(c.get(key), str):
                found.append((f"{label} has a control with no string `{key}`", f"set `{key}` to a string"))
        if "skill" in c and not (isinstance(c["skill"], str) and c["skill"].startswith("/")):
            found.append((f"{label}: control `skill` starts with `/`", "name the skill with its plugin prefix, such as `/dev:fix`"))
        kind = c.get("kind")
        if kind not in ("choice", "ticks"):
            found.append((f"{label}: control kind is `choice` or `ticks`", "set `kind` to `choice` or `ticks`"))
        elif kind == "ticks" and not c.get("options"):
            found.append((f"{label}: a `ticks` control `ticks` needs `options`", "list the actions to tick in `options`"))
        elif kind == "choice" and not (c.get("options") or row.get("solutions")):
            found.append((f"{label}: a `choice` control `choice` needs `options` or row `solutions`", "list the options, or give the row `solutions`"))
    return found


def check_solutions(row, label):
    solutions = row.get("solutions")
    if solutions is None:
        return []
    if not isinstance(solutions, list) or not solutions:
        return [(f"{label} has bad `solutions`", "make `solutions` a list of objects")]
    found = []
    if not isinstance(row.get("before"), dict):
        found.append((f"{label} has `solutions` but no `before` visual", "add a `before` visual of the code as it is"))
    else:
        found.extend(check_visuals([row["before"]], f"{label} `before`"))
    for s in solutions:
        sid = s.get("id") if isinstance(s, dict) else None
        for key in ("title", "how"):
            if not (isinstance(s, dict) and isinstance(s.get(key), str) and s[key]):
                found.append((f"{label}: solution `{sid}` needs `{key}`", f"set `{key}` to a string"))
        if not (isinstance(s, dict) and isinstance(s.get("after"), dict)):
            found.append((f"{label}: solution `{sid}` needs `after`", "add an `after` visual of the same view as `before`"))
        else:
            found.extend(check_visuals([s["after"]], f"{label}: solution `{sid}` `after`"))
    return found


def check_row(row, label):
    if not isinstance(row, dict):
        return [(f"{label}: a row is not an object", "make each row an object")]
    found = []
    row_id = row.get("id")
    if not isinstance(row_id, str):
        found.append((f"{label}: a row has no string `id`", "set `id` to a string"))
    if not isinstance(row.get("cells"), dict):
        found.append((f"{label}: row `{row_id}` has no `cells` object", "set `cells` to an object"))
    if "fold" in row and not (isinstance(row["fold"], str) and row["fold"].strip()):
        found.append((f"{label}: row `{row_id}` `fold` is not a label", "set `fold` to the text that shows while the row is closed, or leave it out"))
    found.extend(check_controls(row, f"{label}: row `{row_id}`"))
    found.extend(check_solutions(row, f"{label}: row `{row_id}`"))
    found.extend(check_visuals(row.get("visuals"), f"{label}: row `{row_id}`"))
    return found


def check_empty_sections(run):
    if not isinstance(run, dict) or not isinstance(run.get("sections"), list):
        return []
    rows = run.get("rows") if isinstance(run.get("rows"), list) else []
    used = [row.get("section") for row in rows if isinstance(row, dict)]
    found = []
    for s in run["sections"]:
        if not isinstance(s, dict) or not s.get("badge") or s.get("tone") == "success" or s.get("name") in used:
            continue
        reason = s.get("no_action")
        if not (isinstance(reason, str) and reason.strip()):
            found.append((
                f"run {run.get('run')}: section `{s.get('name')}` is not `success`, and has no row and no `no_action`",
                "add a row for each action, or set `no_action` to the reason that there is none",
            ))
    return found


def check_run(run):
    if not isinstance(run, dict):
        return None, [("a run is not an object", "make each run an object")]
    found = []
    number = run.get("run")
    ok = isinstance(number, int) and not isinstance(number, bool)
    if not ok:
        found.append(("a run has no integer `run`", "set `run` to an integer"))
    label = f"run {number}"
    for key in ("title", "date", "answer"):
        if not isinstance(run.get(key), str):
            found.append((f"{label}: `{key}` is missing or not a string", f"set `{key}` to a string"))
    found.extend(check_links(run, label))
    rows = run.get("rows")
    visuals = run.get("visuals")
    shown = isinstance(visuals, list) and any(isinstance(v, dict) and not v.get("fold") for v in visuals)
    found.extend(check_visuals(visuals, label))
    sections = run.get("sections")
    if sections is not None:
        names = [s.get("name") for s in sections] if isinstance(sections, list) and all(isinstance(s, dict) for s in sections) else None
        if names is None or not all(isinstance(n, str) for n in names):
            found.append((f"{label}: bad `sections`", "make `sections` a list of objects with a string `name`"))
        else:
            used = [x.get("section") for x in (visuals or []) + (rows if isinstance(rows, list) else []) if isinstance(x, dict) and x.get("section")]
            for name in sorted(set(used) - set(names)):
                found.append((f"{label}: section `{name}` is not in the run `sections`", "add it to `sections`, or fix the name"))
    if rows and not shown:
        found.append((f"{label}: has rows but no visual that shows unfolded", "add a visual before the rows, such as `bars` of the rows by status"))
    if rows and not isinstance(rows, list):
        found.append((f"{label}: `rows` is not a list", "set `rows` to a list"))
    elif rows:
        columns = run.get("columns")
        good = isinstance(columns, list) and columns and all(
            isinstance(c, dict) and "key" in c and "label" in c for c in columns
        )
        if not good:
            found.append((f"{label}: rows have no valid `columns`", "give `columns` a list of objects with `key` and `label`"))
        for row in rows:
            found.extend(check_row(row, label))
    return (number if ok else None), found


def problems(data):
    if not isinstance(data, dict):
        return [("the runs block is not an object", "write an object with title, path, skill, and runs")]
    found = []
    for key in ("title", "path", "skill"):
        if not isinstance(data.get(key), str):
            found.append((f"top key `{key}` is missing or not a string", f"set `{key}` to a string"))
    runs = data.get("runs")
    if not isinstance(runs, list):
        found.append(("top key `runs` is missing or not a list", "set `runs` to a list of runs"))
        return found
    if runs:
        found.extend(check_empty_sections(runs[0]))
    numbers = []
    for run in runs:
        number, run_found = check_run(run)
        found.extend(run_found)
        if number is not None:
            numbers.append(number)
    ids = collections.Counter(
        row["id"]
        for run in runs
        if isinstance(run, dict)
        for row in (run.get("rows") if isinstance(run.get("rows"), list) else [])
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    )
    for row_id, count in ids.items():
        if count > 1:
            found.append((f"duplicate row id `{row_id}`", "give each row a unique `id`"))
    if len(set(numbers)) != len(numbers) or numbers != sorted(numbers, reverse=True):
        found.append(("run numbers are not unique and in falling order", "number the runs, newest first"))
    return found


def main(argv):
    parser = argparse.ArgumentParser(prog="check_report.py", description="Check the runs block of an HTML report.")
    parser.add_argument("report")
    path = parser.parse_args(argv[1:]).report
    with open(path, encoding="utf-8") as f:
        text = f.read()
    match = BLOCK.search(text)
    if not match:
        print(f"{path}: no runs block found. Fix: write the file with write_report.py.")
        return 1
    try:
        data = json.loads(match.group(2))
    except ValueError as error:
        print(f"{path}: the runs block does not parse: {error}. Fix: correct the JSON in the block.")
        return 1
    found = problems(data)
    for problem, fix in found:
        print(f"{path}: {problem}. Fix: {fix}.")
    if found:
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
