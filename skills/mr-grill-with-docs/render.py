#!/usr/bin/env python3
"""Check a grill.json and write grill.html beside it.

Usage: python3 render.py <path to grill.json>
"""

import json
import pathlib
import shutil
import subprocess
import sys

STATUSES = ("open", "decided", "dropped")


def problems(grill):
    """Return what is wrong with the grilling, as a list of messages."""
    if not isinstance(grill, dict):
        return ["the file must hold a JSON object"]
    found = []
    for key, kind in (("title", str), ("round", int), ("proposals", list)):
        if not isinstance(grill.get(key), kind):
            found.append(f'"{key}" is missing or has the wrong type')
    if found:
        return found

    needs = {}
    for place, p in enumerate(grill["proposals"], 1):
        if not isinstance(p, dict) or type(p.get("id")) is not int:
            found.append(f'proposal at position {place}: "id" must be a number')
            continue
        name = f"proposal {p['id']}"
        if p["id"] in needs:
            found.append(f"{name}: the number is used twice")
        for key in ("title", "proposal", "rationale"):
            if not isinstance(p.get(key), str) or not p[key].strip():
                found.append(f'{name}: "{key}" is missing')
        if p.get("status") not in STATUSES:
            found.append(f'{name}: "status" must be one of {", ".join(STATUSES)}')
        alternatives = p.get("alternatives", [])
        if not isinstance(alternatives, list) or not all(
            isinstance(a, dict) and isinstance(a.get("key"), str) and isinstance(a.get("text"), str)
            for a in alternatives
        ):
            found.append(f'{name}: each alternative needs a "key" and a "text"')
        depends_on = p.get("depends_on", [])
        if not isinstance(depends_on, list) or not all(type(d) is int for d in depends_on):
            found.append(f'{name}: "depends_on" must be a list of numbers')
            depends_on = []
        needs[p["id"]] = depends_on

    for number, depends_on in needs.items():
        for other in depends_on:
            if other not in needs:
                found.append(f"proposal {number}: depends on {other}, which doesn't exist")

    # Take away proposals whose dependencies are all gone; what stays is in, or behind, a circle.
    left = {n: {d for d in ds if d in needs} for n, ds in needs.items()}
    while True:
        free = [n for n, ds in left.items() if not ds & left.keys()]
        if not free:
            break
        for n in free:
            del left[n]
    if left:
        found.append(f"proposals depend on each other in a circle, among {sorted(left)}")
    return found


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip())
    source = pathlib.Path(sys.argv[1]).expanduser().resolve()
    try:
        grill = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        sys.exit(f"Can't read {source}: {err}")
    found = problems(grill)
    if found:
        sys.exit(f"{source} has problems:\n" + "\n".join(f"- {f}" for f in found))

    # "<" is escaped so that no text in the grilling can end the script element.
    data = json.dumps(grill).replace("<", "\\u003c")
    template = pathlib.Path(__file__).resolve().with_name("page.html").read_text(encoding="utf-8")
    page = source.with_suffix(".html")
    page.write_text(template.replace("__GRILL__", data, 1), encoding="utf-8")

    print(page)
    if shutil.which("wslpath"):
        windows = subprocess.run(["wslpath", "-w", str(page)], capture_output=True, text=True)
        if windows.returncode == 0:
            print("From Windows:", windows.stdout.strip())


if __name__ == "__main__":
    main()
