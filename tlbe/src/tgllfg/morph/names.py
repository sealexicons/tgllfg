# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/morph/names.py

"""Find names by their capitals (ADR-0029).

A capital marks a name unless something else explains it: the word is
the first of a sentence, or the whole text is in capitals. A second
capital right after the first word has no such explanation, so
``Anna-Liza`` and ``Mary Jane`` are names even at the start of a
sentence. So is an unknown word before a colon: ``Sheila: Umalis siya.``

A name is a run of parts:

* a word that is unknown or a plain noun: ``Patrick``, ``Jose Rizal``
* words joined by hyphens, all capitalized: ``Anna-Liza``, ``May-Ann``
* a title or initial with its period: ``Dr. Santos``, ``Jose P. Rizal``
* a lower-case link between two other parts: ``Juan dela Cruz``

A word that the lexicon has as something else is a name right after a
marker for persons (``si Lalo``) or a title (``Dr. Magpayo``), unless it
is a day, month or the like, or a linker follows (``si Mahal na Ana``).
``Nina`` is one anywhere inside a sentence, except before another capital
(``Bahay Nina Juan``), because lower-case *nina* is only a marker.
"""

import re
from dataclasses import dataclass

from ..core.common import MorphAnalysis, Token
from .prefix_policy import CC_FINAL_PREFIXES

_SENTENCE_ENDS = frozenset({".", "?", "!", "…", ":"})
# ASCII and the two characters that look like it (U+2010, U+2011).
HYPHENS = frozenset({"-", "\u2010", "\u2011"})

# Titles written with a period, which doesn't end the sentence.
_TITLES = frozenset({
    "atty", "bb", "dr", "dra", "engr", "fr", "gng", "gob", "hon", "mr",
    "mrs", "ms", "prof", "rev", "sen", "sr", "sta", "sto",
})

_LINKS = frozenset({"da", "de", "del", "dela", "delos", "di", "la", "las",
                    "los", "van", "von"})

# Names that the lexicon has only as a function word.
_ALSO_NAMES = frozenset({"nina"})

# At the start of a sentence, ``Taga-Bulacan`` and ``Nagpa-Jace`` are words
# made from a name, not names.
_PREFIXES = CC_FINAL_PREFIXES | {
    "i", "ika", "ka", "ma", "na", "pa", "magpa", "nagpa", "pagpa",
    "pinaka", "taga",
}


@dataclass(frozen=True)
class _Part:
    """One part of a possible name, up to the token ``end``."""
    end: int
    is_name: bool = True      # False for a title or an initial
    # The part is a name by itself, even at the start of a sentence.
    is_certain: bool = False


def _is_unknown(analyses: list[MorphAnalysis]) -> bool:
    """True iff the lexicon has nothing for the word."""
    return all(a.pos == "_UNK" for a in analyses)


def _is_capitalized(token: Token) -> bool:
    return token.surface[0].isupper()


def _has_special_noun(analyses: list[MorphAnalysis]) -> bool:
    """True for days, months, units and other nouns with features of
    their own. A noun for a person isn't special: ``Kuya Felix`` (#288).
    Neither is one for a place or a trip: ``Avenida Quezon`` (#334).
    """
    return any(
        a.pos == "NOUN"
        and not a.feats.keys() <= {"LEMMA", "PLACE", "TRIP", "SEM_CLASS"}
        or a.pos == "NOUN" and a.feats.get("SEM_CLASS", "PERSON") != "PERSON"
        for a in analyses
    )


def _is_plain_noun(analyses: list[MorphAnalysis]) -> bool:
    return (
        all(a.pos == "NOUN" for a in analyses)
        and not _has_special_noun(analyses)
    )


def _marks_person(analyses: list[MorphAnalysis]) -> bool:
    """True for *si*, *ni*, *kay* and their plurals *sina*, *nina*, *kina*."""
    return any(
        a.pos in ("DET", "ADP") and a.feats.get("HUMAN") is True
        for a in analyses
    )


def _is_linked_to_next(tokens: list[Token], i: int) -> bool:
    """True if a linker ties the word at ``i`` to what follows, so that it
    describes a name and isn't one: ``Mahal na Ana``, ``Mahal kong Ana``.
    ``Mang Ambo`` is split into *man*, *-ng* and *Ambo*."""
    if tokens[i + 1:i + 2] and tokens[i + 1].surface == "-ng":
        return True
    return any(
        link.surface in ("na", "-ng") and _is_capitalized(name)
        for link, name in zip(tokens[i + 1:i + 3], tokens[i + 2:i + 4])
    )


def _follows_title(tokens: list[Token], i: int) -> bool:
    """True right after a title with its period: ``Dr. Magpayo``."""
    return (
        i > 1 and tokens[i - 1].surface == "." and tokens[i - 2].norm in _TITLES
    )


