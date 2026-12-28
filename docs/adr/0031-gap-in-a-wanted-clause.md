<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# The gap can be the subject of a wanted clause

In *Ano ang gusto ni Maria na gawin ni Juan?* "What does Maria want Juan to do?", the thing
asked about is the subject of the clause that Maria wants. So the gap can be the subject of
the `XCOMP` or `COMP` of *gusto* and its kind (*ayaw*, *nais*, *ibig*, *kaya*) and of *dapat*,
*puwede*, *maaari* and *kailangan*. Such clauses have their own categories, `S_GAP_WANTED` and
its relatives, whose rules state the one path that applies: `(↑ REL-PRO) = (↑ XCOMP SUBJ)` or
`(↑ REL-PRO) = (↑ COMP SUBJ)`. [ADR-0032](0032-tried-clause-is-the-subject.md) adds a third
path for verbs like *subukan*.

This is an exception to one consequence of
[ADR-0003](0003-relativize-subjects-only.md), which says that a subject inside `COMP`
can't be extracted. The rest of that decision stands: a gap is always the subject of its own
clause.

The exception is one of names more than of facts. Kroeger (1991, §7.2.2) finds that a clause
with a gap must itself be the subject of the verb above it. In his terms the wanted clause is
that subject. Here the one who wants is the subject instead (see "Psych predicates take
GEN-marked SUBJ" in analysis-choices.md), so the clause has to be an `XCOMP` or `COMP`.

## Considered Options

- The wider path `{COMP | XCOMP}* SUBJ` in the general relative clause rules. ADR-0003
  rejected it, and the reason still holds: *Aling kotse ang sinabihan mo si Pedro na binili
  ni Linda?* is ungrammatical (Kroeger 1991, 7:11b).
- Making the clause the subject of *gusto*, as Kroeger does. It would change the analysis of
  every sentence with *gusto*, which this question alone doesn't justify.

## Consequences

- *Kaya* and the modals other than *kailangan* have no `COMP` frame, so *Ano ang kaya ni Maria
  na gawin ni Juan?* has no parse.
- Questions about a clause after *sabihin* or *akalain* (*Alin ang sinabi mong binili ni
  Linda?*) aren't covered, though Kroeger's rule is the same there. They have no parse, or are
  read as two separate descriptions.

Details: module docstring of `tlbe/src/tgllfg/cfg/wanting.py`.
