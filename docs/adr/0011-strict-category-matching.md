<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# A category matches only if it carries every feature the rule asks for

`NP[CASE=NOM]` matches only a phrase that has `CASE=NOM`. The earlier matcher accepted a
phrase that did not mention the feature and left constraints to reject it later, which
filled the chart with doomed edges. The change roughly halved fast-test time.

## Considered Options

- Keeping the permissive matcher and adding constraining equations to each rule that
  leaked.

## Consequences

- A rule that sets a feature by equation must also state it on its left-hand side.
  Otherwise no parent asking for that feature will match.

Details: [coverage.md](../../tlbe/docs/coverage.md); `matches` in
`tlbe/src/tgllfg/cfg/compile.py`.
