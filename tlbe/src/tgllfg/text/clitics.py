# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/text/clitics.py

"""Token-stream pre-passes between tokenize and morph analysis:

* :func:`split_enclitics` splits hand-marked ``host=enc`` orthography
  (a development convention) into separate host and enclitic tokens.
* :func:`split_linker_ng` splits the bound linker enclitic ``-ng``
  off of vowel-final hosts (``batang`` → ``bata`` + ``-ng``). The
  split is informed by the morph analyzer: a ``Vng`` surface that is
  itself a known full form (e.g. ``bumibilang``, ``darating``) is
  left untouched; only when the full surface is unknown AND the
  stem is known does the split fire. The synthetic ``-ng`` token
  carries that exact surface so it cannot collide with the
  standalone case marker ``ng``.
* :func:`split_apostrophe_t` (Phase 5k Commit 2) merges the
  post-vowel bound-clitic ``'t`` (= contracted ``at`` "and") into a
  synthetic ``at`` token. The tokenizer's ``\\w+|\\S`` regex splits
  ``Maria't`` into three tokens (``Maria`` / ``'`` / ``t``); this
  pre-pass collapses the apostrophe + ``t`` pair into one ``at``
  token routing to the standalone Phase 5k Commit 1 ``at``
  PART[COORD=AND] lex entry.
* :func:`split_apostrophe_ng` turns the ``'ng`` of ``Sino'ng`` into the
  same ``-ng`` token as in ``Sinong`` (#290).
* :func:`join_contractions` gives ``p'ano`` the norm of ``paano`` (#319).
"""

import re

from ..clitics import ends_with_question_word
from ..core.common import Token

ENCLITICS = {"na", "pa", "ba", "din", "rin", "yata", "man", "daw", "raw", "lang"}

_VOWEL_NG_END = re.compile(r"^(.+[aeiouAEIOU])ng$")


def split_enclitics(tokens: list[Token]) -> list[Token]:
    """Split annotated enclitic attachments of the form
    ``host=enclitic`` (e.g. ``kumain=na``) into two tokens. The
    split fires only when the host is non-empty AND the suffix is a
    known enclitic from :data:`ENCLITICS`; otherwise the token is
    preserved unchanged. This guards against eating the standalone
    ``=`` symbol (the digit-tokenization closing deferral added it
    as a symbolic equality PART for arithmetic) and against the
    pre-2026-05-04 silent drop of the post-``=`` portion when it
    wasn't a recognised enclitic.

    *Ayoko* "I don't like" is *ayaw ko* said fast, so it becomes two tokens
    too, and *ayokong* three (#318).
    """
    out: list[Token] = []
    for t in tokens:
        if t.norm in ("ayoko", "ayokong"):
            host = "Ayaw" if t.surface[0].isupper() else "ayaw"
            out.append(Token(host, "ayaw", t.start, t.start + 3))
            out.append(Token("ko", "ko", t.start + 3, t.start + 5))
            if t.norm == "ayokong":
                out.append(Token("-ng", "-ng", t.start + 5, t.end))
        elif "=" in t.surface:
            base, after = t.surface.split("=", 1)
            if base and after in ENCLITICS:
                out.append(Token(base, base.lower(), t.start, t.start+len(base)))
                out.append(Token(after, after.lower(), t.start+len(base)+1, t.end))
            else:
                out.append(t)
        else:
            out.append(t)
    return out


_VOWELS = "aeiouAEIOU"
_THERE_IS = frozenset({"wala", "mayroon", "meron"})
_PERSONAL_MARKERS = frozenset({"si", "ni", "kay", "sina", "nina", "kina"})

# Apostrophe glyphs the bound-clitic splitters accept in the ``[X, ', C]``
# slot. The OCR'd reference corpora render the ``'y`` / ``'t`` enclitic
# apostrophe variously as a straight quote, a bullet (U+2022), or a
# middle dot (U+00B7) — ``Kayo•y`` / ``ko•y`` / ``bawa•t``. The
# vowel-final-host + bare-``y``/``t``-follower guard keeps this from
# firing on the hyphen-redup (``dala•dalawa``) or leading-bullet
# (``•Juan``) uses of the same glyphs.
_APOSTROPHE_LIKE = ("'", "•", "·")


