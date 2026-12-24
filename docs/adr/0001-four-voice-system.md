<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Four voices, with applicative and causative as separate features

`VOICE` takes Kroeger's four values (`AV`, `OV`, `DV`, `IV`). The finer Schachter &
Otanes "focus" types are expressed by the secondary features `APPL` and `CAUS`. Each
voice matches one primary affix slot, and the subject and object tests distinguish four
patterns, not seven or more; the finer differences are thematic.

## Considered Options

- One voice value per Schachter & Otanes focus label. Rejected because it multiplies
  voice rules for contrasts with no syntactic effect. The `voice_alias` table maps those
  labels to `(VOICE, APPL, CAUS)`, so data tagged that way can still be imported.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 4 §7.1".
