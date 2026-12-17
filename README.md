# mr-skills

My skills for coding agents. Each one records which skills it was derived from, and at which commit.

| Skill | What it does |
| --- | --- |
| [`mr-drill-with-docs`](skills/mr-drill-with-docs/SKILL.md) | Drills a ticket, plan or idea down to agreed decisions, then records them in the glossary and ADRs |

## Install

The skills work with Claude Code and GitHub Copilot CLI. To install them for all your projects:

```bash
npx skills add mrajcok/mr-skills --global --agent claude-code                  # Claude Code
npx skills add mrajcok/mr-skills --global --agent github-copilot               # Copilot CLI
npx skills add mrajcok/mr-skills --global --agent claude-code github-copilot   # both
```

Or copy a skill's whole folder to `~/.claude/skills/` for Claude Code, or `~/.copilot/skills/` for Copilot CLI. In a
session that is already open, Copilot CLI needs `/skills reload`.

`mr-drill-with-docs` needs Python 3 to make its page.

## `mr-drill-with-docs`

In either agent:

```
/mr-drill-with-docs #42
```

1. The agent researches the ticket and proposes an answer for each decision.
2. The agent's reply lists the proposals, the most consequential first, each with a one-line rationale and its
   alternatives in a few words. A page shows the same proposals with the full rationale and alternatives folded away.
3. You accept proposals, choose alternatives or comment, then paste the reply that the page makes into the session. You
   can also type a short reply, such as `yes` or `3a`, or `why 3` to see the full rationale and alternatives of 3.
4. The agent proposes the next round, until nothing is open. If you change an answer, it reconsiders only the proposals
   that depend on it.
5. After you approve them, it writes the glossary terms and ADRs.

A UI that shows the page itself can start the skill with `--ui`, such as `/mr-drill-with-docs --ui #42`. The replies
then leave the rationale and alternatives to the page.

## Lineage

Each skill has a `lineage.yml` that lists its sources: the repo, the folder, the commit it was derived from, the last
commit reviewed since, and what was taken.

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

`mr-drill-with-docs` is adapted from `grilling` and `domain-modeling` in
[mattpocock/skills](https://github.com/mattpocock/skills) by Matt Pocock, and builds on ideas from
[`lplan`](https://github.com/lucasmeijer/lucas-skills) by Lucas Meijer.

## License

[MIT](LICENSE). Notices for adapted material are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