def _is_apostrophe(host: Token, mark: Token, letter: Token) -> bool:
    """True if `mark` joins `letter` to `host`. The curly one, which phones
    and word processors type, is also a closing quotation mark, so it
    counts only between two letters (#318)."""
    return mark.surface in _APOSTROPHE_LIKE or (
        mark.surface == "’"
        and mark.start == host.end
        and letter.start == mark.end
    )

# Words shortened in the middle: what is on each side of the apostrophe, and
# the full word. *'Yun* and *'wag* have lost their first letters, so the
# lexicon has them as words of their own.
CONTRACTIONS = {
    ("p", "ano"): "paano",
    ("ganu", "n"): "ganoon",
    ("gano", "n"): "ganoon",
}


def join_contractions(tokens: list[Token]) -> list[Token]:
    """Make one token of the three in ``p'ano`` and ``ganu'n`` (#319), with
    the full word (``paano``, ``ganoon``) as its surface and norm."""
    out: list[Token] = []
    i = 0
    while i < len(tokens):
        host = tokens[i]
        if (
            i + 2 < len(tokens)
            and _is_apostrophe(*tokens[i:i + 3])
            and tokens[i + 1].start == host.end
            and tokens[i + 2].start == tokens[i + 1].end
        ):
            word = CONTRACTIONS.get((host.norm, tokens[i + 2].norm))
            if word is not None:
                surface = word.capitalize() if host.surface[0].isupper() else word
                out.append(Token(surface, word, host.start, tokens[i + 2].end))
                i += 3
                continue
        out.append(host)
        i += 1
    return out


# Phase 10.J.post-8.4: explicit map of <host> norm → canonical
# <host>ng full form for the apostrophe-variant collapse path in
# :func:`split_apostrophe_t`. Used only when ``<host>t`` is not a
# known surface; small explicit registry rather than a generic
# ``<host>ng`` lookup because the productive ``-ng`` linker /
# particle suffix is too widely-distributed for the lookup alone
# (``na't`` → ``na + at`` is the productive reading, NOT ``na't`` →
# ``nang``). Currently a single entry; add forms as they attest.
_T_NG_VARIANTS = {
    "hangga": "hanggang",  # "until/as long as"
}


