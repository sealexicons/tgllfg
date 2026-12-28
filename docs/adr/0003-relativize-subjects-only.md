<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Only subjects relativize, through a gap

Tagalog relativizes only the *ang*-phrase and uses voice to make another argument the
subject. Relative clauses therefore contain a subject gap, and long-distance cases reach
it with `(↓3 REL-PRO) = (↓3 XCOMP* SUBJ)`. The `SUBJ_GAP` feature enforces the
restriction in c-structure.

## Considered Options

- Resumptive pronouns. Rejected because the standard language does not relativize this
  way and the reference grammars attest no stable form.
- A wider path such as `{COMP | XCOMP}* SUBJ`. Rejected because subjects inside `COMP`
  cannot be extracted, so it would overgenerate.

## Consequences

- The restriction covers relative clauses only. *Ay*-fronting has its own gap categories
  for objects and obliques.
- [ADR-0031](0031-gap-in-a-wanted-clause.md) makes one exception, for the clause after
  *gusto* and its kind, and [ADR-0032](0032-tried-clause-is-the-subject.md) another, for
  the clause after *subukan* and its kind.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 6.D";
[fu-extension-audit.md](../../tlbe/docs/fu-extension-audit.md).
