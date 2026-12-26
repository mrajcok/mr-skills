# mr-skills

My skills for coding agents. Each one records which skills it was derived from, and at which commit.

| Skill | What it does |
| --- | --- |
| [`mr-grill-with-docs`](skills/mr-grill-with-docs/SKILL.md) | Grills a ticket, plan or idea down to agreed decisions, then records them in the glossary and ADRs |
| [`mr-to-sub-issues`](skills/mr-to-sub-issues/SKILL.md) | Splits a spec into thin vertical-slice sub-issues with blocking edges, revised over rounds until all are agreed |
| [`mr-simplify`](skills/mr-simplify/SKILL.md) | Reviews the agent's whole body of work and applies what it missed: simplifications, shared code, dead code, leftovers and shortcuts |

## Install

The skills work with Claude Code and GitHub Copilot CLI. To install them for all your projects:

```bash
npx skills add mrajcok/mr-skills --global --agent claude-code                  # Claude Code
npx skills add mrajcok/mr-skills --global --agent github-copilot               # Copilot CLI
npx skills add mrajcok/mr-skills --global --agent claude-code github-copilot   # both
```

Or copy a skill's whole folder to `~/.claude/skills/` for Claude Code, or `~/.copilot/skills/` for Copilot CLI. In a
session that is already open, Copilot CLI needs `/skills reload`.

`mr-grill-with-docs` and `mr-to-sub-issues` need Python 3 to make their pages.

## `mr-grill-with-docs`

In either agent:

```
/mr-grill-with-docs #42
```

1. The agent researches the ticket and proposes an answer for each decision.
2. The agent's reply lists the proposals, the most consequential first, each with a one-line rationale and its
   alternatives in a few words. A page shows the same proposals with the full rationale and alternatives folded away.
3. You accept proposals, choose alternatives or comment, then paste the reply that the page makes into the session. You
   can also type a short reply, such as `yes` or `3a`, or `why 3` to see the full rationale and alternatives of 3.
4. The agent proposes the next round, until nothing is open. If you change an answer, it reconsiders only the proposals
   that depend on it.
5. After you approve them, it writes the glossary terms and ADRs.

A UI that shows the page itself can start the skill with `--ui`, such as `/mr-grill-with-docs --ui #42`. The replies
then leave the rationale and alternatives to the page.

## `mr-to-sub-issues`

In either agent:

```
/mr-to-sub-issues #42
```

1. The agent reads the spec and the comments of people who work on the repo, then the code, glossary and ADRs it touches.
2. It proposes numbered sub-issues, each a thin vertical slice with what it delivers, its acceptance criteria and the
   sub-issues that block it, every sub-issue after its blockers. A page shows the same sub-issues.
3. You answer with a short reply, typed or pasted from the page. The agent revises the list over rounds until no sub-issue
   is open. Sub-issue numbers are never reused.
4. When you accept the whole list, the agent says so. Nothing is published until you reply `publish`.
5. `publish` approves the whole list and publishes the accepted sub-issues as GitHub issues, with `gh`, blockers first.
   It is refused, naming the open sub-issues, while any sub-issue is open. Dropped sub-issues are never published.

| Reply | Meaning |
| --- | --- |
| `yes` | Accept every open sub-issue |
| `yes to 4` | Accept the open sub-issues down to 4; the rest stay open |
| `3: <comment>` | Push back on 3, and accept the open ones above it |
| `3+4` | Merge sub-issues into one new sub-issue (`3+4+6` also works) |
| `split 3: <how>` | Replace 3 with new sub-issues split as you describe; `split 3` lets the agent propose the split |
| `5 blocked by 1 2` | Set exactly those blockers on 5; `5 blocked by none` clears them |
| `drop 3` | Remove 3 from the plan |
| `why 3` | Show the acceptance criteria of 3 and the reason for its blockers; `why` alone does this for every open sub-issue |
| `publish` | Approve the whole list and publish it; only when no sub-issue is open |

