#!/usr/bin/env python3
import argparse
import collections
import datetime
import html as htmllib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REGULAR_USE = 5

HERE = Path(__file__).resolve().parent
DEFAULT_ROOT = HERE.parents[4]
DEFAULT_WRITER = HERE.parents[3] / "primitives" / "skills" / "write-report" / "scripts" / "write_report.py"
NAME = re.compile(r"^name:\s*(\S+)", re.M)
DESCRIPTION = re.compile(r"^description:\s*(>[-+]?|\|[-+]?)?\s*(.*?)(?=^\S|\Z)", re.S | re.M)

SLICES = [
    ("Existing, used", ("Existing", True), "var(--success)"),
    ("Added, used", ("Added", True), "var(--info)"),
    ("Existing, not used", ("Existing", False), "var(--danger)"),
    ("Added, not used", ("Added", False), "var(--warning)"),
]
DOT = {("Existing", True): "🟢", ("Added", True): "🔵", ("Existing", False): "🔴", ("Added", False): "🟠"}
EXCUSES = {"rare": " Low use is normal here.", "home": " No counts from the home machine yet."}
DOT_ORDER = {dot: i for i, dot in enumerate(DOT.values())}

spec = importlib.util.spec_from_file_location("usage", HERE.parents[1] / "retire-a-skill" / "scripts" / "usage.py")
usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usage)


def ago(date, today):
    days = (today - date).days
    if days >= 30:
        return "No"
    if days == 0:
        return "today"
    return f"{days} day ago" if days == 1 else f"{days} days ago"


def period(today, days, back):
    end = today - datetime.timedelta(days=back * days)
    return end - datetime.timedelta(days=days - 1), end


def split_counts(names, born, calls, start, end):
    counts = collections.Counter()
    for name in names:
        if born[name] > end:
            continue
        kind = "Existing" if born[name] < start else "Added"
        counts[(kind, any(start <= d <= end for d in calls[name]))] += 1
    return counts


def git_dates(root, *args):
    out = subprocess.run(["git", "-C", str(root), "log", "--format=%as", *args], capture_output=True, text=True).stdout.split()
    return [datetime.date.fromisoformat(d) for d in out]


def purpose(root, domain, name):
    text = (Path(root) / "skills" / domain / "skills" / name / "SKILL.md").read_text().split("---")[1]
    match = DESCRIPTION.search(text)
    words = re.split(r"\s+Use when", " ".join(match.group(2).split()))[0].split() if match else []
    return " ".join(words[:20]) + ("..." if len(words) > 20 else "")


def pie(counts):
    total = sum(counts.values())
    live = [(n, counts[key], color) for n, key, color in SLICES if counts[key]]
    parts = []
    angle = -math.pi / 2
    if len(live) == 1:
        parts.append(f'<circle cx="0" cy="0" r="1" fill="{live[0][2]}"/>')
    else:
        for _, n, color in live:
            sweep = 2 * math.pi * n / total
            x1, y1 = math.cos(angle), math.sin(angle)
            x2, y2 = math.cos(angle + sweep), math.sin(angle + sweep)
            large = 1 if sweep > math.pi else 0
            parts.append(
                f'<path d="M0 0 L{x1:.4f} {y1:.4f} A1 1 0 {large} 1 {x2:.4f} {y2:.4f} Z" '
                f'fill="{color}" stroke="var(--canvas)" stroke-width="0.02"/>'
            )
            angle += sweep
    return f'<svg viewBox="-1.05 -1.05 2.1 2.1" class="mx-auto w-44">{"".join(parts)}</svg>'


def legend(counts):
    items = "".join(
        f'<li class="flex items-center gap-2"><span class="inline-block h-3 w-3" style="background:{color}"></span>'
        f'{name}<span class="ml-auto font-mono font-bold">{counts[key]}</span></li>'
        for name, key, color in SLICES
    )
    return f'<ul class="mt-3 space-y-1 text-sm">{items}</ul>'


def pair(names, born, calls, today, days):
    blocks = []
    for back, label in ((1, f"{days} days before"), (0, f"Last {days} days")):
        counts = split_counts(names, born, calls, *period(today, days, back))
        blocks.append(
            f'<div><div class="kicker mb-2 text-center text-muted">{label}</div>{pie(counts)}{legend(counts)}</div>'
        )
    return f'<div class="grid grid-cols-2 gap-10">{"".join(blocks)}</div>'