def _is_word_used_as_name(
    tokens: list[Token], analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if the capitalized word at ``i``, inside a sentence, is a name
    even though the lexicon has another word with its spelling."""
    if (
        (_marks_person(analyses[i - 1]) or _follows_title(tokens, i))
        and not _has_special_noun(analyses[i])
        and not _is_linked_to_next(tokens, i)
    ):
        return True
    # In ``Bahay Nina Juan``, *Nina* is the marker.
    return tokens[i].norm in _ALSO_NAMES and not (
        i + 1 < len(tokens) and _is_capitalized(tokens[i + 1])
    )


def _hyphenated_end(tokens: list[Token], start: int) -> int:
    """The end of the word at ``start``, with any parts that hyphens
    attach to it."""
    end = start + 1
    while (
        end + 1 < len(tokens)
        and tokens[end].surface in HYPHENS
        and tokens[end - 1].end == tokens[end].start
        and tokens[end].end == tokens[end + 1].start
        and tokens[end + 1].surface[0].isalnum()
    ):
        end += 2
    return end


def _has_period_part(
    tokens: list[Token], i: int, after_initial: bool
) -> bool:
    """True for a title or an initial with its period: ``Dr.`` before a
    capital, and both letters of ``U.S.``"""
    surface = tokens[i].surface
    if not (i + 1 < len(tokens) and tokens[i + 1].surface == "."):
        return False
    is_initial = len(surface) == 1
    if not is_initial and tokens[i].norm not in _TITLES:
        return False
    if is_initial and after_initial:
        return True
    return i + 2 < len(tokens) and _is_capitalized(tokens[i + 2])


def _read_part(
    tokens: list[Token],
    analyses: list[list[MorphAnalysis]],
    i: int,
    *,
    starts_sentence: bool,
    after_initial: bool,
) -> _Part | None:
    """The part of a name at ``i``, if there is one."""
    token = tokens[i]
    if not _is_capitalized(token):
        return None
    if _has_period_part(tokens, i, after_initial):
        # ``A. Kumain ang bata.``: a letter that labels the sentence.
        if starts_sentence and len(token.surface) == 1:
            return None
        return _Part(i + 2, is_name=False)
    end = _hyphenated_end(tokens, i)
    prefix = re.split(r"[-\u2010\u2011]", token.surface)[0].lower()
    if starts_sentence and prefix in _PREFIXES:
        return None
    if end - i > 1:
        parts = range(i, end, 2)
        if all(
            _is_capitalized(tokens[p]) and not _has_special_noun(analyses[p])
            for p in parts
        ):
            return _Part(end, is_certain=True)
        return None
    if len(token.surface) > 1 and (
        _is_unknown(analyses[i])
        or _is_plain_noun(analyses[i])
        or (
            not starts_sentence
            and _is_word_used_as_name(tokens, analyses, i)
        )
    ):
        # ``merge_names`` has already joined a token such as ``Mary Jane``.
        joined = any(p[:1].isupper() for p in re.split(r"\W", token.surface)[1:])
        return _Part(end, is_certain=joined)
    return None


def _opens_quotation(
    tokens: list[Token], analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if the quotation mark at ``i`` starts a quoted sentence. After
    a case marker or a linker, it starts a noun phrase."""
    surface = tokens[i].surface
    if surface == '"':
        if sum(t.surface == '"' for t in tokens[:i]) % 2:
            return False
    elif surface not in ("“", "‘"):
        return False
    return i == 0 or not any(
        a.pos in ("DET", "ADP") or "LINK" in a.feats for a in analyses[i - 1]
    )


def _links_end(tokens: list[Token], i: int) -> int:
    """The end of the lower-case links at ``i``: ``dela``, ``de la``."""
    while i < len(tokens) and tokens[i].surface in _LINKS:
        i += 1
    return i


def find_names(
    tokens: list[Token], analyses: list[list[MorphAnalysis]]
) -> list[tuple[int, int]]:
    """Return the ``(start, end)`` token ranges that are names. Parts next
    to each other, such as ``Jose Rizal``, are one name."""
    if not any(c.islower() for t in tokens for c in t.surface):
        return []
    names: list[tuple[int, int]] = []
    starts_sentence = True
    i = 0
    while i < len(tokens):
        surface = tokens[i].surface
        if not surface[0].isalnum():
            starts_sentence = (
                starts_sentence
                or surface in _SENTENCE_ENDS
                or _opens_quotation(tokens, analyses, i)
            )
            i += 1
            continue
        parts, end = _read_name(tokens, analyses, i, starts_sentence)
        # ``Sheila: Umalis siya.``
        is_speaker = _is_unknown(analyses[i]) and (
            end < len(tokens) and tokens[end].surface == ":"
        )
        if _is_name(parts, starts_sentence and not is_speaker):
            names.append((i, end))
        elif not parts:
            end = _hyphenated_end(tokens, i)
        # A number or a letter that labels the sentence doesn't start it.
        is_label = surface.isdigit() or (
            len(surface) == 1 and tokens[i + 1:i + 2]
            and tokens[i + 1].surface == "."
        )
        starts_sentence = starts_sentence and bool(is_label)
        i = end
    return names


def _read_name(
    tokens: list[Token],
    analyses: list[list[MorphAnalysis]],
    start: int,
    starts_sentence: bool,
) -> tuple[list[_Part], int]:
    """Read as many parts of a name as there are from ``start``."""
    parts: list[_Part] = []
    end = start
    while end < len(tokens):
        next_start = end
        if parts and parts[-1].is_name:
            next_start = _links_end(tokens, end)
            if next_start == len(tokens):
                break
        part = _read_part(
            tokens, analyses, next_start,
            starts_sentence=starts_sentence and not parts,
            after_initial=bool(parts) and not parts[-1].is_name
            and len(tokens[end - 2].surface) == 1,
        )
        if part is None:
            break
        parts.append(part)
        end = part.end
    return parts, end


def _is_name(parts: list[_Part], starts_sentence: bool) -> bool:
    """True if the capitals of ``parts`` are enough evidence for a name."""
    if len(parts) > 1:
        return True
    return bool(parts) and parts[0].is_name and (
        parts[0].is_certain or not starts_sentence
    )
