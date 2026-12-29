# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/place_predicates.py

"""The place and the time after *wala* "not at" (#334).

:mod:`tgllfg.cfg.place_predicates` reads each *sa* phrase after *wala* both as
the place (``LOC``) and as a time (in ``ADJUNCT``), and the words decide::

    Wala siya sa bahay.             the place
    Wala siya sa Sabado.            a time, and the place is understood
    Wala siya sa isang Sabado.
    Wala siya sa 2020.
    Wala siya sa Sabado sa bahay.   both

``SEM_CLASS`` says which nouns are times. *Isang Sabado* doesn't have it in its
f-structure, so the class comes from the words of the sentence.

An event does take place at a time: ``Wala sa Sabado ang parada.``

The parser skips a word that it doesn't know. Then *ang pagoda sa bahay* would
be *ang sa bahay* "the one at home", and *ay* and an unknown verb with *sa akin*
would be *ay sa akin* "is mine".
"""

from itertools import pairwise

from ..core.common import FStructure
from ..core.feats import TIME_CLASSES
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import LexItems, members

_PHRASE_PREDS = ("BE-LOC <SUBJ>", "BE-DAT <SUBJ>", "BE-PP <SUBJ>")


def _names_without_events(lex_items: LexItems) -> set[object]:
    return {
        name
        for word in lex_items for ma, _ in word
        if ma.pos == "NOUN" and ma.feats.get("SEM_CLASS") in TIME_CLASSES
        for name in (ma.lemma, ma.feats.get("LEMMA"))
    }


def _is_time(phrase: FStructure, times: set[object]) -> bool:
    joined = members(phrase, "CONJUNCTS")
    if joined:
        return all(_is_time(m, times) for m in joined)
    owner = phrase.feats.get("POSS")
    if phrase.feats.get("LEMMA") == "loob" and isinstance(owner, FStructure):
        return _is_time(owner, times)  # *sa loob ng dalawang araw*
    if "TIME_VALUE" in phrase.feats:
        return True
    if "LEMMA" in phrase.feats:
        return phrase.feats["LEMMA"] in times
    return "CARDINAL_VALUE" in phrase.feats  # *2020*


def _position(phrase: FStructure, lex_items: LexItems) -> int:
    """Where the last word is that `phrase` may be named after, or -1."""
    joined = members(phrase, "CONJUNCTS")
    if joined:
        return min(_position(m, lex_items) for m in joined)
    name = "LEMMA" if "LEMMA" in phrase.feats else "CARDINAL_VALUE"
    value = phrase.feats.get(name)
    return max((
        i for i, word in enumerate(lex_items) for ma, _ in word
        if value is not None and (
            value == ma.feats.get(name) or name == "LEMMA" and value == ma.lemma
        )
    ), default=-1)


def _follows_wala(phrase: FStructure, lex_items: LexItems) -> bool:
    """Whether *wala* denies `phrase`, and not *hindi*."""
    for word in reversed(lex_items[:max(_position(phrase, lex_items), 0)]):
        lemmas = {ma.lemma for ma, _ in word}
        if lemmas & {"wala", "hindi"}:
            return "wala" in lemmas
    return False


def _sa_follows_wala(lex_items: LexItems) -> bool:
    """Whether a *sa* phrase follows each *wala* in the sentence."""
    return all(
        any(ma.feats.get("CASE") == "DAT" for ma, _ in after)
        for word, after in pairwise(lex_items)
        if any(ma.lemma == "wala" for ma, _ in word)
    )


def _is_misread(
    clause: FStructure, times: set[object], lex_items: LexItems
) -> bool:
    """Whether `clause`, "not at", takes a time for the place or for a part of
    another phrase, or a place for something that isn't the place."""
    place, subject = clause.feats.get("LOC"), clause.feats.get("SUBJ")
    if not isinstance(place, FStructure) or not isinstance(subject, FStructure):
        return False
    is_understood = place.feats == {"PRED": "PRO"}
    is_event = subject.feats.get("EVENT") is True
    if not is_understood and not _follows_wala(place, lex_items):
        return False
    if _is_time(place, times) and not (
        is_event and _position(place, lex_items) < _position(subject, lex_items)
    ):
        return True
    phrases = [
        m for m in members(clause, "ADJUNCT") if m.feats.get("CASE") == "DAT"
    ]
    if any(not _is_time(p, times) for p in phrases):
        return True
    # *Ang batang wala* and *sa bahay* are one phrase
    if is_understood and (
        any(m.feats.get("CASE") == "DAT" for m in members(subject, "ADJUNCT"))
        or not phrases and _sa_follows_wala(lex_items)
    ):
        return True
    # *Si Ana sa Sabado* and *Sabado sa bahay* aren't phrases
    return any(
        m.feats.get("CASE") == "DAT" and (p in phrases or _is_time(m, times))
        for p in (*phrases, place, *([] if is_event else [subject]))
        for m in members(p, "ADJUNCT")
    )


def _skips_word_after(word: str, lex_items: LexItems) -> bool:
    """Whether an unknown word follows `word`, *ang* or *ay*. *Mga* or *hindi*
    may stand between."""
    follows = False
    for cands in lex_items:
        if follows and all(ma.pos == "_UNK" for ma, _ in cands):
            return True
        follows = any(ma.lemma == word for ma, _ in cands) or follows and any(
            "PLURAL_MARKER" in ma.feats or ma.lemma == "hindi"
            for ma, _ in cands
        )
    return False


def _is_one_at(node: FStructure) -> bool:
    """Whether `node` is *ang sa bahay* or *ang para sa bata*."""
    return node.feats.get("PRED") == "PRO" and any(
        m.feats.get("PRED") in _PHRASE_PREDS for m in members(node, "ADJ")
    )


def _is_phrase_after_ay(node: FStructure) -> bool:
    """Whether `node` is ``Ang libro ay sa akin.`` or ``Ang miting ay bukas.``"""
    topic, subject = node.feats.get("TOPIC"), node.feats.get("SUBJ")
    return node.feats.get("PRED") in (*_PHRASE_PREDS, "ADV <SUBJ>") and (
        topic is not None and topic is subject
    )


def check_place_predicates(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each clause with *wala* in `f` that
    confuses the time and the place, and for each *ang sa bahay* or *ay sa akin*
    that skips a word."""
    has_wala = any(ma.lemma == "wala" for word in lex_items for ma, _ in word)
    after_ang, after_ay = (
        _skips_word_after(word, lex_items) for word in ("ang", "ay")
    )
    if not (has_wala or after_ang or after_ay):
        return []
    times = _names_without_events(lex_items)
    found = []
    for node, path in walk_fstructures(f):
        if (
            has_wala
            and node.feats.get("PRED") == "BE-LOC <SUBJ>"
            and node.feats.get("POLARITY") == "NEG"
            and _is_misread(node, times, lex_items)
        ):
            found.append(Diagnostic(
                kind="time-and-place-confused",
                message="a sa phrase after wala is a time or the place",
                path=path,
            ))
        if after_ang and _is_one_at(node) or (
            after_ay and _is_phrase_after_ay(node)
        ):
            found.append(Diagnostic(
                kind="word-skipped-before-phrase",
                message="an unknown word stands in front of the phrase",
                path=path,
            ))
    return found


__all__ = ["check_place_predicates"]
