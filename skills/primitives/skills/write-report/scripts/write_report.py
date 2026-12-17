#!/usr/bin/env python3
"""Write or update an HTML report. Usage: write_report.py [--replace-latest] <report path> <run json path>
With --replace-latest, the new run takes the place, the number, and the row IDs of the latest run.
Rebuild a report from the current template, with its runs block unchanged: write_report.py --rebuild <report path>"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "template.html")
BLOCK = re.compile(r'(<script type="application/json" id="runs">)(.*?)(</script>)', re.S)


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)


def read_block(text, label):
    match = BLOCK.search(text)
    if not match:
        fail(f"{label}: no runs block found.")
    try:
        return json.loads(match.group(2))
    except ValueError as error:
        fail(f"{label}: the runs block does not parse: {error}")


def rebuild(report):
    with open(report, encoding="utf-8") as f:
        text = f.read()
    read_block(text, "runs block in the report")
    block = BLOCK.search(text).group(2)
    with open(TEMPLATE, encoding="utf-8") as f:
        template = f.read()
    with open(report, "w", encoding="utf-8") as f:
        f.write(BLOCK.sub(lambda m: m.group(1) + block + m.group(3), template, count=1))
    print("file://" + report)


def row_key(row):
    return json.dumps([row.get("section"), row.get("title") or row.get("cells")], sort_keys=True)


def keep_row_ids(rows, old_rows, number):
    taken = {row["id"] for row in rows if "id" in row}
    for row in rows:
        if "id" in row:
            continue
        same = [old["id"] for old in old_rows if row_key(old) == row_key(row) and old["id"] not in taken]
        if same:
            row["id"] = same[0]
            taken.add(same[0])
    used = taken | {old["id"] for old in old_rows}
    last = max([int(i.split(".")[1]) for i in used if re.fullmatch(rf"r{number}\.\d+", i)], default=0)
    for row in rows:
        if "id" not in row:
            last += 1
            row["id"] = f"r{number}.{last}"


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--rebuild":
        return rebuild(os.path.abspath(sys.argv[2]))
    args = sys.argv[1:]
    replace = args[:1] == ["--replace-latest"]
    if replace:
        args = args[1:]
    if len(args) != 2:
        fail("Usage: write_report.py [--replace-latest] <report path> <run json path>")
    report = os.path.abspath(args[0])
    with open(args[1], encoding="utf-8") as f:
        try:
            given = json.load(f)
        except ValueError as error:
            fail(f"run json does not parse: {error}")
    new_run = given.get("run")
    if not isinstance(new_run, dict):
        fail("run json has no run object.")

    earlier = []
    if os.path.exists(report):
        with open(report, encoding="utf-8") as f:
            earlier = read_block(f.read(), "runs block in the report").get("runs", [])

    new_run = dict(new_run)
    if replace:
        if not earlier:
            fail(f"{report}: no run to replace. Run the script with no --replace-latest.")
        latest = max(earlier, key=lambda r: r["run"])
        earlier = [r for r in earlier if r is not latest]
        new_run["run"] = latest["run"]
        if "date" in latest:
            new_run.setdefault("date", latest["date"])
        keep_row_ids(new_run.get("rows", []), latest.get("rows", []), latest["run"])
    else:
        new_run["run"] = max([r["run"] for r in earlier], default=0) + 1
    new_run.setdefault("date", datetime.date.today().isoformat())
    for n, row in enumerate(new_run.get("rows", []), start=1):
        row.setdefault("id", f"r{new_run['run']}.{n}")
        for solution, letter in zip(row.get("solutions", []), "ABCDEFGHIJ"):
            solution.setdefault("id", letter)

    data = {"title": given.get("title", "Report"), "path": report, "skill": given.get("skill", "")}
    data["runs"] = sorted([new_run] + earlier, key=lambda r: r["run"], reverse=True)

    body = json.dumps(data, indent=1, ensure_ascii=False).replace("</", "<\\/")
    with open(TEMPLATE, encoding="utf-8") as f:
        template = f.read()
    text = BLOCK.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(3), template, count=1)

    with open(report, "w", encoding="utf-8") as f:
        f.write(text)

    folder = os.path.dirname(report)
    names = [n for n in os.listdir(folder) if n.endswith(".html")]
    names.sort(key=lambda n: os.path.getmtime(os.path.join(folder, n)), reverse=True)
    with open(os.path.join(folder, "reports.js"), "w", encoding="utf-8") as f:
        f.write("window.REPORTS = " + json.dumps(names) + ";\n")

    print("file://" + report)


main()
