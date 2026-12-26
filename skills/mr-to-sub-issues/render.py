#!/usr/bin/env python3
"""Check a sub-issues.json and write sub-issues.html beside it.

Usage: python3 render.py <path to sub-issues.json>
"""

import json
import pathlib
import shutil
import subprocess
import sys

STATUSES = ("open", "accepted", "dropped")


def problems(plan):
    """Return what is wrong with the plan, as a list of messages."""
    if not isinstance(plan, dict):
        return ["the file must hold a JSON object"]
    found = []
    for key, kind in (("title", str), ("source", str), ("round", int), ("summary", str), ("sub_issues", list)):
        if not isinstance(plan.get(key), kind) or (kind is int and isinstance(plan[key], bool)):
            found.append(f'"{key}" is missing or has the wrong type')
    if found:
        return found

    by_id = {}
    for place, t in enumerate(plan["sub_issues"], 1):
        if not isinstance(t, dict) or type(t.get("id")) is not int:
            found.append(f'sub-issue at position {place}: "id" must be a number')
            continue
        name = f"sub-issue {t['id']}"
        if t["id"] in by_id:
            found.append(f"{name}: the number is used twice")
            continue
        by_id[t["id"]] = t
        status = t.get("status")
        if status not in STATUSES:
            found.append(f'{name}: "status" must be one of {", ".join(STATUSES)}')
        if status != "dropped":
            for key in ("title", "delivers"):
                if not isinstance(t.get(key), str) or not t[key].strip():
                    found.append(f'{name}: "{key}" is missing')
        for key in ("title", "delivers", "answer"):
            if key in t and not isinstance(t[key], str):
                found.append(f'{name}: "{key}" must be text')
        if status != "dropped":
            criteria = t.get("criteria")
            if not isinstance(criteria, list) or not all(isinstance(c, str) for c in criteria):
                found.append(f'{name}: "criteria" must be a list of text')
            blockers = t.get("blocked_by")
            if not isinstance(blockers, list) or not all(type(b) is int for b in blockers):
                found.append(f'{name}: "blocked_by" must be a list of numbers')
                t = dict(t, blocked_by=[])
                by_id[t["id"]] = t
        issue = t.get("issue", "")
        if issue != "" and (type(issue) is not int or issue <= 0):
            found.append(f'{name}: "issue" must be empty or an issue number')
        elif issue != "" and status != "accepted":
            found.append(f"{name}: has an issue number but isn't accepted")

    live = {n: t for n, t in by_id.items() if t.get("status") != "dropped"}
    for n, t in live.items():
        for b in t["blocked_by"]:
            if b == n:
                found.append(f"sub-issue {n}: is blocked by itself")
            elif b not in by_id:
                found.append(f"sub-issue {n}: blocked by {b}, which doesn't exist")
            elif b not in live:
                found.append(f"sub-issue {n}: blocked by {b}, which is dropped")

    # Take away sub-issues whose blockers are all gone; what stays is in, or behind, a circle.
    left = {n: {b for b in t["blocked_by"] if b in live and b != n} for n, t in live.items()}
    while True:
        free = [n for n, bs in left.items() if not bs & left.keys()]
        if not free:
            break
        for n in free:
            del left[n]
    if left:
        found.append(f"sub-issues block each other in a circle, among {sorted(left)}")
    return found


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip())
    source = pathlib.Path(sys.argv[1]).expanduser().resolve()
    try:
        plan = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        sys.exit(f"Can't read {source}: {err}")
    found = problems(plan)
    if found:
        sys.exit(f"{source} has problems:\n" + "\n".join(f"- {f}" for f in found))

    # "<" is escaped so that no text in the plan can end the script element.
    data = json.dumps(plan).replace("<", "\\u003c")
    template = pathlib.Path(__file__).resolve().with_name("page.html").read_text(encoding="utf-8")
    page = source.with_suffix(".html")
    page.write_text(template.replace("__SUB_ISSUES__", data, 1), encoding="utf-8")

    print(page)
    if shutil.which("wslpath"):
        windows = subprocess.run(["wslpath", "-w", str(page)], capture_output=True, text=True)
        if windows.returncode == 0:
            print("From Windows:", windows.stdout.strip())


if __name__ == "__main__":
    main()
