<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Hyphens after *mag-*, *nag-* and *pag-* are significant

Before a vowel, prefixes in the *mag-* family are recognized only with a hyphen. Without
that rule, *mag-alit* "quarrel" and *magalit* (from *galit* "anger") are the same word.
The *maka-* family is accepted both ways, because the reference grammars vary.

## Considered Options

- Ignoring hyphens for every prefix, as before Phase 10.Y.

## Consequences

- Unhyphenated input such as *magaral* is an unknown word.

Details: module docstring of `tlbe/src/tgllfg/morph/prefix_policy.py`.