def table(columns, rows, mono):
    head = "".join(
        f'<th class="kicker border-b border-ink py-2 pr-4 text-muted">{htmllib.escape(c)}</th>' for c in columns
    )
    body = ""
    for row in rows:
        cells = "".join(
            f'<td class="py-2 pr-4 align-top{" font-mono" if i in mono else ""}">{htmllib.escape(str(c))}</td>'
            for i, c in enumerate(row)
        )
        body += f'<tr class="border-b border-rule">{cells}</tr>'
    return f'<table class="w-full text-left text-sm"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def fold(title, columns, rows, mono):
    return {
        "question": title,
        "html": (
            f'<details><summary class="kicker cursor-pointer text-muted">{len(rows)} skills</summary>'
            f'<div class="mt-3">{table(columns, rows, mono)}</div></details>'
        ),
    }


def count_in(dates, start, end):
    return sum(1 for d in dates if start <= d <= end)


def domain_summary(domain, names, calls, today):
    last7 = sum(1 for n in names if count_in(calls[n], *period(today, 7, 0)))
    last30 = sum(1 for n in names if count_in(calls[n], *period(today, 30, 0)))
    never = sum(1 for n in names if not calls[n])
    return (
        f"You called {last7} of {len(names)} {domain} skills in the last 7 days, and {last30} in the last 30. "
        f"{never} never called."
    )


def own_marketplace(root):
    try:
        return json.loads((Path(root) / ".claude-plugin" / "marketplace.json").read_text()).get("name")
    except (OSError, ValueError):
        return None


def installed_skills(plugins_file, user_dir, own_market):
    third, loose = [], []
    try:
        plugins = json.loads(Path(plugins_file).read_text()).get("plugins")
    except (OSError, ValueError, AttributeError):
        plugins = None
    for key, installs in (plugins if isinstance(plugins, dict) else {}).items():
        plugin, _, market = key.partition("@")
        if market == own_market or not isinstance(installs, list) or not installs or not isinstance(installs[0], dict):
            continue
        for skill_md in sorted(Path(str(installs[0].get("installPath", ""))).glob("skills/*/SKILL.md")):
            third.append((plugin, skill_md.parent.name))
    for skill_md in sorted(Path(user_dir).glob("*/SKILL.md")):
        match = NAME.search(skill_md.read_text(errors="ignore"))
        name = match.group(1) if match else skill_md.parent.name
        if name not in loose:
            loose.append(name)
    return third, loose


def use_dot(last7, last30):
    if not last30:
        return "🔴"
    if not last7:
        return "🟡"
    return "🟢" if last30 >= REGULAR_USE else "🔵"


def third_summary(names, calls, today):
    last7 = sum(1 for n in names if count_in(calls[n], *period(today, 7, 0)))
    last30 = sum(1 for n in names if count_in(calls[n], *period(today, 30, 0)))
    never = sum(1 for n in names if not calls[n])
    return f"Skills: {len(names)} · Called in 7 days: {last7} · Called in 30 days: {last30} · Never called: {never}"


def added(root, key, skills):
    """Returns the date a skill first existed. A deprecated skill keeps its date from before the move."""
    domain, name = key.split(":")
    shared = domain != "deprecated" and sum(1 for k in skills if usage.bare(k) == name) > 1
    dates = git_dates(root, "--diff-filter=A", "--", f"skills/{domain if shared else '*'}/skills/{name}/SKILL.md")
    return dates[-1] if dates else None


