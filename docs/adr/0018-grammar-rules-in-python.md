<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Grammar rules are Python code, not data

The lexicon is data, but the grammar stays in `cfg/*.py`. Rules carry equations and
budgets, and loops generate many of their variants, so a data format would need its own
language and would lose type checking and refactoring.

## Considered Options

- YAML rules with a database model. Worth reopening if something needs it, such as
  versioned grammars, or an inspector that queries rules.

## Consequences

- The readable reference, `tlbe/docs/grammar.md`, is generated and checked by a test.

Details: [grammar.md](../../tlbe/docs/grammar.md).
