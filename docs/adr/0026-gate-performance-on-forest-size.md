<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# CI gates performance on forest size, not time

Shared CI machines make timings unreliable, so the gate compares the number of trees for
a fixed set of sentences with a baseline. The count is the same on every machine and
rises when a rule overgenerates. Timings are still reported by `tgllfg bench`.

## Considered Options

- A wall-time threshold.

## Consequences

- A slowdown that leaves the tree count unchanged passes CI.

Details: `tlbe/src/tgllfg/bench/runner.py`.
