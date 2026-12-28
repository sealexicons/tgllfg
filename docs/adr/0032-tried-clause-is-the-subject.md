<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# What is tried or feared is the subject of the verb

In *Sinubukan ni Ana na umalis* "Ana tried to leave", the clause is the `SUBJ` of
*sinubukan*, as *ang isda* is in *Sinubukan ni Ana ang isda*. Ana is the `OBJ-AGENT`, and
also acts in the clause. The same goes for *balakin*, *isipin*, *iwasan* and the other
verbs with `CTRL_CLASS=INTRANS` outside the actor voice. In actor voice the person is the
subject, so the clause is the `XCOMP`: *Nagbalak si Ana na umalis*.

So a gap can also be the subject of a clause that is itself the subject. In *Ano ang
sinubukan ni Ana na gawin?* "What did Ana try to do?", the rules of `S_GAP_WANTED` state
the path `(↑ REL-PRO) = (↑ SUBJ SUBJ)`. This adds a third path to the two of
[ADR-0031](0031-gap-in-a-wanted-clause.md), which otherwise stands. It is the plain case of
the rule in Kroeger (1991, §7.2.2) that a clause with a gap must be the subject of the verb
above it.

## Considered Options

- An `XCOMP` in every voice, as with *gusto*. The verb's own voice then says nothing about
  the clause, though it is what the voice selects: *subukan* and *balakin* have the thing
  tried or planned as their subject.
- The path `{XCOMP | COMP | SUBJ} SUBJ` in one rule. A path with alternatives works on the
  right side of an equation, but each verb has only one of them, and the rule would apply
  to verbs for which the choice is wrong.

## Consequences

- Questions about a clause after *sabihin*, which is a subject as well, still aren't
  covered: *Ano ang sinabi mong binili ni Linda?*
- The one who tries and the one who acts are one f-structure, as with other verbs of control.

Details: module docstring of `tlbe/src/tgllfg/cfg/same_actor.py`.
