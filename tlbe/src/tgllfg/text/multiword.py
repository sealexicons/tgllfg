# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/text/multiword.py

"""Pre-parse multiword recognition.

Tokens that the canonical orthography writes with an internal hyphen
(``tag-init``, ``daan-daan``, ``humigit-kumulang``, ``tig-isa``,
``kani-kaniya``, ...) tokenize via the default ``\\w+|\\S`` regex as
three separate tokens (``X``, ``-``, ``Y``). The seed lex carries
the canonical *single*-token form (``taginit``, ``daandaan``, ...)
so the morph analyzer's hash-keyed lookup can find it. This module's
:func:`merge_hyphen_compounds` runs as a pre-parse pass to bridge
the two: it collapses ``X``, ``-``, ``Y`` into a single ``XY`` token
when ``XY`` is a known surface in the analyzer index, leaving every
other ``X-Y`` triple alone (notably the symbolic-arithmetic ``5 - 3``
where both sides are digits and the joined form would not be a
compound noun in the lex).

The plan §18 entry on hyphenated lex items called this out as a
post-Phase-5f closing deferral covering Phase 5f Commits 14
(seasons), 16 (``humigit-kumulang`` approximator), 18 (collective
numerals), 19 (distributive cardinals), and 21 (distributive-
possessive). All five constructions are unlocked by the same
single-pass merge — no productive paradigm-engine work needed at
this layer (productive ``tag-`` / ``tig-`` / ``card_redup`` /
``kani-`` paradigms are a separate deferral).

:func:`split_taga_prefix` goes the other way: it separates *taga-* from
the place after it. So does :func:`split_clock_prefix` with *mag-* before a
clock time.
"""

from ..core.common import Token
from ..morph.prefix_policy import is_vowel_initial


def merge_multiword_compounds(tokens: list[Token]) -> list[Token]:
    """Collapse a run of tokens whose lowercased space-joined norms match a
    registered multi-word expression into a single token, longest-match-first.

    The MWE inventory is data-driven (``data/tgl/mwe.yaml``, surfaced as
    :meth:`tgllfg.morph.analyzer.Analyzer.multiword_norms`) and **n-gram**:
    ``oras Pilipino`` / ``ibig sabihin`` are bigrams, ``parang kailan lang`` is
    a trigram. (Phase 14.final.post-12 replaced the hardcoded bigram-only
    ``_MULTIWORD_NORMS`` set + split ``nouns.yaml`` companions with this.)

    The merged token preserves the original whitespace-separated surface form
    (so ``oras Pilipino`` keeps its capitalization + word boundary) and uses
    the joined-with-space lowercased form as its norm — the same key the
    analyzer indexes the MWE's ``MorphAnalysis`` under, so ``analyze_one``
    finds it directly. Sentence-internal merges only; the merged token spans
    the first token's ``start`` to the last token's ``end``.
    """
    from ..morph.analyzer import _get_default

    analyzer = _get_default()
    norms = analyzer.multiword_norms()
    if not norms:
        return tokens
    max_n = max(len(s.split()) for s in norms)
    out: list[Token] = []
    i = 0
    n = len(tokens)
    while i < n:
        merged = False
        # Longest window first so a trigram MWE wins over a bigram prefix it
        # contains (and so two adjacent MWEs don't mis-merge across the seam).
        for k in range(min(max_n, n - i), 1, -1):
            window = tokens[i:i + k]
            joined_norm = " ".join(t.norm for t in window)
            if joined_norm in norms and not (
                window[-1].norm == "di"
                and _is_clitic_pronoun(tokens[i + k:i + k + 1])
            ):
                out.append(Token(
                    surface=" ".join(t.surface for t in window),
                    norm=joined_norm,
                    start=window[0].start,
                    end=window[-1].end,
                ))
                i += k
                merged = True
                break
        if not merged:
            out.append(tokens[i])
            i += 1
    return out


