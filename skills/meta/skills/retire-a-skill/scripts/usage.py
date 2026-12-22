#!/usr/bin/env python3
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[5]
COMMAND = re.compile(r"<command-name>/?([^<\s]+)</command-name>")
READ_BY_PATH = re.compile(r"/((?:persona|principle)-[^/]+)/SKILL\.md$")
SKILL_FILE = re.compile(r"(?:^|/)(?:skills/([^/]+)|([^/]+)/\d[^/]*)/skills/([\w-]+)/SKILL\.md$")
PRINTED = re.compile(r"^\s*(?:cat|head|sed(?!.*\s(?:-[A-Za-z]*i|--in-place)))\s")
REDIRECT = re.compile(r">>?\s*\S+")
SKILL_PATH = re.compile(r"[^\s'\"<>=()]+/SKILL\.md\b")
MACHINE = re.compile(r"[\w-]+")
KEEP_DAYS = 90
COLUMNS = ["skill", "domain", "cur", "prev", "all", "typed", "model", "read", "last_used", "idle_days"]


def bare(name):
    return name.split(":")[-1]


def recent(event, today):
    try:
        date = datetime.date.fromisoformat(event["ts"][:10])
    except (KeyError, TypeError, ValueError):
        return False
    return (today - date).days <= KEEP_DAYS


def skill_file(path):
    """Names the skill that a SKILL.md path belongs to, as domain:name, or None."""
    match = SKILL_FILE.search(os.path.normpath(path))
    return f"{match[1] or match[2]}:{match[3]}" if match else None


def printed_skills(command):
    parts = [part for part in re.split(r"[;&|\n]+", command) if PRINTED.match(part)]
    return {skill for part in parts for path in SKILL_PATH.findall(REDIRECT.sub("", part)) if (skill := skill_file(path))}


def main_worktree(root):
    out = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True
    ).stdout.strip()
    return os.path.dirname(out) if out else os.path.realpath(root)


def works_in(cwd, repo):
    return bool(repo) and isinstance(cwd, str) and (cwd == repo or cwd.startswith((f"{repo}/", f"{repo}.")))


def events_in(record, repo=None):
    message = record.get("message")
    ts = record.get("timestamp")
    if not isinstance(message, dict) or not ts:
        return
    content = message.get("content")
    session = record.get("sessionId", "")
    edits_skills = works_in(record.get("cwd"), repo)
    if isinstance(content, str):
        match = COMMAND.search(content)
        if match and record.get("uuid"):
            yield {"id": record["uuid"], "ts": ts, "session": session, "skill": match.group(1), "kind": "typed"}
    elif isinstance(content, list):
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use" and block.get("name") == "Skill":
                skill = (block.get("input") or {}).get("skill")
                if skill and block.get("id"):
                    yield {"id": block["id"], "ts": ts, "session": session, "skill": skill, "kind": "model"}
            elif block.get("type") == "tool_use" and block.get("name") == "Read":
                path = (block.get("input") or {}).get("file_path")
                if not isinstance(path, str) or not block.get("id"):
                    continue
                match = READ_BY_PATH.search(path)
                skill = match.group(1) if match else None if edits_skills else skill_file(path)
                if skill:
                    yield {"id": block["id"], "ts": ts, "session": session, "skill": skill, "kind": "read"}
            elif block.get("type") == "tool_use" and block.get("name") == "Bash" and not edits_skills:
                command = (block.get("input") or {}).get("command")
                if isinstance(command, str) and block.get("id"):
                    for skill in sorted(printed_skills(command)):
                        yield {"id": f"{block['id']}:{skill}", "ts": ts, "session": session, "skill": skill, "kind": "read"}


def read_store(path):
    events = []
    try:
        with open(path) as f:
            for line in f:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if isinstance(event, dict) and isinstance(event.get("id"), str) and isinstance(event.get("skill"), str):
                    events.append(event)
    except OSError:
        pass
    return events


def ingest(projects, store, today, repo=None):
    stored = read_store(store)
    events = [e for e in stored if recent(e, today)]
    seen = {e["id"] for e in events}
    fresh = []
    for path in sorted(Path(projects).rglob("*.jsonl")):
        try:
            with open(path, errors="ignore") as f:
                for line in f:
                    if '"Skill"' not in line and "command-name" not in line and "SKILL.md" not in line:
                        continue
                    try:
                        record = json.loads(line)
                    except ValueError:
                        continue
                    for event in events_in(record, repo):
                        if event["id"] not in seen and recent(event, today):
                            seen.add(event["id"])
                            fresh.append(event)
        except OSError:
            continue
    if fresh or len(events) != len(stored):
        write_events(store, events + fresh)
    return events + fresh


