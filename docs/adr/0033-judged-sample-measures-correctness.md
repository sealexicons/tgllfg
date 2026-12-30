<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# A judged random sample measures how often parses are right

The corpus audit counts sentences that parse, not parses that are right. So a random sample
of the parsed sentences gets a written reading, made without looking at the parse, and the
parse is compared with it. The readings are tracked in `tlbe/data/tgl/correctness/`, and a
test fails when a sentence that was parsed correctly no longer is.

This adds to [ADR-0025](0025-audit-instead-of-gold-evaluation.md), which otherwise stands:
the audit still guards coverage, and there is still no gold corpus from outside. The sample
is small and made here, so far only by a language model, so its figures are always published with
their margin of error and with who has checked them.

A second set, the unseen sentences, is never used for development, because the audit's sentences are.
Its sentences are judged by separate runs of the model, which report only counts. No gap is fixed or
noted because of one, even when that would be an easy gain.

## Considered Options

- An outside gold corpus. None exists for LFG analyses of Tagalog.
- Judging the parses directly. It is faster, but whoever sees the parse first tends to agree
  with it.
- Full f-structures as readings. They would tie the readings to the project's notation, and a
  fluent speaker couldn't check them.

## Consequences

- A figure for correctness holds for the sample's day. It has to be drawn again when the
  parser has changed a lot.
- The readings share a weakness with the parser: the same language model helps with both.
  Only fluent speakers can remove it.

Details: [measuring-correctness.md](../../tlbe/docs/measuring-correctness.md).
