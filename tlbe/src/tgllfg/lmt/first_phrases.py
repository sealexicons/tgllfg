# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/first_phrases.py

"""A time or place before the clause, its ``FOCUS`` (#334).

*Hindi* before it denies that phrase, and *hindi* after it the clause (Schachter
& Otanes 1972 §7.2, Kroeger 1991 ch. 5 (39))::

    Hindi kahapon bumili si David.      "It wasn't yesterday that he bought"
    Kahapon hindi bumili si David.      "Yesterday he didn't buy"
    Hindi sa opisina siya kumain.       "It wasn't at the office that he ate"

"Not [yesterday he bought]" has the f-structure of the second one, so no
equation can reject it for the first, and the order of the words decides.

A topic comes before the focus: ``Kahapon, dito siya kumain.`` "Tomorrow [at
night, he left]" is not a reading of ``Bukas ng gabi, umalis siya.``

*Sa akin* can come first, but *akin* alone is "mine": ``Doon ka sa amin
maghapunan.`` isn't about those who have supper at *amin*.

*Hindi* before *palagi* and its kind denies the adverb in the same way: ``Hindi
palaging nagsusumbrero si Juan.`` "Juan doesn't always wear a hat" (Schachter &
Otanes 1972 §7.2).

:mod:`tgllfg.cfg.first_phrases` and :mod:`tgllfg.cfg.linked_adverbs` have the
rules.
"""

from itertools import pairwise

from ..core.common import FStructure, MorphAnalysis
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import LexItems


def _starts_phrase(ma: MorphAnalysis, phrase: FStructure) -> bool:
    """Whether `ma` can be the first word of `phrase`, a time or place before
    the clause."""
    for name in ("TIME_FRAME", "PREP_TYPE"):
        if name in phrase.feats:
            return ma.feats.get(name) == phrase.feats[name]
    if phrase.feats.get("CASE") == "DAT":
        # *dito* has no ``MARKER``, nor has *sa akin at sa iyo* as a whole
        return ma.pos in ("ADP", "PRON") and ma.feats.get("CASE") == "DAT" and (
            "CONJUNCTS" in phrase.feats
            or ma.feats.get("MARKER") == phrase.feats.get("MARKER")
        )
    return ma.lemma == phrase.feats.get("LEMMA")


def _is_denied(phrase: FStructure, lex_items: LexItems) -> bool:
    """Whether *hindi* stands right before `phrase`."""
    return any(
        any(ma.lemma == "hindi" for ma, _ in before)
        and any(_starts_phrase(ma, phrase) for ma, _ in word)
        for before, word in pairwise(lex_items)
    )


def _positions(phrase: FStructure, lex_items: LexItems) -> list[int]:
    """Where the words are that `phrase` may be named after."""
    lemma = phrase.feats.get("LEMMA")

    def names(ma: MorphAnalysis) -> bool:
        if lemma is not None:
            return lemma in (ma.lemma, ma.feats.get("LEMMA"))
        if phrase.feats.get("CASE") == "NOM":  # *siya*
            return ma.pos == "PRON" and ma.feats.get("CASE") == "NOM"
        return _starts_phrase(ma, phrase)

    return [
        i for i, word in enumerate(lex_items) if any(names(ma) for ma, _ in word)
    ]


def _is_before(
    focus: FStructure, topic: object, lex_items: LexItems
) -> bool:
    """Whether `focus` comes before `topic`, if there is one."""
    if not isinstance(topic, FStructure):
        return False
    first, second = (_positions(p, lex_items) for p in (focus, topic))
    return bool(first and second) and first[-1] < second[0]


def _is_pronoun_alone(phrase: FStructure) -> bool:
    """Whether `phrase` is *akin*, *kanya* or the like without *sa*. *Dito* has a
    ``DEIXIS``, and *sa akin at sa iyo* has ``CONJUNCTS``."""
    return phrase.feats.get("CASE") == "DAT" and phrase.feats.keys().isdisjoint(
        {"MARKER", "DEIXIS", "CONJUNCTS"}
    )


def _is_clause_denied_for(
    clause: FStructure, phrase: FStructure, lex_items: LexItems
) -> bool:
    """Whether `clause` is denied though *hindi* belongs to `phrase`."""
    return (
        clause.feats.get("POLARITY") == "NEG"
        and "POLARITY" not in phrase.feats
        and _is_denied(phrase, lex_items)
    )


def _adverbs(clause: FStructure) -> list[FStructure]:
    """*Palagi*, *bigla* and the like in front of `clause`."""
    members = clause.feats.get("ADJ")
    return [
        m for m in (members if isinstance(members, frozenset) else ())
        if isinstance(m, FStructure) and "ADV_TYPE" in m.feats
    ]


def check_first_phrases(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each clause in `f` that is denied
    instead of the adverb, time or place before it, for each topic behind the focus,
    and for each pronoun without *sa* that is taken for a place."""
    found = []
    for node, path in walk_fstructures(f):
        if any(
            _is_clause_denied_for(node, adverb, lex_items)
            for adverb in _adverbs(node)
        ):
            found.append(Diagnostic(
                kind="denied-adverb-read-as-clause",
                message="hindi before an adverb denies that adverb",
                path=path,
            ))
        phrase = node.feats.get("FOCUS")
        if not isinstance(phrase, FStructure):
            continue
        if _is_clause_denied_for(node, phrase, lex_items):
            found.append(Diagnostic(
                kind="denied-phrase-read-as-clause",
                message="hindi before a time or place denies that phrase",
                path=path,
            ))
        if _is_before(phrase, node.feats.get("TOPIC"), lex_items):
            found.append(Diagnostic(
                kind="topic-behind-focus",
                message="the topic comes before the focus",
                path=path,
            ))
        if _is_pronoun_alone(phrase):
            found.append(Diagnostic(
                kind="pronoun-read-as-place",
                message="a pronoun before the clause needs sa",
                path=path,
            ))
    return found


__all__ = ["check_first_phrases"]
