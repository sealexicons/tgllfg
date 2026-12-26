# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/unclaimed_object.py

"""Keep a verb's object from being read as something else (#283).

A transitive verb in actor voice may go without an object
(*Naglinis siya.* "she cleaned"). The possessive rule attaches a *ng*
phrase to any noun phrase, so *Naglinis siya ng bahay* would get a
second parse: no object, and *siya* "owned" by the house. When a verb
lacks its object, :func:`check_unclaimed_object` rejects a parse in
which a *ng* phrase owns something that can't have an owner:

* a pronoun, a demonstrative or a headless relative (*ang naglinis*);
* a person's name, if the owner is a common noun;
* a coordination of these.

Two owners are fine. *Kumain kami ni Maria* means "Maria and I ate",
and a noun can have an owner: *Naglinis ang anak ng kapitbahay* "the
neighbor's child cleaned".

*Kumain ang naglinis ng bahay* is ambiguous in another way: either verb
could take the house. :func:`relatives_without_object` lets the ranker
put the nearer verb first.

The equation language can't state any of this: it has no way to negate
two conditions together, and a verb's transitivity isn't in the
f-structure.
"""

from collections.abc import Iterator, Sequence

from ..core.common import FStructure, LexicalEntry, MorphAnalysis
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures

type LexItems = Sequence[Sequence[tuple[MorphAnalysis, LexicalEntry | None]]]

PERSON_MARKERS = frozenset({"SI", "SINA", "NI", "NINA", "KAY", "KINA"})


def _without_object(f: FStructure, lex_items: LexItems) -> Iterator[FStructure]:
    """Clauses in `f` whose verb could have an object but doesn't.

    A state such as *nakahanda* "ready" counts too: with an object, the
    same word is a verb.
    """
    preds: set[str] = set()
    states: set[str] = set()
    for candidates in lex_items:
        transitive = {
            ma.lemma for ma, _ in candidates
            if ma.pos == "VERB" and ma.feats.get("TR") == "TR"
        }
        for ma, entry in candidates:
            if ma.pos == "ADJ" and ma.feats.get("RESULTATIVE") is True:
                states |= transitive & {ma.lemma}
            elif (
                entry is not None
                and entry.subject_only
                and ma.feats.get("VOICE") == "AV"
                and ma.feats.get("TR") == "TR"
            ):
                preds.add(entry.pred)
    if not preds and not states:
        return
    for node, _ in walk_fstructures(f):
        if node.feats.get("ADJ_LEMMA") in states or (
            node.feats.get("PRED") in preds and node.feats.get("VOICE") == "AV"
        ):
            yield node


def members(f: FStructure, feat: str) -> list[FStructure]:
    value = f.feats.get(feat)
    if not isinstance(value, frozenset):
        return []
    return [m for m in value if isinstance(m, FStructure)]


def can_own(owner: FStructure, owned: FStructure) -> bool:
    marker = owner.feats.get("MARKER")
    if owned.feats.get("MARKER") in PERSON_MARKERS:
        # si Nanay ko, but not "si Ana ng basura"
        return marker != "NG"
    if "COORD" in owned.feats:
        return any(can_own(owner, m) for m in members(owned, "CONJUNCTS"))
    if owned.feats.get("PRED") == "PRO":
        return False
    if "PRED" not in owned.feats and "CARDINAL_VALUE" not in owned.feats:
        # A pronoun: kami ni Maria "Maria and I"
        return owned.feats.get("NUM") == "PL" and marker in PERSON_MARKERS
    return True


def check_unclaimed_object(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each hidden object in `f`."""
    clauses = {clause.id for clause in _without_object(f, lex_items)}
    if not clauses:
        return []
    diagnostics: list[Diagnostic] = []
    for node, path in walk_fstructures(f):
        owner = node.feats.get("POSS")
        if not isinstance(owner, FStructure) or can_own(owner, node):
            continue
        # A verb inside the owner has nothing to do with it:
        # Mag-uwi ka ng makakain "bring home something to eat".
        if clauses <= {inner.id for inner, _ in walk_fstructures(owner)}:
            continue
        diagnostics.append(Diagnostic(
            kind="object-read-as-owner",
            message="a ng phrase owns something that can't have an owner, "
                    "and a verb lacks its object",
            path=(*path, "POSS"),
        ))
    return diagnostics


def relatives_without_object(f: FStructure, lex_items: LexItems) -> int:
    """How many relative clauses in `f` have a verb without its object,
    while the verb of the clause around them has one."""
    clauses = {clause.id for clause in _without_object(f, lex_items)}
    if not clauses:
        return 0
    return len({
        relative.id
        for outer, _ in walk_fstructures(f)
        if "OBJ" in outer.feats or "OBJ-AGENT" in outer.feats
        for node, _ in walk_fstructures(outer)
        for relative in members(node, "ADJ")
        if relative.id in clauses and "REL-PRO" in relative.feats
    })


__all__ = [
    "PERSON_MARKERS",
    "LexItems",
    "can_own",
    "check_unclaimed_object",
    "members",
    "relatives_without_object",
]
