<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Second-position clitics are reordered before parsing

Clitic pronouns and particles follow the first word whatever they belong to, so a pass
between morphology and parsing moves them to a fixed order. The grammar then needs no
rules for every place a cluster can appear.

## Considered Options

- Letting the grammar accept clitics in surface position, at the cost of many more
  rules.
- Merging fixed phrases such as *gayon din* into one token first. Guards that leave a
  clitic beside its host proved cleaner, because the grammar rules stay unchanged.

## Consequences

- When two halves of a sentence parse but the whole does not, suspect a guard in
  `clitics/placement.py` that matches too much.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 4 §7.3";
[diagnostics.md](../../tlbe/docs/diagnostics.md).
