# Shared files
Files in this directory are meant to be used/shared in multiple repos.

## CODING_STANDARDS.md
This file limits comments in code to only those that are necessary to explain non-obvious invariants or external quirks.
It was inspired by Lauren Tan's Dec 2026 AI Engineer Code Summit talk, All Code Is Slop (Except Mine).
Their team cut their codebase from 65,824 comments down to 1,227. They removed 99% of comments because AI agents use them as an "escape hatch" to justify taking shortcuts instead of fixing root causes

Matt Pocock's implement and implement-spec skills call his code-review skill which looks at CODING_STANDARDS.md.
