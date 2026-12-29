# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/lengths_of_time.py

"""A length of time that is read as something else (#334).

* ``Dalawang taon na akong nagtatrabaho.`` "I have been working for two years"
  isn't "I am two years [that work]". Placement moves *ako* behind the verb, so
  the linker and the verb stand right behind *taon*, and the predicate would be
  the noun with a relative clause.
  *Buong araw* there isn't "a whole day [that I worked]" either, nor *batang
  tatlong oras nang natutulog* "a child of three hours".
* ``Sa bahay ka lang ba buong araw?`` "Are you at home all day?" isn't "At home,
  are you the whole day?", and ``Umulan buong araw.`` "It rained all day" isn't
  "The whole day rained". A subject needs *ang*, unless it comes before *ay*.
* ``Natulog siya nang buong araw.`` "He slept all day" isn't "He slept when there
  was a whole day".

:mod:`tgllfg.cfg.lengths_of_time` has the rules for the right readings.
"""

from itertools import pairwise

from ..core.common import FStructure
from ..core.feats import TIME_CLASSES
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import LexItems, lemmas_where, members

_PREDICATES = frozenset({"VERB", "ADJ"})
_AGES = frozenset({"BE-N <SUBJ>", "WH <SUBJ>"})


def _times_before_predicate(lex_items: LexItems) -> set[str]:
    """The nouns for a time that a linker and a predicate follow."""
    found = set()
    for i, link in enumerate(lex_items[1:-1], 1):
        after = lex_items[i + 1]
        if any("LINK" in ma.feats for ma, _ in link) and any(
            ma.pos in _PREDICATES or ma.feats.get("SEM_CLASS") == "PERSON"
            or "EXISTENTIAL" in ma.feats
            or "LOC_EXISTENTIAL" in ma.feats or "POLARITY" in ma.feats
            for ma, _ in after
        ):
            found |= {
                ma.lemma for ma, _ in lex_items[i - 1]
                if ma.feats.get("SEM_CLASS") in TIME_CLASSES
            }
    return found


def _has_subject_marker(lex_items: LexItems) -> bool:
    """Whether *ang* or its like stands before a *buo* in the sentence."""
    return any(
        any(ma.feats.get("CASE") == "NOM" and ma.pos == "DET" for ma, _ in before)
        and any("WHOLE" in ma.feats for ma, _ in word)
        for before, word in pairwise(lex_items)
    )


def check_lengths_of_time(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each length of time in `f` that is read
    as somebody's age, a subject or a clause."""
    times = lemmas_where(lex_items, lambda ma: (
        ma.feats.get("SEM_CLASS") in TIME_CLASSES
    ))
    if not times:
        return []
    linked = _times_before_predicate(lex_items)
    has_marker = _has_subject_marker(lex_items)

    def is_misread(clause: FStructure) -> bool:
        subject = clause.feats.get("SUBJ")
        if (
            clause.feats.get("PRED") in _AGES
            and clause.feats.get("N_LEMMA") in linked
        ):
            return True
        for phrase in (
            clause.feats.get("PRED-NP"), *members(clause, "N-MOD"),
        ):
            if isinstance(phrase, FStructure) and (
                phrase.feats.get("LEMMA") in linked
            ):
                return True
        if not isinstance(subject, FStructure) or (
            subject.feats.get("LEMMA") not in times
        ):
            return False
        if clause.feats.get("PRED") == "EXIST <SUBJ>" and (
            "QUANT" in clause.feats
            and (
                clause.feats.get("SUBORD_TYPE") == "TEMP_WHEN"
                or subject.feats["LEMMA"] in linked
            )
        ):
            return True
        return (
            "WHOLE" in subject.feats
            and not has_marker
            and clause.feats.get("TOPIC") is not subject
        )

    return [
        Diagnostic(
            kind="length-of-time-misread",
            message="this length of time says how long something goes on",
            path=path,
        )
        for node, path in walk_fstructures(f) if is_misread(node)
    ]


__all__ = ["check_lengths_of_time"]
