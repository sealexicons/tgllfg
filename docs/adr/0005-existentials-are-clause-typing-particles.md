<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Existentials are clause-typing particles, and possession is an existential

*May*, *mayroon*, *wala* and *nasa* are `PART` entries with their own clause rules and a
`CLAUSE_TYPE`, because they have no voice, aspect or control behaviour. "I have a book"
is analysed as "a book of mine exists": the predicate is `EXIST <SUBJ>` and the owner is
`POSSESSOR` on the subject.

## Considered Options

- Verb entries for these words, or a transitive `HAVE <SUBJ, OBJ>` predicate.

## Consequences

- Code looking for possession must check `HAVE` and `SUBJ POSSESSOR`; there is no
  possessive predicate to find.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 5j".