def _is_clitic_pronoun(tokens: list[Token]) -> bool:
    """True for *ko*, *siya* and the like, which come right after the short
    *hindi*: in ``E di siya umalis.`` "So he didn't leave", *e di* isn't
    "so then" (#319)."""
    from ..morph.analyzer import _get_default

    return any(
        a.pos == "PRON" and a.feats.get("is_clitic") is True
        for t in tokens for a in _get_default().analyze_one(t)
    )


# *Mag-alas singko*, *mag-aalas singko*
_CLOCK_PREFIXES = {
    f"{prefix}{clock}": prefix
    for prefix in ("mag-", "mag-a") for clock in ("ala", "alas")
}


def split_clock_prefix(tokens: list[Token]) -> list[Token]:
    """Separate *mag-* from a clock time (#334): ``mag-alas singko`` "be five
    o'clock" becomes ``mag-``, ``alas`` and ``singko``, and ``mag-aalas singko``
    "will be five o'clock" becomes ``mag-a``, ``alas`` and ``singko``."""
    out: list[Token] = []
    for token in tokens:
        prefix = _CLOCK_PREFIXES.get(token.norm)
        if prefix is None:
            out.append(token)
            continue
        n = len(prefix)
        middle = token.start + n
        out += [
            Token(token.surface[:n], prefix, token.start, middle),
            Token(token.surface[n:], token.norm[n:], middle, token.end),
        ]
    return out


_TAGA = "taga"
# Words that ask for or point at the place after *taga-*.
_TAGA_PLACES = frozenset({
    "saan", "dito", "rito", "diyan", "riyan", "doon", "roon",
})


def split_taga_prefix(tokens: list[Token]) -> list[Token]:
    """Give *taga-* "from" the norm ``taga-`` and drop its hyphen:
    ``Taga-Cebu`` becomes ``Taga-`` and ``Cebu``. The place is a name,
    known by its capital, a word such as *saan*, or a noun such as *bukid*
    that has the feature ``PLACE`` (#334). It may be written apart (``Taga
    saan``) or, if it isn't a name, together (``Tagasaan``, ``Tagabukid``). An
    occupation such as ``taga-luto`` "cook" stays as it is, and so does
    *taga-* before a noun that is also the root of a verb, such as *labas*. In
    a text all in capitals, which say nothing there (ADR-0029), any known noun
    that isn't the root of a verb can be the place.

    A name with *ng* between two capitals, ``taga-Lungsod ng Quezon``, becomes
    one token, so that *ng Quezon* isn't read as an owner or an object."""
    from ..morph.analyzer import _get_default
    from ..morph.names import HYPHENS

    analyzer = _get_default()
    all_capitals = not any(c.islower() for t in tokens for c in t.surface)

    def is_common_place(word: str) -> bool:
        return word in _TAGA_PLACES or any(
            a.pos == "NOUN" and a.feats.get("PLACE") is True
            for a in analyzer.analyze_one(Token(word, word, 0, len(word)))
        ) and not analyzer.is_verb_root(word)

    def is_place(token: Token) -> bool:
        if is_common_place(token.norm):
            return True
        if all_capitals:
            return (
                any(a.pos == "NOUN" for a in analyzer.analyze_one(token))
                and not analyzer.is_verb_root(token.norm)
            )
        return token.surface[0].isupper()

    out: list[Token] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        i += 1
        n = len(_TAGA)
        if token.norm[:n] == _TAGA and is_common_place(token.norm[n:]):
            middle = token.start + n
            prefix, place = token.surface[:n], token.surface[n:]
            out.append(Token(prefix, "taga-", token.start, middle))
            out.append(Token(place, place.lower(), middle, token.end))
            continue
        if token.norm == _TAGA:
            rest = tokens[i:i + 2]
            if (
                len(rest) == 2
                and rest[0].surface in HYPHENS
                and token.end == rest[0].start
                and rest[0].end == rest[1].start
                and is_place(rest[1])
            ):
                surface = token.surface + rest[0].surface
                token = Token(surface, "taga-", token.start, rest[0].end)
                i += 1
            elif rest and is_place(rest[0]):
                token = Token(token.surface, "taga-", token.start, token.end)
            name = tokens[i:i + 3]
            if (
                token.norm == "taga-"
                and not all_capitals
                and len(name) == 3
                and name[1].surface == "ng"
                and name[0].surface[0].isupper()
                and name[2].surface[0].isupper()
            ):
                surface = " ".join(t.surface for t in name)
                out.append(token)
                token = Token(
                    surface, surface.lower(), name[0].start, name[2].end
                )
                i += 3
        out.append(token)
    return out


