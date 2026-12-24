<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# A noun phrase shares one f-structure with its case marker and noun

Simple noun-phrase rules use `(↑) = ↓1` and `(↑) = ↓2`, so every feature of the noun is
visible on the phrase. Copying features one at a time shares only the features that
someone thought to list.

## Considered Options

- One equation per copied feature. Still used where only particular features should
  rise. It used to leave an empty value for each feature that the source lacked; since
  #267 it copies nothing in that case.

## Consequences

- Noun-level modifier rules need a tag such as `N_RC` that the simple rules reject;
  otherwise the same modifier parses twice.
- Noun modifiers live in `ADJ-MOD`, because `ADJ` already holds clause-level adjuncts.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 6.G".
