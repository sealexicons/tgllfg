<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# *Sarili* is bound by the actor, inside the reflexive noun phrase

The antecedent of *sarili* is the actor, which is not always the subject. Four
noun-phrase rules set `ANTECEDENT` by looking outward to the clause that contains them,
for example `((SUBJ ↑) {OBJ | OBJ-AGENT | OBJ-CAUSER})`.

## Considered Options

- Clause-level rules, one per voice, word order and direction. This was the first
  version: it took 24 rules and missed reflexives in embedded clauses.
- Separate binding rules for embedded clauses. Unnecessary, since control already shares
  the subject.

## Consequences

- Only possessed *sarili* (*sarili niya*) is bound; bare *sarili* gets no antecedent.

Details: [analysis-choices.md](../../tlbe/docs/analysis-choices.md), "Phase 6.F";
[fu-extension-audit.md](../../tlbe/docs/fu-extension-audit.md) §2.3.
