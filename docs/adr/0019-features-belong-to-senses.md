<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Lexical features belong to a sense, not a lemma

*Kuwarto* means "room" and "quarter (of an hour)", with different features. Each lemma
has one or more `lemma_sense` rows that carry the features, lexical entries point at a
sense, and the analyzer produces one root per sense.

## Considered Options

- A feature column on `lemma`, which cannot represent the second sense.

Details: [lexicon.md](../../tlbe/docs/lexicon.md).
