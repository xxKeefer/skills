#!/usr/bin/env python3
"""Write a PR walkthrough page. Usage: render.py <page path> <walkthrough json path>"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "template.html")
BLOCK = re.compile(r'(<script type="application/json" id="walkthrough">)(.*?)(</script>)', re.S)
AXES = ["Radius", "Complexity", "Damage", "Depth", "Coupling", "Tests", "Performance"]
SCORES = {"poor", "ok", "good"}
VISUALS = ("code", "mermaid", "html")


def check_visual(visual, label, errors):
    if not isinstance(visual, dict) or len([k for k in VISUALS if k in visual]) != 1:
        errors.append(f"{label}: give one of {', '.join(VISUALS)}")


def check(data):
    errors = []
    axes = data.get("axes", [])
    if [a.get("name") for a in axes] != AXES:
        errors.append(f"axes: give {', '.join(AXES)}, in that order")
        return errors
    for axis in axes:
        if axis.get("score") not in SCORES:
            errors.append(f"{axis['name']}: score is poor, ok, or good")
        for n, problem in enumerate(axis.get("problems", []), start=1):
            pid = f"{axis['name'].lower()}.{n}"
            problem["id"] = pid
            for key in ("title", "what", "why", "before", "solutions"):
                if not problem.get(key):
                    errors.append(f"{pid}: needs {key}")
            if problem.get("before"):
                check_visual(problem["before"], f"{pid} before", errors)
            for solution, letter in zip(problem.get("solutions", []), "ABCDEFGH"):
                solution["id"] = letter
                for key in ("title", "how", "after"):
                    if not solution.get(key):
                        errors.append(f"{pid} {letter}: needs {key}")
                if solution.get("after"):
                    check_visual(solution["after"], f"{pid} {letter} after", errors)
    return errors


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 1
    page = os.path.abspath(sys.argv[1])
    with open(sys.argv[2], encoding="utf-8") as f:
        data = json.load(f)
    errors = check(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    data["path"] = page
    body = json.dumps(data, indent=1, ensure_ascii=False).replace("</", "<\\/")
    with open(TEMPLATE, encoding="utf-8") as f:
        template = f.read()
    os.makedirs(os.path.dirname(page), exist_ok=True)
    with open(page, "w", encoding="utf-8") as f:
        f.write(BLOCK.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(3), template, count=1))
    print("file://" + page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
