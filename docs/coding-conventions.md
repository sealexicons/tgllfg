<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Coding conventions

- **SPDX header on every tracked source file**
  (`*.{css,html,ini,js,jsx,md,py,toml,ts,tsx,yaml,yml}`): the two lines
  `Copyright (c) 2025-2026 G & R Associates LLC` /
  `SPDX-License-Identifier: MIT OR Apache-2.0` at the top, in the file type's
  comment syntax (`//` for JS / TS), after any shebang. Exempt: JSON and empty
  `__init__.py` files, which stay empty. Generators of tracked files must emit
  the header.
- **No `from __future__ import annotations`.** Python ≥ 3.14 has lazy
  annotations by default (PEP 649).
- **`__init__.py` for exports only.** Module code goes in `module/common.py` or
  `module/utils.py` and is re-exported.
- **Binary feats must be registered.** Atoms used in `[X=true]` category
  patterns must first appear in `BINARY_FEATS` (`tlbe/src/tgllfg/core/feats.py`),
  else a `ValueError` at compile time. Whenever the set changes, also update:
  - `tlbe/docs/definitions.md` — glossary entry; **source of truth** for feat
    definitions (gated by `test_every_binary_feat_documented`)
  - `tlbe/docs/feats-binary-audit.md` — binary-vs-enum classification
  - the count in `tlbe/tests/tgllfg/test_phase5n_c4_feats_audit.py`
- **Terse feature names.** `NEG_SCOPE`, not `POLARITY-WIDE-SCOPE`:
  underscore-separated, ≤ 2 segments, terse values.
- **Orthographic variants point at a canonical lemma** via the `LEMMA`
  feature — don't duplicate `LexicalEntries`. The more modern
  form is the lemma (*nandito*, with *narito* as its variant), unless there is
  a principled reason against it.
- **No half-finished implementations**, abstractions for hypothetical future
  requirements, or backwards-compatibility shims for unshipped code.
