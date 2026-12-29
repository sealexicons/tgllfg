# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/trips.py

"""Where a trip goes or starts, and where someone is from (#334).

``Mahaba ang biyahe papunta sa Cebu.`` has two readings: *papunta sa Cebu* can
belong to *biyahe*, by the rule in :mod:`tgllfg.cfg.place_words`, or to the
clause, as in ``Sumakay ako ng bus papunta sa Cebu.`` Right behind the noun for
the trip, or behind its owner, it is the trip that goes there. The feature
``TRIP`` in the lexicon says which nouns those are.

*Galing* is a preposition, "from", and a noun, "skill". A skill isn't what
someone is, so in ``ang babaeng galing sa Maynila`` it is the preposition.
"""

from ..core.common import FStructure
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import LexItems, members


def _trip_before(lex_items: LexItems, i: int) -> set[object]:
    """The names of the trip that ends right before word `i`: *biyahe*, *biyahe
    niya*, *biyahe ni Ana*."""
    def is_owner(j: int) -> bool:
        return any(
            ma.pos in ("PRON", "ADP") and ma.feats.get("CASE") == "GEN"
            for ma, _ in lex_items[j]
        )

    def names(j: int) -> set[object]:
        return {
            ma.feats.get("LEMMA", ma.lemma) for ma, _ in lex_items[j]
            if ma.feats.get("TRIP") is True
        } if j >= 0 else set()

    for owner in range(3):
        if owner and (i - owner < 0 or not is_owner(i - owner)):
            continue
        if found := names(i - owner - 1):
            return found
    return set()


def trips_to_nowhere(f: FStructure, lex_items: LexItems) -> int:
    """How many trips are read without the phrase right behind them that says
    where they go or start."""
    trips = [
        (_trip_before(lex_items, i), {
            ma.feats.get("LEMMA", ma.lemma) for ma, _ in word
            if ma.pos == "PREP"
            and ma.feats.get("PREP_TYPE") in ("GOAL", "SOURCE")
        })
        for i, word in enumerate(lex_items)
    ]
    return sum(
        node.feats.get("LEMMA") in names and not any(
            m.feats.get("LEMMA") in prepositions
            for m in members(node, "ADJUNCT")
        )
        for names, prepositions in trips if names and prepositions
        for node, _ in walk_fstructures(f)
    )


def people_as_skills(f: FStructure) -> int:
    """How often *galing* "from" is read as "skill": as what someone is, or as
    what describes a noun."""
    return sum(
        node.feats.get("PRED") == "BE-N <SUBJ>"
        and node.feats.get("N_LEMMA") == "galing"
        and "POSS" not in node.feats
        or any(
            m.feats.get("LEMMA") == "galing" for m in members(node, "N-MOD")
        )
        for node, _ in walk_fstructures(f)
    )


__all__ = ["people_as_skills", "trips_to_nowhere"]
