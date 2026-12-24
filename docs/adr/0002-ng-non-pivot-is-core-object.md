<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# The *ng*-marked non-pivot is a core object, not an oblique agent

In non-actor voices the *ang*-phrase is always `SUBJ`, and the *ng*-marked argument is a
typed object: `OBJ-AGENT`, `OBJ-CAUSER` or `OBJ-PATIENT`. Subject tests pick out the
*ang*-phrase in every voice, so these clauses are not passives, and the *ng*-phrase
behaves like a core argument.

## Considered Options

- `OBL-AG`, the older "passive" analysis. It was in the first drafts and was removed.
- Bare `OBJ` in every voice. Used until Phase 5b, when typed objects brought the grammar
  into line with the mapping theory (ADR-0014). Actor voice keeps bare `OBJ`.

## Consequences

- Rules that refer to the actor must name a different function in each voice (see
  ADR-0008).

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), first entry.