def write_events(path, events):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w") as f:
        for event in events:
            f.write(json.dumps(event) + "\n")
    os.replace(tmp, path)


def join_machines(events, folder, machine, today):
    """Writes this machine's events to the shared folder, with no session ID, and returns the events of every machine."""
    folder = Path(folder)
    write_events(folder / f"{machine}.jsonl", [{k: e.get(k) for k in ("id", "ts", "skill", "kind")} for e in events])
    joined = [{**e, "machine": machine} for e in events]
    machines = {machine}
    seen = {e["id"] for e in events}
    for path in sorted(folder.glob("*.jsonl")):
        if path.stem == machine or not MACHINE.fullmatch(path.stem):
            continue
        machines.add(path.stem)
        for event in read_store(path):
            if event["id"] not in seen and recent(event, today):
                seen.add(event["id"])
                joined.append({**event, "machine": path.stem})
    return joined, sorted(machines)


def repo_skills(root):
    skills = {}
    for skill_md in sorted(Path(root).glob("skills/*/skills/*/SKILL.md")):
        domain = skill_md.parents[2].name
        skills[f"{domain}:{skill_md.parent.name}"] = domain
    return skills


def past_domains(root):
    out = subprocess.run(
        ["git", "-C", str(root), "log", "--format=", "--name-only", "--", "*.claude-plugin/plugin.json"],
        capture_output=True,
        text=True,
    ).stdout
    return {Path(line).parts[-3] for line in out.splitlines() if len(Path(line).parts) >= 3}


def owner(skill, skills, past=frozenset(), third=(), loose=()):
    """Names the skill that a call counts for: mine, third party, deleted, or None."""
    domain, _, name = skill.rpartition(":")
    holders = [key for key in skills if bare(key) == name]
    live = [key for key in holders if skills[key] != "deprecated"]
    if domain:
        if (domain, name) in third:
            return "third", skill
        if skill in skills:
            return "mine", skill
        if domain in skills.values():
            if f"deprecated:{name}" in skills:
                return "mine", f"deprecated:{name}"
            return ("mine", holders[0]) if len(holders) == 1 else ("deleted", skill)
        return ("deleted", skill) if domain in past else None
    if name in loose:
        return "third", name
    if holders:
        return "mine", (live or holders)[0]
    owners = [key for key in third if key[1] == name]
    return ("third", ":".join(owners[0])) if len(owners) == 1 else None


def build_rows(skills, events, today, days, past=frozenset()):
    stats = {name: {"cur": 0, "prev": 0, "all": 0, "typed": 0, "model": 0, "read": 0, "last": None} for name in skills}
    for event in events:
        target = owner(event["skill"], skills, past)
        if not target or target[0] != "mine":
            continue
        try:
            date = datetime.date.fromisoformat(event["ts"][:10])
        except ValueError:
            continue
        age = (today - date).days
        s = stats[target[1]]
        s["all"] += 1
        s[event["kind"]] += 1
        if 0 <= age < days:
            s["cur"] += 1
        elif days <= age < 2 * days:
            s["prev"] += 1
        if s["last"] is None or date > s["last"]:
            s["last"] = date
    rows = []
    for name, s in stats.items():
        last = s["last"]
        rows.append(
            [
                bare(name),
                skills[name],
                s["cur"],
                s["prev"],
                s["all"],
                s["typed"],
                s["model"],
                s["read"],
                last.isoformat() if last else "-",
                (today - last).days if last else "-",
            ]
        )
    rows.sort(key=lambda r: (r[2], r[4], r[0], r[1]))
    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Count skill use from Claude Code transcripts. Keeps a store of the last 90 days, so history outlives transcript cleanup."
    )
    parser.add_argument("--projects", default=os.path.expanduser("~/.claude/projects"))
    parser.add_argument("--store", default=os.path.expanduser("~/.claude/skill-usage.jsonl"))
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    args = parser.parse_args()

    events = ingest(args.projects, args.store, args.today, main_worktree(args.root))
    rows = build_rows(repo_skills(args.root), events, args.today, args.days, past_domains(args.root))
    print("\t".join(COLUMNS))
    for row in rows:
        print("\t".join(str(c) for c in row))
    return 0


if __name__ == "__main__":
    sys.exit(main())
