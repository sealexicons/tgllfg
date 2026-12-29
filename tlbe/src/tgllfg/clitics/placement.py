# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Pre-parse Wackernagel-cluster reordering.

Algorithm
---------

1. Scan the morph-analyzed token sequence for the **placement
   anchor** — by default the first verb token ("V token"). When no
   verb is present (Phase 5e Commit 22 lift of the Phase 4 §7.3
   verbless-fragment deferral), fall back to the first non-clitic,
   non-punctuation, non-``PART[POLARITY=NEG]`` token. This covers
   verbless predicate constructions like ``Maganda na ka``
   "You are beautiful already" (adj-pred + adv enclitic + 2sg-NOM
   clitic), where ``maganda`` serves as the predicate anchor and
   the cluster is built post-anchor exactly as in the verbed case.
2. Collect every other token whose primary analysis carries
   ``is_clitic=True`` (any analysis among its candidates). These are
   pronominal clitics (``PRON``) and adverbial enclitics (``PART``).
   **Exception** (Phase 5c §7.8 follow-on): a pronominal clitic
   immediately following a NOUN is the possessor of that noun
   (``ang libro ko``), not a clause-level clitic. Such tokens are
   left in place so the grammar's NP-internal possessive rule
   binds them as ``POSS``.
3. Remove the remaining clitics from their original positions,
   leaving a cluster-free skeleton.
4. Insert all moved clitics immediately after the anchor, sorted
   by the priorities in the lexicon (``data/tgl/clitics.yaml``).
   Clitics not in the priority table sort after the listed ones
   (priority = ``DEFAULT_PRIORITY``).