def build(root, events, today, plugins_file, user_dir, domains=None, machines=(), expected=None):
    skills, past = usage.repo_skills(root), usage.past_domains(root)
    domains_of = {n: d for n, d in skills.items() if domains is None or d in domains}
    third, loose = installed_skills(plugins_file, user_dir, own_marketplace(root))
    third_names = loose + [f"{plugin}:{name}" for plugin, name in third]
    third_calls = collections.defaultdict(list)
    born = {n: added(root, n, skills) or today for n in domains_of}
    modified = {
        n: (git_dates(root, "-1", "--", f"skills/{d}/skills/{usage.bare(n)}") or [today])[0] for n, d in domains_of.items()
    }
    calls = collections.defaultdict(list)
    deleted_calls = collections.defaultdict(list)
    reads = collections.defaultdict(list)
    by_machine = collections.defaultdict(list)
    dates_of = {"mine": calls, "third": third_calls, "deleted": deleted_calls}
    first = None
    for event in events:
        try:
            date = datetime.date.fromisoformat(event["ts"][:10])
        except ValueError:
            continue
        first = date if first is None else min(first, date)
        target = usage.owner(event["skill"], skills, past, third, loose)
        is_read = event.get("kind") == "read"
        if not target or is_read and target[0] != "mine":
            continue
        dates_of[target[0]][target[1]].append(date)
        by_machine[(event.get("machine"), target[1])].append(date)
        if is_read:
            reads[target[1]].append(date)

    names = sorted(domains_of)
    w7, w30 = period(today, 7, 0), period(today, 30, 0)
    p30 = period(today, 30, 1)
    used7 = sum(1 for n in names if count_in(calls[n], *w7))
    used30 = sum(1 for n in names if count_in(calls[n], *w30))

    def total(days, back):
        start, end = period(today, days, back)
        return sum(count_in(calls[n], start, end) for n in names)

    changes = []
    for n in names:
        before, now = count_in(calls[n], *p30), count_in(calls[n], *w30)
        if before != now:
            changes.append((abs(now - before), n, before, now))
    changes.sort(key=lambda c: (-c[0], c[1]))
    moves = [[n, str(b), str(a), f"{a - b:+d}"] for _, n, b, a in changes[:10]]

    visuals = [
        {
            "question": "Last 7 days against the 7 days before: which skills were used?",
            "html": pair(names, born, calls, today, 7),
        },
        {
            "question": "Last 30 days against the 30 days before: which skills were used?",
            "html": pair(names, born, calls, today, 30),
        },
        {
            "question": "How many calls did each period hold?",
            "bars": [
                ["Last 7 days", total(7, 0)],
                ["7 days before", total(7, 1)],
                ["Last 30 days", total(30, 0)],
                ["30 days before", total(30, 1)],
            ],
        },
        {
            "question": "Which skills changed most in 30 days?",
            "fold": True,
            "table": {"columns": ["Skill", "Before", "Now", "Change"], "rows": moves},
        },
    ]

    by_domain = collections.defaultdict(list)
    for n in names:
        by_domain[domains_of[n]].append(n)
    columns = ["", "Called", "Read", *machines, "Skill name", "Skill description", "Added", "Modified"]
    name_at = columns.index("Skill name")
    sections = []
    for domain in sorted(by_domain, key=lambda d: (-len(by_domain[d]), d)):
        members = by_domain[domain]
        use = (expected or {}).get(domain)
        excused = EXCUSES[use] if use == "rare" or use == "home" and "home" not in machines else ""
        sections.append({"name": domain, "summary": domain_summary(domain, members, calls, today) + excused})
        for days in (7, 30):
            visuals.append(
                {
                    "section": domain,
                    "question": f"Last {days} days against the {days} days before: which skills were used?",
                    "html": pair(members, born, calls, today, days),
                }
            )
        used, stale = [], []
        for n in members:
            if born[n] > w30[1]:
                continue
            kind = "Existing" if born[n] < w30[0] else "Added"
            times = count_in(calls[n], *w30)
            read = count_in(reads[n], *w30)
            row = [
                DOT[(kind, times > 0)],
                times - read,
                read,
                *(count_in(by_machine[(m, n)], *w30) for m in machines),
                usage.bare(n),
                purpose(root, domain, usage.bare(n)),
                ago(born[n], today),
                ago(modified[n], today),
            ]
            (used if times else stale).append(row)
        used.sort(key=lambda r: (-r[1], -r[2], r[name_at]))
        stale.sort(key=lambda r: (DOT_ORDER[r[0]], r[name_at]))
        if used:
            visuals.append({"section": domain, **fold("Used Skills", columns, used, {name_at})})
        if stale and not excused:
            visuals.append({"section": domain, **fold("Stale Skills", columns, stale, {name_at})})

    deleted = {n: (count_in(d, *w7), count_in(d, *w30)) for n, d in deleted_calls.items()}
    rows = sorted(([n, *counts] for n, counts in deleted.items() if counts[1]), key=lambda r: (-r[2], r[0]))
    if rows and domains is None:
        sections.append(
            {"name": "Deleted skills", "summary": "Calls to a skill or a domain that is gone. No other count includes them."}
        )
        visuals.append(
            {
                "section": "Deleted skills",
                "question": "Which deleted skills had calls in the last 30 days?",
                "html": table(["Skill", "Last 7 days", "Last 30 days"], rows, {0}),
            }
        )

    if third_names and domains is None:
        sections.append({"name": "Third party", "summary": third_summary(third_names, third_calls, today)})
        ranked = sorted(
            third_names,
            key=lambda n: (-count_in(third_calls[n], *w30), n),
        )
        rows = []
        for n in ranked:
            last7, last30 = count_in(third_calls[n], *w7), count_in(third_calls[n], *w30)
            rows.append([use_dot(last7, last30), n, last7, last30])
        visuals.append(
            {
                "section": "Third party",
                "question": "Which third party skills did you use?",
                "html": table(["", "Skill", "Last 7 days", "Last 30 days"], rows, {1}),
            }
        )

    meta = {"Skills": str(len(names))}
    if first is not None and first > p30[0]:
        meta = {"Data gap": f"No calls before {first.isoformat()}, so the 30 days before is thin", **meta}
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    run = {
        "title": "Skill use: this week and this month",
        "head": head,
        "meta": meta,
        "answer": f"You called {used7} of {len(names)} skills in the last 7 days, and {used30} in the last 30.",
        "sections": sections,
        "visuals": visuals,
    }
    return {"title": "Skill use report", "run": run}


