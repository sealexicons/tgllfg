<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Judged and unseen sentences

[measuring-correctness.md](../../../docs/measuring-correctness.md) explains these files.

| File | Content |
| --- | --- |
| `audit-sample.jsonl` | 200 audit sentences with their correct readings |
| `review-choices.jsonl` | the English meanings that fluent speakers choose from, for the same sentences: [speaker-review.md](../../../docs/speaker-review.md) |
| `speaker-answers.jsonl` | what the speakers answered. Not there until somebody has |
| `unseen.jsonl` | 600 sentences that were never used for development |
| `unseen-judgements.jsonl` | the correct readings of those that parsed |

**Don't open the two `unseen` files while working on the parser**, and don't search this folder
with `grep`. `tgllfg audit unseen` prints the counts without showing a sentence.

## Where the unseen sentences are from

They aren't covered by the project's licence, but by those of their sources:

- `tatoeba`: [Tatoeba](https://tatoeba.org), [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).
  `locator` is the sentence's number (`https://tatoeba.org/sentences/show/<number>`) and `writer` its
  author. The same goes for the English translation. Downloaded on 2026-12-30.
- `global-voices`: [Global Voices](https://globalvoices.org),
  [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), from the
  [OPUS](https://opus.nlpl.eu) collection, v2018q4 (J. Tiedemann, 2012, *Parallel Data, Tools and
  Interfaces in OPUS*, LREC). `locator` starts with the article's year, month and name.

The sentences are unchanged.