def split_apostrophe_t(tokens: list[Token]) -> list[Token]:
    """Merge the post-vowel bound clitic ``'t`` into a synthetic
    ``at`` token.

    The bound clitic ``'t`` is the post-vowel contraction of the
    additive coordinator ``at`` "and" (Phase 5k Commit 1
    PART[COORD=AND]). It surfaces in:

    * NP-level coordination: ``Maria't Juan`` (= ``Maria at Juan``).
    * Coordinated cardinals: ``isa't kalahati`` "one and a half";
      ``apat na pu't lima`` 45; ``isang daan at dalawampu`` 120
      vs ``isang daa't dalawampu``.
    * Other lexicalised doublets where post-vowel ``'t`` joins two
      NPs / NUMs.

    The tokenizer's ``\\w+|\\S`` regex splits ``Maria't`` (or the
    space-separated ``Maria 't``) into three tokens:
    ``[Maria, ', t]``. This pre-pass collapses any
    ``[X, ', t]`` triple where ``X`` ends in a vowel into
    ``[X, at]`` (a synthetic ``at`` token spanning the original
    ``'`` and ``t`` positions). The synthetic token's surface is
    ``at`` so it routes to the same Phase 5k Commit 1 ``at``
    PART[COORD=AND] lex entry as the standalone form.

    Runs before :func:`split_linker_ng` so the synthesised ``at``
    is in place before bound-``-ng`` detection (no interaction in
    practice — ``at`` doesn't end in ``-ng``).
    """
    # Phase 9.X.c6: prefer the lexically-joined ``Xt`` form when it
    # is itself a known surface — ``sapagka't`` (= ``sapagkat``
    # "because", written with internal apostrophe) collapses to a
    # single ``sapagkat`` token rather than ``sapagka`` + ``at``.
    # The ``sapagka + at`` reading would be semantically nonsense
    # ("because and"); the joined form is the canonical lex entry.
    #
    # Phase 10.J.post-8.4 extends the c6 collapse with a second
    # known-surface lookup: ``Xng`` (the ``-ng`` restore). When
    # ``Xt`` is not lex but ``Xng`` is, the apostrophe represents
    # the dropped ``ng`` of a fixed conjunctive adverb. Attested:
    # ``hangga't`` (= ``hanggang`` "until/as long as") — `hanggat`
    # is not lex, but `hanggang` is. The default ``hangga at``
    # reading is semantically wrong ("as long as AND").
    from ..morph.analyzer import _get_default
    analyzer = _get_default()
    out: list[Token] = []
    i = 0
    n = len(tokens)
    while i < n:
        host = tokens[i]
        if (
            i + 2 < n
            and _is_apostrophe(*tokens[i:i + 3])
            and tokens[i + 2].norm == "t"
            and host.surface
            and host.surface[-1] in _VOWELS
        ):
            joined_t = host.surface + "t"
            if (
                analyzer.is_known_surface(joined_t.lower())
                # *Sago't gulaman* is "sago and jelly", not *sagot*
                # "answer" (#318).
                and not analyzer.is_known_surface(host.norm)
            ):
                # Joined ``Xt`` is a known lex entry (e.g. ``sapagkat``).
                # Emit single token with surface = joined form, spanning
                # the original X + ' + t positions.
                out.append(Token(
                    surface=joined_t,
                    norm=joined_t.lower(),
                    start=host.start,
                    end=tokens[i + 2].end,
                ))
                i += 3
                continue
            if host.norm in _T_NG_VARIANTS:
                # post-8.4: ``<host>'t`` is an orthographic variant of
                # the ``<host>ng`` canonical (currently only
                # ``hangga't`` → ``hanggang``). Emit single token.
                canonical = _T_NG_VARIANTS[host.norm]
                preserved_case = host.surface + canonical[len(host.norm):]
                out.append(Token(
                    surface=preserved_case,
                    norm=canonical,
                    start=host.start,
                    end=tokens[i + 2].end,
                ))
                i += 3
                continue
            out.append(host)
            ap_start = tokens[i + 1].start
            t_end = tokens[i + 2].end
            out.append(Token(
                surface="at", norm="at",
                start=ap_start, end=t_end,
            ))
            i += 3
        else:
            out.append(host)
            i += 1
    return out