def merge_names(tokens: list[Token]) -> list[Token]:
    """Join the words of a name (``Jose Rizal``, ``Anna-Liza``) into one
    token, so that the analyzer treats it as one noun (ADR-0029)."""
    from ..morph.analyzer import _get_default
    from ..morph.names import HYPHENS

    out: list[Token] = []
    done = 0
    for start, end in _get_default().name_spans(tokens):
        if end - start == 1:
            continue
        surface = tokens[start].surface
        for left, right in zip(tokens[start:end], tokens[start + 1:end]):
            surface += "" if left.end == right.start else " "
            surface += "-" if right.surface in HYPHENS else right.surface
        out.extend(tokens[done:start])
        out.append(Token(
            surface=surface,
            norm=surface.lower(),
            start=tokens[start].start,
            end=tokens[end - 1].end,
        ))
        done = end
    return out + tokens[done:]


def _split_cc_prefix(text: str) -> tuple[str, str] | None:
    """Phase 10.Y helper. If ``text`` is a hyphenless CC-final-prefix +
    vowel-initial-stem form (``nagarte`` = ``nag`` + ``arte``;
    ``nakaupo`` = ``naka`` + ``upo``), return the ``(prefix, base)``
    split. Otherwise return ``None``. Used by
    :func:`merge_hyphen_compounds` to try a hyphen-inserted variant
    of an unrecognized hyphenless join when the analyzer's surface
    index keys the form hyphenated. The closed
    :data:`tgllfg.morph.prefix_policy.CC_FINAL_PREFIXES` set is
    iterated longest-first to avoid ambiguous splits (``nakipag``
    before ``nak`` etc.).
    """
    from ..morph.prefix_policy import CC_FINAL_PREFIXES
    for prefix in sorted(CC_FINAL_PREFIXES, key=len, reverse=True):
        if (
            text.startswith(prefix)
            and len(text) > len(prefix)
            and is_vowel_initial(text[len(prefix):])
        ):
            return prefix, text[len(prefix):]
    return None


def _known_compound(left: str, right: str) -> str | None:
    """The spelling of ``left-right`` that the analyzer knows: with its
    hyphen (``may-ari`` "owner", which isn't ``mayari`` "be finished"), or
    joined (``daandaan``)."""
    from ..morph.analyzer import _get_default

    analyzer = _get_default()
    for spelling in (f"{left}-{right}", left + right):
        if analyzer.is_known_surface(spelling.lower()):
            return spelling
    return None


