<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# A corpus audit guards coverage instead of gold-standard scoring

`tgllfg audit` parses about 6,000 cited sentences and compares each one's result bucket
with a checked-in baseline. Curated f-structure checks live in pytest. A planned `tgllfg
eval` command was dropped, because no gold corpus exists and these two cover the need.

## Considered Options

- `tgllfg eval` with gold parses. Worth reopening if an external gold corpus appears.

## Consequences

- The audit sees whether a sentence parses, not whether the f-structure is right. Pytest
  catches the latter, and [ADR-0033](0033-judged-sample-measures-correctness.md) adds a
  sample that measures it.
- The example sentences are tracked in git, so each must cite its source.

Details: [coverage.md](../../tlbe/docs/coverage.md).