def split_apostrophe_y(tokens: list[Token]) -> list[Token]:
    """Merge the post-vowel bound clitic ``'y`` into a synthetic
    ``ay`` token.

    The bound clitic ``'y`` is the post-vowel contraction of the
    topic-comment particle ``ay`` (Phase 4 §7.13 ay-fronted topic
    construction). It surfaces wherever ``ay`` would: between a
    fronted topic and the comment clause when the topic ends in a
    vowel. Examples:

    * ``Ang tawag nila rito'y siyesta.`` (= ``rito ay siyesta``).
    * ``Mangyari'y mahirap...`` (= ``Mangyari ay mahirap...``).
    * ``Ang malalakas na hangin nito'y nakapipinsala...``
      (= ``nito ay nakapipinsala...``).

    The tokenizer's ``\\w+|\\S`` regex splits ``rito'y`` (or the
    space-separated ``rito 'y``) into three tokens:
    ``[rito, ', y]``. This pre-pass collapses any
    ``[X, ', y]`` triple where ``X`` ends in a vowel into
    ``[X, ay]`` (a synthetic ``ay`` token spanning the original
    ``'`` and ``y`` positions). The synthetic token's surface is
    ``ay`` so it routes to the existing ``ay`` PART[LINK=AY]
    lex entry.

    Mirrors :func:`split_apostrophe_t` (Phase 5k Commit 2) in
    shape — both merge a ``[X, ', <C>]`` triple into a synthetic
    function-word token when X is vowel-final.

    Phase 10.J.post-8.4: also attempt an ``-n`` restore on the
    host. The fixed adverbs ``kadalasan`` "usually", ``minsan``
    "sometimes", ``karaniwan`` "ordinarily" are conventionally
    written with a dropped ``-n`` before the ``'y`` clitic
    (``Kadalasa'y``, ``minsa'y``, ``Karaniwa'y``). When the bare
    host ``<X>`` is unknown but ``<X>n`` is a known surface, emit
    ``<X>n`` instead of ``<X>`` followed by the synthetic ``ay``.
    *Ika'y* gets back the ``-w`` of *ikaw* the same way (#318).
    """
    from ..morph.analyzer import _get_default
    analyzer = _get_default()
    out: list[Token] = []
    i = 0
    n = len(tokens)
    while i < n:
        host = tokens[i]
        if (
            i + 2 < n
            and _is_apostrophe(*tokens[i:i + 3])
            and tokens[i + 2].norm == "y"
            and host.surface
            and host.surface[-1] in _VOWELS
        ):
            ap_start = tokens[i + 1].start
            y_end = tokens[i + 2].end
            # *Karaniwa'y* has lost the *n* of *karaniwan*, and *ika'y*
            # the *w* of *ikaw* (#318).
            whole = None
            if not analyzer.is_known_surface(host.norm):
                whole = next(
                    (
                        host.surface + letter for letter in "nw"
                        if analyzer.is_known_surface(host.norm + letter)
                    ),
                    None,
                )
            if whole is not None:
                # Restore the lost consonant so the analyzer hits
                # the canonical adverb (Kadalasan / minsan / karaniwan / ikaw).
                # Span covers the original host position; the synthetic
                # ``ay`` covers the ``'y`` glyph positions.
                out.append(Token(
                    surface=whole, norm=whole.lower(),
                    start=host.start, end=host.end,
                ))
            else:
                out.append(host)
            # The *y* of *kuwarenta'y singko* "45" is Spanish "and" (#319).
            word = "y" if _is_spanish_tens(host) else "ay"
            out.append(Token(
                surface=word, norm=word,
                start=ap_start, end=y_end,
            ))
            i += 3
        else:
            out.append(host)
            i += 1
    return out


def _is_spanish_tens(token: Token) -> bool:
    """True for *beynte*, *treynta*, *kuwarenta* and *singkuwenta*."""
    from ..morph.analyzer import _get_default

    return any(
        a.feats.get("SPANISH") is True
        and a.feats.get("CARDINAL_VALUE") in ("20", "30", "40", "50")
        for a in _get_default().analyze_one(token)
    )


def split_apostrophe_ng(tokens: list[Token]) -> list[Token]:
    """Merge the ``'`` and ``ng`` of ``Sino'ng`` into one ``-ng`` token.

    ``Sino'ng`` and ``Sinong`` are two spellings of the same word (#290),
    so both give ``sino`` and ``-ng``. Other words are left alone: the
    apostrophe is only usual in a question, after the question word or a
    particle (``Ano'ng kinain mo?``, ``Ano ba'ng kinain mo?``).
    """
    out: list[Token] = []
    for t in tokens:
        if (
            t.norm == "ng"
            and len(out) >= 2
            # Phones and word processors type the curly one.
            and out[-1].surface in (*_APOSTROPHE_LIKE, "’")
            and out[-1].start == out[-2].end
            and out[-1].end == t.start
            and out[-2].surface[-1] in _VOWELS
            and _follows_question_word(out[:-1])
        ):
            apostrophe = out.pop()
            out.append(Token("-ng", "-ng", apostrophe.start, t.end))
        else:
            out.append(t)
    return out


