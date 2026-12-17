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
2. A page shows the proposals, the most consequential first, with the rationale and alternatives folded away.
3. You accept proposals, choose alternatives or comment, then paste the reply that the page makes into the session. You
   can also type a short reply, such as `yes` or `3a`.
4. The agent proposes the next round, until nothing is open. If you change an answer, it reconsiders only the proposals
   that depend on it.
5. After you approve them, it writes the glossary terms and ADRs.

## Lineage

Each skill has a `lineage.yml` that lists its sources: the repo, the folder, the commit it was derived from, the last
commit reviewed since, and what was taken.

`mr-drill-with-docs` is adapted from `grilling` and `domain-modeling` in
[mattpocock/skills](https://github.com/mattpocock/skills) by Matt Pocock, and builds on ideas from
[`lplan`](https://github.com/lucasmeijer/lucas-skills) by Lucas Meijer.

## License

[MIT](LICENSE). Notices for adapted material are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
