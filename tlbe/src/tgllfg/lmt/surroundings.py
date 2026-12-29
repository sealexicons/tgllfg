# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/surroundings.py

"""Read an adjective as "it is ..." only if nothing else in the sentence
could be what it describes (#292).

*Mainit pa* alone says that it is still hot. In *Kinain niya ang isda
dahil mainit pa* "he ate the fish because it was still hot", it is the
fish that was hot. The rules for that reading are in
:mod:`tgllfg.cfg.shared_subjects` and :mod:`tgllfg.cfg.joined_verbs`. They
don't cover every case, and elsewhere the only parse would be the wrong one.

So a parse is rejected if someone or something is mentioned

* before the adjective: *Masarap ang kape at mainit pa*, *May kape pero
  malamig na*. In *Mainit dito at umalis siya* "it's hot here and he
  left", nothing has been mentioned yet;
* anywhere, if the adjective is in a subordinate clause: *Kapag malamig
  na, inumin mo ang kape*.

*Dito* and the like make the meaning clear: *Umalis siya dahil mainit
dito*. They don't after *at*, *pero* and *o*, where the subject is usually
shared (*Mabait siya at tahimik dito*), or after *nang*, where the
adjective says how something is done (*Kumain siya nang tahimik dito*).

A person isn't dark or rainy, so in *Umuwi siya noong madilim na* "he went home
when it was dark" it doesn't matter that he is mentioned (#334). But a person
can be quiet, and food that isn't mentioned can be hot.

A person isn't a place (*Mainit kay Maria*), and *huwag* tells somebody
what not to be (*Huwag maingay dito*).
"""

from ..core.common import FStructure, MorphAnalysis
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import LexItems, PERSON_MARKERS, members

type _Words = list[list[MorphAnalysis]]

# Adjectives for light and weather, which can't describe a person
_NOT_OF_PEOPLE = frozenset({
    "araw", "dilim", "ginaw", "hangin", "liwanag", "ulan", "ulap", "umido",
})


def _is_ambient(f: FStructure) -> bool:
    """Whether `f` is an adjective clause that says "it is ..."."""
    return f.feats.get("IMPERSONAL") is True and "ADJ_LEMMA" in f.feats


def _mentions(words: _Words, i: int) -> bool:
    """Whether the word at `i` starts a phrase for someone or something:
    *ang*, *si*, *ng*, *ni*, *ito*, a pronoun, *may* or *wala*. The part
    of the day in *alas singko ng hapon* doesn't count."""
    before_time = i + 1 < len(words) and any(
        ma.feats.get("SEM_CLASS") == "TIME" for ma in words[i + 1]
    )
    return not before_time and any(
        (ma.pos in ("DET", "ADP") and ma.feats.get("CASE") in ("NOM", "GEN"))
        or (ma.pos == "PRON" and "CASE" in ma.feats and "WH" not in ma.feats)
        or (ma.pos == "PART" and ma.feats.get("EXISTENTIAL") is True)
        for ma in words[i]
    )


def _is_person(words: _Words, i: int) -> bool:
    """Whether the word at `i`, which :func:`_mentions` something, starts a
    phrase for a person: a pronoun, *si Ana* or *ang mga bata*."""
    if any(
        ma.pos == "PRON" or ma.feats.get("MARKER") in PERSON_MARKERS
        for ma in words[i]
    ):
        return True
    return any(
        ma.feats.get("SEM_CLASS") == "PERSON"
        for word in words[i + 1:i + 3] for ma in word
    )


def _describes_next_word(words: _Words, i: int) -> bool:
    """Whether the adjective at `i` is like the one in *mainit ang kape*,
    *mainit siya* or *mainit na kape*."""
    if i + 1 == len(words):
        return False
    following = words[i + 1]
    is_linker = any("LINK" in ma.feats for ma in following) and not any(
        ma.feats.get("is_clitic") is True for ma in following
    )
    return is_linker or any(
        ma.pos in ("DET", "PRON") and ma.feats.get("CASE") == "NOM"
        for ma in following
    )


def _position(words: _Words, lemma: object) -> int | None:
    """Where the adjective `lemma` is that lacks a subject."""
    for i, word in enumerate(words):
        if any(
            ma.pos == "ADJ" and ma.feats.get("LEMMA") == lemma for ma in word
        ) and not _describes_next_word(words, i):
            return i
    return None


def _is_only_place_a_person(f: FStructure) -> bool:
    """Whether the clause has *kay Maria* or *sa kanya*, and no place."""
    places = [
        m for m in members(f, "ADJUNCT")
        if m.feats.get("CASE") == "DAT" and m.feats.get("ROLE") != "STANDARD"
    ]
    return bool(places) and all(
        m.feats.get("HUMAN") is True
        or m.feats.keys().isdisjoint({"LEMMA", "DEIXIS", "CONJUNCTS"})
        for m in places
    )


def _misreading(
    f: FStructure, shares_subject: bool, words: _Words
) -> str | None:
    """Why the adjective clause `f` can't mean "it is ...", if it can't.
    `shares_subject` is whether *at*, *pero* or *o* joins it."""
    if f.feats.get("CLAUSE-MOOD") == "IMP":
        return "huwag tells somebody what not to be"
    if _is_only_place_a_person(f):
        return "a person is not a place"
    subordinate = f.feats.get("SUBORD_TYPE")
    says_how = subordinate == "TEMP_WHEN"
    if not (shares_subject or says_how) and any(
        "DEIXIS" in m.feats for m in members(f, "ADJUNCT")
    ):
        return None
    position = _position(words, f.feats["ADJ_LEMMA"])
    if position is None:
        return None
    adjective = f.feats["ADJ_LEMMA"]

    def mentioned(positions: range) -> bool:
        return any(
            _mentions(words, i)
            and not (adjective in _NOT_OF_PEOPLE and _is_person(words, i))
            for i in positions
        )

    if mentioned(range(position)):
        return "something is mentioned before the adjective"
    if subordinate is not None and not says_how and mentioned(
        range(position, len(words))
    ):
        return "the main clause mentions something"
    return None


def check_surroundings(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each adjective in `f` that is read
    as "it is ..." although it describes something else."""
    clauses = [n for n in walk_fstructures(f) if _is_ambient(n[0])]
    if not clauses:
        return []
    joined = {
        c.id
        for node, _ in walk_fstructures(f)
        if node.feats.get("COORD") in ("AND", "BUT", "OR")
        for c in members(node, "CONJUNCTS")
    }
    words = [[ma for ma, _ in candidates] for candidates in lex_items]
    return [
        Diagnostic(kind="adjective-read-as-it-is", message=reason, path=path)
        for node, path in clauses
        if (reason := _misreading(node, node.id in joined, words)) is not None
    ]


__all__ = ["check_surroundings"]