def _follows_question_word(tokens: list[Token]) -> bool:
    """True if `tokens` ends with a question pronoun, or with one and
    the particles behind it."""
    from ..morph.analyzer import _get_default

    analyzer = _get_default()
    return ends_with_question_word([analyzer.analyze_one(t) for t in tokens])


def _is_adjective_and_linker(tokens: list[Token], i: int) -> bool:
    """True if the adjective at ``i`` is a shorter one with *-ng*, because
    the word after it is what it describes: ``matabang bata`` "fat child",
    but ``Matabang ang pakwan.`` "The watermelon is bland." (#319)."""
    from ..morph.analyzer import _get_default

    analyzer = _get_default()
    word = tokens[i]
    stem = word.surface.removesuffix("ng")
    shorter = Token(stem, stem.lower(), word.start, word.start + len(stem))
    if not all(
        any(a.pos == "ADJ" for a in analyzer.analyze_one(t))
        for t in (word, shorter)
    ):
        return False
    return any(
        a.pos in ("NOUN", "ADJ", "VERB", "NUM", "_UNK")
        for t in tokens[i + 1:i + 2] for a in analyzer.analyze_one(t)
    )


def _is_name_and_linker(tokens: list[Token], i: int) -> bool:
    """Whether an unknown word is a name with a linker: ``Gusto ni Lindang
    matulog.`` "Linda wants to sleep." (#330).

    Only between *ni* or its kind and a verb, and only if the name still has
    two syllables without *-ng*. In ``Gusto ni Feng na matulog`` and ``Kumain
    si Lumbang kahapon`` the name itself ends in *ng*.
    """
    from ..morph.analyzer import _get_default

    name = tokens[i].surface
    stem = name.removesuffix("ng")
    if (
        i == 0
        or i + 1 == len(tokens)
        or not name[0].isupper()
        or tokens[i - 1].norm not in _PERSONAL_MARKERS
        or sum(c in _VOWELS for c in stem) < 2
    ):
        return False
    return any(
        a.pos == "VERB" for a in _get_default().analyze_one(tokens[i + 1])
    )


def _is_already_and_linker(tokens: list[Token], i: int) -> bool:
    """True for the *nang* of ``Wala nang tubig sa pitsel.`` "There isn't any
    more water in the pitcher" (S&O 1972 p. 430) and ``Mayroon nang parke.``
    "There is a park now" (Zamar 2023 §11.4.2), which is *na* "already" and
    the linker, as *pang* is *pa* and the linker (#332).

    Before a verb (``Wala nang dumarating.``), ``cfg/clause.py`` has a rule for
    *nang* itself.
    """
    from ..morph.analyzer import _get_default

    if (
        tokens[i].norm != "nang"
        or i == 0
        or i + 1 == len(tokens)
        or tokens[i - 1].norm not in _THERE_IS
    ):
        return False
    after = tokens[i + 1]
    word = after.norm.removesuffix("ng")  # *malaking bahay* "big house"
    return after.norm == "mga" or any(
        a.pos in ("NOUN", "ADJ", "NUM", "Q")
        for t in (after, Token(word, word, after.start, after.end))
        for a in _get_default().analyze_one(t)
    )