def merge_hyphen_compounds(tokens: list[Token]) -> list[Token]:
    """Collapse ``X``, ``-``, ``Y`` token triples into a single
    ``XY`` token when both flanking tokens are alphabetic and the
    joined form is a known surface in the analyzer index. A noun known
    only with its hyphen (``may-ari``) keeps it.

    When the right flanker carries the bound ``-ng`` linker
    (``kani-kaniyang``, ``daan-daang``, ``humigit-kumulang`` —
    note the last one's ``-ng`` is part of the lex entry, not the
    bound linker), the merge tries both the literal join and a
    join-with-``ng``-stripped form. If only the stripped form is
    known, the merge emits two tokens: the merged compound and a
    synthetic ``-ng`` linker token (mirroring
    :func:`split_linker_ng`'s emit shape) so the downstream
    grammar sees a uniform ``Compound + PART[LINK=NG]``
    sequence.

    Symbolic-arithmetic ``-`` between digits is preserved because
    both flanking tokens fail the ``isalpha()`` check; non-canonical
    hyphenated compounds (``Mr-Juan``, ``foo-bar``) are preserved
    because neither variant of the joined form is in the lex.
    """
    from ..morph.analyzer import _get_default

    analyzer = _get_default()
    out: list[Token] = []
    i = 0
    n = len(tokens)
    while i < n:
        if (
            i + 2 < n
            and tokens[i + 1].surface == "-"
            # The tokenizer has already joined the prefix of
            # *pag-iyak-iyak* (#318).
            and tokens[i].surface.replace("-", "").isalpha()
            and tokens[i + 2].surface.isalpha()
        ):
            x = tokens[i]
            y = tokens[i + 2]
            # The root of *mag-window-shopping* has a hyphen itself (#319).
            if (
                i + 4 < n
                and tokens[i + 3].surface == "-"
                and tokens[i + 4].surface.isalpha()
            ):
                z = tokens[i + 4]
                whole = _known_compound(x.surface, f"{y.surface}-{z.surface}")
                if whole is not None:
                    out.append(Token(whole, whole.lower(), x.start, z.end))
                    i += 5
                    continue
            # *Patong* was split into *pato* "duck" and the linker, but
            # *patung-patong* is one word (#318).
            if (
                i + 3 < n
                and tokens[i + 3].surface == "-ng"
                and tokens[i + 3].start == y.end
            ):
                whole = _known_compound(x.surface, y.surface + "ng")
                if whole is not None:
                    end = tokens[i + 3].end
                    out.append(Token(whole, whole.lower(), x.start, end))
                    i += 4
                    continue
            whole = _known_compound(x.surface, y.surface)
            if whole is not None:
                out.append(Token(
                    surface=whole,
                    norm=whole.lower(),
                    start=x.start,
                    end=y.end,
                ))
                i += 3
                continue
            # Phase 10.Y: when ``x`` is itself a CC-final-prefix + vowel-
            # initial-stem form (``Nagarte`` = ``nag`` + ``arte``), the
            # analyzer index now keys the inflected-moderative output
            # under the hyphenated canonical form (``nag-artearte``,
            # not ``nagartearte``). The hyphenless ``joined`` above
            # doesn't hit; try the hyphen-inserted variant too. The
            # hyphen-insertion split is unambiguous because
            # :data:`CC_FINAL_PREFIXES` is a closed set and the regex
            # matches longest-first.
            prefix_split = _split_cc_prefix(x.surface.lower())
            if prefix_split is not None:
                prefix, base = prefix_split
                joined_with_hyphen = f"{prefix}-{base}{y.surface.lower()}"
                if analyzer.is_known_surface(joined_with_hyphen):
                    # Preserve x.surface's original casing on the
                    # emitted surface (mirrors the bare-join path's
                    # ``surface=joined`` convention).
                    cased_x_prefix = x.surface[: len(prefix)]
                    cased_x_base = x.surface[len(prefix):]
                    emitted_surface = (
                        f"{cased_x_prefix}-{cased_x_base}{y.surface}"
                    )
                    out.append(Token(
                        surface=emitted_surface,
                        norm=joined_with_hyphen,
                        start=x.start,
                        end=y.end,
                    ))
                    i += 3
                    continue
            # Bound -ng linker carve-out: ``kani-kaniyang`` →
            # ``kanikaniya`` + synthetic ``-ng`` linker token.
            if y.surface.lower().endswith("ng") and len(y.surface) > 2:
                y_stem = y.surface[:-2]
                joined_stem = _known_compound(x.surface, y_stem)
                if joined_stem is None:
                    # *Kaluma-lumaang* has lost the *n* of *-an* (#318).
                    joined_stem = _known_compound(x.surface, y_stem + "n")
                if joined_stem is not None:
                    stem_end = x.start + len(x.surface) + 1 + len(y_stem)
                    out.append(Token(
                        surface=joined_stem,
                        norm=joined_stem.lower(),
                        start=x.start,
                        end=stem_end,
                    ))
                    out.append(Token(
                        surface="-ng",
                        norm="-ng",
                        start=stem_end,
                        end=y.end,
                    ))
                    i += 3
                    continue
        out.append(tokens[i])
        i += 1
    return out
