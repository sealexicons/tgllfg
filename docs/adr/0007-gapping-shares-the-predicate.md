<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Gapped clauses share the first clause's predicate

In "Maria ate rice and Juan bread", the second conjunct is an f-structure whose `PRED`,
voice, aspect and mood are shared with the verb of the first. The matrix is marked
`GAPPING`.

## Considered Options

- Empty verb categories. Rejected because the grammar has no other empty categories.
- A small-clause category for the verbless conjunct. Rejected because nothing else needs
  it.

## Consequences

- Rules are written per clause frame, so each new gapped frame needs a new rule.
  Object-only, mixed-voice and adjunct-only gapping are not covered.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 5n.C.2
Commit 4".
