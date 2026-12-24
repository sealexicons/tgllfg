<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Morphology is a Python rule cascade, not a finite-state transducer

Paradigm cells in YAML list affix operations, and named Python functions apply the sound
changes. The original plan preferred `pynini`/OpenFst, but the cascade reached the
needed coverage without a dependency that is awkward to install on macOS.

## Considered Options

- `pynini`/OpenFst: more expressive and composable.

## Consequences

- Analysis is a lookup in an index of generated forms, so a form no paradigm generates
  is an unknown word.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 2
morphology".
