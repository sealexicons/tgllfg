<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# A failed unification leaves the graph unchanged

`FGraph.unify` either succeeds or restores the previous state, using a journal of undo
entries. Functional uncertainty tries many alternatives, so taking a snapshot has to be
cheap.

## Considered Options

- Copying the whole graph per snapshot. Built first, and slowed the test suite by 6.4%,
  against 3.3% for the journal.

## Consequences

- Every new mutation of the graph must record an undo entry, and paths are not
  compressed while a snapshot is open.

Details: module docstring of `tlbe/src/tgllfg/fstruct/graph.py`.
