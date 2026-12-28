<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# YAML holds the lexicon; PostgreSQL is an optional copy

Language data is edited as YAML in `tlbe/data/tgl/` and seeded into PostgreSQL. The
parser reads YAML unless `TGLLFG_LEX_BACKEND=db`, and it always works from memory.
Reviewable diffs and a parser that runs without a database mattered more than live
editing. The database serves fuzzy search and the API.

## Considered Options

- PostgreSQL as the source of truth, as first planned.

## Consequences

- The `db` setting covers roots, names, particles, pronouns, paradigms and the argument
  frames in `data/tgl/lexicon/`. Clitic order and multiword expressions always load from
  YAML.

Details: [lexicon.md](../../tlbe/docs/lexicon.md);
[lex-yaml-schema.md](../../tlbe/docs/lex-yaml-schema.md).