def main():
    parser = argparse.ArgumentParser(
        description="Build the skill use report from the transcripts: pies, tables, and counts for two windows."
    )
    parser.add_argument("--projects", default=os.path.expanduser("~/.claude/projects"))
    parser.add_argument("--store", default=os.path.expanduser("~/.claude/skill-usage.jsonl"))
    parser.add_argument("--plugins", default=os.path.expanduser("~/.claude/plugins/installed_plugins.json"))
    parser.add_argument("--user-skills", default=os.path.expanduser("~/.claude/skills"))
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    parser.add_argument("--json", help="write the run JSON to this file, or - for stdout")
    parser.add_argument("--html", help="write the HTML report to this file")
    parser.add_argument("--writer", type=Path, default=DEFAULT_WRITER)
    parser.add_argument("--domains", help="keep only these domains, as a comma list. Drops the third party section.")
    parser.add_argument("--expected", type=Path, default=HERE / "expected_use.json")
    parser.add_argument("--shared", type=Path, help="join the counts of each machine through this folder")
    parser.add_argument("--machine-file", type=Path, default=Path.home() / ".claude" / "skill-usage.machine")
    args = parser.parse_args()
    if not args.json and not args.html:
        parser.error("give --json or --html")
    domains = None
    if args.domains:
        domains = set(args.domains.split(","))
        unknown = domains - set(usage.repo_skills(args.root).values())
        if unknown:
            parser.error(f"unknown domain: {', '.join(sorted(unknown))}")

    machine = args.machine_file.read_text().strip() if args.shared and args.machine_file.is_file() else ""
    if args.shared and not usage.MACHINE.fullmatch(machine):
        print(f"error: no machine name. Fix: write one word, such as work, to {args.machine_file}", file=sys.stderr)
        return 1

    events = usage.ingest(args.projects, args.store, args.today, usage.main_worktree(args.root))
    machines = ()
    if args.shared:
        events, machines = usage.join_machines(events, args.shared, machine, args.today)
    doc = build(args.root, events, args.today, args.plugins, args.user_skills, domains, machines, json.loads(args.expected.read_text()))
    text = json.dumps(doc, indent=1)
    if args.json == "-":
        print(text)
    elif args.json:
        Path(args.json).write_text(text)
    if args.html:
        with tempfile.TemporaryDirectory() as tmp:
            run_json = Path(tmp) / "run.json"
            run_json.write_text(text)
            out = Path(args.html).resolve()
            out.parent.mkdir(parents=True, exist_ok=True)
            for script, extra in ((args.writer, [str(out), str(run_json)]), (args.writer.with_name("check_report.py"), [str(out)])):
                done = subprocess.run(["python3", "-I", str(script), *extra], capture_output=True, text=True)
                if done.returncode:
                    print(done.stdout + done.stderr, file=sys.stderr)
                    return 1
                print(done.stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
