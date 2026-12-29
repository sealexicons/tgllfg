# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/unclaimed_object.py

"""Keep a verb's object from being read as something else (#283), and
the place that somebody leaves (#288).

A transitive verb in actor voice may go without an object
(*Naglinis siya.* "she cleaned"). The possessive rule attaches a *ng*
phrase to any noun phrase, so *Naglinis siya ng bahay* would get a
second parse: no object, and *siya* "owned" by the house. When a verb
lacks its object, :func:`check_unclaimed_object` rejects a parse in
which a *ng* phrase owns something that can't have an owner:

* a pronoun, a demonstrative or a headless relative (*ang naglinis*);
* a person's name, if the owner is a common noun;
* a coordination of these.

Two owners are fine. *Kumain kami ni Maria* means "Maria and I ate"
(likewise *kami ng asawa ko* "my spouse and I", ``SEM_CLASS=PERSON``),
and a noun can have an owner: *Naglinis ang anak ng kapitbahay* "the
neighbor's child cleaned".

*Kumain ang naglinis ng bahay* is ambiguous in another way: either verb
could take the house. :func:`relatives_without_object` lets the ranker
put the nearer verb first.

With *umalis* and *lumabas*, the *ng* phrase is the place left instead
of an object. :func:`check_unclaimed_place` rejects it as the owner of
the one who leaves: *Lumabas ka ng bahay*. A time or an amount stays,
since *Umalis ako ng alas otso* has no other parse yet.

:func:`check_owned_pronoun` rejects the owner of a *sa* pronoun with any verb,
and of a pronoun that a time says something about.

Elsewhere such an owner only puts a parse after others that are ranked
equal (:func:`unlikely_owners`): in *Kumain ka ng balat ng lechon* the skin
belongs to the roast pig, not to *ka*. Rejecting it everywhere would
leave dozens of sentences without a parse (ADR-0030).

The equation language can't state any of this: it has no way to negate
two conditions together, and a verb's transitivity isn't in the
f-structure.
"""

from collections.abc import Callable, Iterator, Sequence

from ..core.common import FStructure, LexicalEntry, MorphAnalysis
from ..core.feats import NOT_A_PLACE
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


def preds_where(
    lex_items: LexItems, test: Callable[[MorphAnalysis, LexicalEntry], bool]
) -> set[str]:
    """The PREDs of the words in a sentence for which `test` holds."""
    return {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None and test(ma, entry)
    }


def lemmas_where(
    lex_items: LexItems, test: Callable[[MorphAnalysis], bool]
) -> set[str]:
    """The lemmas of the words in a sentence for which `test` holds."""
    return {
        ma.lemma for candidates in lex_items for ma, _ in candidates if test(ma)
    }


def basic_preds(lex_items: LexItems) -> set[str]:
    """The PREDs of verbs like *kumain*, whose completed form is a basic form
    too: what somebody should do."""
    return preds_where(lex_items, lambda ma, _: (
        ma.affix_class == "um" and ma.feats.get("ASPECT") == "PFV"
    ))


def is_inflected(clause: FStructure, basic: set[str]) -> bool:
    """Whether the verb of `clause` has begun or is going on, and so isn't in
    the basic form. `basic` are the PREDs that look the same."""
    aspect = clause.feats.get("ASPECT")
    return aspect == "IPFV" or (
        aspect == "PFV" and clause.feats.get("PRED") not in basic
    )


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
        # A pronoun: kami ni Maria "Maria and I", kami ng asawa ko
        return owned.feats.get("NUM") == "PL" and (
            marker in PERSON_MARKERS
            or owner.feats.get("SEM_CLASS") == "PERSON"
        )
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


def check_owned_pronoun(f: FStructure) -> list[Diagnostic]:
    """Return a blocking diagnostic for each *sa* pronoun with an owner, which
    is always another phrase of the clause: the yard in ``Ipinalilinis niya sa
    akin ng bakuran ang walis.`` (#334). *Sa amin ni Maria* is "to Maria and
    me".

    The same goes for *siya* and its kind if what they do or are is said by a
    time: in ``*Kagabi siya ng alas otso umalis.`` it isn't "of the one who
    left at eight"."""
    nodes = list(walk_fstructures(f))
    subjects = {
        id(node.feats.get("SUBJ")) for node, _ in nodes
        if node.feats.get("PRED") == "ADV <SUBJ>"
        and node.feats.get("ADV_TYPE") == "TIME"
    }
    return [
        Diagnostic(
            kind="object-read-as-owner",
            message="a ng phrase owns a pronoun",
            path=(*path, "POSS"),
        )
        for node, path in nodes
        if (node.feats.get("CASE") == "DAT" or id(node) in subjects)
        and node.feats.keys().isdisjoint(
            {"PRED", "DEIXIS", "TIME_VALUE", "CARDINAL_VALUE", "COORD"}
        )
        and isinstance(owner := node.feats.get("POSS"), FStructure)
        and not can_own(owner, node)
    ]


def check_unclaimed_place(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each place left that is read as
    the owner of the one who leaves."""
    preds = {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None and ma.feats.get("LEAVE_CLASS") is True
    }
    if not preds:
        return []
    diagnostics: list[Diagnostic] = []
    for node, path in walk_fstructures(f):
        subj = node.feats.get("SUBJ")
        if (
            node.feats.get("PRED") not in preds
            or node.feats.get("VOICE") != "AV"
            or not isinstance(subj, FStructure)
        ):
            continue
        owner = subj.feats.get("POSS")
        if (
            isinstance(owner, FStructure)
            and owner.feats.keys().isdisjoint(NOT_A_PLACE)
            and not can_own(owner, subj)
        ):
            diagnostics.append(Diagnostic(
                kind="object-read-as-owner",
                message="the place left owns the one who leaves it",
                path=(*path, "SUBJ", "POSS"),
            ))
    return diagnostics


def unlikely_owners(f: FStructure) -> int:
    """How unlikely the owners in `f` are, to choose between parses that
    are ranked equal:

    * 2 for one that is impossible, or a thing that owns a person:
      *Nagluto kami ng nanay ko ng isda* isn't about the fish's mother;
    * 1 for a *ng* phrase that joins a plural pronoun. *Kayo ng magulang*
      can be "you and the parent", but in *Inaasahan kayo ng mga magulang
      ko*, the parents are the ones who expect.
    """
    costs: dict[object, int] = {}
    for node, _ in walk_fstructures(f):
        owner = node.feats.get("POSS")
        if not isinstance(owner, FStructure):
            continue
        by_common_noun = owner.feats.get("MARKER") == "NG"
        by_person = owner.feats.get("SEM_CLASS") == "PERSON"
        if not can_own(owner, node) or (
            node.feats.get("SEM_CLASS") == "PERSON"
            and by_common_noun
            and not by_person
        ):
            costs[node.id] = 2
        elif "PRED" not in node.feats and by_common_noun and by_person:
            costs[node.id] = 1
    return sum(costs.values())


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
    "basic_preds",
    "can_own",
    "check_owned_pronoun",
    "check_unclaimed_object",
    "check_unclaimed_place",
    "is_inflected",
    "lemmas_where",
    "members",
    "preds_where",
    "relatives_without_object",
    "unlikely_owners",
]
