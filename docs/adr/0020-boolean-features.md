<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Yes/no features are Python booleans listed in one catalogue

Binary features were once the strings `"YES"` and `"NO"`, which unquoted YAML silently
turned into booleans that some constraints never matched. They are now `bool`
everywhere, and `BINARY_FEATS` lists them.

## Considered Options

- Keeping the strings and quoting them carefully. This had already failed more than
  once.

## Consequences

- A new binary feature must be added to `BINARY_FEATS` before `[FEAT]` works in a rule,
  and documented in `definitions.md`, which a test enforces.

Details: [feats-binary-audit.md](../../tlbe/docs/feats-binary-audit.md);
[definitions.md](../../tlbe/docs/definitions.md).