def split_linker_ng(tokens: list[Token]) -> list[Token]:
    """Split the bound linker ``-ng`` from vowel-final hosts.

    The decision rule:

    * If it is *nang* between *wala* or *mayroon* and a noun, split it into
      *na* and the linker (:func:`_is_already_and_linker`).
    * Else, if the surface is itself a known full form (verb / noun /
      particle / pronoun in the analyzer index), keep it intact.
      This protects the 122+ verb forms ending in ``Vng``
      (``bumibilang``, ``darating``, ...).
    * Else, if the stem (surface without trailing ``ng``) is a known
      surface, split into stem + synthetic ``-ng`` token.
    * Else, if the n-restored stem (the stem with trailing ``n``
      appended) is a known surface, split into the n-restored stem
      + synthetic ``-ng`` token. This covers the 1sg / 1pl.excl /
      1pl.incl DAT pronoun preposed forms ``aking`` / ``aming`` /
      ``ating`` (from ``akin`` / ``amin`` / ``atin`` via
      n-deletion sandhi before the bound ``-ng`` linker — Phase 5f
      closing deferral on the generic preposed-possessor
      construction).
    * Else, if it is a name before a verb (*ni Lindang matulog*), split it
      (:func:`_is_name_and_linker`).
    * Else, leave intact (will fall through to ``_UNK``).

    The synthetic linker token uses surface ``-ng`` so its morph
    lookup hits the dedicated ``-ng`` particle entry rather than the
    standalone genitive case marker ``ng``.
    """
    from ..morph.analyzer import _get_default

    analyzer = _get_default()
    out: list[Token] = []
    n = len(tokens)
    for i, t in enumerate(tokens):
        m = _VOWEL_NG_END.match(t.surface)
        if m is None:
            out.append(t)
            continue
        if (
            analyzer.is_known_surface(t.norm)
            and not _is_already_and_linker(tokens, i)
            and not _is_adjective_and_linker(tokens, i)
        ):
            out.append(t)
            continue
        # Phase 8.L Commit 4 left-flanker carve-out: when this
        # token is immediately followed by ``-`` + alphabetic,
        # it's the LEFT flanker of a hyphen compound (e.g.,
        # ``Kasing-edad``). Defer to :func:`merge_hyphen_compounds`
        # in that case rather than preemptively peeling ``-ng``
        # off the left flanker — otherwise the canonical
        # hyphen-joined form (``kasingedad``) is unreachable.
        # The right-flanker case (``kani-kaniyang``) is
        # unaffected because the right flanker doesn't see the
        # next-`-` lookahead.
        # The right flanker can have a linker itself: ``labing-isang``.
        if (
            i + 2 < n
            and tokens[i + 1].surface == "-"
            and tokens[i + 2].surface.isalpha()
            and any(
                analyzer.is_known_surface((t.surface + hyphen + right).lower())
                for hyphen in ("", "-")
                for right in (
                    tokens[i + 2].surface,
                    tokens[i + 2].surface.removesuffix("ng"),
                )
            )
        ):
            out.append(t)
            continue
        stem = m.group(1)
        n_restored = stem + "n"
        stem_known = analyzer.is_known_surface(stem.lower())
        n_restored_known = analyzer.is_known_surface(n_restored.lower())
        # Phase 9.X.c33: when both stem and n-restored stem are known,
        # prefer the n-restored split only when n-restored is a 2P
        # clitic. The audit's only ambiguous case is ``ding``:
        # stem ``di`` (PART[NEG_TAG], non-clitic) and n-restored
        # ``din`` (PART[ADV=ALSO], is_clitic 2P) are both known.
        # The natural reading of ``X ding Y`` is ``X din-LINK Y``
        # (additive 2P clitic with bound linker).
        # Counter-case ``iyong``: stem ``iyo`` (PRON[2sg DAT]) is
        # the right split — n-restored ``iyon`` (DET[DEM-DIST])
        # is not a clitic, so the rule sticks with stem.
        prefer_n_restored = False
        if n_restored_known and stem_known:
            nr_lower = n_restored.lower()
            nr_analyses = analyzer._index.particles.get(nr_lower, [])
            prefer_n_restored = any(
                m.feats.get("is_clitic") is True for m in nr_analyses
            )
        if n_restored_known and (prefer_n_restored or not stem_known):
            stem_end = t.start + len(stem)
            out.append(Token(
                surface=n_restored, norm=n_restored.lower(),
                start=t.start, end=stem_end,
            ))
            out.append(Token(surface="-ng", norm="-ng", start=stem_end, end=t.end))
            continue
        if stem_known or _is_name_and_linker(tokens, i):
            stem_end = t.start + len(stem)
            out.append(Token(
                surface=stem, norm=stem.lower(),
                start=t.start, end=stem_end,
            ))
            out.append(Token(surface="-ng", norm="-ng", start=stem_end, end=t.end))
            continue
        out.append(t)
    return out
