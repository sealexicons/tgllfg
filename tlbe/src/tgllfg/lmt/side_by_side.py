# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/side_by_side.py

"""Reject a wrong reading of clauses that only a comma joins (#332).

:mod:`tgllfg.cfg.side_by_side` joins any two clauses, but:

* In ``Umulan, kaya umuwi siya.`` it is *kaya* that joins them. So do *at*,
  *kasi* and *pagkatapos*.
* ``Umalis siya, bago kumain.`` isn't "he left; eating is new", nor is
  ``Bago kumain, umalis siya.``, and ``Kumain ako, tapos umalis siya.`` isn't
  "he is done leaving".
* In ``Maaga pa, madilim na.`` the *na* is about the second clause, and not
  about both. Nor is the *pa* in ``Kumain ka na ba o hindi pa?``.
* ``Oras na makita ko siya, aalis ako.`` starts with "the moment that", and
  ``Saan man siya pumunta, susunod ako.`` with "wherever". Neither is a clause
  by itself.
* ``Kumain siya, uminom.`` needs an *at*, but ``Mayaman na siya, guwapo pa.``
  has *na* and *pa* instead.
* ``Pagkatapos basahin ang sulat, umuwi siya.`` isn't "then read the letter; he
  went home".
* *Niya* of ``Kasabi-sabi niya, umalis daw ako.`` belongs to the word before it.
* In ``Sinabi niya na kung aalis ka, aalis ako.`` the *kung* clause goes with
  what follows it, and so does that of *at nang*.
"""

from itertools import pairwise, product

from ..core.common import FStructure
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import LexItems, members

_JOINERS = frozenset({"ADDITIVE", "BECAUSE", "SO", "THEN"})


def _words_beside_commas(lex_items: LexItems) -> set[object]:
    """The words next to a comma, except for the first one of the
    sentence: that one joins nothing."""
    lemmas = [
        {ma.lemma for ma, _ in candidates} | {
            ma.feats.get("LEMMA") for ma, _ in candidates
        }
        for candidates in lex_items
    ]
    commas = [i for i, words in enumerate(lemmas) if "," in words]
    return {
        word
        for comma in commas for i in (comma - 1, comma + 1)
        if 0 < i < len(lemmas)
        for word in lemmas[i]
    }


def _has_at_nang(lex_items: LexItems) -> bool:
    return any(
        (a.lemma, b.lemma) == ("at", "nang")
        for first, second in pairwise(lex_items)
        for (a, _), (b, _) in product(first, second)
    )


def _starts_with_after(lex_items: LexItems) -> bool:
    """``Pagkatapos basahin ang sulat, umuwi siya.``: not "then", which has a
    comma after it."""
    first, second = [
        {ma.lemma for ma, _ in candidates} for candidates in lex_items[:2]
    ]
    return "pagkatapos" in first and "," not in second


def _starts_with_opener(clause: FStructure) -> bool:
    noun = clause.feats.get("N_LEMMA")
    if noun == "oras":
        return "CARDINAL_VALUE" not in clause.feats
    if noun == "kasama":
        return "POSS" not in clause.feats  # "together with"
    place = clause.feats.get("LOC")
    return isinstance(place, FStructure) and place.feats.get("LEMMA") in (
        "oras", "sandali"
    )


def _has_particle(f: FStructure) -> bool:
    return any("CLITIC_CLASS" in word.feats for word in members(f, "ADJ"))


def _has_na_and_pa(whole: FStructure) -> bool:
    """*Na* in one clause, and *pa* in the other or behind both."""
    clauses = members(whole, "CONJUNCTS")
    aspects = [
        {p.feats.get("ASPECT_PART") for p in members(f, "ADJ")}
        for f in (whole, *clauses)
    ]
    return any("ALREADY" in a and "STILL" not in a for a in aspects[1:]) and (
        any("STILL" in a for a in aspects)
    )


