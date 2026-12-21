#!/usr/bin/env python3
"""Report lineage sources that have changed since they were last reviewed.

Reads skills/*/lineage.yml, and asks GitHub for commits to each source's folder after its "reviewed" commit.

Usage: python3 scripts/check_lineage.py            only report
       python3 scripts/check_lineage.py --issues   also open or update an issue for each changed source

Needs PyYAML and a logged-in gh.
"""

import json
import pathlib
import subprocess
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
LABEL = "lineage"


class CheckError(Exception):
    pass


def gh(*args, stdin=None):
    done = subprocess.run(["gh", *args], input=stdin, capture_output=True, text=True, cwd=ROOT)
    if done.returncode != 0:
        raise CheckError(f"gh {' '.join(args[:2])}: {done.stderr.strip()}")
    return done.stdout


def commits_since(repo, path, reviewed):
    """Return the commits to the folder after the reviewed one, newest first."""
    found = []
    page = 1
    while True:
        batch = json.loads(gh("api", "--method", "GET", f"repos/{repo}/commits",
                              "-f", f"path={path}", "-F", "per_page=100", "-F", f"page={page}"))
        for commit in batch:
            if commit["sha"] == reviewed:
                return found
            found.append(commit)
        if len(batch) < 100:
            raise CheckError(f"{repo} has no commit {reviewed} to {path}. Check \"repo\", \"path\" and \"reviewed\"")
        page += 1


def describe(skill, source, commits):
    """Return the issue's title and body."""
    repo, path, reviewed = source["repo"], source["path"], source["reviewed"]
    lines = [
        f"`{path}` in [{repo}](https://github.com/{repo}) has changed since it was last reviewed for `{skill}`.",
        "",
    ]
    for commit in commits:
        # The message is someone else's text. As code, its @names and #numbers don't notify or link to anyone.
        subject = (commit["commit"]["message"].splitlines() or [""])[0].replace("`", "'") or "(no message)"
        date = commit["commit"]["committer"]["date"][:10]
        url = f"https://github.com/{repo}/commit/{commit['sha']}"
        lines.append(f"- {date} [{commit['sha'][:7]}]({url}) `{subject}`")
    lines += [
        "",
        f"What `{skill}` took from it: {source['took'].strip()}",
        "",
        f"Its license when last reviewed: {source['license']}.",
        "",
        "To finish:",
        "",
        "1. Take what is useful, or nothing. If you take something, set `derived-from` to the commit below too.",
        f"2. Set `reviewed` for `{source['name']}` in `skills/{skill}/lineage.yml` to `{commits[0]['sha']}`.",
        "3. Close this issue. If `reviewed` isn't updated, the next check opens a new one.",
        "",
        f"Last reviewed: `{reviewed}`",
    ]
    return f"Lineage: {source['name']} has changed ({skill})", "\n".join(lines) + "\n"


def report(title, body, open_issues):
    existing = open_issues.get(title)
    if existing is None:
        print("  " + gh("issue", "create", "--title", title, "--label", LABEL, "--body-file", "-", stdin=body).strip())
    elif existing["body"].replace("\r\n", "\n").strip() != body.strip():
        gh("issue", "edit", str(existing["number"]), "--body-file", "-", stdin=body)
        print(f"  updated #{existing['number']}")
    else:
        print(f"  #{existing['number']} already says so")


def main():
    if sys.argv[1:] not in ([], ["--issues"]):
        sys.exit((__doc__ or "").strip())
    make_issues = bool(sys.argv[1:])
    open_issues = {}
    if make_issues:
        gh("label", "create", LABEL, "--force", "--color", "5319e7",
           "--description", "A skill's source has changed")
        listed = json.loads(gh("issue", "list", "--state", "open", "--label", LABEL, "--limit", "1000",
                               "--json", "number,title,body"))
        open_issues = {issue["title"]: issue for issue in listed}

    failed = False
    for file in sorted(ROOT.glob("skills/*/lineage.yml")):
        skill = file.parent.name
        for source in yaml.safe_load(file.read_text(encoding="utf-8"))["sources"]:
            if "repo" not in source:
                print(f"{skill}: {source['name']}: not a repo, not checked")
                continue
            # One source that can't be checked must not hide news about the others.
            try:
                commits = commits_since(source["repo"], source["path"], source["reviewed"])
                print(f"{skill}: {source['name']}: {len(commits)} new")
                if commits and make_issues:
                    report(*describe(skill, source, commits), open_issues)
            except CheckError as err:
                failed = True
                print(f"{skill}: {source['name']}: {err}", file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
