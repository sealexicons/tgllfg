<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Forest search is capped, by rule and by sentence

Some sentences have more trees than can be solved. A rule can carry a `budget` limiting
the trees it yields per span, and the pipeline stops after 5,000 trees per sentence. The
rule budget targets known offenders without affecting other rules.

## Considered Options

- Only a sentence cap. It gives up before reaching valid trees that sit deep in the
  forest.

## Consequences

- A sentence can fail because of a cap and not because of the grammar. Raise
  `max_tree_iterations` before concluding that a rule is missing.

Details: `parse_text` in `tlbe/src/tgllfg/core/pipeline.py`; `Rule` in
`tlbe/src/tgllfg/cfg/grammar.py`.