Before step 1, the pronouns between *huwag* and its linker go behind the
predicate, with *ito* or *iyan* (``Huwag mo itong kainin.``, #288). *Ito*
between *hindi*, a time or a place and the verb goes behind the verb
(``Kahapon ko ito kinain.``, #334).

A time or place before the clause has the pronouns behind it (``Bukas ng gabi
siya aalis.``, ``Sa bahay siya kumain.``). They go to the predicate that
follows. A pronoun inside the phrase stays there, and the sentence is rejected
(``*Bukas siya ng gabi aalis.``, ``*Sa bahay siya ni Ana kumain.``, #334). *Ko*
and its kind may be who acts or whose place it is (:func:`_is_owner_of_place`).

*Palagi*, *bigla* and their kind have the pronouns between them and the linker
(``Palagi kang nasa bahay.``, #334). They go to the predicate as well
(:func:`_predicate_after_linked_adverb`).

Other tokens that are not clitics keep their original relative order.
Words preceding the anchor (e.g. the negation particle ``hindi``)
are unaffected — they remain ahead of the anchor. Any non-possessor
clitic appearing before the anchor is hoisted out and lands in the
post-anchor cluster, which is the desired Wackernagel surface form.

The ``-ng`` of *sinong* and *anong* is the linker or *ang*
(``Sinong kumain?``, #290). That is decided first, from the words around it, and
so are a few other words with two readings, such as *dahil* and *bago*.

A pronoun that is the subject of *wala* "not at" stays behind it
(``Wala siya sa bahay.``, #289).

If the input sentence has neither a verb nor any other anchor
candidate, *wala* with such a subject is the anchor (``Wala pa siya.``).
Without that (e.g., the input is empty, all clitics, or only
punctuation), no reordering is performed.

*Na* "already" stays behind a number phrase that is the predicate, and a
pronoun that is its subject stays there too (``Limang taon na siya.``, #293).
If the number says how long something goes on, both belong to the clause
behind the linker (``Limang taon na akong nagtatrabaho.``), and *nang* is *na*
and the linker (``Limang taon nang nagtatrabaho si Ana.``, #334).
"""

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import takewhile

from tgllfg.core.common import MorphAnalysis, Token
from tgllfg.core.feats import (
    FREQUENCIES_WITH_LINKER, LINKED_ADVERBS, PARTS_OF_DAY, TIME_CLASSES,
    UNLINKED_ADVERBS, UNLINKED_FREQUENCIES,
)

DEFAULT_PRIORITY: int = 999

# Nouns in a time phrase, with *medya* "half past" (#291)
_TIME_NOUN_CLASSES = (*TIME_CLASSES, "FRACTION")
# Adverbs that say how long, also in *buong maghapon* (#334)
_WHOLE_DAY = ("maghapon", "magdamag")


@dataclass(frozen=True)
class CliticOrder:
    """Priority table for clitic surfaces. Lower priority sorts
    earlier in the cluster."""

    priorities: Mapping[str, int]

    def priority_for(self, surface: str) -> int:
        return self.priorities.get(surface.lower(), DEFAULT_PRIORITY)


def _get_default_order() -> CliticOrder:
    """The order in the lexicon that the parser uses."""
    from ..morph.analyzer import _get_default

    return CliticOrder(priorities=_get_default().clitic_priorities)


def _is_clitic_token(cands: list[MorphAnalysis]) -> bool:
    """A token is treated as a clitic if any of its candidate analyses
    declares ``is_clitic=True``."""
    return any(ma.feats.get("is_clitic") is True for ma in cands)


def _is_verb_token(cands: list[MorphAnalysis]) -> bool:
    return any(ma.pos == "VERB" for ma in cands)


def _is_noun_after_sa(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for a word after *sa* that can be a noun: *ibaba* in *May mga
    bisita po tayo sa ibaba* is "downstairs", not "take down" (#318)."""
    return (
        i > 0
        and any(
            ma.pos == "ADP" and ma.feats.get("CASE") == "DAT"
            and not ma.feats.get("DEM")
            for ma in analyses[i - 1]
        )
        and any(ma.pos == "NOUN" for ma in analyses[i])
    )


def _is_neg_part(cands: list[MorphAnalysis]) -> bool:
    """``PART[POLARITY=NEG]`` — ``hindi`` / ``huwag``. These sit
    pre-predicate and don't serve as the placement anchor."""
    return any(
        ma.pos == "PART" and ma.feats.get("POLARITY") == "NEG"
        for ma in cands
    )


def _is_punct_token(cands: list[MorphAnalysis]) -> bool:
    return any(ma.pos == "PUNCT" for ma in cands)


def _is_comma_token(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.pos == "PUNCT" and ma.feats.get("PUNCT_CLASS") == "COMMA"
        for ma in cands
    )


def _is_question_word_before_comma(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True for ``bakit`` in ``Bakit, kilala mo ba si Felix?`` "Why, do
    you know Felix?" (#302), also with particles before the comma
    (``Bakit po, ...``). It is outside the clause that follows, so it
    isn't the predicate. In ``Sino ba siya, Juan?`` it is: the pronoun
    is its subject."""
    if not any(ma.feats.get("WH") is True for ma in analyses[i]):
        return False
    after = next(
        (cands for cands in analyses[i + 1:] if not _is_adv_clitic(cands)),
        [],
    )
    return _is_comma_token(after)


def _find_verbless_anchor(
    analyses: list[list[MorphAnalysis]],
) -> int | None:
    """Phase 5e Commit 22: find the placement anchor for verbless
    inputs. The anchor is the first token that's not a clitic, not
    a PART (modifier / linker / negation), and not punctuation. This
    covers NOUN/ADJ/ADP predicate heads (``Maganda na ka``,
    ``Bata ka``, ``Dito siya``) and lets the same cluster machinery
    used for verbed clauses apply uniformly.

    Phase 5n.A Commit 2 (§18 L69 follow-on): the prior heuristic
    skipped only ``PART[POLARITY=NEG]``, which matched ``hindi`` /
    ``huwag`` but not the Phase 5h comparative ``Mas`` or the
    Phase 5h intensifier ``Lubos`` (PART[INTENSIFIER=YES]). When
    Commit 2 lifted ``is_clitic: true`` onto the NOM-PRONs, the
    placement pass started picking these prefix-PARTs as the anchor
    and hoisting the PRON to a wrong cluster slot
    (``Mas matalino siya`` reordered to ``Mas siya matalino``,
    breaking the predicative-comparative grammar). Skipping all
    PART tokens (they aren't predicate heads in Tagalog, except for
    *nandito* and its set) generalises the heuristic correctly.

    A time before the clause isn't its predicate (#334): ``Kanina, masaya
    siya.``, ``Kahapon maganda siya.``

    Returns ``None`` if no anchor is found (input is empty, all
    clitics, or only punctuation / PART). Caller falls back to
    no-op."""
    start = _after_first_phrase(analyses)
    # ``Buong araw akong wala sa bahay.``
    length = _length_end(analyses, start)
    if length is not None:
        link = _pronouns_end(analyses, length)
        if link < len(analyses) and _is_linker(analyses[link]):
            predicate = _predicate_end_after(analyses, link)
            if predicate is not None:
                return predicate
    for i, cands in enumerate(analyses[start:], start):
        if not cands:
            continue
        if _is_clitic_token(cands):
            continue
        if _is_punct_token(cands):
            continue
        if _is_question_word_before_comma(analyses, i):
            continue
        # *Dahil* before a clause, as in ``dahil kasama mo ako`` (#332)
        if i == 0 and any("COMP_TYPE" in ma.feats for ma in cands) and not (
            any(ma.pos == "ADP" for cs in analyses[1:2] for ma in cs)
        ):
            continue
        # ``Hindi siya laging nasa bahay.``: the predicate is behind the
        # linker (#334)
        if _is_linked_adverb(cands) and _is_linker(
            [ma for word in analyses[i + 1:i + 2] for ma in word]
        ):
            return _predicate_end_after(analyses, i + 1)
        # *Nandito* "is here" and its set are the only PARTs that are
        # predicates by themselves:
        # ``Nandito ba siya?`` (#286).
        if any(
            ma.feats.get("LOC_EXISTENTIAL") is True and "DEIXIS" in ma.feats
            for ma in cands
        ):
            return i
        # Skip PART-only tokens — they're modifiers (negation,
        # comparative ``mas``, intensifier ``lubos`` /
        # ``masyado``, linkers ``-ng`` / ``na``, ``ay`` fronter,
        # subordinators, etc.), never predicate heads.
        if all(ma.pos == "PART" for ma in cands):
            continue
        # Phase 5n.B Commit 17: ``hindi`` now has both a
        # PART[POLARITY=NEG] entry (negation, particles.yaml) and
        # a PRON[INTERJ=YES, ANSWER=NEG] entry (answer-clause,
        # pronouns.yaml). The all-PART check above no longer
        # skips it because of the PRON reading. Explicitly skip
        # tokens with any negation-PART reading so the verbless-
        # neg-hoist logic still finds the post-NEG anchor (the
        # ADJ / NOUN / ADP predicate head).
        if _is_neg_part(cands):
            continue
        return i
    return None


def _surface_for_priority(cands: list[MorphAnalysis]) -> str:
    """The surface used to look up priority. Use the first analysis's
    lemma — clitics have a stable canonical form (``mo``, ``na``, etc.)
    even when the grammar would treat them with multiple senses."""
    if not cands:
        return ""
    return cands[0].lemma


def _is_pron_clitic(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.feats.get("is_clitic") is True and ma.pos == "PRON" for ma in cands
    )


def _is_adv_clitic(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.feats.get("is_clitic") is True and ma.pos == "PART" for ma in cands
    )


def _is_sentence_initial_particle(cands: list[MorphAnalysis]) -> bool:
    """``PART[DISCOURSE_POS=SENTENCE_INITIAL]`` — discourse-initial
    modal / mood / connective particles (``siguro`` / ``marahil`` /
    ``samakatuwid`` / ...). Phase 5n.B Commit 18 added a polysemous
    second entry for ``siguro`` / ``marahil`` with
    ``CLITIC_CLASS=2P`` to admit clause-medial usage; the placement
    engine skips reordering when this reading is present at a
    pre-anchor position so the original sentence-initial
    interpretation is preserved."""
    return any(
        ma.feats.get("DISCOURSE_POS") == "SENTENCE_INITIAL" for ma in cands
    )


def _is_post_wh_pron_man(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is the EVEN-particle ``man``
    immediately preceded by a wh-PRON, OR by ``pa`` (STILL-clitic)
    that is itself immediately preceded by a wh-PRON.

    Phase 5n.B Commit 22 (§18 L46 + L102): the productive
    negative-indefinite construction ``wh + man`` (``ano man``,
    ``sino man``) requires the ``man`` 2P-clitic to stay
    adjacent to its preceding wh-PRON so the ``PRON →
    PRON[WH=YES] PART[man,ADV=EVEN]`` indef-builder rule can
    fire. Without this exception, the standard 2P-clitic
    placement moves ``man`` to clause-final, breaking the
    adjacency. Suppressing the move here keeps ``ano man`` /
    ``sino man`` parseable; the lexicalized contracted forms
    (``anuman`` / ``sinuman``) are unaffected (single tokens,
    no placement question).

    Phase 10.J.post-12.16: extended to accept the 3-token
    idiom ``wh + pa + man`` (``ano pa man`` "whatever else /
    no matter what", ``sino pa man`` "whoever else"). The
    ``pa`` (STILL) 2P-clitic sits between the wh-PRON and
    ``man``; both must stay adjacent for the new 3-daughter
    indef-builder rule (``PRON[INDEF=NEG_INDEF] → PRON PART
    PART`` in cfg/nominal.py) to fire. PAMILYA/sent-2's
    ``... siyentipiko o ano pa man, ...`` instantiates this.
    Companion helper :func:`_is_pa_between_wh_pron_and_man`
    handles the ``pa`` position (skip the reorder of ``pa``
    when it sits inside the ``wh + pa + man`` idiom).
    """
    if i == 0:
        return False
    if not any(
        ma.feats.get("LEMMA") == "man" and ma.pos == "PART"
        for ma in analyses[i]
    ):
        return False
    prev = analyses[i - 1]
    if any(
        ma.pos == "PRON" and ma.feats.get("WH") is True for ma in prev
    ):
        return True
    # Phase 10.J.post-12.16: accept ``wh + pa + man`` 3-token form.
    # ``man`` preceded by ``pa`` (STILL) that is itself preceded by
    # a wh-PRON.
    if i >= 2 and any(
        ma.pos == "PART" and ma.feats.get("ASPECT_PART") == "STILL"
        for ma in prev
    ):
        prev_prev = analyses[i - 2]
        return any(
            ma.pos == "PRON" and ma.feats.get("WH") is True
            for ma in prev_prev
        )
    return False


def _is_man_after_sakali(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True for *man* in *sakali mang* "in case" (#332)."""
    return (
        i > 0
        and any(ma.lemma == "man" for ma in analyses[i])
        and any(ma.lemma == "sakali" for ma in analyses[i - 1])
    )


def _is_pa_between_wh_pron_and_man(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is the STILL-particle ``pa``
    immediately preceded by a wh-PRON AND immediately followed
    by the EVEN-particle ``man``.

    Phase 10.J.post-12.16: companion to
    :func:`_is_post_wh_pron_man` for the ``wh + pa + man``
    3-token idiom (``ano pa man`` "whatever else", ``sino pa
    man`` "whoever else"). Both ``pa`` and ``man`` are 2P
    clitics that would otherwise be moved to clause-final by
    the standard Wackernagel placement, breaking the fixed
    idiom's adjacency. Suppressing both moves keeps the
    3-daughter ``PRON[INDEF=NEG_INDEF] → PRON PART PART``
    indef-builder rule (cfg/nominal.py) firing intact.

    Drives PAMILYA/sent-2's ``... siyentipiko o ano pa man, ...``
    surface.
    """
    if i == 0 or i + 1 >= len(analyses):
        return False
    if not any(
        ma.pos == "PART" and ma.feats.get("ASPECT_PART") == "STILL"
        for ma in analyses[i]
    ):
        return False
    prev = analyses[i - 1]
    if not any(
        ma.pos == "PRON" and ma.feats.get("WH") is True for ma in prev
    ):
        return False
    nxt = analyses[i + 1]
    return any(
        ma.pos == "PART" and ma.feats.get("LEMMA") == "man"
        for ma in nxt
    )


def _is_post_discourse_head_din(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is the ALSO-clitic ``din`` immediately
    preceded by a multi-word discourse-connective head
    (``gayon`` / ``ganon``).

    Phase 5n.B Commit 23 (§18 L103): the multi-word discourse
    connectives ``gayon din`` / ``ganon din`` "likewise" require
    ``din`` to stay adjacent to its head so the Phase 5m C11
    grammar rule (``PART → PART PART`` matching gayon/ganon +
    din) can fire. Without this exception, the standard 2P-
    clitic placement moves ``din`` to clause-final, breaking
    the adjacency. Suppressing the move here keeps the multi-
    word connectives parseable; the bare ``din`` 2P-clitic
    (``Kumain ako rin/din.``) is unaffected — the gate is
    narrowly scoped to the post-gayon / post-ganon position."""
    if i == 0:
        return False
    if not any(
        ma.feats.get("LEMMA") == "din" and ma.pos == "PART"
        for ma in analyses[i]
    ):
        return False
    prev = analyses[i - 1]
    return any(
        ma.feats.get("LEMMA") in ("gayon", "ganon") and ma.pos == "PART"
        for ma in prev
    )


def _is_existential_head(cands: list[MorphAnalysis]) -> bool:
    """True if ``cands`` carries an existential-head reading
    (``wala`` / ``may`` / ``mayroon``). PART entries with
    ``EXISTENTIAL=True``. Phase 10.J.post-12.2.

    Used by ``_is_post_existential_pa`` (narrow adjacency
    preservation, Layer 2 per user 2026-05-31 direction): the
    existential head opens its own embedded clitic domain inside
    an NP; the aspect-clitic ``pa`` should not be hoisted into
    the matrix Wackernagel cluster when it belongs to that
    domain. Currently scoped narrowly to the NP-internal modifier
    context (``DET ... wala pa -ng N -ng N``); the broader
    domain-aware refactor (existential as inner anchor in
    ``_enclosing_anchor_for_clitic``) is parked for a future PR if
    the narrow guard proves insufficient. See trace in
    ``tmp/trace_placement_walapa.py`` for the diagnosis."""
    return any(
        ma.pos == "PART" and ma.feats.get("EXISTENTIAL") is True
        for ma in cands
    )


def _looks_like_existential_nominal_complement(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if positions ``i+1`` (LINK=NG, in either PART or ADP form)
    and ``i+2`` (an N/NOUN/ADJ token) form the existential's nominal
    complement after a ``pa`` at position ``i``.

    The pattern ``pa LINK[NG] N`` is the signature of an embedded
    existential modifier ``wala pa -ng N`` inside an NP. Standalone
    ``Wala pang asawa.`` also matches this shape; the gate's caller
    further checks the existential head at ``i-1`` for the trigger.
    Phase 10.J.post-12.2."""
    if i + 2 >= len(analyses):
        return False
    next_cands = analyses[i + 1]
    next2_cands = analyses[i + 2]
    has_link_ng = any(
        (ma.pos == "PART" and ma.feats.get("LINK") == "NG")
        or (ma.pos == "ADP" and ma.feats.get("MARKER") == "NG")
        for ma in next_cands
    )
    if not has_link_ng:
        return False
    has_nominal = any(
        ma.pos in ("N", "NOUN", "ADJ")
        for ma in next2_cands
    )
    return has_nominal


def _is_post_existential_pa(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is the ASPECT-clitic ``pa``
    immediately preceded by an existential head (``wala`` / ``may``
    / ``mayroon``) that is itself embedded inside an NP (preceded
    somewhere upstream by a DET/CASE-marker), and followed by an
    existential nominal complement (LINK[NG] + N).

    Phase 10.J.post-12.2 — Layer 2 of the user 2026-05-31 fix for
    PAMILYA/sent-16 (``Kapisan din ang wala pang asawang kapatid ng
    ama o ina.``). The trace in ``tmp/trace_placement_walapa.py``
    shows the placement engine hoists ``pa`` into the matrix
    Wackernagel cluster alongside ``din``, because the verbless
    matrix anchor short-circuits ``_enclosing_anchor_for_clitic``
    (line 587-588): "if matrix anchor is not VERB, return matrix
    anchor". Result: ``pa`` ends up at clause-end, separated from
    its existential anchor ``wala`` by 4+ intervening tokens.

    The deeper architectural fix (Layer 1) is to teach
    ``_enclosing_anchor_for_clitic`` that existential heads are
    inner-clause anchors even under a verbless matrix. The narrow
    adjacency guard here is the implementation bridge: keep ``pa``
    adjacent to its existential head when (a) the existential is
    embedded inside an NP — there's a DET (``ang`` / ``ng`` / ``sa``)
    upstream of the existential head, indicating NP-internal context
    — AND (b) the nominal-complement shape follows. The DET-precedes
    check distinguishes the EMBEDDED modifier (``ang wala pang
    asawa-ng kapatid``) from the STANDALONE existential (``Wala pang
    asawa.``), which must NOT be touched (its old path — pa moves
    to clause-end + outer-S clitic-absorb — still works).

    The construction-preserving exception is analogous to the
    existing narrowly-scoped exceptions: post-wh-PRON ``man``,
    post-gayon/ganon ``din``, post-N possessive pronouns, etc."""
    if i == 0:
        return False
    if not any(
        ma.pos == "PART"
        and ma.feats.get("ASPECT_PART") == "STILL"
        and ma.feats.get("is_clitic") is True
        for ma in analyses[i]
    ):
        return False
    if not _is_existential_head(analyses[i - 1]):
        return False
    if not _looks_like_existential_nominal_complement(analyses, i):
        return False
    # Distinguish standalone from embedded: an embedded existential
    # has a DET (``ang`` / ``ng`` / ``sa``) somewhere upstream of
    # the existential head. Standalone clauses don't.
    for j in range(i - 2, -1, -1):
        if any(ma.pos == "DET" for ma in analyses[j]):
            return True
        # CASE-marker ``ng`` (ADP[CASE=GEN]) before the existential
        # also signals embedded context (``ang X ng wala pang ...``).
        if any(
            ma.pos == "ADP" and ma.feats.get("CASE") == "GEN"
            for ma in analyses[j]
        ):
            return True
    return False


def _is_post_noun_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is a pronominal clitic immediately
    preceded by a NOUN-reading token.

    Phase 5c §7.8 follow-on: in the pronominal possessive form
    (``ang libro ko`` / ``ang aklat mo`` / etc.) the GEN pronoun
    is the possessor of the head noun, NOT a clause-level
    argument. The §7.3 Wackernagel pass would otherwise hoist
    the pronoun out of its post-N possessive position into the
    post-V cluster, where the grammar reads it as an OBJ /
    OBJ-AGENT clitic instead. Suppressing the move here keeps
    the pronoun in place so the existing
    ``NP[CASE=X] → NP[CASE=X] NP[CASE=GEN]`` possessive rule fires.
    """
    if i == 0:
        return False
    if not _is_pron_clitic(analyses[i]):
        return False
    prev_pos = {ma.pos for ma in analyses[i - 1]}
    return "NOUN" in prev_pos or "N" in prev_pos


def _predicate_after_first_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """If ``analyses[i]`` is a pronoun behind a time or place that starts its
    clause, the last word of the verb or other predicate that it belongs to
    (#291, #334)::

        alas otso ng gabi siya kumain       alas otso ng gabi kumain siya
        umalis si Ana at kahapon ko nakita ang isda
                    umalis si Ana at kahapon nakita ko ang isda
        kahapon ako nasa Maynila            kahapon nasa Maynila ako
        sa bahay siya kumain                sa bahay kumain siya
        hindi siya sa bahay                 hindi sa bahay siya

    Pronouns follow the first phrase, not the first word. So the noun in
    front of this one doesn't own it, and neither does a verb in an earlier
    clause.
    """
    if not _is_pron_clitic(analyses[i]):
        return None
    predicate = _predicate_after_linked_adverb(analyses, i)
    if predicate is not None:
        return predicate
    is_subject = any(ma.feats.get("CASE") == "NOM" for ma in analyses[i])
    if is_subject:
        phrase = _phrase_behind_hindi_end(analyses, i)
        if phrase is not None:
            return phrase
    end = _predicate_end_after(analyses, i)
    if end is None or _first_phrase_start(analyses, i) is None:
        return None
    if not is_subject and (
        # ``Noong kaarawan ko, ...`` "on my birthday"
        i and any(ma.feats.get("EVENT") is True for ma in analyses[i - 1])
        or not _is_verb_token(analyses[end])
        or _is_owner_of_place(analyses, i, end)
    ):
        return None
    return end


def _is_linked_adverb(cands: list[MorphAnalysis]) -> bool:
    """*Palagi*, *madalas*, *bigla*, *agad* and the like (#334)."""
    return any(
        ma.pos == "ADV" and (
            ma.feats.get("ADV_TYPE") == "FREQUENCY"
            or ma.feats.get("LEMMA") in LINKED_ADVERBS
        )
        for ma in cands
    )


def _needs_linker(cands: list[MorphAnalysis]) -> bool:
    """*Palagi*, *lagi* and *bigla*."""
    return _is_linked_adverb(cands) and any(
        ma.feats.get("FREQ_VALUE") == "HABITUAL"
        or ma.feats.get("LEMMA") == "bigla"
        for ma in cands
    )


def _pronouns_end(analyses: list[list[MorphAnalysis]], i: int) -> int:
    """Where the pronouns and particles end that start at `i`, with *ito*."""
    while i < len(analyses) and (
        _is_clitic_token(analyses[i]) or _is_nominative_dem(analyses[i])
    ):
        i += 1
    return i


def _predicate_after_linked_adverb(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """If ``analyses[i]`` is a pronoun or *ito* between *palagi* or its like and
    the linker, the last word of the predicate that it belongs to (#334)::

        palagi ka -ng nasa bahay            palagi -ng nasa bahay ka
        bigla niya -ng binuksan ang pinto   bigla -ng binuksan niya ang pinto
        palagi ko siya -ng kasama           palagi -ng kasama ko siya
    """
    adverb = i - 1
    while adverb > 0 and (
        _is_clitic_token(analyses[adverb])
        or _is_nominative_dem(analyses[adverb])
    ):
        adverb -= 1
    start = _linked_phrase_start(analyses, adverb + 1)
    if start is None:
        return None
    link = _pronouns_end(analyses, i)
    if link == len(analyses) or not _is_linker(analyses[link]) or (
        # ``limang taon ako nang namatay ang lolo`` "when"
        start < adverb and any(ma.lemma == "nang" for ma in analyses[link])
    ):
        return None
    end = _predicate_end_after(analyses, link)
    if _may_start_first_phrase(analyses, start):
        return end
    # ``Dapat palagi kang nasa bahay.`` ``Dapat lagi kang mag-aral.`` has a rule
    # with the pronoun in its place.
    is_after_modal = any(
        ma.feats.get("CTRL_CLASS") == "MODAL" for ma in analyses[adverb - 1]
    )
    return end if (
        is_after_modal and end is not None and not _is_verb_token(analyses[end])
    ) else None


def _add_linker_after_adverb(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """Add the linker of *palagi* and *bigla* that isn't written after pronouns
    and particles: ``Bigla na lang tumawag si Ana.``, ``Palagi ka na lang
    nagtatrabaho.`` (#334). Right after the adverb it has to be there."""
    result = list(analyses)
    for i in reversed(range(len(analyses))):
        if not _needs_linker(analyses[i]) or not _may_start_first_phrase(
            analyses, i
        ):
            continue
        end = _pronouns_end(analyses, i + 1)
        if end in (i + 1, len(analyses)) or _is_linker(analyses[end]):
            continue
        if _predicate_end_after(analyses, end - 1) is not None or any(
            # ``Lagi na lang ikaw ang nagbabayad.``
            ma.pos == "PRON" and ma.feats.get("CASE") == "NOM"
            for ma in analyses[end]
        ):
            result.insert(end, _word("-ng"))
    return result


def _is_na_beside_adverb(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if *na* at `i` links an adverb to the clause, and isn't "already":
    ``Madalas na kumakain si Ben.``, ``Umalis na bigla ang bisita.`` (#334). After
    a vowel the linker would be *-ng*."""
    if i == 0 or i + 1 >= len(analyses):
        return False
    before, after = analyses[i - 1], analyses[i + 1]
    if _is_linked_adverb(before):
        return (
            all(ma.lemma[-1] not in "aeiou" for ma in before)
            and _pronouns_end(analyses, i + 1) == i + 1
            and _predicate_end_after(analyses, i) is not None
        )
    return _is_verb_token(before) and any(
        ma.pos == "ADV" and (
            ma.feats.get("LEMMA") == "bigla"
            or ma.feats.get("FREQ_VALUE") in FREQUENCIES_WITH_LINKER
        )
        for ma in after
    )


def _is_plain_hindi(cands: list[MorphAnalysis]) -> bool:
    """*Hindi*, and not *huwag* or *wala*."""
    return _is_neg_part(cands) and not (
        _is_huwag(cands) or _is_existential_head(cands)
    )


def _phrase_behind_hindi_end(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """If ``analyses[i]`` stands between *hindi* and a place, time or *para sa*
    phrase that is the predicate, the last word of that phrase (#334)::

        hindi siya sa bahay                 hindi sa bahay siya
        hindi ito para sa iyo               hindi para sa iyo ito

    None if a predicate follows the phrase: ``Hindi siya sa bahay kumain.``
    """
    before = i - 1
    while before > 0 and _is_clitic_token(analyses[before]):
        before -= 1
    if before < 0 or not _is_plain_hindi(analyses[before]):
        return None
    start = _skip_particles(analyses, i + 1)
    end = _place_end(analyses, start)
    if end is None:
        end = start
        while end < len(analyses) and _is_in_time_phrase(analyses, end):
            end += 1
        if not _is_time_phrase(analyses[start:end]):
            return None
    if _predicate_end_after(analyses, end - 1) is not None:
        return None
    return end - 1


def _is_owner_of_place(
    analyses: list[list[MorphAnalysis]], i: int, verb: int
) -> bool:
    """True if *ko* or its like at `i`, between a place and `verb`, says whose
    place it is, and not who acts::

        Sa bahay ko kumain si Ana.              "at my house"
        Sa bahay ko kinain ng bata ang isda.    "at my house"
        Sa bahay ko kinain ang isda.            "I ate", though both can be
        Kay Maria ko ibinigay ang libro.        "I gave"
        Sa tingin ko sinadya iyon.              "in my view"
    """
    noun = _word_before_particles(analyses, i)
    if not any(ma.pos == "NOUN" for ma in noun) or any(
        "DEIXIS_TIME" in ma.feats or ma.feats.get("SEM_CLASS") in TIME_CLASSES
        for ma in noun
    ):
        return False
    if any("CONTENT" in ma.feats for ma in noun):
        return True
    if any(
        ma.feats.get("MARKER") in ("KAY", "KINA", "NI", "NINA")
        for cands in analyses[i - 2:i] for ma in cands
    ):
        return False
    after = analyses[verb + 1:verb + 2]
    return all(
        ma.feats.get("VOICE") == "AV"
        # ``Sa bahay ko siya nakita.``: "I saw"
        and not (ma.feats.get("MOOD") == "NVOL" and ma.feats.get("TR") == "TR")
        for ma in analyses[verb] if ma.pos == "VERB"
    ) or any(
        ma.feats.get("CASE") == "GEN" for cands in after for ma in cands
    )


def _is_owner_behind_particle(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True for *ninyo* in ``Sa tingin ba ninyo, tama ako?``, ``Sa bahay ba
    ninyo natulog si Ana?``"""
    if i < 2 or not _is_adv_clitic(analyses[i - 1]) or not any(
        ma.pos == "PRON" and ma.feats.get("CASE") == "GEN"
        for ma in analyses[i]
    ) or _first_phrase_start(analyses, i) is None:
        return False
    after = _skip_particles(analyses, i + 1)
    if after == len(analyses):
        return False
    if _is_punct_token(analyses[after]) or any(
        ma.feats.get("LINK") == "AY" for ma in analyses[after]
    ):
        return any(ma.pos == "NOUN" for ma in _word_before_particles(analyses, i))
    end = _predicate_end_after(analyses, i)
    return end is not None and _is_owner_of_place(analyses, i, end)


def _first_phrase_start(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """Where the time or place starts that ends in front of ``analyses[i]`` and
    its particles, if it opens a clause or follows *hindi* or *bakit*."""
    end = i
    while end and _is_clitic_token(analyses[end - 1]):
        end -= 1
    for start in range(end):
        if _may_start_first_phrase(analyses, start) and (
            _place_end(analyses, start) == end
            or _length_end(analyses, start) == end
        ):
            return start
    start = end
    while start and (
        _is_in_time_phrase(analyses, start - 1)
        or start > 1 and (
            # tuwing Lunes, Martes at Biyernes
            _is_comma_token(analyses[start - 1])
            # bukas daw ng gabi
            or _is_adv_clitic(analyses[start - 1])
        )
    ):
        start -= 1
        if _may_start_first_phrase(analyses, start) and _is_time_phrase(
            analyses[start:end]
        ):
            return start
    return None


def _may_start_first_phrase(
    analyses: list[list[MorphAnalysis]], start: int
) -> bool:
    """True if a clause starts at `start`, or if only *hindi* or a question word
    such as *bakit* comes before."""
    return start == 0 or _opens_clause(analyses[start - 1]) or any(
        ma.pos == "ADV" and ma.feats.get("WH") is True
        for ma in analyses[start - 1]
    ) or _is_neg_part(analyses[start - 1])


def _place_end(
    analyses: list[list[MorphAnalysis]], start: int
) -> int | None:
    """Where the phrase ends that starts at `start` with *dito*, *sa* or *kay*,
    or with a preposition: *dito sa Maynila*, *sa maliit na bahay ni Ana*, *para
    kay Pedro*, *sa Lunes at sa Martes* (#334). None if there is no such phrase.
    A pronoun behind it isn't included, nor is a clause that belongs to it."""
    def is_a(j: int, *pos: str) -> bool:
        return j < len(analyses) and any(ma.pos in pos for ma in analyses[j])

    if start >= len(analyses):
        return None
    if is_a(start, "PREP"):
        return _place_end(analyses, _skip_particles(analyses, start + 1))
    if not any(
        ma.pos == "ADP" and ma.feats.get("CASE") == "DAT"
        for ma in analyses[start]
    ):
        return None
    if _is_dito(analyses[start]):
        return _place_end(analyses, start + 1) or start + 1
    noun = _noun_end(analyses, start + 1)
    if noun is None:
        return None
    after = _skip_particles(analyses, noun)
    if is_a(after, "PART") and any(
        "COORD" in ma.feats for ma in analyses[after]
    ):
        after += 1
    return _place_end(analyses, after) or noun


def _noun_end(
    analyses: list[list[MorphAnalysis]], start: int
) -> int | None:
    """Where the noun behind *sa* or *ng* ends that starts at `start`, with what
    describes it and its owner: *maliit na bahay ni Ana*, *kantong ito*, *gitna
    mismo ng siyudad*, *akin*."""
    def is_word(j: int) -> bool:
        return j < len(analyses) and not _is_clitic_token(analyses[j]) and any(
            ma.pos in ("NOUN", "ADJ", "NUM", "Q", "PRON", "_UNK")
            or ma.pos == "DET" and ma.feats.get("DEM") is True
            for ma in analyses[j]
        )

    j = start
    if j < len(analyses) and any(
        "PLURAL_MARKER" in ma.feats for ma in analyses[j]
    ):
        j += 1
    if _is_na_before_noun(analyses, j + 1):  # *darating na Lunes*
        j += 2
    if not is_word(j):
        return None
    while j + 2 < len(analyses) and _is_linker(analyses[j + 1]) and is_word(
        j + 2
    ) and not _is_verb_token(analyses[j + 2]):
        j += 2
    if j + 1 < len(analyses) and any(
        ma.lemma == "mismo" for ma in analyses[j + 1]
    ):
        j += 1
    owner = _skip_particles(analyses, j + 1)
    if owner < len(analyses) and any(
        ma.feats.get("MARKER") in ("NG", "NI", "NINA") for ma in analyses[owner]
    ):
        return _noun_end(analyses, owner + 1)
    return j + 1


def _skip_particles(analyses: list[list[MorphAnalysis]], i: int) -> int:
    while i < len(analyses) and _is_adv_clitic(analyses[i]):
        i += 1
    return i


def _is_dito(cands: list[MorphAnalysis]) -> bool:
    """*Dito*, *diyan* and *doon*."""
    return any(
        ma.pos == "ADP" and ma.feats.get("CASE") == "DAT"
        and ma.feats.get("DEM") is True
        for ma in cands
    )


def _predicate_end_after(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """The last word of the predicate behind ``analyses[i]``, which *hindi*,
    *ito* and particles may precede: a verb, *maganda*, *nandito*, *nasa
    Maynila*, *may eksamen*, *wala* or a noun."""
    def is_a(j: int, *pos: str) -> bool:
        return j < len(analyses) and any(ma.pos in pos for ma in analyses[j])

    j = i + 1
    while j < len(analyses) and not is_a(j, "VERB") and (
        _is_clitic_token(analyses[j])
        or _is_nominative_dem(analyses[j])
        or _is_neg_part(analyses[j]) and not _is_existential_head(analyses[j])
    ):
        j += 1
    if is_a(j, "VERB"):
        return j
    if j == len(analyses):
        return None
    if _is_nasa(analyses[j]) or any(ma.lemma == "may" for ma in analyses[j]):
        return j + 1 if is_a(j + 1, "NOUN", "VERB") else None
    if _is_existential_head(analyses[j]) or any(
        ma.feats.get("LOC_EXISTENTIAL") is True for ma in analyses[j]
    ):
        return j
    # *mas maganda*, *masyadong maganda*
    for skip in (1, 2):
        if is_a(j + skip, "ADJ") and not is_a(j, "ADJ", "NOUN", "DET", "ADP") and (
            skip == 1 or _is_linker(analyses[j + 1])
        ):
            j += skip
            break
    if is_a(j, "ADJ", "NOUN"):
        while j + 2 < len(analyses) and _is_linker(analyses[j + 1]):
            j += 2
        # ``Sa bahay ka lang ngayon.``: the place is the predicate
        return None if _is_time_name(analyses[j]) or is_a(j, "ADV") else j
    return None


def _is_inside_first_phrase(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for a pronoun that splits the time or place at the start of its
    clause, as in ``*Bukas siya ng gabi aalis.`` (Kroeger 1991 ch. 5 (22b)) and
    ``*Sa siya bahay kumain.`` It stays there, so that the sentence is
    rejected."""
    if not _is_pron_clitic(analyses[i]):
        return False
    if i and any(
        ma.pos == "ADP" and ma.feats.get("MARKER") in ("SA", "KAY", "KINA")
        for ma in analyses[i - 1]
    ):
        return True
    after = i + 1
    while after < len(analyses) and _is_clitic_token(analyses[after]):
        after += 1
    joined = [*analyses[:i], *analyses[after:]]
    if any(  # *Tatlong siya oras kumain*, *Alas siya otso umalis*
        (end_of(joined, start) or 0) > i
        for end_of in (_length_end, _clock_time_end) for start in range(i)
    ):
        return True
    if _splits_preposition(analyses, i):
        return True
    if after < len(analyses) and any(
        ma.feats.get("MARKER") == "NG" or ma.lemma in ("nang", "-ng")
        for ma in analyses[after]
    ):
        after += 1
    return (
        after < len(analyses)
        and (_is_time_name(analyses[after]) or _is_clock_marker(analyses[after]))
        and _first_phrase_start(analyses, i) is not None
    )


def _splits_preposition(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True for *siya* in ``*Mula siya sa Maynila umuwi.`` In ``Mula siya sa
    Maynila.`` the phrase is the predicate, and *siya* its subject."""
    start = i
    while start and _is_clitic_token(analyses[start - 1]):
        start -= 1
    if not start or not any(ma.pos == "PREP" for ma in analyses[start - 1]):
        return False
    after = i + 1
    while after < len(analyses) and _is_clitic_token(analyses[after]):
        after += 1
    joined = [*analyses[:start], *analyses[after:]]
    end = _place_end(joined, start - 1)
    return end is not None and end > start and (
        _predicate_end_after(joined, end - 1) is not None
    )


def _read_as_conjunction(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """*Dahil*, *bago* and *para* without their reading as a preposition, if a
    pronoun behind them shows that a clause follows (#334)::

        Umalis ako dahil siya sa Maynila nakatira.  "because it's in Manila
                                                    that he lives"
        *Dahil siya sa ulan umalis.                 not "because of the rain"
    """
    return [
        [ma for ma in cands if ma.pos != "PREP"]
        if i + 1 < len(analyses)
        and _is_pron_clitic(analyses[i + 1])
        and any("COMP_TYPE" in ma.feats for ma in cands)
        and _splits_preposition(analyses, i + 1)
        else cands
        for i, cands in enumerate(analyses)
    ]


def _is_time_name(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.pos == "NOUN" and (
            ma.feats.get("SEM_CLASS") in _TIME_NOUN_CLASSES
            or ma.feats.get("EVENT") is True
        )
        for ma in cands
    )


def _is_clock_marker(cands: list[MorphAnalysis]) -> bool:
    """*Alas*, and *alasotso* as one word."""
    return any(
        "CLOCK_MARKER" in ma.feats or "TIME_VALUE" in ma.feats for ma in cands
    )


def _clock_time_end(analyses: list[list[MorphAnalysis]], start: int) -> int | None:
    """Where the clock time ends that starts at `start`, if there is one: *alas
    otso*, *mga alas-otso y medya*, *alas diyes kinse*, *mag-aalas dos*."""
    def is_a(j: int, *names: str) -> bool:
        return j < len(analyses) and any(
            name in ma.feats for ma in analyses[j] for name in names
        )

    i = start
    while is_a(i, "PLURAL_MARKER", "PFX"):
        i += 1
    if is_a(i, "TIME_VALUE"):  # *alasotso*, *ala una*
        i += 1
    elif is_a(i, "CLOCK_MARKER"):
        i += 1
        if i < len(analyses) and any(
            ma.feats.get("PUNCT_CLASS") == "HYPHEN" for ma in analyses[i]
        ):
            i += 1
        if not is_a(i, "CARDINAL_VALUE"):
            return None
        i += 1
    else:
        return None
    while is_a(i, "MINUTE_OP") or is_a(i, "SPANISH") or i > start and any(
        ma.feats.get("SEM_CLASS") == "FRACTION"
        for cands in analyses[i:i + 1] for ma in cands
    ):
        i += 1
    return i


def _length_end(analyses: list[list[MorphAnalysis]], start: int) -> int | None:
    """Where the length of time ends that starts at `start`, if there is one:
    *tatlong oras*, *mga dalawampu't limang taon*, *ilang araw*, *buong gabi*,
    *buong magdamag*, *isang oras at labinlimang minuto* (#334)."""
    def is_a(j: int, *names: str) -> bool:
        return j < len(analyses) and any(
            ma.feats.get(name) not in (None, False)
            for ma in analyses[j] for name in names
        )

    i = start
    while is_a(i, "APPROX", "PLURAL_MARKER", "COMP_PHRASE"):
        i += 1
    is_whole = is_a(i, "WHOLE")
    if not is_whole and not (i < len(analyses) and (
        _is_quantity(analyses[i])
        or any(ma.lemma == "kalahati" for ma in analyses[i])
    )):
        return None
    i += 1
    while (
        i + 1 < len(analyses)
        and any(ma.feats.get("COORD") == "AND" for ma in analyses[i])
        and _is_quantity(analyses[i + 1])
    ):
        i += 2
    if i + 1 >= len(analyses) or not _is_linker(analyses[i]) or not any(
        ma.feats.get("SEM_CLASS") == "PERIOD"
        or ma.lemma == "linggo" or ma.lemma in PARTS_OF_DAY
        or is_whole and ma.lemma in _WHOLE_DAY
        for ma in analyses[i + 1]
    ):
        return None
    end = i + 2
    if end < len(analyses) and any(
        ma.feats.get("COORD") == "AND" for ma in analyses[end]
    ):
        return _length_end(analyses, end + 1) or end
    return end


def _long_time_end(
    analyses: list[list[MorphAnalysis]], start: int
) -> int | None:
    """:func:`_length_end`, also for *matagal* "long", *maghapon* "all day" and
    *magdamag* "all night"."""
    if any(
        ma.pos == "ADJ" and ma.lemma == "tagal"
        or ma.pos == "ADV" and ma.lemma in _WHOLE_DAY
        for ma in analyses[start]
    ):
        return start + 1
    return _length_end(analyses, start)


def _linked_phrase_start(
    analyses: list[list[MorphAnalysis]], end: int
) -> int | None:
    """Where the adverb or length of time starts that ends in front of `end`
    and that a linker can follow: *palagi*, *tatlong oras*."""
    if end and _is_linked_adverb(analyses[end - 1]):
        return end - 1
    return next((
        start for start in range(end)
        if _may_start_first_phrase(analyses, start)
        and _long_time_end(analyses, start) == end
    ), None)


def _split_nang_after_length(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """*Nang* behind a length of time is *na* "already" and the linker (#334)::

        tatlong oras nang kumakain si Ana   tatlong oras na -ng kumakain si Ana
        limang oras ka nang nandito         limang oras ka na -ng nandito

    In ``limang taon ako nang namatay ang lolo`` "I was five when grandfather
    died", the clause behind *nang* has a subject of its own."""
    result = list(analyses)
    for i in reversed(range(1, len(analyses) - 1)):
        if not any(ma.lemma == "nang" for ma in analyses[i]):
            continue
        end = i
        while end and _is_clitic_token(analyses[end - 1]):
            end -= 1
        between = analyses[end:i]
        if (
            _linked_phrase_start(analyses, end) is None
            or not any(
                _long_time_end(analyses, start) == end for start in range(end)
            )
            or any(_may_be_already(cands) for cands in between)
            or _predicate_end_after(analyses, i) is None
        ):
            continue
        clause = _until_next_clause(analyses[i + 1:])
        if _has_nominative(between) and _has_nominative(clause):
            continue
        already = [ma for ma in _word("na") if ma.feats.get("is_clitic") is True]
        result[i:i + 1] = [already, _word("-ng")]
    return result


def _until_next_clause(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    return list(takewhile(
        lambda cands: not any(
            ma.pos == "PUNCT" or "COMP_TYPE" in ma.feats for ma in cands
        ),
        analyses,
    ))


def _is_na_after_length(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for *na* "already" in ``Ilang oras na bang natutulog si Ana?``: a
    linker comes last, so it isn't followed by a particle (#334)."""
    return (
        i + 1 < len(analyses)
        and _is_adv_clitic(analyses[i + 1])
        and _linked_phrase_start(analyses, i) is not None
        and not _is_linked_adverb(analyses[i - 1])
    )


def _is_before_length(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for *nang* in ``Natulog siya nang tatlong oras.``"""
    return i + 1 < len(analyses) and _length_end(analyses, i + 1) is not None


def _starts_a_clause(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    return i == 0 or _opens_clause(analyses[i - 1])


def _is_after_clock_time(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for *na* in ``Alas dos na.``, which is "already" there. A clock time
    has no linker (#334)."""
    return any(
        _starts_a_clause(analyses, start)
        and _clock_time_end(analyses, start) == i
        for start in range(i)
    )


def _is_after_day(
    analyses: list[list[MorphAnalysis]], i: int, *classes: str
) -> bool:
    """True for *na* and *pa* in ``Lunes na.``, ``Gabi na ngayon.`` and ``Umaga
    na nang umuwi siya.`` (#334): a noun of one of the `classes` starts the
    clause, and nothing that the noun could be linked to follows."""
    if i == 0 or not _starts_a_clause(analyses, i - 1) or not any(
        "ASPECT_PART" in ma.feats for ma in analyses[i]
    ) or not any(
        ma.pos == "NOUN" and ma.feats.get("SEM_CLASS") in classes
        for ma in analyses[i - 1]
    ):
        return False
    after = _skip_particles(analyses, i + 1)
    return after == len(analyses) or any(
        ma.pos == "PUNCT" or "ORTHOGRAPHIC_TERMINATOR" in ma.feats
        or ma.lemma == "nang"
        or ma.pos == "ADV" and "DEIXIS_TIME" in ma.feats
        or "COORD" in ma.feats
        for ma in analyses[after]
    )


def _is_first_adverb(cands: list[MorphAnalysis]) -> bool:
    """*Taun-taon* "every year", *madalas*, *magdamag* and others that can be
    the first phrase without a linker."""
    return any(
        ma.pos == "ADV" and (
            ma.feats.get("FREQ_VALUE") in UNLINKED_FREQUENCIES
            or ma.feats.get("LEMMA") in UNLINKED_ADVERBS
        )
        for ma in cands
    )


def _is_time_phrase(words: list[list[MorphAnalysis]]) -> bool:
    """True if one of `words`, which may all be in a time phrase, shows
    that they are one. *Linggo* alone doesn't, but *umaga* does, as in ``Umaga
    siya kumain.`` (Schachter & Otanes 1972 §7.2)."""
    return any(
        (ma.pos == "ADV" and "DEIXIS_TIME" in ma.feats)
        or not ma.feats.keys().isdisjoint(
            ("TIME_FRAME", "CLOCK_MARKER", "TIME_VALUE", "WH")
        )
        for cands in words
        for ma in cands
    ) or bool(words) and any(
        _is_first_adverb(words[0])
        or ma.pos == "ADP" and ma.feats.get("CASE") == "DAT"
        or len(words) == 1 and ma.lemma in PARTS_OF_DAY
        for ma in words[0]
    )


def _after_first_phrase(analyses: list[list[MorphAnalysis]]) -> int:
    """Where the clause starts that a time or place comes before: ``Kanina lang,
    | masaya siya.``, ``Kahapon ay | nandito siya.``, ``Sa bahay, | malungkot
    ka.``, ``Dito | masaya siya.`` 0 if there is no such phrase (#334). Before a
    comma or *ay*, any adverb is outside the clause."""
    clause = 0
    while True:
        rest = analyses[clause:]
        end = 0
        while end < len(rest) and _is_in_time_phrase(rest, end):
            end += 1
        is_first_phrase = end > 0 and _is_time_phrase(rest[:end])
        if not is_first_phrase:
            place = _place_end(rest, 0) or (_length_end(rest, 0) if rest else None)
            is_first_phrase = place is not None
            end = place or int(
                any(ma.pos == "ADV" for cands in rest[:1] for ma in cands)
            )
        if not end:
            return clause
        after = _skip_particles(rest, end)
        if after < len(rest) and _is_post_noun_pron(rest, after):
            after = _skip_particles(rest, after + 1)  # *sa bahay ko, ...*
        if after == len(rest):
            return clause
        if _is_comma_token(rest[after]) or any(
            ma.feats.get("LINK") == "AY" for ma in rest[after]
        ):
            clause += after + 1
            continue
        if is_first_phrase and not _is_linker(rest[end - 1]) and (
            _starts_predicate(rest[after])
            or _is_nasa(rest[after])
            or any(
                ma.pos == "NOUN" or ma.feats.get("LOC_EXISTENTIAL") is True
                for ma in rest[after]
            )
        ):
            return clause + after
        return clause


def _owner_end(analyses: list[list[MorphAnalysis]], noun: int) -> int:
    """The last word of the owner of `noun` (*aklat ko*, *aklat ni Ana*, *aklat
    ng mga bata*), or `noun` if it has none or is no noun."""
    if _is_verb_token(analyses[noun]) or all(
        ma.pos != "NOUN" for ma in analyses[noun]
    ):
        return noun
    if noun + 1 < len(analyses) and _is_post_noun_pron(analyses, noun + 1):
        return noun + 1
    owner = noun + 2
    if any(
        "PLURAL_MARKER" in ma.feats
        for cands in analyses[owner:owner + 1] for ma in cands
    ):
        owner += 1
    if owner < len(analyses) and any(
        ma.pos == "ADP" and ma.feats.get("CASE") == "GEN"
        for ma in analyses[noun + 1]
    ) and any(ma.pos in ("NOUN", "_UNK") for ma in analyses[owner]):
        return owner
    return noun


def _place_dem_after_predicate(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """Move *ito*, *iyan* or *iyon* from between *hindi* or a time and the
    predicate to behind the predicate. It isn't a clitic, but stands where one
    would, after any pronoun (#334)::

        kahapon ko ito kinain               kahapon ko kinain ito
        hindi ito aklat ko                  hindi aklat ko ito
        hindi ito para sa iyo               hindi para sa iyo ito
    """
    result = list(analyses)
    for i in range(1, len(analyses) - 1):
        # not *sa panahong ito*
        if not _is_nominative_dem(analyses[i]) or _is_linker(analyses[i - 1]):
            continue
        end = _predicate_after_linked_adverb(analyses, i)
        before = i - 1
        while before and _is_clitic_token(analyses[before]):
            before -= 1
        if end is None and not _is_plain_hindi(analyses[before]) and (
            _first_phrase_start(analyses, i) is None
        ):
            continue
        if end is None:
            end = _phrase_behind_hindi_end(analyses, i)
        if end is None:
            end = _predicate_end_after(analyses, i)
        if end is None:
            continue
        end = _owner_end(analyses, end)
        result[i:end + 1] = [*analyses[i + 1:end + 1], analyses[i]]
    return result


def _starts_with_first_phrase(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if a time or place and then *ay*, a verb or another predicate follow
    ``analyses[i]``: ``Sinabi niya na dito nakatira si Ana.``"""
    end = i + 1
    while end < len(analyses) and _may_be_in_time_phrase(analyses[end]):
        end += 1
    if not _is_time_phrase(analyses[i + 1:end]):
        end = _place_end(analyses, i + 1) or len(analyses)
    return end < len(analyses) and (
        any(ma.feats.get("LINK") == "AY" for ma in analyses[end])
        or _next_content_is_verb(analyses, end - 1)
        or _starts_with_verbless_predicate(analyses, end - 1)
    )


def _is_before_first_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True for *na* "already" in ``Anong oras na siya kumain?``. No linker
    stands before a pronoun like this one, nor between *dito* and a verb:
    ``Dito na nakatira si Ana.``"""
    if i and _is_dito(analyses[i - 1]) and _may_start_first_phrase(
        analyses, i - 1
    ) and any(
        _is_verb_token(cands)
        for cands in analyses[_skip_particles(analyses, i + 1):][:1]
    ):
        return True
    j = i + 1
    while j < len(analyses) and _is_adv_clitic(analyses[j]):
        j += 1
    return (
        j < len(analyses)
        and _predicate_after_first_pron(analyses, j) is not None
    )


def _is_before_clock_time(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``alas otso``, ``alasotso`` or ``mga alas otso`` follows."""
    after = analyses[i + 1:i + 3]
    if after and any("PLURAL_MARKER" in ma.feats for ma in after[0]):
        after = after[1:]
    return bool(after) and any(
        "CLOCK_MARKER" in ma.feats or "TIME_VALUE" in ma.feats
        for ma in after[0]
    )


def _may_be_in_time_phrase(cands: list[MorphAnalysis]) -> bool:
    """True for each word of ``bukas ng gabi``, ``tuwing Sabado at
    Linggo``, ``mga alas otso y medya``, ``noong isang taon``, ``tuwing araw
    ng Pasko``, ``noong nakaraang dalawang taon`` and ``anong oras``. Many of
    them, such as *ng* and *isa*, are also used elsewhere: see
    :func:`_is_time_phrase`."""
    return any(
        _is_time_name([ma])
        or ma.feats.get("LEMMA") == "nakaraan"
        or (ma.pos == "ADV" and "DEIXIS_TIME" in ma.feats)
        or ma.pos == "NUM"
        or (ma.pos == "ADP" and ma.feats.get("MARKER") == "NG")
        or (ma.pos == "PRON" and ma.feats.get("LEMMA") == "ano")
        or (ma.pos == "PUNCT" and ma.feats.get("PUNCT_CLASS") == "HYPHEN")
        or (ma.pos == "PART" and (
            ma.feats.get("LINK") == "NG"
            or ma.feats.get("COORD") in ("AND", "OR")
            or not ma.feats.keys().isdisjoint(
                ("TIME_FRAME", "CLOCK_MARKER", "MINUTE_OP", "PLURAL_MARKER")
            )
        ))
        for ma in cands
    )


def _is_in_time_phrase(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """:func:`_may_be_in_time_phrase`, and words that depend on those around
    them: *sa* in *sa Sabado*, *nang* in *bukas nang alas otso*, *hanggang* in
    *tuwing Hunyo hanggang Agosto*, *ni Ana* in *noong kaarawan ni Ana*, and
    *taun-taon* (#334)."""
    word = analyses[i]
    if _may_be_in_time_phrase(word) or _is_first_adverb(word):
        return True
    after = analyses[i + 1] if i + 1 < len(analyses) else []
    if any(ma.pos == "ADP" and ma.feats.get("MARKER") == "SA" for ma in word):
        return _is_time_name(after) or any(
            "DEIXIS_TIME" in ma.feats for ma in after
        ) or any(ma.pos == "NUM" for ma in after) and any(
            _is_time_name(cands) for cands in analyses[i + 2:i + 4]
        )
    if i == 0:
        return False
    before = analyses[i - 1]
    if any(ma.lemma == "nang" for ma in word):
        return _is_time_name(after) or _is_clock_marker(after)
    if any(ma.feats.get("COMP_TYPE") == "TEMP_UNTIL" for ma in word):
        return _is_time_name(before) and _is_time_name(after)
    if any(ma.feats.get("MARKER") == "NI" for ma in word):
        return _can_have_owner(before)
    if not any(ma.pos in ("NOUN", "_UNK") for ma in word):
        return False
    marker = i - 1
    if any("PLURAL_MARKER" in ma.feats for ma in before):
        marker -= 1
    return marker > 0 and _can_have_owner(analyses[marker - 1]) and any(
        ma.feats.get("MARKER") in ("NG", "NI") for ma in analyses[marker]
    )


def _can_have_owner(cands: list[MorphAnalysis]) -> bool:
    """True for a time that can belong to somebody or something: *kaarawan ni
    Ana*, *araw ng mga Ina*."""
    return any(
        ma.feats.get("EVENT") is True or ma.feats.get("SEM_CLASS") == "PERIOD"
        for ma in cands
    )


def _opens_clause(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.pos == "PUNCT"
        or "COMP_TYPE" in ma.feats
        or "COORD" in ma.feats
        or "LINK" in ma.feats
        or ma.feats.get("QUOT_ROLE") == "OPEN"
        for ma in cands
    )


def _quantity_predicate_start(
    analyses: list[list[MorphAnalysis]], end: int
) -> int | None:
    """If a clause starts with a number phrase that ends at `end`, the
    position of its first word: *lima*, *halos limang taon*, *limang taong
    gulang*, *limampu't walong taon*, *ilang taon*, *marami* (#293).

    After *ng* or *ang* the phrase isn't the predicate. In ``isang daang
    taon`` and ``dalawang taon at limang buwan``, no rule combines the
    numbers, so these don't count."""
    start = end
    counted = False
    while (
        start >= 2
        and any(ma.pos == "NOUN" for ma in analyses[start - 1])
        and _is_linker(analyses[start - 2])
    ):
        if counted and any(
            "COLL_VALUE" in ma.feats for ma in analyses[start - 1]
        ):
            return None
        counted = True
        start -= 2
    if not start or not _is_quantity(analyses[start - 1]):
        return None
    start -= 1
    while start:
        before = analyses[start - 1]
        if any(
            ma.feats.get("APPROX") is True or "PLURAL_MARKER" in ma.feats
            for ma in before
        ):
            start -= 1  # halos, mga
        elif start >= 2 and _is_quantity(analyses[start - 2]) and (
            any(ma.feats.get("COORD") == "AND" for ma in before)
        ):
            start -= 2
        else:
            break
    if start == 0:
        return start
    if not _opens_clause(analyses[start - 1]) or (
        _quantity_predicate_start(analyses, start - 1) is not None
    ):
        return None
    return start


def _is_quantity(cands: list[MorphAnalysis]) -> bool:
    """*Lima*, *limampu*; *ilan*, *marami*, *magkano*."""
    return any(
        (ma.pos == "NUM" and ma.feats.get("CARDINAL") is True)
        or (ma.pos == "Q" and ma.feats.get("VAGUE") is True)
        for ma in cands
    )


def _is_linker(cands: list[MorphAnalysis]) -> bool:
    return any(ma.feats.get("LINK") in ("NA", "NG") for ma in cands)


def _quantity_of_subject(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """If ``analyses[i]`` begins the subject of a number phrase, maybe
    behind particles, the position where the number phrase starts (#293)::

        limang taon na ang bata         lima na ba siya

    In ``limang taon na akong nagtatrabaho`` the pronoun has a linker, and
    the number says how long. In ``alas otso siya kumain`` it belongs to
    the verb.
    """
    if i >= len(analyses) or not any(
        ma.pos in ("DET", "PRON") and ma.feats.get("CASE") == "NOM"
        for ma in analyses[i]
    ):
        return None
    if i + 1 < len(analyses) and _is_linker(analyses[i + 1]) and not any(
        ma.lemma == "nang" for ma in analyses[i + 1]
    ):  # In ``limang taon na siya nang umalis si Ana``, *nang* is "when"
        return None
    if _predicate_after_first_pron(analyses, i) is not None:
        return None
    end = i
    while end and _is_adv_clitic(analyses[end - 1]):
        end -= 1
    return _quantity_predicate_start(analyses, end)


def _is_na_after_quantity(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True for *na* "already" between a number phrase and its subject. The
    subject shows that this isn't the linker of ``apat na bata`` (#293)."""
    if not _may_be_already(analyses[i]):
        return False
    subject = i + 1
    while subject < len(analyses) and _is_adv_clitic(analyses[subject]):
        subject += 1
    return _quantity_of_subject(analyses, subject) is not None


def _is_na_before_quantity(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True for *na* "that" in ``sinabi niya na limang taon na ang bata``:
    it stands between a pronoun and a clause with a number phrase as its
    predicate (#293)."""
    return (
        0 < i < len(analyses)
        and _may_be_already(analyses[i])
        and _is_pron_clitic(analyses[i - 1])
        and any(
            _quantity_of_subject(analyses, subject) == i + 1
            for subject in range(i + 2, len(analyses))
        )
    )


def _may_be_already(cands: list[MorphAnalysis]) -> bool:
    return any(ma.feats.get("ASPECT_PART") == "ALREADY" for ma in cands)


def _place_na_after_quantity(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """Put *na* in front of a pronoun that is the subject of a number
    phrase, so that it can only belong to this clause (#293)::

        limang taon ka na               limang taon na ka
    """
    result = list(analyses)
    for i in range(1, len(result)):
        if not _may_be_already(result[i]):
            continue
        subject = i - 1
        while subject and _is_adv_clitic(result[subject]):
            subject -= 1
        if (
            _is_pron_clitic(result[subject])
            and _quantity_of_subject(result, subject) is not None
        ):
            result.insert(subject, result.pop(i))
    return result


def _clause_with_quantity(
    analyses: list[list[MorphAnalysis]], anchor: int
) -> int | None:
    """The position of *at*, *dahil* or the like behind `anchor` that joins
    a clause with a number phrase as its predicate (#293)::

        kumain na siya at lima na ang bata
                       ^
    Particles of the first clause must not end up in the second one."""
    for i in range(anchor + 1, len(analyses)):
        start = _quantity_of_subject(analyses, i)
        if start is None or start - 1 <= anchor:
            continue
        joins = analyses[start - 1]
        # ``alam mo ba kung ilan sila``: this clause is an argument
        if any(ma.feats.get("COMP_TYPE") == "INTERROG" for ma in joins):
            continue
        if any("COORD" in ma.feats or "COMP_TYPE" in ma.feats for ma in joins):
            return start - 1
    return None


def _is_post_ang_quality_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is a GEN pronominal clitic that is the
    possessor in the Phase 10.E.1 ``ang``-exclamative
    (``Ang ganda-ganda mo!`` / ``Ang puti mo!``): a GEN-PRON
    immediately preceded by an ADJ quality head that is itself
    immediately preceded by ``ang`` (DET[CASE=NOM]).

    The NOUN-headed exclamative (``Ang ganda mo!``) already keeps its
    pronoun in place via :func:`_is_post_noun_pron`; this is the
    parallel for the ADJ-headed surfaces (the bare-X-X redup
    ``ADJ[REDUP=FULL]`` and the simple ``ADJ[PREDICATIVE]``). The
    pronoun is a phrasal possessor, not a clause-level argument — the
    Wackernagel pass must not hoist it into a post-anchor cluster, or
    the ``S → DET[CASE=NOM] ADJ ... NP[CASE=GEN]`` exclamative rule
    can't consume it. Gated on the preceding ``ang`` so it doesn't
    affect ordinary post-ADJ NOM pronouns (``Maganda ka``).
    """
    if i < 2:
        return False
    if not _is_pron_clitic(analyses[i]):
        return False
    if not any(ma.feats.get("CASE") == "GEN" for ma in analyses[i]):
        return False
    if "ADJ" not in {ma.pos for ma in analyses[i - 1]}:
        return False
    return "DET" in {ma.pos for ma in analyses[i - 2]}


def _is_post_doubled_adj_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is a pronominal clitic immediately
    following a ``ma-X na ma-X`` linked-intensive adjective complex
    (Phase 10.E.2 / PK91 §4.5 — ``Mabait na mabait ka.`` "you are very
    kind", ``Magandang maganda ka.``, ``Magandang-maganda ka.``).

    PK91 (Kroeger 1991 §4.5) treats the linked-intensive as a complex
    zero-level adjective (A°): for Wackernagel purposes it is a single
    prosodic word, so a 2P clitic attaches *after the whole complex*,
    never between the conjuncts (``*Mabait ka=ng mabait``). The default
    placement pass anchors the clitic to the first content word and so
    hoists it into the middle (``Mabait na mabait ka`` →
    ``*Mabait ka na mabait``), destroying the construction. Leaving the
    clitic in place is exactly right — every attested surface already
    has it post-complex, and the in-between order is ungrammatical.

    Detection: a clitic PRON at ``i`` preceded by ``[ADJ,
    PART[LINK=NA|NG], ADJ]`` whose two ADJs share a lemma. The
    same-lemma gate mirrors the grammar rule's ``(↑ LEMMA) = ↓3 LEMMA``
    so this never fires on the unrelated two-adjective linker
    construction (``mahirap na masarap``).
    """
    if i < 3:
        return False
    if not _is_pron_clitic(analyses[i]):
        return False
    adj2 = analyses[i - 1]
    # ``Bising-bisi siya.``: a hyphen may follow the linker
    hyphen = any(ma.feats.get("PUNCT_CLASS") == "HYPHEN" for ma in analyses[i - 2])
    first = i - 4 if hyphen else i - 3
    if first < 0:
        return False
    adj1, link = analyses[first], analyses[first + 1]
    if not any(
        ma.pos == "PART" and ma.feats.get("LINK") in ("NA", "NG")
        for ma in link
    ):
        return False
    lemmas1 = {ma.lemma for ma in adj1 if ma.pos == "ADJ"}
    lemmas2 = {ma.lemma for ma in adj2 if ma.pos == "ADJ"}
    return bool(lemmas1 and lemmas2 and (lemmas1 & lemmas2))


def _is_pre_linker_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is a pronominal clitic immediately
    followed by a bound ``-ng`` linker (``LINK=NG`` PART).

    Phase 5d Commit 6: in the possessive-linker RC form
    (``aklat kong binasa`` "the book that I read") the pronoun is
    the possessor of the head noun AND the actor of the relative
    clause's non-AV verb. The pronoun was tokenized as part of a
    fused ``Vng`` form (``kong`` / ``mong`` / ``niyang``) and
    ``split_linker_ng`` separated it into PRON + ``-ng`` PART.
    The §7.3 Wackernagel pass would otherwise pull the pronoun
    into the post-V cluster, leaving the orphan ``-ng`` linker
    floating and breaking the construction. Suppressing the move
    keeps PRON adjacent to its linker so the new
    ``NP → NP PRON PART[LINK=NG] S_GAP_NA`` wrap rule fires.

    Note: this also fires for ``isda kong kinain`` (head noun
    without its own linker) — which is the same construction.
    Both are kept in place uniformly.

    Phase 10.J.post-7.1: narrowed to **only the possessor-of-N
    case**. When the preceding token is an ADJ (not an N), the
    same surface shape is the *clitic-absorbed-linker* pattern
    (``madali + niya + -ng + nasagot`` = "easily he/she answered"),
    where ``niya`` is the V's GEN-AGENT clitic absorbing the
    ADJ-modifier's ``-ng`` linker. In that pattern the clitic MUST
    move to the canonical post-V position so the chart's
    ``ADJ + -ng + V + ...`` rule fires. Without this narrowing the
    audit case ``Madali niyang nasagot ang tanong.`` (palibhasa-
    marunong exemplar) zero-parsed because the chart had no
    ``ADJ + PRON-CLITIC + LINKER + V`` rule.
    """
    if not _is_pron_clitic(analyses[i]):
        return False
    if i + 1 >= len(analyses):
        return False
    if not _is_ng_linker(analyses[i + 1]):
        return False
    if _predicate_after_linked_adverb(analyses, i) is not None:
        return False
    # Phase 10.J.post-7.1: exclude the *ADJ-preceded* case — that's
    # the clitic-absorbed-linker pattern (``ADJ + PRON + -ng + V``)
    # where the PRON belongs as the V's GEN-AGENT and the -ng is
    # the ADJ-modifier linker. The pre-existing keep-in-place cases
    # all involve N / Q / PART (possessor-of-N RC, Q-PRON-linker
    # ``Pareho silang kumain``, ``Mayroon akong aklat``, etc.).
    if i == 0:
        return True
    prev = analyses[i - 1]
    if prev and all(ma.pos == "ADJ" for ma in prev):
        return False
    return True


def _wala_of_subject_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """The position of *wala* "not at" if ``analyses[i]`` is its
    subject: ``Wala siya sa bahay.``, ``Wala pa siya.`` (#289).

    It already stands in second place, behind *wala* and any adverbial
    clitics. Moving it to the anchor would split the place
    (``wala sa siya bahay``) or take it to the verb of another clause
    (``Umalis ako dahil wala siya.``).

    A linker after the pronoun or its clitics means not having something
    (``Wala siyang aklat.``, ``Wala ka bang aklat?``).
    """
    if not any(
        ma.pos == "PRON"
        and ma.feats.get("is_clitic") is True
        and ma.feats.get("CASE") == "NOM"
        for ma in analyses[i]
    ):
        return None
    before = i - 1
    while before >= 0 and _is_adv_clitic(analyses[before]):
        before -= 1
    if before < 0 or not (
        _is_existential_head(analyses[before])
        and _is_neg_part(analyses[before])
    ):
        return None
    after = i + 1
    while after < len(analyses) and _is_adv_clitic(analyses[after]):
        after += 1
    if after < len(analyses) and _is_ng_linker(analyses[after]):
        return None
    return before


def _is_topic_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is a pronominal clitic immediately
    followed by an ``ay`` particle (``PART[LINK=AY]``), or by a comma
    (``Ako, umalis.``, #332).

    Phase 5n.A Commit 2 (§18 L69): when ``ako`` / ``siya`` / ``tayo``
    / ``kami`` / ``kayo`` / ``sila`` were given ``is_clitic: true``
    in ``data/tgl/pronouns.yaml`` to fix the hindi-wrap × non-``ka``
    NOM-clitic 0-parses (``Hindi ako kumain``), the existing
    Wackernagel pass would otherwise hoist these PRONs out of their
    ay-fronting topic position (``Ako ay kumain``) into the post-V
    cluster, breaking the Phase 4 §7.4 ay-fronting rule's
    ``[NP, ay, S]`` shape. Suppressing the move keeps the PRON in
    sentence-initial topic position so the existing ay-fronting
    grammar fires.

    Detection: PRON-clitic at position ``i`` followed (possibly
    after intervening 2P clitics) by a PART carrying ``LINK=AY``.
    The detection is right-context-only and applies regardless of
    the PRON's sentence position — so embedded ay-fronting
    (``Sinabi niya na ako ay kumain``) is also handled, not just
    sentence-initial topics.

    Phase 9.W: extended to look past intervening clitic-PARTs (e.g.
    ``Sila rin ay sasayaw.`` "They too will dance" — ``rin`` is a
    2P-clitic adverb between the topic ``sila`` and the ay-linker;
    ``sila`` should still stay in topic position).

    The same for one that opens the sentence before a comma: ``Kami,
    magpapahinga.``, ``Ako naman, susulat sa amin.`` (#332).
    """
    if not _is_pron_clitic(analyses[i]):
        return False
    look = i + 1
    while look < len(analyses):
        next_cands = analyses[look]
        if any(
            ma.pos == "PART" and ma.feats.get("LINK") == "AY"
            for ma in next_cands
        ) or i == 0 and _is_comma_token(next_cands):
            return True
        if any(
            ma.feats.get("is_clitic") is True
            and ma.feats.get("CLITIC_CLASS") == "2P"
            for ma in next_cands
        ):
            look += 1
            continue
        return False
    return False


def _is_pre_ang_pred_pron(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` is a NOM PRON-clitic followed (but for
    adverbial clitics) by an ``ang`` / ``si`` NOM determiner — a
    PRON-pivot predicational sentence (``Ako ang guro.``,
    ``Siya si Juan.``).

    Phase 8.X: sibling of ``_is_topic_pron`` for the non-``ay``
    PRON-pivot construction. Without this check, the Wackernagel
    pass hoists ``Ako`` (``is_clitic=true`` per Phase 5n.A C2) out
    of initial position past the ``ang`` anchor, producing the
    token stream ``ang ako guro`` which no rule covers. With this
    check, the PRON stays in initial position so the Phase 8.X
    Commit 2 rule ``S → PRON[CASE=NOM] NP[CASE=NOM]`` fires on
    the natural left-to-right surface.

    Restricted to NOM PRON-clitics — the NOM-PRON / GEN-PRON /
    DAT-PRON paradigms are case-disjoint (``ako`` vs ``ko`` vs
    ``akin``), so this can't false-positive on a non-NOM-PRON.

    Restricted to ``DET[CASE=NOM, DEM=false]`` right-context — the
    DEM-marked DETs (``ito`` / ``iyan`` / ``iyon``) have their own
    PRON-pivot grammar coverage (PRON + bare-DEM-subject parses
    via the standalone-DEM rule wrapping to NP). Excluding DEM here
    is harmless coverage-wise and stays narrowly targeted at the
    ``ang`` / ``si`` predication.

    Adverbial clitics may stand between the two (#283): ``Sila rin
    ang bibili ng isda.``, ``Ako na ang gagawa.``
    """
    if not _is_pron_clitic(analyses[i]):
        return False
    # NOM-only: ``ako`` / ``ka`` / ``siya`` / ``kami`` / ``tayo``
    # / ``kayo`` / ``sila``. The other clitic PRONs (``ko`` GEN,
    # ``mo`` GEN, ``ko`` DAT, etc.) are case-distinct surfaces.
    if not any(
        ma.pos == "PRON" and ma.feats.get("CASE") == "NOM"
        and ma.feats.get("is_clitic") is True
        for ma in analyses[i]
    ):
        return False
    j = i + 1
    while j < len(analyses) and _is_adv_clitic(analyses[j]):
        j += 1
    if j >= len(analyses):
        return False
    next_cands = analyses[j]
    return any(
        ma.pos == "DET"
        and ma.feats.get("CASE") == "NOM"
        and ma.feats.get("DEM") is not True
        for ma in next_cands
    )


def _is_post_embedded_v_pron(
    analyses: list[list[MorphAnalysis]], i: int, matrix_v_idx: int
) -> bool:
    """True if ``analyses[i]`` is a pronominal clitic immediately
    preceded by a VERB token that is NOT the matrix verb.

    Phase 5d Commit 10: in constructions with a relative clause
    (``Tumakbo ang batang kinain ko`` "the child I-ate ran"), the
    pronoun ``ko`` is an argument of the embedded RC verb
    ``kinain`` (the OV-actor / OBJ-AGENT), not a clause-level
    argument of the matrix ``tumakbo``. Without this check the
    Wackernagel pass would hoist ``ko`` into the matrix's post-V
    cluster, breaking the RC analysis (the OV S_GAP frame requires
    a GEN-NP after the V).

    The check distinguishes this from the regular Wackernagel case
    where the PRON sits in the matrix V's post-V cluster: there
    the preceding VERB token IS the matrix verb. Only suppress the
    move when the preceding VERB is some other (embedded) V.

    ``kilala`` and ``mahal`` count as verbs here (#287): in ``Kumain
    ang batang kilala ko`` "the child I know ate", ``ko`` is the one
    who knows.
    """
    if i == 0:
        return False
    if not _is_pron_clitic(analyses[i]):
        return False
    if not any(
        ma.pos == "VERB" or ma.feats.get("STATIVE_PRED") is True
        for ma in analyses[i - 1]
    ):
        return False
    return (i - 1) != matrix_v_idx


def _enclosing_anchor_for_clitic(
    analyses: list[list[MorphAnalysis]],
    i: int,
    matrix_anchor: int,
) -> int:
    """Return the anchor index that ``analyses[i]`` (a clitic) belongs
    to in a SAY-class indirect-speech construction or NP-embedded
    existential.

    Phase 9.W: when a ``na``-linker (``PART[LINK=NA]`` after
    disambiguation, with no remaining clitic reading) occurs
    between the matrix anchor and the candidate clitic, the clitic
    is inside an inner clause. Its anchor should be the inner
    clause's V (the next VERB after the ``na``-linker), not the
    matrix anchor.

    Phase 10.F: complementizers (``PART`` with ``COMP_TYPE`` feat —
    ``kung`` / ``kapag`` / ``na`` / ...) also open an embedded
    clause.

    Phase 10.J.post-12.2 (Layer 1, per user 2026-05-31): existential
    heads (``wala`` / ``may`` / ``mayroon`` — ``PART[EXISTENTIAL]``)
    open an embedded existential clause inside an NP modifier. The
    existential becomes the inner anchor for its aspect-clitic
    (``pa``), even when the matrix anchor is verbless (e.g., an
    ADJ-class predicate like ``Kapisan``). The pre-Phase-10.J.post-12.2
    short-circuit ("if matrix anchor is not VERB, return matrix anchor")
    was too strong: it hoisted embedded existential clitics into the
    matrix Wackernagel cluster, breaking ``Kapisan din ang wala pang
    asawang kapatid.`` (see ``tmp/trace_placement_walapa.py``).

    The "no remaining clitic reading" gate (Phase 9.W) matters: if
    both readings survive the disambiguator (the default-both-readings
    fallthrough in :func:`disambiguate_homophone_clitics`), the
    placement pass still wants to treat ``na`` as the aspectual
    ``ALREADY`` clitic and move it to clause-final — counting it as
    a clause boundary here would break verbless-anchor cases like
    ``Maganda na ka ba.``

    The existential-as-inner-anchor branch is GATED: it only fires
    when the existential head is followed immediately by a LINK[NG]
    + N pattern (the existential's nominal complement) AND the
    candidate clitic ``pa`` sits between them. This narrow scoping
    matches the ``wala pa -ng N`` modifier construction without
    affecting verbless-anchor cases like ``Bata na ka.`` (no
    existential head in the path).

    Returns the matrix anchor if no inner-clause boundary is crossed,
    or the inner anchor if one is. If an inner-clause boundary is
    crossed but no inner V/existential exists (shouldn't happen with
    a proper SAY-class na-S source), returns the matrix anchor as
    fallback.
    """
    if i <= matrix_anchor:
        return matrix_anchor

    # Phase 10.J.post-12.2 Layer 1: existential-head inner anchor.
    # Even when the matrix anchor is verbless, an existential head
    # embedded inside an NP (DET upstream) opens an embedded
    # existential domain for its aspect-clitic ``pa``. The same
    # narrow EMBEDDED-context scope as ``_is_post_existential_pa``
    # ensures we don't disturb standalone existential clauses
    # (``Wala pang asawa.``) where ``pa`` correctly anchors to the
    # matrix.
    if (
        i > 0
        and _is_post_existential_pa(analyses, i)
    ):
        return i - 1

    if not _is_verb_token(analyses[matrix_anchor]):
        return matrix_anchor
    last_boundary = -1
    for j in range(matrix_anchor + 1, i):
        cands = analyses[j]
        is_confirmed_linker = (
            any(
                ma.pos == "PART"
                and ma.feats.get("LINK") == "NA"
                and ma.feats.get("is_clitic") is not True
                for ma in cands
            )
            and not any(
                ma.feats.get("is_clitic") is True for ma in cands
            )
        )
        # Phase 10.F: a complementizer (``PART`` with a ``COMP_TYPE``
        # feat — ``kung`` / ``kapag`` / ``na`` / ...) also opens an
        # embedded clause. Clitics after it (``Alam ko kung kumain ba
        # siya`` — the embedded yes/no-Q ``ba`` + subject ``siya``)
        # belong to that clause, not the matrix; they must anchor to the
        # embedded verb instead of being hoisted across the boundary
        # into the matrix cluster (which destroyed the embedded ba-Q).
        is_complementizer = any(
            ma.pos == "PART" and ma.feats.get("COMP_TYPE") is not None
            for ma in cands
        )
        # Phase 10.J.post-12.14: a comma closes any embedded clause
        # opened by an earlier ``na``-linker or complementizer. The
        # post-comma material is a separate clause (an RC or
        # SubordClause has ended at the comma); a clitic appearing
        # after the comma belongs to the new clause, not to the V
        # inside the just-closed embedded clause.
        #
        # Drives PANAHON/sent-36 closure:
        # ``Puno pa rin ang mga patubigan sa bukid kaya pagkaani ng
        #   palay na itinanim noong Hunyo, sisimulan na ang ikalawang
        #   pagtatanim.``
        # Without the reset, the embedded RC ``palay na itinanim``
        # opens an inner clause anchored on ``itinanim``; the trailing
        # ``na`` 2P clitic (inside the post-comma main S ``sisimulan
        # na ang ...``) was being mis-routed to ``itinanim`` and
        # placed inside the RC, breaking the chart's RC + comma + S
        # structure. The reset re-routes the clitic to the matrix
        # anchor (or whatever the post-comma context resolves to via
        # subsequent re-opens), where it is correctly placed at
        # clause-final via the ``S → S PART[CLITIC_CLASS=2P]`` rule.
        if _is_comma_token(cands) and last_boundary != -1:
            last_boundary = -1
            continue
        # ``Napansin mong huli ka na.``: so does *-ng* after a pronoun
        # (#318), and in ``Gusto kong mahalin mo ako.`` (#330)
        is_reported_ng = (
            _is_ng_linker(cands)
            and any(ma.pos == "PRON" for ma in _word_before_particles(analyses, j))
            and _is_after_clause_taker(analyses, j, *_WANTING)
        )
        if is_confirmed_linker or is_complementizer or is_reported_ng:
            last_boundary = j
    if last_boundary == -1:
        return matrix_anchor
    # ``Sinabi niya na kahapon ay masaya siya.`` (#334)
    before_clause = last_boundary + _after_first_phrase(
        analyses[last_boundary + 1:]
    )
    if _is_after_clause_taker(
        analyses, last_boundary, *_WANTING
    ) and _starts_with_verbless_predicate(analyses, before_clause):
        # ``Sinabi niya na maganda siya.`` (#318)
        predicate = _find_verbless_anchor(analyses[last_boundary + 1:])
        if predicate is not None:
            return last_boundary + 1 + predicate
    for j in range(last_boundary + 1, i):
        if _is_verb_token(analyses[j]):
            return j
    for j in range(i + 1, len(analyses)):
        if _is_verb_token(analyses[j]):
            return j
    return matrix_anchor


def _is_na_at_clause_boundary(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]``, the ``na`` token, is not the first
    word and is immediately followed by a clause-boundary
    marker (comma punct, or the orthographic-terminator period
    surface).

    Phase 9.W: after a NOUN, distinguishes the ALREADY-aspectual reading
    (``pag tanghali na,`` / ``Tanghali na.``) from the linker
    reading (``aklat na binasa``, ``bata na malaki``). At a clause
    boundary there's no follow-up linker target, so both readings
    must remain available — the disambiguator's default-NOUN-branch
    "always linker" rule was over-eager for this case.

    The period ``.`` is tokenized as ``PART[ORTHOGRAPHIC_TERMINATOR=
    true]`` (not POS=PUNCT) per the tokenizer's terminator
    convention; comma ``,`` is POS=PUNCT[PUNCT_CLASS=COMMA].
    """
    if i == 0 or i + 1 >= len(analyses):
        return False
    next_cands = analyses[i + 1]
    return any(
        ma.pos == "PUNCT"
        or ma.feats.get("ORTHOGRAPHIC_TERMINATOR") is True
        for ma in next_cands
    )


def _adjunct_clause_start(analyses: list[list[MorphAnalysis]]) -> int | None:
    """Where the clause begins that follows the main clause, with the comma
    if it has one: ``Kumain ka na ba | noong umalis siya?`` (#332). None if
    another clause comes in between, which *si Ana at si Ben* doesn't have,
    or if the word opens no clause of its own
    (:func:`_opens_adjunct_clause`)."""
    for i in range(1, len(analyses) - 1):
        if _opens_next_clause(analyses, i):
            return i
        if _is_moment_that(analyses, i):
            has_sa = any(ma.pos == "ADP" for ma in analyses[i - 1])
            return i - has_sa or None
        if _is_instead_of(analyses, i):
            return i - 1 if _is_comma_token(analyses[i - 1]) else i
        if any("COMP_TYPE" in ma.feats for ma in analyses[i]):
            if not _opens_adjunct_clause(analyses, i):
                return None
            return i - 1 if _is_comma_token(analyses[i - 1]) else i
        if any("COORD" in ma.feats for ma in analyses[i]) and (
            _starts_joined_clause(analyses, i + 1)
        ) or (
            _is_punct_token(analyses[i])
            and not any("COMP_TYPE" in ma.feats for ma in analyses[i + 1])
            and not _is_instead_of(analyses, i + 1)
            and not _is_comma_in_list(analyses, i)
        ):
            return None
    return None


def _is_comma_in_list(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for both commas of *sina Ana, Ben, at Carla*: only nouns, names and
    their markers come between it and *at* or *o*."""
    if not _is_comma_token(analyses[i]):
        return False
    for k in range(i + 1, len(analyses) - 1):
        if any("COORD" in ma.feats for ma in analyses[k]):
            return not _starts_joined_clause(analyses, k + 1)
        if not _is_comma_token(analyses[k]) and not any(
            ma.pos in ("NOUN", "DET", "ADP", "_UNK") for ma in analyses[k]
        ):
            return False
    return False


def _is_instead_of(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for the *sa* of *sa halip na* "instead of" at `i`."""
    return i + 1 < len(analyses) and (
        any(ma.pos == "ADP" for ma in analyses[i])
        and any(
            ma.feats.get("COMP_TYPE") == "INSTEAD" for ma in analyses[i + 1]
        )
    )


def _joined_clause_start(analyses: list[list[MorphAnalysis]]) -> int | None:
    """Where the second of two clauses begins, with what joins them:
    ``Mabait si Ana | pero pagod na ako.``, ``Kung gusto mo, | isama mo
    sila.``, ``Maaga pa, | madilim na.`` (#332). *At* may also join two
    phrases, so it counts only after a comma and before a predicate, or
    between a whole clause and a verb: ``Umalis na si Ana | at umuulan.``"""
    tag = _speech_tag_end(analyses, 0)
    if tag is not None and (
        _is_comma_token(analyses[tag]) or _starts_predicate(analyses[tag])
    ):
        return tag
    # In ``Dahil din sa init, umalis siya.`` the opener has no clause
    words = [cands for cands in analyses if not _is_adv_clitic(cands)]
    has_opener = any("COMP_TYPE" in ma.feats for ma in analyses[0]) and (
        not any(ma.pos == "ADP" for cands in words[1:2] for ma in cands)
    )
    for i in range(1, len(analyses) - 1):
        is_comma = _is_comma_token(analyses[i])
        joins = {ma.feats.get("COORD") for ma in analyses[i + is_comma]}
        if "BUT" in joins or (
            # not the comma of ``Tuwing Lunes, Martes at Biyernes``
            is_comma and has_opener and not _is_comma_in_list(analyses, i)
        ):
            return i
        if any(ma.feats.get("PUNCT_CLASS") == "COLON" for ma in analyses[i]):
            return i + 1  # *B: Maganda siya.*
        if "AND" in joins and _is_remark(analyses[:i]):
            return i
        if is_comma and _speech_tag_end(analyses, i + 1) is not None:
            return i  # ``Umalis na raw siya, sabi ni Ana.``
        if is_comma:
            is_clause = any(
                _is_predicate(cands) for cands in analyses[i:]
            ) if joins & {"AND", "OR", "SO"} else (
                _ends_clause(analyses[:i])
                and _starts_clause(analyses, i + 1)
            )
            return i if is_clause else None
        if joins & {"AND", "OR", "SO"} and _ends_clause(analyses[:i]) and (
            _starts_joined_clause(analyses, i + 1)
            or "SO" in joins and not _is_clitic_token(analyses[i + 1])
        ):
            return i
    return None


def _speech_tag_end(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """Where the words after *sabi niya*, *tanong ni Ana* or *akala ko* at `i`
    begin (#332), or None if there is no such phrase or nothing follows. The
    owner may be a pronoun, or *ni*, *ng* or *nina* and one word."""
    words = analyses[i:]
    if len(words) < 3 or not any(
        "CONTENT" in ma.feats or ma.feats.get("CTRL_CLASS") == "KNOW"
        for ma in words[0]
    ):
        return None
    is_ng = [
        any(ma.pos == pos and ma.feats.get("CASE") == "GEN" for ma in words[1])
        for pos in ("PRON", "ADP")
    ]
    end = i + 2 if is_ng[0] else i + 3
    return end if any(is_ng) and end < len(analyses) else None


def _is_remark(before: list[list[MorphAnalysis]]) -> bool:
    """True for *mabuti na lang* in ``Mabuti na lang at maaga ka.``"""
    return any(
        "REMARK" in ma.feats or "INTERJ" in ma.feats for ma in before[0]
    ) and all(_is_adv_clitic(cands) for cands in before[1:])


def _ends_clause(before: list[list[MorphAnalysis]]) -> bool:
    """True for a predicate and its *ang* phrase, for one word with
    particles of its own, such as *maaga pa* "it's early" or *sige na* "go
    ahead", for a weather verb, and for *walang pera*."""
    words = [cands for cands in before if not _is_adv_clitic(cands)]
    if not words:
        return False
    if any(ma.feats.get("IMPERSONAL") is True for ma in words[0]):
        return True  # *Umulan kahapon*
    if _is_existential_head(words[0]) and any(
        ma.pos == "NOUN" for cands in words[1:] for ma in cands
    ):
        return True  # *Wala nang pera*
    if len(words) == 1 < len(before):
        return any(
            ma.pos in ("ADJ", "VERB")
            or ma.feats.get("SEM_CLASS") == "TIME"
            or "ANSWER" in ma.feats
            or "INTERJ" in ma.feats
            or ma.feats.get("DISCOURSE") == "GO_AHEAD"
            for ma in words[0]
        )
    if _clock_time_end(words, 0) == len(words) < len(before):
        return True  # *Alas otso na*
    has_subject = _has_nominative(words) or any(
        "KITA" in ma.feats for cands in words for ma in cands
    )
    return has_subject and (
        any(_is_predicate(cands) for cands in words)
        or any(ma.pos == "NOUN" for ma in words[0])  # *Titser si Ana*
    )


def _starts_joined_clause(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True if a clause starts at `i`, after *at* or *o*, and not another
    noun or adjective, as in *malaki at masarap na isda* or ``Bago pa at
    maganda ang damit.``"""
    if any(ma.pos == "NOUN" for ma in analyses[i]):
        # ``Guro si Ana at doktor si Ben.``, but *ng isda at kanin*, though
        # *kanin* is a verb too
        about = [c for c in analyses[i + 1:] if not _is_adv_clitic(c)]
        if _has_nominative(analyses[:i]) and about and (
            _is_nominative_marker(about[0])
        ):
            return True
        if i > 2 and any(
            ma.pos == "ADP" and ma.feats.get("CASE") == "GEN"
            for ma in analyses[i - 3]
        ):
            return False
    if any(ma.pos == "ADJ" for ma in analyses[i]):
        has_subject = _has_nominative(analyses[i:])
        return has_subject == _has_nominative(analyses[:i]) and not any(
            _is_linker(cands) and not _is_adv_clitic(cands)
            # *karaniwang ang inaani ay prutas* "usually, ...", *magang-maga*
            and not _is_nominative_marker(after)
            and not any(ma.feats.get("PUNCT_CLASS") == "HYPHEN" for ma in after)
            for cands, after in zip(
                analyses[i + 1:i + 2], analyses[i + 2:i + 3], strict=False,
            )
        )
    return _starts_predicate(analyses[i]) or any(
        "LOC_EXISTENTIAL" in ma.feats for ma in analyses[i]
    )


def _starts_clause(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True if another clause starts at `i`, after a comma, and not another
    phrase, such as *ang guro ko* in ``Umalis na si Ana, ang guro ko.``"""
    if _is_nominative_marker(analyses[i]) or _is_nominative_dem(analyses[i]):
        return _starts_with_subject(analyses, i - 1)
    return _starts_predicate(analyses[i]) or _has_nominative(analyses[i:])


def _opens_next_clause(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for the comma or *at* before "then": ``Kumain na ako, | tapos
    umalis siya.``, ``Kumain na ako | at pagkatapos, umalis siya.``"""
    return (
        _is_comma_token(analyses[i])
        or any(ma.feats.get("COORD") == "AND" for ma in analyses[i])
    ) and any(ma.feats.get("DISCOURSE") == "THEN" for ma in analyses[i + 1])


def _opens_adjunct_clause(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """False for *kung* in ``Tinanong ba niya kung umalis ka?``, which says
    what was asked, for *dahil* in *dahil sa lindol*, and for *noong* in
    *noong Lunes*. *Nang* can also join the two halves of *kumain nang
    kumain*, or stand for *na* and a linker (``Magaling ka nang kumanta.``),
    so it counts only before another verb with an *ang* phrase, or before a
    weather verb."""
    word, after = analyses[i], analyses[i + 1]
    if _is_ng_linker(after):  # *bagong* "new"
        return False
    if any(ma.pos == "PREP" for ma in word) and any(
        ma.pos == "ADP" for ma in after
    ):
        return False
    if any("LINK" in ma.feats for ma in word):
        verbs = {ma.lemma for ma in after if ma.pos == "VERB"}
        has_subject = _has_nominative(analyses[i + 1:]) or any(
            ma.feats.get("IMPERSONAL") is True for ma in after
        )
        return bool(verbs) and has_subject and not any(
            ma.pos == "VERB" and ma.lemma in verbs
            for ma in _word_before_particles(analyses, i)
        )
    if any(ma.feats.get("COMP_TYPE") == "INTERROG" for ma in word) and (
        any(ma.feats.get("WH") is True for ma in after)
        or _is_after_clause_taker(analyses, i)
        or any(
            ma.feats.get("ASK_CLASS") is True
            for cands in analyses[:i] for ma in cands
        )
    ):
        return False
    if any(ma.feats.get("COMP_TYPE") == "TEMP_UNTIL" for ma in word) and (
        _is_in_time_phrase(analyses, i)
    ):
        return False  # *tuwing Hunyo hanggang Agosto*
    if any("TIME_FRAME" in ma.feats for ma in word):
        end = i + 1
        while end < len(analyses) and _may_be_in_time_phrase(analyses[end]):
            end += 1
        # ``noong limang taon siya`` "when she was five" is a clause
        return end == i + 1 or end < len(analyses) and (
            _is_pron_clitic(analyses[end])
            or _is_nominative_marker(analyses[end])
        )
    return True


def _is_na_after_opener(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for the *na* of *kahit na* "even though" (S&O 1972 §6.17),
    *imbes na* and *sa halip na* "instead of", *malamang na* "probably" and
    *pagkatapos na pagkatapos* "right after", which isn't "already" (#332).
    *Kahit na sino* "anyone" is another matter."""
    return (
        any(ma.lemma == "na" for ma in analyses[i])
        and any(
            ma.lemma in ("kahit", "malamang", "pagkatapos")
            or ma.feats.get("COMP_TYPE") == "INSTEAD"
            for ma in analyses[i - 1]
        )
        and i + 1 < len(analyses)
        and not any(ma.feats.get("WH") is True for ma in analyses[i + 1])
    )


def _is_almost(cands: list[MorphAnalysis]) -> bool:
    return any(ma.lemma == "muntik" for ma in cands)


def _link_after_almost(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """Where the linker is that belongs to *muntik* at `i`, behind its
    pronouns and particles: ``Muntik ko na siyang makalimutan.`` (#332)"""
    end = i + 1
    while end < len(analyses) and (
        _is_clitic_token(analyses[end])
        or _is_nominative_dem(analyses[end])
        or _is_linker(analyses[end])
    ):
        end += 1
    return end - 1 if end > i + 1 and _is_linker(analyses[end - 1]) else None


def _set_word_clitics(
    analyses: list[list[MorphAnalysis]],
) -> tuple[list[list[MorphAnalysis]], list[list[MorphAnalysis]]]:
    """Place what goes with the words of :mod:`tgllfg.cfg.set_words` (#332),
    and return the clitics that must then stay where they are as well::

        muntik ko na siya -ng makalimutan    muntik na -ng makalimutan ko siya
        kumain - dili ka                     dili - kumain ka

    The particles of *kasabi-sabi ba naman* and *dili nga ba't*, the pronoun
    of *kadinig-dinig ko* and *sana* of *sana'y* are in place already.
    """
    result: list[list[MorphAnalysis]] = []
    kept: list[list[MorphAnalysis]] = []
    i = 0
    while i < len(analyses):
        cands = analyses[i]
        result.append(cands)
        i += 1
        if _is_almost(cands):
            link = _link_after_almost(analyses, i - 1)
            if link is None:
                continue
            start = link + 1
            if start < len(analyses) and any(
                ma.feats.get("POLARITY") == "NEG" for ma in analyses[start]
            ):
                start += 1
            end = _predicate_end(analyses, start)
            if end is None:
                continue
            cluster = analyses[i:link]
            particles = [c for c in cluster if _is_adv_clitic(c)]
            pronouns = [c for c in cluster if not _is_adv_clitic(c)]
            result += [*particles, *analyses[link:end], *pronouns]
            kept += [*particles, *pronouns]
            i = end
        elif any(ma.lemma == "dili" for ma in cands) and (
            len(result) > 2 and _is_verb_token(result[-3])
            and any(
                ma.feats.get("PUNCT_CLASS") == "HYPHEN" for ma in result[-2]
            )
        ):
            result[-3:] = [result[-1], result[-2], result[-3]]
        elif any(
            ma.lemma in ("dili", "kasabi-sabi", "katanong-tanong")
            or ma.feats.get("DISCOURSE_POS") == "BEFORE_GEN"
            for ma in cands
        ):
            while i < len(analyses) and _is_clitic_token(analyses[i]):
                result.append(analyses[i])
                kept.append(analyses[i])
                i += 1
        elif any(ma.lemma == "sana" for ma in cands) and i < len(
            analyses
        ) and any(ma.feats.get("LINK") == "AY" for ma in analyses[i]):
            kept.append(cands)
    return result, kept


def _is_moment_that(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for *oras* in ``Aalis ako oras na makita ko siya.`` and *sandali*
    in *sa sandaling makita ko siya* (#332), but not in *anim na oras*."""
    return (
        i + 2 < len(analyses)
        and any(ma.lemma in ("oras", "sandali") for ma in analyses[i])
        and _is_linker(analyses[i + 1])
        and _is_verb_token(analyses[i + 2])
        and not _is_linker(analyses[i - 1])
        and not any(ma.pos in ("DET", "NUM") for ma in analyses[i - 1])
    )


def _is_joining_kasi(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True if ``analyses[i]`` is *kasi* "because" before a clause (#332):
    ``Umalis siya kasi umuulan.``, and not the particle in ``Umalis kasi
    siya.`` or ``Hindi kasi umalis si Ana.``

    It opens the sentence, or follows a comma, or it has a predicate on both
    sides. An *ang* phrase after it counts only if the first clause has one
    already: ``Umalis siya kasi si Ana ang dumating.`` A noun counts only if
    both clauses have one: ``Umalis si Ana kasi bata pa siya.``, but not
    ``kasi gabi na umuwi si Ben``.
    """
    clause = _word_run(analyses[:i])
    if not clause:
        return True
    if not any(_is_predicate(cands) for cands in clause):
        return False
    after = analyses[i + 1:]
    return bool(after) and (
        _starts_predicate(after[0])
        or _has_nominative(clause)
        and (
            _is_nominative_marker(after[0])
            or any(ma.pos == "NOUN" for ma in after[0])
            and _has_nominative(after)
            and not any(
                _is_verb_token(cands)
                for cands in [c for c in after if not _is_adv_clitic(c)][1:2]
            )
        )
    )


def _word_run(words: list[list[MorphAnalysis]]) -> list[list[MorphAnalysis]]:
    """The words after the last punctuation mark, or word such as *kung*, or
    *at* before a clause. The *at* of *sina Ana at Ben* is one of them."""
    start = len(words)
    while start and not any(
        ma.pos == "PUNCT" or "COMP_TYPE" in ma.feats
        or "COORD" in ma.feats and (
            start == len(words) or _starts_joined_clause(words, start)
        )
        for ma in words[start - 1]
    ):
        start -= 1
    return words[start:]


def _is_predicate(cands: list[MorphAnalysis]) -> bool:
    """True for a word that a clause can say something with."""
    return any(
        ma.pos in ("ADJ", "VERB") and ma.feats.get("CTRL_CLASS") not in (
            "RAISING", "RAISING_BARE", *_WANTING
        )
        or "EXISTENTIAL" in ma.feats
        for ma in cands
    )


def _starts_predicate(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.pos in ("ADJ", "VERB")
        or "EXISTENTIAL" in ma.feats
        or ma.feats.get("POLARITY") == "NEG"
        for ma in cands
    )


def disambiguate_homophone_clitics(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """Disambiguate homophone tokens that carry both clitic and
    non-clitic analyses (notably ``na``, which is both the aspectual
    second-position enclitic ``ALREADY`` and the standalone linker).

    The decision is left-context-driven:

    * If the preceding content token is a NOUN, the surface here is
      almost certainly the linker (``aklat na binasa``, ``bata na
      malaki``). Drop the clitic analyses so placement leaves the
      token in place and the grammar's relativization rules see the
      linker reading. **Exception**: between a number phrase and its
      subject it is the clitic (``limang taon na ang bata``, #293).
    * If the preceding token is a VERB (or PRON in cluster position),
      the surface here is the aspectual / Wackernagel enclitic
      (``kumain na``, ``kinain mo na``). Drop the linker analyses so
      placement moves the token to the cluster. **Exception** for
      Phase 4 §7.10: when the PRON is preceded by a control verb
      (``CTRL_CLASS != NONE``), the PRON is the experiencer / pivot
      and the following ``na`` is the linker introducing XCOMP
      (``Kaya namin na kumain``). Preserve linker readings in that
      case.
    * Otherwise (sentence-initial, after a clitic, after punctuation),
      leave both readings in place — the parser will pick whichever
      yields a complete f-structure, or the placement pass's own
      cluster-slot filter will resolve it.

    Returns a new list; analyses lists are not mutated in place.
    """
    out: list[list[MorphAnalysis]] = []
    for i, cands in enumerate(analyses):
        if any(ma.lemma == "kasi" for ma in cands):
            is_opener = _is_joining_kasi(analyses, i)
            out.append([
                ma for ma in cands
                if (ma.feats.get("is_clitic") is True) != is_opener
            ])
            continue
        if i and (
            _is_na_after_opener(analyses, i)
            or any(
                _is_almost(before) and _link_after_almost(analyses, j) == i
                for j, before in enumerate(analyses[:i])
            )
        ):
            out.append([ma for ma in cands if "LINK" in ma.feats])
            continue
        if any(ma.lemma == "halip" for ma in cands):
            # *Sa halip na umalis* is "instead of leaving", and not "in a
            # substitute that left" (#332). It is the noun in *sa halip ng
            # pera*, *sa halip na isda* and *sa halip na si Ben*.
            is_opener = (
                i + 2 < len(analyses)
                and _is_linker(analyses[i + 1])
                and _starts_predicate(analyses[i + 2])
            )
            out.append([
                ma for ma in cands if (ma.pos == "PART") == is_opener
            ])
            continue
        if _is_before_clock_time(analyses, i) or _is_before_length(analyses, i):
            # ``Kumain ang bata nang alas otso.``: a clock time is no kind
            # of child, so this *nang* is never the linker (#291). Nor is it
            # before a length of time (#334).
            cands = [
                ma for ma in cands
                if ma.lemma != "nang" or ("COMP_TYPE" in ma.feats) != (
                    # *pagkatapos nang tatlong araw*, for *ng*
                    i > 0 and any(
                        b.lemma == "pagkatapos" for b in analyses[i - 1]
                    )
                )
            ]
        before = i - 1
        if before > 0 and _is_comma_token(analyses[before]):
            before -= 1
        if i and _may_be_in_time_phrase(analyses[before]):
            # ``nang alas otso at umuwi ako``, ``nang alas otso kaya umuwi
            # ako``: these join. They don't start a clause that the time
            # belongs to (#291). *Kaya* in ``Anong oras kaya kumain ang
            # bata?`` is "I wonder".
            asks = any(ma.feats.get("WH") is True for w in out for ma in w)
            joins = ("at",) if asks else ("at", "kaya")
            cands = [
                ma for ma in cands
                if ma.lemma not in joins or "DISCOURSE_POS" not in ma.feats
            ]
        has_clitic = any(ma.feats.get("is_clitic") is True for ma in cands)
        has_non_clitic = any(ma.feats.get("is_clitic") is not True for ma in cands)
        if not (has_clitic and has_non_clitic):
            out.append(cands)
            continue
        prev = analyses[i - 1] if i > 0 else None
        prev_pos = (
            {ma.pos for ma in prev} if prev is not None else set()
        )
        after = analyses[i + 1] if i + 1 < len(analyses) else []
        if (
            _is_before_first_pron(analyses, i)
            or _is_after_clock_time(analyses, i)
            or _is_na_after_length(analyses, i)
            or _is_after_day(analyses, i, *_TIME_NOUN_CLASSES)
            or _is_na_after_quantity(analyses, i)
            # the first *na* of ``alam na niya na limang taon ang bata``
            or _is_na_before_quantity(analyses, i + 2)
        ):
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is True])
        elif (
            _is_na_before_quantity(analyses, i)
            or _is_na_beside_adverb(analyses, i)
            or _is_na_before_opener(analyses, i)
            or _is_na_before_kasama(analyses, i)
            or _is_na_before_noun(analyses, i)
            or _is_na_before_name(analyses, i)
        ):
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif ("NOUN" in prev_pos or "N" in prev_pos) and "ADJ" not in prev_pos:
            # Phase 9.W: when ``na`` after a NOUN is followed by a
            # clause boundary (sentence-final punct or comma), the
            # ALREADY-aspectual reading is the linguistically
            # correct one — e.g. ``pag tanghali na,`` "when (it's)
            # already noon" in a temporal subord-clause body, and
            # bare ``Tanghali na.`` "(It's) noon already" verbless
            # N-PRED. Keep both readings so the parser can pick the
            # linker (if a later rule absorbs it) or the aspectual
            # (if the SubordClause + ALREADY rule absorbs it).
            #
            # Phase 9.W: ``and "ADJ" not in prev_pos`` excludes the
            # N/ADJ polysemous case (``puno`` = "tree, leader" N +
            # "full" ADJ). For polysemous heads, fall through to the
            # ADJ branch's right-context check instead — the NOUN
            # branch was incorrectly stripping the ALREADY reading
            # for ADJ-PRED + ALREADY clauses (``Puno na ang mga
            # bus.``).
            if _is_na_at_clause_boundary(analyses, i) or any(
                "COORD" in ma.feats for ma in after  # *Gabi na at umalis siya*
            ):
                out.append(cands)
            elif any("REMARK" in ma.feats for ma in prev or []) and (
                _is_adv_clitic(after)
            ):  # *Buti na lang at umalis ka* (#332)
                out.append([ma for ma in cands if ma.feats.get("is_clitic") is True])
            elif (
                i == 1
                or _is_comma_token(analyses[i - 2])
                or _is_existential_head(analyses[i - 2])
                or _is_nasa(analyses[i - 2])
                or any("COORD" in ma.feats for ma in analyses[i - 2])
                and _has_nominative(analyses[:i - 2])
            ) and _is_subject_after_particles(
                analyses, i + 1
            ):  # *Titser na si Maria* "Maria is a teacher now", *May sakit na
                # siya* "he is ill already", *Nasa bahay na pala siya*, *Guro
                # si Ana at doktor na si Ben* (#332)
                out.append([ma for ma in cands if ma.feats.get("is_clitic") is True])
            else:
                out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif prev is not None and any(
            ma.pos == "NUM" and (
                ma.feats.get("CARDINAL") is True
                or ma.feats.get("ORDINAL") is True
            )
            for ma in prev
        ):
            # Phase 5f Commit 1: cardinal followed by ``na`` is the
            # linker for the consonant-final cardinals
            # (``apat na bata``, ``anim na isda``, ``siyam na aklat``).
            # Vowel-final cardinals use the bound ``-ng`` linker (which
            # has no clitic homophone), so this branch matters only
            # for ``apat`` / ``anim`` / ``siyam``.
            #
            # Phase 5f Commit 7: extended to ordinals too — consonant-
            # final ordinals (``ikaapat``, ``ikaanim``, ``ikasiyam``)
            # also use standalone ``na`` linker
            # (``ang ikaapat na aklat`` "the fourth book"). Without
            # the extension, the Wackernagel pass would hoist ``na``
            # to clause-end as the ALREADY enclitic.
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif (
            prev is not None
            and any(ma.feats.get("COMP_PHRASE") == "MAHIGIT" for ma in prev)
            and i + 1 < len(analyses)
            and any(ma.pos == "NUM" for ma in analyses[i + 1])
        ):
            # ``mahigit na sampung bata`` "more than ten children" (#319)
            out.append([
                ma for ma in cands if ma.feats.get("is_clitic") is not True
            ])
        elif prev is not None and any(
            ma.pos == "Q" and ma.feats.get("VAGUE") is True
            for ma in prev
        ):
            # Phase 5f Commit 15: vague-cardinal Q followed by ``na``
            # is the linker for the consonant-final vague cardinals
            # (``ilan na bata``, ``iilan na bata``, ``karamihan na
            # bata``). Vowel-final vague Qs (``marami``, ``kaunti``,
            # ``konti``, ``kakaunti``) use the bound ``-ng`` linker
            # which has no clitic homophone, so this branch matters
            # only for the consonant-final ``ilan`` / ``iilan`` /
            # ``karamihan``. Gated on ``VAGUE: YES`` so non-vague Qs
            # (``lahat``, ``iba``) — which never use the linker form
            # in Phase 5f scope — keep their existing behaviour.
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif (
            prev is not None
            and any(ma.pos == "ADJ" for ma in prev)
            and _na_right_context_is_linker_target(analyses, i)
        ):
            # Phase 5g Commits 2 / 5 / 6: ADJ followed by ``na``
            # followed by a linker-admitting target is the linker
            # rather than the ALREADY clitic. Three sub-cases:
            #
            # * NP-internal modifier (Commit 2): right context
            #   is NOUN / N / ADJ. ``mabilis na bata`` "quick child";
            #   ``mabilis na magandang bata`` "quick beautiful child"
            #   (inner step of a multi-modifier chain).
            # * Manner-adverb (Commit 5): right context is VERB.
            #   ``mabilis na tumakbo`` "ran quickly" — the
            #   ADJ + linker + V composition that gives the
            #   predicative-adj its adverbial reading.
            # * Post-modifier demonstrative on adj-modified head
            #   (Commit 6): right context is a DEM-DET. ``ang
            #   batang mabait na ito`` "this kind child" — the
            #   inner NP ``ang batang mabait`` projects from a
            #   post-N adj-modified N (``bata + -ng + mabait``);
            #   the post-modifier-dem rule then wraps with
            #   ``mabait + na + ito`` (consonant-final ``mabait``
            #   takes standalone ``na``).
            #
            # The right-context check distinguishes these linker
            # uses from the predicative-adj clause's ALREADY
            # clitic (``Maganda na ka`` / ``Maganda na ang bata``
            # — right context PRON / plain DET DEM=NO; the
            # disambiguator falls through to the default
            # both-readings branch and the placement pass treats
            # ``na`` as ALREADY).
            #
            # Vowel-final adjectives (``maganda``, ``matalino``)
            # take the bound ``-ng`` linker (split off by
            # ``split_linker_ng``), which has no clitic homophone,
            # so this branch matters only for consonant-final
            # adjectives (``mabilis``, ``malusog``, ``masarap``,
            # ``masipag``, ``mabait``, ...).
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif (
            prev is not None
            and any(
                ma.pos == "PART" and ma.feats.get("LEMMA") == "lalo"
                for ma in prev
            )
        ):
            # 9.X.c20: ``lalo na X`` is a fixed-phrase emphatic
            # discourse marker ("especially X") where ``na`` is the
            # linker regardless of right context — X can be NOUN /
            # ADJ / VERB or even a case-marker-headed NP (e.g.,
            # ``lalo na ng palay`` "especially of rice" in PANAHON
            # sent-30). The right-context check used by the broader
            # PART[INTENSIFIER] + na branch (next elif) wouldn't
            # admit the ng-NP context, so we factor out the lalo-
            # specific case as its own branch with no right-context
            # constraint. Drops the ALREADY clitic reading so
            # ``na`` stays in place between ``lalo`` and the
            # emphasized constituent.
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif (
            prev is not None
            and (
                any(
                    ma.pos == "PART" and ma.feats.get("INTENSIFIER") is True
                    for ma in prev
                )
                or any(
                    ma.pos == "PART" and ma.feats.get("LEMMA") == "naman"
                    for ma in prev
                )
            )
            and _na_right_context_is_linker_target(analyses, i)
        ):
            # Phase 5h Commit 5: particle intensifier (``lubos`` /
            # ``sobra`` / ``masyado`` / ``medyo`` with
            # ``INTENSIFIER: YES``) followed by ``na`` followed by an
            # ADJ is the linker for the intensifier-ADJ wrapper rule
            # in cfg/nominal.py (``Lubos na maganda ang bata``).
            # 9.X.c21: extended to PART[LEMMA=naman] so the topic-NP
            # + naman + RC pattern (``Ang ulan naman na kasama nito
            # ay nagpapabaha`` — PANAHON sent-23) also routes ``na``
            # to the linker reading. Without this, the
            # both-readings default lets ``reorder_clitics`` move
            # the entire ``na`` token to clause-final, stripping
            # the LINK=NA reading and breaking the NP-RC wrap rule.
            # Without this branch, the default-both-readings
            # fallthrough lets reorder_clitics treat ``na`` as the
            # ALREADY clitic and move it to clause-final position,
            # breaking the wrapper-rule's adjacent PART-PART-ADJ
            # pattern.
            #
            # Vowel-final intensifiers (``sobra``, ``talaga``,
            # ``masyado``, ``medyo``) take the bound ``-ng`` linker
            # (split off by ``split_linker_ng`` once each particle is
            # a known surface — no clitic homophone), so this branch
            # matters only for consonant-final ``lubos`` and the rare
            # alternative free-``na`` forms of the vowel-final
            # particles. (``medyo`` also admits a zero-linker variant
            # via its dedicated rule in cfg/nominal.py.)
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif prev is not None and any(
            ma.pos in ("DET", "ADP") and ma.feats.get("DEM") is True
            for ma in prev
        ):
            # Phase 5e Commit 16 (corrected in Commit 17):
            # demonstrative DET/ADP followed by ``na`` is the linker
            # for pre-modifier dem (``iyan na bata`` / ``iyon na
            # bata`` / ``niyan na isda``) and for the dem-on-RC
            # construction (``batang ito na kumain``). The dem
            # carries CASE/MARKER/DEIXIS; the following ``na``
            # introduces the head N or the relative-clause body —
            # never the aspectual ``ALREADY``. PROX dems take the
            # bound ``-ng`` linker, which is unambiguously a linker
            # (no clitic homophone), so this branch matters only for
            # the MED / DIST surface forms.
            #
            # Note on the boolean check: morph entries set
            # ``DEM: YES`` in particles.yaml, which YAML parses as
            # the Python boolean ``True``. The Phase 5e Commit 16
            # version of this branch compared against the literal
            # string ``"YES"`` and silently never fired; the parses
            # that appeared to work in the MED / DIST cases were
            # actually fallbacks (clitic-pass moved the ``na`` to
            # clause-final and the bare-NP rule absorbed
            # ``DET[DEM=YES] N`` directly). The corrected check
            # uses ``is True`` so the branch fires as designed.
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif (
            prev is not None
            and _is_adv_clitic(prev)
            and _is_na_of_reported_clause(analyses, i)
        ):
            # ``Napansin mo ba na umalis si Ana?`` (#318)
            out.append([ma for ma in cands if ma.feats.get("is_clitic") is not True])
        elif "VERB" in prev_pos or "PRON" in prev_pos:
            # Three left-context exceptions where ``na`` should be
            # the linker rather than the aspectual clitic:
            #
            # 1. Control verb directly followed by ``na`` (Phase 5c
            #    §7.6 follow-on, Commit 3): a control verb's lex
            #    requires an XCOMP introduced by a linker, so
            #    ``na`` after ``pumayag`` / ``gusto`` etc. is the
            #    linker, unless a pronoun or particle follows. Without
            #    this, nested-control sentences like
            #    ``Gusto kong pumayag na kumain`` lose the linker
            #    and don't parse. In ``Pumayag na si Ed.`` there is
            #    no clause (#330).
            # 2. PRON preceded by a control verb (Phase 4 §7.10):
            #    ``Kaya namin na kumain`` — psych control with
            #    consonant-final pronominal experiencer; the
            #    following ``na`` is the linker introducing XCOMP, unless
            #    no clause follows: ``Ayaw ko na sa iyo.`` (#330).
            # 3. PRON preceded by a NOUN (NP-internal possessive)
            #    + ``na`` + VERB (Phase 5e Commit 6, lifting Phase
            #    5d Commit 10's deferral): ``bata ko na nakita``
            #    "child of-mine which-saw" — the PRON is the head
            #    NP's possessor, the ``na`` is the linker
            #    introducing the RC. Look at BOTH sides:
            #    PRON-after-NOUN preceding AND VERB (or NEG+VERB)
            #    following. The look-ahead skips
            #    PART[POLARITY=NEG] so ``bata ko na hindi kinain``
            #    works too.
            #
            # Before a pronoun or particle, *na* after such a verb is
            # "already": ``Alam na ba niya kung ano ang nangyari?`` (#318).
            # In ``Dapat na siya ang umalis.`` the pronoun starts the clause.
            is_before_clitic = (
                i + 1 < len(analyses)
                and _is_clitic_token(analyses[i + 1])
                and not _is_topic_pron(analyses, i + 1)
                and not _is_pre_ang_pred_pron(analyses, i + 1)
            )
            is_ctrl_verb = (
                "VERB" in prev_pos
                and not is_before_clitic
                and not _is_na_without_clause(analyses, i)
                and any(
                    ma.pos == "VERB"
                    and ma.feats.get("CTRL_CLASS") not in (None, "NONE")
                    for ma in analyses[i - 1]
                )
            )
            prev_prev = analyses[i - 2] if i >= 2 else None
            is_ctrl_pron_seq = (
                "PRON" in prev_pos
                # Gusto mo na bang kumain? But *na* is the linker in
                # Kailangan mo na raw umuwi, which has no other.
                and not (
                    is_before_clitic and not _is_only_linker(analyses, i)
                )
                and prev_prev is not None
                and any(
                    ma.pos == "VERB"
                    and ma.feats.get("CTRL_CLASS") not in (None, "NONE")
                    for ma in prev_prev
                )
                and not _is_na_without_clause(analyses, i)
            )
            is_post_noun_pron_with_v_following = (
                "PRON" in prev_pos
                and prev_prev is not None
                and any(ma.pos in ("NOUN", "N") for ma in prev_prev)
                and _next_content_is_verb(analyses, i)
            )
            # Phase 10.J.post-12.6: V[non-AV] + ``na`` + N participial
            # ("called X" / "what is harvested as X"). The Phase 9.X.c52
            # rule ``N → V[VOICE=OV|DV|IV] PART N`` admits this
            # construction (PANAHON sent-28's ``tinatawag na 'monsoon'``,
            # sent-41's ``sinasabing oras Pilipino`` — though sent-41
            # uses the bound ``-ng`` linker), but the disambiguator's
            # default VERB-prev branch was stripping the linker reading
            # of free-standing ``na``, leaving only the ALREADY clitic
            # — :func:`reorder_clitics` then hoisted ``na`` to clause-
            # final and broke c52's adjacent V-PART-N pattern.
            #
            # Narrow gates:
            #   * V must be non-AV (OV / DV / IV). AV verbs followed by
            #     ``na N`` are still resolved to the ALREADY reading
            #     (existing behavior). For c52 the V is always non-AV
            #     (the construction is a passive participle).
            #   * Right context must be linker-admitting (NOUN / N /
            #     ADJ / VERB) per
            #     :func:`_na_right_context_is_linker_target` — the same
            #     check used by the ADJ + na + X branch above.
            #
            # Strips the ALREADY-clitic reading so :func:`reorder_clitics`
            # leaves ``na`` in place. The AV vs non-AV gate avoids
            # touching the dominant AV-V + ``na`` clause-clitic case
            # (``Kumain na siya.``).
            is_non_av_v_lk_n_participial = (
                "VERB" in prev_pos
                and any(
                    ma.pos == "VERB"
                    and ma.feats.get("VOICE") in ("OV", "DV", "IV")
                    for ma in analyses[i - 1]
                )
                and _na_right_context_is_linker_target(analyses, i)
            )
            if (
                is_ctrl_verb
                or is_ctrl_pron_seq
                or _is_na_of_reported_clause(analyses, i)
                or _is_na_after_who_is_told(analyses, i)
                or is_post_noun_pron_with_v_following
                or is_non_av_v_lk_n_participial
            ):
                out.append([
                    ma for ma in cands if ma.feats.get("is_clitic") is not True
                ])
            else:
                out.append([
                    ma for ma in cands if ma.feats.get("is_clitic") is True
                ])
        else:
            out.append(cands)
    return out


def _word_before_particles(
    analyses: list[list[MorphAnalysis]], i: int
) -> list[MorphAnalysis]:
    """The word before ``analyses[i]``, not counting particles such as *ba*."""
    before = i - 1
    while before > 0 and _is_adv_clitic(analyses[before]):
        before -= 1
    return analyses[before] if before >= 0 else []


# *Gusto* and its kind, and *dapat*, *puwede*, *maaari* and *kailangan*
_WANTING = ("PSYCH", "MODAL")


def _is_after_clause_taker(
    analyses: list[list[MorphAnalysis]], i: int, *classes: str
) -> bool:
    """True if the verb before ``analyses[i]`` takes a clause, and nothing
    between the two starts one: *na* in ``Sinabi niya sa akin na umalis si
    Ana.`` (#318). `classes` are CTRL_CLASS values that count besides verbs
    of saying and *alam*."""
    for cands in reversed(analyses[:i]):
        if _is_clitic_token(cands):
            continue
        if _is_verb_token(cands):
            return any(
                ma.feats.get("SAY_CLASS") is True
                or ma.feats.get("CTRL_CLASS") in ("KNOW", *classes)
                for ma in cands
            )
        if _is_punct_token(cands) or any(
            not ma.feats.keys().isdisjoint(("LINK", "COMP_TYPE", "COORD"))
            for ma in cands
        ):
            return False
    return False


def _is_na_after_who_is_told(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` comes between who is told, let or forced and a
    second verb (#332)::

        Inutusan ko siya na kumain.
        Pinilit niya ang batang nag-aaral na matulog.

    In ``Pinilit na niya ang bata`` it is "already"."""
    if not _next_content_is_verb(analyses, i):
        return False
    person = False
    for cands in reversed(analyses[:i]):
        if _is_punct_token(cands) or any(
            not ma.feats.keys().isdisjoint(("COMP_TYPE", "COORD"))
            for ma in cands
        ):
            return False
        if _is_verb_token(cands) and any(
            ma.feats.get("CTRL_CLASS") == "TRANS"
            or ma.feats.get("RAISES") is True
            for ma in cands
        ):
            return person
        person = person or any(
            ma.pos in ("DET", "PRON") and ma.feats.get("CASE") == "NOM"
            for ma in cands
        )
    return False


def _is_na_of_reported_clause(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if ``analyses[i]`` starts what was said or perceived (#318)::

        Sinabi niya na umalis si Ana.       Hindi ko nakita na umalis si Ana.

    In ``Sinabi ko na kay Ana ang balita.`` it is "already", and so it is in
    ``hindi na siya aalis``."""
    if _is_neg_part(analyses[i - 1]) or not _is_after_clause_taker(analyses, i):
        return False
    is_nang = any("COMP_TYPE" in ma.feats for ma in analyses[i])
    return (
        _next_content_is_verb(analyses, i)
        # *Na* "already" comes after *hindi*
        or any(
            _is_huwag(cands) or _is_plain_hindi(cands)
            for cands in analyses[i + 1:i + 2]
        )
        or _starts_with_first_phrase(analyses, i)
        or _starts_with_subject(analyses, i)
        # ``Isinulat niya nang maganda ang aklat.``
        or not is_nang and (
            _starts_with_verbless_predicate(analyses, i)
            # ``Sinabi niya na muntik na siyang malunod.``, ``na mukhang
            # masaya siya`` (#332)
            or any(
                ma.lemma == "muntik"
                or ma.feats.get("CTRL_CLASS") in ("RAISING", "RAISING_BARE")
                for cands in analyses[i + 1:i + 2] for ma in cands
            )
        )
    )


def _is_na_before_kasama(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for ``Umalis ako na kasama si Ana.`` "I left with Ana" (#332).
    "Already" would come before *ako*, but not before *ka*, *ko* or *mo*
    (Schachter & Otanes 1972 §6.2)."""
    return any(
        ma.feats.get("PREP_TYPE") == "COMPANION"
        for cands in analyses[i + 1:i + 2] for ma in cands
    ) and not any(ma.lemma in ("ka", "ko", "mo") for ma in analyses[i - 1])


def _is_na_before_noun(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for ``sa susunod na linggo``, ``ang darating na Lunes`` and ``ng
    pula na bahay``: between the first word of a phrase and its noun, *na* isn't
    "already" (#334)."""
    if not 1 < i < len(analyses) - 1:
        return False
    marker, word, after = analyses[i - 2], analyses[i - 1], analyses[i + 1]
    return (
        any(
            ma.pos in ("ADP", "DET") and ma.feats.get("DEM") is not True
            or "PLURAL_MARKER" in ma.feats
            for ma in marker
        )
        and any(ma.pos in ("VERB", "ADJ") for ma in word)
        and any(ma.pos == "NOUN" for ma in after)
        and not any(ma.pos in ("ADV", "VERB") for ma in after)
    )


def _is_na_before_name(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True for ``Dumating ang kapatid ko na si Ana.`` "My sister Ana came"
    (#332; Schachter & Otanes 1972 p. 127). In ``Guro ko na si Ana.`` "Ana is my
    teacher now" the noun has no marker, and in ``Kilala ng nanay ko na si
    Ana.`` "My mother knows Ana already" Ana is the *ang* phrase. A clause
    after *para* often has none."""
    if not (
        any(
            ma.lemma in ("si", "sina")
            for cands in analyses[i + 1:i + 2] for ma in cands
        )
        and _is_post_noun_pron(analyses, i - 1)
    ):
        return False
    start = i - 2
    while start and any(
        ma.pos in ("NOUN", "ADJ", "NUM", "Q") or ma.lemma == "mga"
        or "LINK" in ma.feats
        for ma in analyses[start]
    ):
        start -= 1
    if any(ma.pos == "DET" for ma in analyses[start]):
        return True
    before = _word_run(analyses[:start])
    opener = analyses[start - len(before) - 1] if len(before) < start else []
    return any(ma.pos == "ADP" for ma in analyses[start]) and (
        _has_nominative(before) or _has_nominative(analyses[i + 3:])
        or any(ma.feats.get("COMP_TYPE") == "PURP" for ma in opener)
    )


def _is_na_before_opener(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True if what was said starts with another clause (#332): ``Sinabi niya
    na kung aalis ka, aalis ako.`` In ``Sinabi niya na kung aalis siya.``
    there is only one, and *na* is "already"."""
    return (
        any("COMP_TYPE" in ma.feats for cs in analyses[i + 1:i + 2] for ma in cs)
        and any(_is_comma_token(cands) for cands in analyses[i + 2:])
        and _is_after_clause_taker(analyses, i)
    )


def _is_nasa(cands: list[MorphAnalysis]) -> bool:
    return any(ma.lemma == "nasa" for ma in cands)


def _is_subject_after_particles(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if an *ang* phrase or pronoun starts at `i`, or behind the
    particles there."""
    while i < len(analyses) and _is_adv_clitic(analyses[i]):
        i += 1
    return i < len(analyses) and (
        _is_nominative_marker(analyses[i]) or _is_pron_clitic(analyses[i])
    )


def _is_nominative_marker(cands: list[MorphAnalysis]) -> bool:
    """*Ang*, *si* and *sina*, but not *ito*."""
    return any(
        ma.pos == "DET"
        and ma.feats.get("CASE") == "NOM"
        and ma.feats.get("DEM") is not True
        for ma in cands
    )


def _starts_with_subject(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if *siya ang umalis*, *si Ana ang umalis* or *si Ana ay umalis*
    follows ``analyses[i]`` (#318), but not just *si Ana*."""
    first = i + 1
    if first < len(analyses) and _is_pron_clitic(analyses[first]):
        return _is_topic_pron(analyses, first) or _is_pre_ang_pred_pron(
            analyses, first
        )
    if first >= len(analyses) or not (
        _is_nominative_marker(analyses[first])
        or _is_nominative_dem(analyses[first])
    ):
        return False
    for cands in analyses[first + 1:]:
        if _is_nominative_marker(cands) or any(
            ma.feats.get("LINK") == "AY" for ma in cands
        ):
            return True
        if _is_punct_token(cands) or any(
            not ma.feats.keys().isdisjoint(("COMP_TYPE", "COORD"))
            for ma in cands
        ):
            return False
    return False


def _is_only_linker(analyses: list[list[MorphAnalysis]], i: int) -> bool:
    """True if a verb directly follows the pronouns and particles after *na* at
    ``analyses[i]``: ``Kailangan mo na raw umuwi.`` In ``Gusto mo na bang
    umuwi?`` there is another linker, and ``Dapat mo na siya tawagin.`` needs
    none (#330)."""
    if any(ma.lemma == "dapat" for c in analyses[max(i - 2, 0):i] for ma in c):
        return False
    after = next(
        (c for c in analyses[i + 1:] if not _is_clitic_token(c)), []
    )
    return _is_verb_token(after)


def _is_na_without_clause(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if *na* at ``analyses[i]`` is "already" after a word that can take
    a clause, or after that word and a pronoun, because no clause follows
    (#330). What follows is the end, or a noun phrase: *Inuutusan ka na*,
    *Pumayag na si Ed*, *Gusto ko na ng isda*, *Ayaw ko na sa iyo*. In *Gusto
    ko na si Ana ang umalis* it is a clause."""
    if _is_na_at_clause_boundary(analyses, i):
        return True
    if (
        i + 1 >= len(analyses)
        or _starts_with_subject(analyses, i)
        # Puwede mo na siya tawagin
        or _is_only_linker(analyses, i)
    ):
        return False
    word = analyses[i - 1 if _is_verb_token(analyses[i - 1]) else i - 2]
    if not any(
        ma.feats.get("CTRL_CLASS") in (*_WANTING, "INTRANS", "TRANS")
        for ma in word
    ):
        return False
    return any(
        ma.pos in ("DET", "ADP", "PRON") and "CASE" in ma.feats
        for ma in analyses[i + 1]
    )


def _starts_with_verbless_predicate(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """True if an adjective, noun, number, *may*, *wala* or a place follows
    ``analyses[i]`` as the predicate of a clause: *maganda siya*, *hindi siya
    doktor*, *nasa bahay siya*. An adjective may describe a verb instead:
    *maagang umalis*. *Kahapon* and *lahat* are no predicates here: ``Nakita
    ko na kahapon si Ana.``"""
    look = i + 1
    while look < len(analyses) and (
        _is_neg_part(analyses[look]) and not _is_existential_head(analyses[look])
        or _is_clitic_token(analyses[look])
        and look > i + 1
    ):
        look += 1
    if look == len(analyses) or _is_verb_token(analyses[look]):
        return False
    if look + 2 < len(analyses) and _is_linker(analyses[look + 1]) and (
        _is_verb_token(analyses[look + 2])
    ):
        return _is_existential_head(analyses[look])
    if any(ma.pos == "ADV" or ma.lemma == "lahat" for ma in analyses[look]):
        return False
    return _is_existential_head(analyses[look]) or any(
        ma.pos in ("ADJ", "NOUN", "NUM", "Q")
        or ma.feats.get("LOC_EXISTENTIAL") is True
        for ma in analyses[look]
    )


def _next_content_is_verb(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """Look ahead from position ``i + 1``, skipping
    ``PART[POLARITY=NEG]`` tokens (negation typically precedes the V
    it negates) and clitic-PRONs in inner-clause 2P position
    (between NEG and V), and return True if the first remaining
    content token is a VERB.

    Used by :func:`disambiguate_homophone_clitics` to decide whether
    ``na`` after a post-noun PRON is the linker (introducing an RC
    / clausal complement) rather than the 2P aspectual clitic.

    Phase 9.W: the clitic-PRON skip closes the inner-clause
    Wackernagel surface ``... na hindi siya V ...`` (sent-866's
    audit shape) — the 2P-PRON ``siya`` sits between ``hindi`` and
    the V at the source surface, and the disambiguator must still
    classify the preceding ``na`` as the linker so the matrix
    SAY-class rule binds the inner S to OBJ.
    """
    look = i + 1
    while look < len(analyses):
        cands = analyses[look]
        poss = {ma.pos for ma in cands}
        is_neg_part = any(
            ma.pos == "PART" and ma.feats.get("POLARITY") == "NEG"
            for ma in cands
        )
        is_clitic_pron = any(
            ma.pos == "PRON" and ma.feats.get("is_clitic") is True
            for ma in cands
        )
        if "VERB" in poss:
            return True
        if (is_neg_part or is_clitic_pron) and "VERB" not in poss:
            look += 1
            continue
        return False
    return False


def _na_right_context_is_linker_target(
    analyses: list[list[MorphAnalysis]], i: int
) -> bool:
    """Look ahead from position ``i + 1`` and return True if the
    first non-punctuation token is a linker-admitting target.

    Used by two disambiguator branches: ADJ + ``na`` (Phase 5g
    Commits 2 / 5 / 6 — adjective modification, manner-adverb,
    post-modifier dem) and PART[INTENSIFIER=YES] + ``na`` (Phase 5h
    Commit 5 — particle intensifiers ``lubos`` / ``sobra`` /
    ``masyado`` / ``medyo`` taking ``na`` linker before an ADJ).
    The check is right-context-only; the caller supplies the
    left-context constraint.

    Linker-admitting right contexts:

    * NOUN / N / ADJ — NP-internal adjective modification
      (Phase 5g Commit 2: ``mabilis na bata``, ``mabilis na
      magandang bata``); Phase 5h Commit 5 intensifier + na + ADJ
      (``lubos na maganda``).
    * VERB — manner-adverb composition (Phase 5g Commit 5:
      ``mabilis na tumakbo``).
    * DET / ADP with ``DEM=YES`` — post-modifier demonstrative on
      an adj-modified head (Phase 5g Commit 6: ``ang batang mabait
      na ito``). Not *dito* and the like, which are places (#292).

    Plain DET / ADP / PRON / clause-end right contexts are NOT
    linker-admitting; the disambiguator's default-both-readings
    fallthrough lets the placement pass treat ``na`` as the
    ALREADY clitic in those cases (predicative-adj clauses,
    ``Maganda na ang bata`` / ``Maganda na ka``).
    """
    look = i + 1
    while look < len(analyses):
        cands = analyses[look]
        poss = {ma.pos for ma in cands}
        # Skip orthographic-terminator punctuation tokens to keep
        # the heuristic robust against trailing punctuation in tests.
        if poss == {"PART"} and all(
            (ma.lemma in (".", "?", "!", ",")) for ma in cands
        ):
            look += 1
            continue
        # Phase 10.J.post-12.6: skip a quote-opener PART so the
        # linker-admitting target lookup reaches the quoted inner N.
        # ``tinatawag na 'monsoon'`` (PANAHON sent-28) — the
        # :func:`normalize_quoted_spans` pre-pass converts the ASCII
        # pair to curly, and the curly opener is a PART[QUOT_ROLE=OPEN]
        # immediately right of ``na``. Without this skip, the check
        # sees a PART and returns False — :func:`reorder_clitics`
        # then moves ``na`` to clause-final, severing the c52
        # participial. Treats the quote-bracket as orthographic
        # (analogous to the terminator-skip above).
        if any(
            ma.pos == "PART" and ma.feats.get("QUOT_ROLE") == "OPEN"
            for ma in cands
        ):
            look += 1
            continue
        # ``Mainit na ngayon.``, ``Mainit na dito.``: a time or a place
        # can't be described by the adjective, so *na* is "already" (#292).
        if any(
            ma.feats.get("ADV_TYPE") == "TIME"
            or (ma.feats.get("DEM") is True and ma.feats.get("CASE") == "DAT")
            for ma in cands
        ):
            return False
        if poss & {"NOUN", "N", "ADJ", "VERB"}:
            return True
        # DEM-DET / DEM-ADP right context: post-modifier dem on
        # an adj-modified head NP (``ang batang mabait na ito``).
        if any(
            ma.pos in ("DET", "ADP") and ma.feats.get("DEM") is True
            for ma in cands
        ):
            return True
        return False
    return False


def _is_huwag(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.pos == "PART"
        and ma.feats.get("POLARITY") == "NEG"
        and ma.feats.get("MOOD") == "IMP"
        for ma in cands
    )


def _is_ng_linker(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.pos == "PART" and ma.feats.get("LINK") == "NG" for ma in cands
    )


def ends_with_question_word(analyses: list[list[MorphAnalysis]]) -> bool:
    """True if `analyses` ends with *sino* or *ano*, or with one and the
    particles behind it (*sino ba*)."""
    for cands in reversed(analyses):
        if any(
            ma.pos == "PRON"
            and ma.feats.get("WH") is True
            and ma.feats.get("LEMMA") in ("sino", "ano")
            for ma in cands
        ):
            return True
        if not _is_adv_clitic(cands):
            return False
    return False


def _read_contracted_ang(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """Decide if the ``-ng`` of a question word is the linker or *ang*
    (#290).

    ``Sinong kumain?`` is short for ``Sino ang kumain?``, while in
    ``Sinong bata ang kumain?`` the ``-ng`` is the linker ("which child").
    Offering both to the parser each time gives wrong parses, such as "who
    is the one who ate and who left" for ``Sinong kumain at sinong
    umalis?``. So the words around it choose, and the parser gets both only
    where they leave it open.
    """
    out = list(analyses)
    for i, cands in enumerate(analyses):
        if not _is_ng_linker(cands) or not ends_with_question_word(analyses[:i]):
            continue
        before, after = analyses[:i], analyses[i + 1:]
        if not after or _is_inside_phrase(before):
            continue
        any_one = _follows_kahit(before)  # *kahit sino* "anyone"
        if not _starts_like_noun(after[0]):
            out[i] = [*cands, *_word("ang")] if any_one else _word("ang")
        elif _is_verb_token(after[0]):
            out[i] = [*cands, *_word("ang")]
        elif not (
            any_one or _has_nominative(after) or _is_exclamation(before, after)
        ):
            # ``Sinong guro at sinong bata?``: the second is a new question
            joined = any(
                "COORD" in ma.feats for ma in _before_question_word(before)
            )
            out[i] = _word("ang") if joined else [*cands, *_word("ang")]
    return out


def _before_question_word(
    before: list[list[MorphAnalysis]],
) -> list[MorphAnalysis]:
    """The word in front of the question word that ends `before`."""
    k = len(before) - 1
    while _is_adv_clitic(before[k]):
        k -= 1
    return before[k - 1] if k else []


def _is_inside_phrase(before: list[list[MorphAnalysis]]) -> bool:
    """True after a case marker (``Sa anong paraan?``), and for *sino man*
    "anyone", where the ``-ng`` starts a relative clause."""
    return any(
        ma.pos in ("ADP", "DET") for ma in _before_question_word(before)
    ) or any(ma.lemma == "man" for ma in before[-1])


def _follows_kahit(before: list[list[MorphAnalysis]]) -> bool:
    return any(ma.lemma == "kahit" for ma in _before_question_word(before))


def _starts_like_noun(cands: list[MorphAnalysis]) -> bool:
    """True if a noun phrase without its marker can start with this word.
    *Gusto* and its kind are also adjectives, but take *ang* here."""
    return any(
        ma.pos in ("NOUN", "NUM", "Q")
        or ma.lemma == "mga"
        or (ma.pos == "ADJ" and not _is_verb_token(cands))
        for ma in cands
    )


def _has_nominative(after: list[list[MorphAnalysis]]) -> bool:
    """True if the clause has its *ang* phrase in `after`, so that the
    ``-ng`` can't be another *ang*."""
    for cands in after:
        if _is_comma_token(cands) or any("COMP_TYPE" in ma.feats for ma in cands):
            return False
        if any(
            ma.pos in ("DET", "PRON")
            and ma.feats.get("CASE") == "NOM"
            and ma.feats.get("WH") is not True
            for ma in cands
        ):
            return True
    return False


def _is_exclamation(
    before: list[list[MorphAnalysis]], after: list[list[MorphAnalysis]]
) -> bool:
    """True for ``Anong ganda ng bahay!`` "How beautiful the house is!".

    A full stop counts as well, except after *kung* (``Alam ko kung anong
    pangalan mo.``). Without a mark at the end, a quality such as *ganda*
    "beauty" decides.
    """
    end = {ma.lemma for ma in after[-1]}
    if "?" in end:
        return False
    if "!" in end:
        return True
    if any("COMP_TYPE" in ma.feats for ma in _before_question_word(before)):
        return False
    return "." in end or any(
        ma.feats.get("SEM_CLASS") == "QUALITY" for ma in after[0]
    )


def _word(surface: str) -> list[MorphAnalysis]:
    """The analyses of a word that the sentence doesn't show."""
    from ..morph.analyzer import _get_default

    return _get_default().analyze_one(Token(surface, surface, 0, 0))


def _is_nominative_dem(cands: list[MorphAnalysis]) -> bool:
    return any(
        ma.feats.get("DEM") is True and ma.feats.get("CASE") == "NOM"
        for ma in cands
    )


def _predicate_end(
    analyses: list[list[MorphAnalysis]], i: int
) -> int | None:
    """Where the predicate that starts at `i` ends, or None if no verb or
    adjective is there. It includes a modifier with its linker
    (*mabilis na tumakbo*, *masyadong maingay*) and joined adjectives
    (*malungkot at masama*)."""

    def is_a(j: int, *pos: str) -> bool:
        return j < len(analyses) and any(ma.pos in pos for ma in analyses[j])

    def is_link(j: int) -> bool:
        return j < len(analyses) and any(
            ma.pos == "PART" and ma.feats.get("LINK") in ("NA", "NG")
            for ma in analyses[j]
        )

    while is_link(i + 1) and not is_a(i, "VERB"):
        i += 2
    if is_a(i, "VERB"):
        return i + 1
    if not is_a(i, "ADJ"):
        return None
    while (
        i + 1 < len(analyses)
        and any("COORD" in ma.feats for ma in analyses[i + 1])
        and is_a(i + 2, "ADJ")
    ):
        i += 2
    return i + 1


def _place_after_huwag(
    analyses: list[list[MorphAnalysis]],
) -> tuple[list[list[MorphAnalysis]], set[int]]:
    """Move the pronouns after *huwag* behind the predicate that they
    belong to (#288), and return their new positions as well::

        huwag ka -ng kumain ng isda     huwag -ng kumain ka ng isda
        huwag mo ito -ng kainin         huwag -ng kainin mo ito

    What follows the linker is then an ordinary clause, as after
    *bawal*. *Ito* and *iyan* aren't clitics, but move along: before the
    linker and a predicate, they are its argument. Adverbial clitics
    stay, and are placed later with the others.

    If no predicate follows the linker, nothing moves.
    """
    result: list[list[MorphAnalysis]] = []
    placed: set[int] = set()
    i = 0
    while i < len(analyses):
        result.append(analyses[i])
        i += 1
        if not _is_huwag(analyses[i - 1]):
            continue
        link = i
        while link < len(analyses) and (
            _is_clitic_token(analyses[link])
            or _is_nominative_dem(analyses[link])
        ):
            link += 1
        if link + 1 >= len(analyses) or not _is_ng_linker(analyses[link]):
            continue
        end = _predicate_end(analyses, link + 1)
        if end is None:
            continue
        cluster = analyses[i:link]
        moved = [c for c in cluster if not _is_adv_clitic(c)]
        result += [c for c in cluster if _is_adv_clitic(c)]
        result += analyses[link:end]
        placed |= set(range(len(result), len(result) + len(moved)))
        result += moved
        i = end
    return result, placed


def reorder_clitics(
    analyses: list[list[MorphAnalysis]],
    order: CliticOrder | None = None,
) -> list[list[MorphAnalysis]]:
    """Return a new analyses list with clitics moved to canonical
    Wackernagel positions and sorted by priority.

    Two cluster positions:

    * **Pronominal clitics** (``PRON`` with ``is_clitic=True``,
      e.g. ``ako``, ``ko``, ``mo``, ``niya``) move to immediately
      after the verb. They appear in NP-argument slots in the
      grammar via the existing ``NP[CASE=X] → PRON[CASE=X]`` rules.
    * **Adverbial enclitics** (``PART`` with ``is_clitic=True`` and
      ``clitic_class=2P``, e.g. ``na``, ``pa``, ``ba``, ``daw``)
      move to the end of the clause. The grammar absorbs them via a
      recursive ``S → S PART[CLITIC_CLASS=2P]`` rule that adds them
      as members of the matrix's ``ADJ`` set.

    Within each group, clitics are sorted by the priority table
    in the lexicon (``data/tgl/clitics.yaml``), unless ``order`` is
    given. Clitics not in the table sort after listed ones
    (priority = ``DEFAULT_PRIORITY``).

    Before the move, the ``-ng`` of *sinong* and *anong* is read as the
    linker or as *ang* (:func:`_read_contracted_ang`), and *dahil siya* as the
    start of a clause (:func:`_read_as_conjunction`). After it, *bago* and
    *tapos* lose the readings that can't stand before a verb
    (:func:`_drop_adjectives_before_verb`).

    After *huwag*, the pronouns go behind the predicate instead, with
    *ito* or *iyan* (:func:`_place_after_huwag`). After *wala* "not at",
    its subject stays where it is (:func:`_wala_of_subject_pron`). *Na*
    "already" stays behind a number phrase that is the predicate
    (:func:`_is_na_after_quantity`), and so does its subject
    (:func:`_quantity_of_subject`).

    *Muntik na*, *kadinig-dinig ko* and the like come first
    (:func:`_set_word_clitics`, #332).

    A clause that follows the main one, such as ``noong bata ka``, has its
    own clitics (:func:`_adjunct_clause_start`, #332). So does one after a
    comma or *pero* (:func:`_joined_clause_start`).

    Other tokens that are not clitics keep their relative order. The
    leading host (e.g. the negation particle ``hindi``) keeps its
    sentence-initial position. Without a clitic, or a word that clitics
    can follow, the order stays the same.
    """
    if not analyses:
        return analyses

    analyses = _read_as_conjunction(_split_nang_after_length(analyses))
    analyses = [
        # ``Kaya hindi na ako umalis.``: "so", and not "be able" (#332)
        [ma for ma in cands if ma.pos == "PART"]
        if any(ma.lemma == "kaya" for ma in cands)
        and i + 1 < len(analyses) and _is_neg_part(analyses[i + 1])
        else cands
        for i, cands in enumerate(analyses)
    ]
    rest = _read_contracted_ang(disambiguate_homophone_clitics(analyses))
    result = []
    while rest:
        joiner = 0
        while joiner < len(rest) - 1 and (
            _is_comma_token(rest[joiner])
            or any("COORD" in ma.feats for ma in rest[joiner])
        ):
            joiner += 1
        # ``Umuulan, kaya hindi ako umalis.``: *kaya* "so" is no verb, but in
        # ``Kaya ko siyang tulungan.`` it is "be able" (#332)
        if joiner and not _is_clitic_token(rest[joiner]) and not _is_linker(
            rest[joiner]
        ):
            result += rest[:joiner]
            rest = rest[joiner:]
            joiner = 0
        words = rest[joiner:]
        start = _adjunct_clause_start(words)
        if start is None:
            start = _joined_clause_start(words)
        end = joiner + start if start else len(rest)
        result += _reorder_clause(rest[:end], order)
        rest = rest[end:]
    return _drop_adjectives_before_verb(result)


def _drop_adjectives_before_verb(
    analyses: list[list[MorphAnalysis]],
) -> list[list[MorphAnalysis]]:
    """Without the adjective readings that aren't possible before a verb::

        Bago linisin ang bahay.     "before", not "new"
        Tapos ihalo mo ang baboy.   "then", not "finished"
        Tapos kumain si Ana.        both

    A rule can only exclude a word after all trees are built, and those with
    *tapos* took up most of the limit (#334)."""
    def is_possible(word: MorphAnalysis, after: list[MorphAnalysis]) -> bool:
        verbs = [ma for ma in after if ma.pos == "VERB"]
        if word.pos != "ADJ" or not verbs:
            return True
        if word.lemma == "tapos":
            return any(ma.feats.get("VOICE") == "AV" for ma in verbs)
        return word.lemma != "bago"

    return [
        [ma for ma in cands if is_possible(ma, after)] or cands
        for cands, after in zip(analyses, [*analyses[1:], []], strict=True)
    ]


def _reorder_clause(
    analyses: list[list[MorphAnalysis]], order: CliticOrder | None
) -> list[list[MorphAnalysis]]:
    """:func:`reorder_clitics` for a sentence without a later adjunct clause,
    or for one of the two parts."""
    analyses = _place_na_after_quantity(_add_linker_after_adverb(analyses))
    analyses, with_set_word = _set_word_clitics(analyses)
    in_place = {id(cands) for cands in with_set_word}
    analyses, after_huwag = _place_after_huwag(
        _place_dem_after_predicate(analyses)
    )

    # Phase 5e Commit 22: anchor selection. The first VERB takes
    # precedence (verbed clauses). If no VERB exists, fall back to
    # the first non-clitic, non-NEG-PART, non-punct token (verbless
    # predicate constructions like ``Maganda na ka``), and then to
    # *wala* (#289). If none exists, no reordering.
    verb_idx: int | None = None
    for i, cands in enumerate(analyses):
        if _is_verb_token(cands) and not _is_noun_after_sa(analyses, i):
            verb_idx = i
            break
    anchor_idx: int | None = (
        verb_idx if verb_idx is not None else _find_verbless_anchor(analyses)
    )
    if anchor_idx is None:
        # ``Wala pa siya.``: nothing but *wala* to attach *pa* to
        anchor_idx = next(
            (
                wala for i in range(len(analyses))
                if (wala := _wala_of_subject_pron(analyses, i)) is not None
            ),
            None,
        )
    if anchor_idx is None:
        return analyses

    pron_indices = [
        i for i, cands in enumerate(analyses)
        if i != anchor_idx
        and i not in after_huwag
        and id(cands) not in in_place
        and _is_pron_clitic(cands)
        and not _is_inside_first_phrase(analyses, i)
        and (
            not _is_post_noun_pron(analyses, i)
            or _predicate_after_first_pron(analyses, i) is not None
        )
        and not _is_owner_behind_particle(analyses, i)
        # ``Kasama mo ako.``: *ako* is in place behind *mo* (#332)
        and not (
            anchor_idx == i - 2
            and _is_pron_clitic(analyses[i - 1])
            and _is_post_noun_pron(analyses, i - 1)
        )
        and not _is_post_ang_quality_pron(analyses, i)
        and not _is_post_doubled_adj_pron(analyses, i)
        and not _is_pre_linker_pron(analyses, i)
        and _wala_of_subject_pron(analyses, i) is None
        and (
            not _is_post_embedded_v_pron(analyses, i, anchor_idx)
            # *sa ibaba siya natulog*: *ibaba* "downstairs" is a verb too
            or _predicate_after_first_pron(analyses, i) is not None
        )
        and not _is_topic_pron(analyses, i)
        and not _is_pre_ang_pred_pron(analyses, i)
        and _quantity_of_subject(analyses, i) is None
    ]
    adv_indices = [
        i for i, cands in enumerate(analyses)
        if i != anchor_idx and _is_adv_clitic(cands)
        and id(cands) not in in_place
        # Phase 5n.B Commit 18: ``siguro`` / ``marahil`` have a
        # polysemous CLITIC_CLASS=2P entry plus the original
        # DISCOURSE_POS=SENTENCE_INITIAL entry. Skip reordering when
        # the token is BEFORE the anchor and has a sentence-initial
        # reading — preserves the clause-initial parse path.
        and not (
            i < anchor_idx
            and _is_sentence_initial_particle(cands)
        )
        # Phase 5n.B Commit 22: ``man`` immediately after a wh-PRON
        # forms the productive negative-indef builder (``ano man``,
        # ``sino man``). Keep adjacent to the wh-PRON so the
        # ``PRON → PRON PART[man,ADV=EVEN]`` rule can fire.
        # Phase 10.J.post-12.16: extended to also cover ``wh + pa
        # + man`` 3-token idiom (``ano pa man``) — ``man`` stays
        # adjacent even when ``pa`` sits between it and the
        # wh-PRON; the companion ``pa`` skip below keeps ``pa``
        # in place too.
        and not _is_post_wh_pron_man(analyses, i)
        and not _is_man_after_sakali(analyses, i)
        # Phase 10.J.post-12.16: ``pa`` between a wh-PRON and
        # ``man`` belongs to the ``wh + pa + man`` 3-token idiom
        # (PAMILYA/sent-2's ``ano pa man``). Without this skip,
        # ``pa`` is hoisted to clause-final and the 3-daughter
        # indef-builder rule's adjacency is broken.
        and not _is_pa_between_wh_pron_and_man(analyses, i)
        # Phase 5n.B Commit 23: ``din`` immediately after ``gayon``
        # or ``ganon`` forms the multi-word discourse connective
        # ``gayon din`` / ``ganon din``. Keep adjacent so the Phase
        # 5m C11 grammar rule can fire.
        and not _is_post_discourse_head_din(analyses, i)
        # Phase 10.J.post-12.2: ``pa`` immediately after an
        # existential head (``wala`` / ``may`` / ``mayroon``) when
        # followed by an existential nominal complement (LINK[NG] +
        # N) belongs to the embedded existential's clitic domain,
        # not the matrix Wackernagel cluster. The verbless-anchor
        # short-circuit in ``_enclosing_anchor_for_clitic`` would
        # otherwise hoist ``pa`` into the matrix cluster, separating
        # it from its existential anchor. See ``_is_post_existential_pa``
        # docstring for the deeper architectural rationale.
        and not _is_post_existential_pa(analyses, i)
        and not _is_na_after_quantity(analyses, i)
        # ``Lunes na.``: without the particle, a day is no clause (#334)
        and not _is_after_day(analyses, i, "DAY", "MONTH", "SEASON")
    ]
    if not pron_indices and not adv_indices:
        return analyses

    if order is None:
        order = _get_default_order()

    # Phase 9.W: per-anchor grouping. Each clitic anchors to the
    # innermost clause containing it. The matrix anchor handles
    # clitics not crossed by any ``na``-linker; inner-clause anchors
    # (V's following a ``na``-linker) handle clitics inside that
    # inner clause. PRONs and ADVs follow the same anchor-selection
    # logic.
    pron_by_anchor: dict[int, list[int]] = {}
    pron_leave_in_place: set[int] = set()
    for i in pron_indices:
        anc = _predicate_after_first_pron(analyses, i)
        if anc is None:
            anc = _enclosing_anchor_for_clitic(analyses, i, anchor_idx)
        # ``Sinabi niya na mahal ko siya.``: both pronouns are in place (#318)
        if anc == -1 or anc != anchor_idx and anc < i and all(
            _is_pron_clitic(cands) for cands in analyses[anc + 1:i]
        ):
            pron_leave_in_place.add(i)
        else:
            pron_by_anchor.setdefault(anc, []).append(i)
    adv_by_anchor: dict[int, list[int]] = {}
    adv_leave_in_place: set[int] = set()
    for i in adv_indices:
        anc = _enclosing_anchor_for_clitic(analyses, i, anchor_idx)
        if anc == -1:
            adv_leave_in_place.add(i)
        else:
            adv_by_anchor.setdefault(anc, []).append(i)

    for anc, ix in pron_by_anchor.items():
        ix.sort(
            key=lambda j: (
                order.priority_for(_surface_for_priority(analyses[j])), j
            )
        )
    for anc, ix in adv_by_anchor.items():
        ix.sort(
            key=lambda j: (
                order.priority_for(_surface_for_priority(analyses[j])), j
            )
        )

    def _filter_pron(cands: list[MorphAnalysis]) -> list[MorphAnalysis]:
        # Tokens in the cluster keep only their clitic-flavored
        # analyses. This avoids having a homophonous non-clitic
        # reading (e.g. ``na`` as a linker rather than the aspectual
        # enclitic) ride into the cluster slot through the grammar's
        # non-conflict feature matcher.
        return [m for m in cands if m.feats.get("is_clitic") is True and m.pos == "PRON"]

    def _filter_adv(cands: list[MorphAnalysis]) -> list[MorphAnalysis]:
        return [m for m in cands if m.feats.get("is_clitic") is True and m.pos == "PART"]

    moved_set: set[int] = (
        {j for ix in pron_by_anchor.values() for j in ix}
        | {j for ix in adv_by_anchor.values() for j in ix}
    )
    inner_anchors_with_adv = {a for a in adv_by_anchor if a != anchor_idx}
    # Particles of the first clause stay in front of ``at lima na siya``.
    joined = _clause_with_quantity(analyses, anchor_idx)
    first_adv = [
        j for j in adv_by_anchor.get(anchor_idx, [])
        if joined is not None and j < joined
    ]
    result: list[list[MorphAnalysis]] = []
    pending_inner_adv: list[int] = []
    for i, cands in enumerate(analyses):
        if i == joined:
            result += [_filter_adv(analyses[j]) for j in first_adv]
        if i in moved_set:
            continue
        # If a token follows an inner-clause boundary that has its
        # own ADV-clitics pending, flush them at the next ``na``-
        # linker or sentence-final punct.
        if pending_inner_adv and _is_punct_token(cands):
            for j in pending_inner_adv:
                result.append(_filter_adv(analyses[j]))
            pending_inner_adv = []
        result.append(cands)
        if i in pron_by_anchor:
            for j in pron_by_anchor[i]:
                result.append(_filter_pron(analyses[j]))
        if i in inner_anchors_with_adv:
            pending_inner_adv = list(adv_by_anchor[i])
    if pending_inner_adv:
        for j in pending_inner_adv:
            result.append(_filter_adv(analyses[j]))
    if anchor_idx in adv_by_anchor:
        for j in adv_by_anchor[anchor_idx]:
            if j not in first_adv:
                result.append(_filter_adv(analyses[j]))
    return result


__all__ = [
    "CliticOrder",
    "DEFAULT_PRIORITY",
    "reorder_clitics",
]