def _misreading(whole: FStructure, beside: set[object]) -> str | None:
    if whole.feats["COORD"] == "JUXT" and "SUBJ" in whole.feats:
        # ``Mayaman na siya, guwapo pa.``
        return None if _has_na_and_pa(whole) else "at would join them"
    if _has_particle(whole) and (
        whole.feats["COORD"] == "JUXT"
        # ``Kumain ka na ba o hindi pa?``. With one *ang* phrase, as in
        # ``Binaha na ang Maynila, at nilindol pa.``, there is no telling
        or "SUBJ" not in whole.feats
        and any(_has_particle(m) for m in members(whole, "CONJUNCTS"))
    ):
        return "the particle belongs to the last clause"
    if any(m.feats.get("Q_TYPE") == "TAG" for m in members(whole, "CONJUNCTS")):
        return "hindi ba asks about both clauses"
    if any("REMARK" in m.feats for m in members(whole, "CONJUNCTS")) and (
        any("SUBJ" in m.feats for m in members(whole, "CONJUNCTS"))
    ):
        return "salamat at is a remark"
    if whole.feats["COORD"] == "JUXT" and not whole.feats.keys().isdisjoint(
        ("SUBORD_TYPE", "COMP_QTYPE")
    ):
        return "the comma ends the kung clause"
    if whole.feats["COORD"] == "JUXT" and "POLARITY" in whole.feats:
        return "hindi belongs to the first clause"
    if whole.feats["COORD"] == "AND" and any(
        "ANSWER" in m.feats for m in members(whole, "CONJUNCTS")
    ):
        return "it is hindi ba't"
    if whole.feats["COORD"] != "JUXT" and (
        len(members(whole, "CONJUNCTS")) == 2
    ):
        return None  # another word does join them
    for clause in members(whole, "CONJUNCTS"):
        if "WH" in (whole.feats.get("Q_TYPE"), clause.feats.get("Q_TYPE")) and (
            any(p.feats.get("LEMMA") == "man" for p in members(clause, "ADJ"))
        ):
            return "it isn't a question, but wherever, whoever"
        if _starts_with_opener(clause):
            return "the clause goes with the other one"
        asked = clause.feats.get("COMP")
        if isinstance(asked, FStructure) and "COMP_QTYPE" in asked.feats:
            return "the kung clause goes with the other one"
        if any(
            word.feats.get("DISCOURSE") in _JOINERS
            and word.feats.get("LEMMA") in beside
            for word in members(clause, "ADJUNCT")
        ):
            return "another word joins the clauses"
        adjective = clause.feats.get("ADJ_LEMMA")
        if (
            adjective == "bago" or adjective == "tapos" and adjective in beside
        ) and (
            "XCOMP" in clause.feats
            or isinstance(subject := clause.feats.get("SUBJ"), FStructure)
            and "ASPECT" in subject.feats
        ):
            return "bago is \"before\", and tapos is \"then\""
    return None


def _is_enough(f: FStructure) -> bool:
    """``Siya, tama na.`` "All right, that's enough", not "she is right
    now"."""
    return (
        f.feats.get("ADJ_LEMMA") == "tama"
        and "TOPIC" in f.feats and f.feats["TOPIC"] is f.feats.get("SUBJ")
        and any(
            word.feats.get("ASPECT_PART") == "ALREADY"
            for word in members(f, "ADJ")
        )
    )


def _is_after_its_word(f: FStructure) -> bool:
    """*Niya* in ``Kasabi-sabi niya, umalis daw ako.`` belongs to the word
    before it: such a pronoun never comes first."""
    topic = f.feats.get("TOPIC")
    return isinstance(topic, FStructure) and (
        topic.feats.get("CASE") == "GEN" and "is_clitic" in topic.feats
    )


def check_side_by_side(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each group of clauses in `f` that
    something else than a comma joins, or for a phrase before the comma that
    belongs elsewhere."""
    if _is_enough(f):
        return [Diagnostic(
            kind="not-side-by-side", message="tama na is \"enough\"", path=(),
        )]
    if _is_after_its_word(f):
        return [Diagnostic(
            kind="not-side-by-side", message="niya follows its word",
            path=("TOPIC",),
        )]
    groups = [
        (node, path)
        for node, path in walk_fstructures(f)
        if "COORD" in node.feats and "CASE" not in node.feats
    ]
    alone = [
        path for node, path in groups if node.feats["COORD"] == "JUXT"
    ]
    if alone and _starts_with_after(lex_items):
        return [Diagnostic(
            kind="not-side-by-side", message="pagkatapos is \"after\"",
            path=alone[0],
        )]
    if alone and _has_at_nang(lex_items):
        return [Diagnostic(
            kind="not-side-by-side",
            message="the first clause goes with only the second",
            path=alone[0],
        )]
    beside = _words_beside_commas(lex_items)
    return [
        Diagnostic(kind="not-side-by-side", message=reason, path=path)
        for node, path in groups
        if (reason := _misreading(node, beside)) is not None
    ]
