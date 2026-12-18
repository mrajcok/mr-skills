# Glossary and ADR rules

Adapted from `domain-modeling` in [mattpocock/skills](https://github.com/mattpocock/skills) (MIT, see `THIRD-PARTY-NOTICES.md` at the root of this skill's repo).

If the repo has its own rules for these files, follow those instead.

## Where they go

- One context, which is most repos: `GLOSSARY.md` at the root and `docs/adr/`.
- Several contexts: `GLOSSARY-MAP.md` at the root says where each one's `GLOSSARY.md` is. Decisions that affect them all go in the root `docs/adr/`; the others go in the context's own `docs/adr/`.

Create a file or folder only when there is something to put in it.

## Glossary

```md
**Order**:
A **Customer**'s request to buy one or more products.
_Avoid_: Purchase, transaction
```

- Choose one word for each concept, and list the rejected ones under `_Avoid_`.
- Say what the thing is, in one or two sentences. Leave out how it is implemented.
- Bold other glossary terms inside a definition.
- Include only terms that mean something particular in this project, not general programming words.

## ADRs

Write one only if all three are true:

1. **Hard to reverse:** changing it later has a real cost.
2. **Surprising:** a future reader would wonder why it was done this way.
3. **A real trade-off:** there were sensible alternatives.

A grilling produces many decisions and few ADRs. The rest belong in the spec.

Name it `docs/adr/NNNN-short-title.md`, numbered one above the highest there:

```md
# Short title of the decision

One to three sentences: the situation, the decision and the reason.
```

Add `## Considered Options` if the rejected alternatives are worth remembering; the grilling's alternatives are a good source. Add `## Consequences` if there are effects that a reader wouldn't expect.

If a decision replaces an older ADR, write the new one, list the old approach under its considered options, and delete the old file.
