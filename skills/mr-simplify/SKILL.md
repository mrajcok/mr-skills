---
name: mr-simplify
description: Review your whole body of work, then apply what it missed - simplifications, shared code, dead code removal, leftovers from earlier attempts, and shortcuts done properly.
disable-model-invocation: true
---

# Simplify

Review your **body of work** as one finished piece, the way a reviewer would see it, rather than as the steps that built it. Then make it as simple as it can be.

The body of work is every change you made in this session. If the skill's arguments name a scope instead (a branch, a commit range, files), use that. If your own changes are unclear, such as after the conversation was summarized, use the current branch's diff against its merge-base with the default branch, plus uncommitted changes, and tell the user that is the scope you took.

## 1. Read it whole

Read every changed file in full, in its final state, not only the changed hunks. Read too the code your changes call and the code that calls them, and the repo's coding standards if it has any (such as `CODING_STANDARDS.md`).

## 2. Find

Check every changed file for each of these:

- **Missed simplifications**, including abstractions with a single user.
- **Code to share**: work done in more than one place, including helpers the repo already has. Share it when the copies would change together.
- **Dead code** nothing reaches now.
- **Leftovers** from dropped approaches: unused helpers and files, old names that survived a rename, comments and docs describing an earlier design.
- **Shortcuts**: swallowed errors, casts and suppressions that silence the type checker or linter, sleeps or retries that hide a race, fixes that treat a symptom.

## 3. Apply

Fix everything you found: simplify, share, delete, and do each shortcut properly. Behavior stays the same, except where a shortcut made it wrong.

When a proper fix needs a decision that is the user's to make, or is far larger than the shortcut it replaces, leave it and ask the user.

Then run the project's tests, linters and build. Done when they pass, or fail only as they did before your fixes, which you report.

## 4. Report

Tell the user what you changed, and what you left and why.
