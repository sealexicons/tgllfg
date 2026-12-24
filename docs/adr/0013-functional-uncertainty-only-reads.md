<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Functional uncertainty finds structure but never creates it

Path patterns such as `XCOMP*` may appear on the right of an equation, where they locate
existing nodes. The shortest match wins. A pattern on the left of a defining equation is
not supported, because the unifier would have to invent an unbounded number of nodes.

## Considered Options

- Set complement in paths, `(GF-COMP)`. The syntax tree could be extended, but the
  grammar audit found no Tagalog construction that needs it.

## Consequences

- Equations run parent first, so a target may not exist yet. Such an equation is queued
  and retried after the others.
- A pattern on the left currently gives a non-blocking `deferred` diagnostic, so the
  mistake is easy to miss.

Details: [fu-evaluation.md](../../tlbe/docs/fu-evaluation.md);
[fu-extension-audit.md](../../tlbe/docs/fu-extension-audit.md) §B.