Running the command again for the same spec continues from the saved session, such as after a stopped publish. In a reply copied from the page, `yes to N` and `N: comment` concern sub-issue N only. Send `publish` alone.

Merging, splitting or dropping a sub-issue updates the blockers of the sub-issues it blocked, and reopens those whose meaning
changed; the next reply says which and why. A UI that shows the page itself can start the skill with `--ui`, such as
`/mr-to-sub-issues --ui #42`. The replies then show each sub-issue's number and title only.

### What `publish` does

- Each issue's body has a link to the spec, what to build and the acceptance criteria, with no file paths or code.
- Each issue becomes a sub-issue of the spec, and its blockers become GitHub's own issue dependencies. A "Blocked by"
  section is used only where GitHub doesn't offer dependencies.
- Each issue gets the ready label that the repo's `docs/agents/triage-labels.md` gives for an implementation sub-issue, or
  `ready-for-agent` when there is no such mapping.
- After the last sub-issue, the spec loses `needs-sub-issues` and keeps `spec`. It is never closed, and its text is never
  edited.
- Each issue's number is saved in `sub-issues.json` as soon as the issue exists. If publishing stops halfway, reply
  `publish` again (or run the skill again on the same spec): sub-issues that have an issue are not created again, a sub-issue
  whose issue exists but wasn't saved is found by a marker in its body, and every published sub-issue's sub-issue link,
  dependencies and label are checked and repaired.

## `mr-simplify`

In either agent, after a piece of work:

```
/mr-simplify
```

The agent rereads everything it changed in the session as one finished piece, then:

1. Applies the simplifications it missed.
2. Shares code that makes sense to share, including helpers the repo already has.
3. Removes code that is now dead.
4. Removes leftovers from earlier attempts.
5. Does the shortcuts it took properly, and asks you when doing one properly needs your decision.

It runs the tests, linters and build, then reports what it changed and what it left. To review something other than the
session's changes, name it, such as `/mr-simplify main..HEAD`.

## Lineage

Each skill has a `lineage.yml` that lists its sources: the repo, the folder, the commit it was derived from, the last
commit reviewed since, and what was taken.
A source that isn't a repo, such as a talk, has its URL instead, and is never checked.

Every Monday, a [GitHub Action](.github/workflows/lineage.yml) looks for newer commits to each source's folder, and
opens an issue labelled `lineage` for each source that has changed. To check at any time, without opening issues (needs
`gh` and PyYAML):

```bash
python3 scripts/check_lineage.py
```

To clear a `lineage` issue:

1. Read the new commits that it lists, and take what is useful into the skill, or nothing.
2. In the skill's `lineage.yml`, set that source's `reviewed` to the commit that the issue gives. If you took something,
   set `derived-from` to the same commit, and update `took` if it no longer fits.
3. Push the change, then close the issue. If `reviewed` isn't updated, the next check opens a new one.

If more commits arrive while an issue is open, the check updates that issue. If a source can't be checked, for example
because its folder has moved, the Action's run fails and its log says why: correct `repo`, `path` or `reviewed`.

The check has two limits:

- GitHub turns off scheduled Actions in a public repo after 60 days without activity. Turn it back on from the repo's
  Actions tab.
- It watches only each source's folder, so it doesn't notice a new or changed license at the top of the source's repo.

`mr-grill-with-docs` is adapted from `grilling` and `domain-modeling`, and `mr-to-sub-issues` from `to-tickets`, in
[mattpocock/skills](https://github.com/mattpocock/skills) by Matt Pocock. `mr-grill-with-docs` also builds on ideas from
[`lplan`](https://github.com/lucasmeijer/lucas-skills) by Lucas Meijer.
`mr-simplify` is adapted from the `/simplify` prompt in Lucas Meijer's talk
[Forget AGI. You're Surrounded by Low-Hanging Fruit](https://www.youtube.com/watch?v=-ZQHi-OiED0).

## License

[MIT](LICENSE). Notices for adapted material are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
