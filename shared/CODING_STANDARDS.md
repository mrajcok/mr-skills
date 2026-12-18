## Code Comments & Workarounds

- Write self-documenting code through clear naming, types, and module boundaries. Do not add inline comments explaining what the code does, restating types, or narrating implementation steps.
- **Never write "excuse" comments.** Do not justify a hack, shortcut, timer, type assertion (`as any`), or temporary workaround with a comment (e.g., `// simplified for now`, `// workaround for...`, `// ensure state settles`). Fix the root cause or stop and surface the blocker.
- Only add a comment for three strict exceptions:
  1. External quirks: a brief link to an upstream browser or library bug that cannot be expressed in code.
  2. Non-obvious invariants: a real constraint that the code cannot express and that would surprise a reader. Examples: why a threshold contradicts standard intuition, or why a test must not call `t.Parallel()` because it shares process-wide state or a Docker daemon. State the constraint in one line. If the constraint is easy to remove, remove it instead of commenting on it. A comment that excuses a workaround is still banned.
  3. ADR pointers: a single-line reference to an Architecture Decision Record (e.g., `// See docs/adr/004-sync-model.md`).
- Enforce rules via lint, not prose. Whenever a workaround or anti-pattern is caught in review, add a lint rule with an actionable error message rather than leaving a warning comment.
