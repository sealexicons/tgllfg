<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# A coordinate structure is a new f-structure without a predicate

Coordination builds a fresh f-structure holding a `CONJUNCTS` set and a `COORD` value.
No conjunct is the head and the whole has no `PRED`. Coordinators are particles that
supply `COORD`, which keeps noun-phrase and clause coordination uniform.

## Considered Options

- Treating the first conjunct as the head, or giving coordinators a predicate of their
  own.

## Consequences

- Anything that expects a `PRED` on the matrix must handle its absence. Mapping returns
  an empty a-structure for these clauses.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 5k".
