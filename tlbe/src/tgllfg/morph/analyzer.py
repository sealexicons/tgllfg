# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/morph/analyzer.py

"""Rule-cascade morphological analyzer.

The engine pre-generates every ``(verb root × paradigm cell)``
surface form at construction time and indexes them in a hash map by
surface. Particle and pronoun lookups are also hash maps. Per-token
analysis is therefore O(1) plus a tiny constant for the few
fallbacks (noun, ``_UNK``).

Operations are applied to the root in YAML-declared order — the
engine does not reorder them. This matters for paradigms like
mang- distributive IPFV where the reduplication target is the
*post-substitution* base (``bili`` → ``mili`` via nasal substitution
→ ``mimili`` via cv_redup → ``namimili`` via prefix).

Operation vocabulary:

* ``cv_redup``         — prepend the first CV of the current base.
* ``foot_redup``       — prepend the first two syllables of the current
                         base, or all of a base that has only two.
* ``infix``            — insert ``value`` after first consonant
                         (or as prefix when base is vowel-initial).
* ``suffix``           — append ``value`` with vowel-hiatus repair.
* ``prefix``           — prepend ``value`` (e.g. ``nag-``, ``mag-``,
                         ``naka-``, ``maka-``, the ``i-`` of IV, or
                         the head ``na-`` / ``ma-`` of a nasal-final
                         prefix that has already had its final ``ng``
                         consumed by ``nasal_substitute``).
* ``nasal_substitute`` — replace the base's first consonant with the
                         homorganic nasal: b/p → m, t/d/s → n,
                         k/g → ng. Used by mang- distributive
                         paradigms; the trailing ``ng`` of the prefix
                         is supplied by this operation, leaving the
                         author to prepend just ``na-`` / ``ma-`` /
                         ``pa-``.

Affix-class filtering: a cell with a non-empty ``affix_class`` only
fires for roots whose ``affix_class`` list contains that string.
This prevents a ``-um-`` only root like ``kain`` from generating
``mag-`` or ``mang-`` forms that don't exist in the language.
"""

import re
from dataclasses import dataclass, field, replace

from ..core.common import MorphAnalysis, Token
from ..core.lexicon_loader import entries_by_lemma
from .names import find_names
from .paradigms import (
    MorphData,
    Operation,
    ParadigmCell,
    Root,
)
from .prefix_policy import (
    DUAL_KEYED_PREFIXES,
    should_hyphenate,
)
from .sandhi import (
    attach_suffix,
    cv2_reduplicate,
    cv_reduplicate,
    foot_reduplicate,
    kani_reduplicate,
    d_to_r_intervocalic,
    infix_after_first_consonant,
    nasal_assim_prefix,
    nasal_substitute,
    raise_final_o,
)

# Phase 5f closing deferral (digit tokenization): a bare digit string
# (``5``, ``1990``, ``42``) analyses as a cardinal NUM, parallel to
# the word-form cardinals (``isa`` / ``dalawa`` / ``tatlo`` / ...) in
# ``data/tgl/particles.yaml``. The same NP-internal modifier /
# predicative-cardinal / arithmetic-predicate / decimal-NUM rules
# that consume ``CARDINAL=YES`` daughters then accept the digit form
# unchanged. ASCII digits only (``\d`` would also match Arabic-Indic
# / Devanagari digits, which the corpus doesn't use).
_DIGIT_RE = re.compile(r"^[0-9]+$")

# Phase 10.J.post-8.2: ``A``/``B``/``C`` and ``X``/``Y``/``Z``
# (and their lowercase counterparts) are the most common
# pedagogical / abstract placeholders. R&G 1981 Intermediate
# uses ``A`` / ``B`` as anonymous dialogue-speaker labels (150+
# / 142+ occurrences in wave-2 rg-intermediate); math / logic /
# abstract-example contexts use X / Y / Z (and occasionally C)
# as variable placeholders; corpus convention may use either
# uppercase or lowercase (e.g., enumerated-list labels ``a.`` /
# ``b.`` / ``c.``, math variables ``x`` / ``y`` / ``z``). The
# grammar treats them as bare proper nouns — they compose as
# ``N`` via the standard ``NP[CASE=X] → DET[CASE=X] N`` rule
# once recognised, but they're **not** PERSON (could substitute
# for a thing, an event, etc.) and lex'ing each individually is
# awkward. This analyzer fallback emits a bare-``NOUN`` analysis
# with only the LEMMA feat — no SUBCLASS commitment — so the
# chart can compose them structurally without the morph layer
# claiming false semantics. **Restricted set** A/B/C + X/Y/Z
# (case-insensitive — 12 surfaces total) is the minimum needed
# for current audit-corpus reach + the canonical math-variable
# convention; explicitly excludes ``G`` (a Tagalog honorific
# abbreviation ``Ginoong`` / "Mr.", e.g., ``G. Santos`` in
# Phase 9b — handled by ``_UNK``-drop + structural composition,
# NOT placeholder semantics) and other letters that have
# specific uses (e.g., ``Y`` minute-operator pre-existing PART
# entry, preserved alongside via additive emission). Extend the
# regex on demand if the corpus surfaces new patterns.
_PLACEHOLDER_LETTER_RE = re.compile(r"^[abcxyzABCXYZ]$")

# Phase 10.E.1: ADJ affix classes that are ADDITIVE — the bare citation
# stays a standalone adjective surface alongside the derived forms.
# Contrast the prefix-deriving classes (``ma_adj`` → ``maganda``;
# ``naka_resultative`` → ``nakaupo``) whose bare root is not itself an
# adjective. A root whose affix_class is a subset of this set keeps its
# bare citation indexed as ADJ (``pula`` / ``puti`` with ``[adj_redup]``);
# ``[ma_adj, adj_redup]`` (e.g. ``ganda``) does not — its bare form is the
# NOUN "beauty".
_ADDITIVE_ADJ_AFFIX_CLASSES = frozenset({
    "adj_redup", "adj_cv2_redup", "bare_adj", "ka_redup_an", "ka_redup_intens",
})


def generate_form(root: Root, cell: ParadigmCell) -> str:
    """Apply ``cell.operations`` to ``root.citation`` in YAML-declared
    order and return the resulting surface form. In a cell with a
    suffix, a root's ``suffix_stem`` replaces the citation.

    Per-root sandhi flags (Phase 2C) are applied at the appropriate
    stage: ``high_vowel_deletion`` modifies suffix attachment;
    ``d_to_r`` runs as a post-processor over the final form so it
    catches both intra-stem and stem-suffix intervocalic /d/.

    Accepts any :class:`ParadigmCell` (the base) or its subclasses
    (:class:`VerbalCell` for verbal-paradigm cells,
    :class:`AdjectiveCell` for Phase 5g adjective derivation). The
    function only consumes ``cell.operations``, which lives on the
    base, so the operation-application engine is shared across both
    paradigm families.
    """
    return _generate_one(root, cell, set(root.sandhi_flags))


def _has_suffix(cell: ParadigmCell) -> bool:
    return any(op.op == "suffix" for op in cell.operations)


def _generate_one(
    root: Root, cell: ParadigmCell, flags: set[str], syllable: str = "",
) -> str:
    """Apply ``cell.operations`` under a given ``flags`` set.

    ``cv_redup`` on the bare root of a loan with ``redup_syllables``
    prepends ``syllable``, by default the first of them: ``hiking``
    (``ha``) gives ``hahiking``, written ``ha-hiking``.

    A cell with a suffix starts from the root's ``suffix_stem``, if it
    has one, so the other operations apply to that stem too: ``kuha``
    (``kun``) gives ``ku-kun-in`` and ``k-in-un-an``.
    """
    base = root.citation
    if root.suffix_stem and _has_suffix(cell):
        base = root.suffix_stem
    if root.redup_syllables and not syllable:
        syllable = root.redup_syllables[0]
    for op in cell.operations:
        if op.op == "cv_redup" and syllable and base == root.citation:
            base = syllable + base
        else:
            base = _apply(op, base, flags, root.citation)
    if "d_to_r" in flags:
        # The /d/ right after *i-* stays: *idinaraos*, not *irinaraos*.
        last = cell.operations[-1] if cell.operations else None
        kept = "i" if last and last.op == "prefix" and last.value == "i" else ""
        base = kept + d_to_r_intervocalic(base.removeprefix(kept))
    return base


# Sandhi flags that add a variant in cells with a suffix, and the flag
# that makes the variant.
_SUFFIX_VARIANT_FLAGS = {
    "also_n_epenthesis": "n_epenthesis",
    "also_high_vowel_deletion": "high_vowel_deletion",
    "also_medial_vowel_syncope": "medial_vowel_syncope",
    "also_no_o_raise": "no_o_raise",
}

# The per-call flag that keeps *-in-* an infix before a sonorant.
_INFIX_IN = "infix_in"


def _generate_form_variants(root: Root, cell: ParadigmCell) -> list[str]:
    """Return all surface variants for ``(root, cell)``.

    Phase 10.J.post-7.1: when the root carries ``cluster_redup`` and
    the cell uses ``cv_redup``, both the cluster-preserved variant
    (e.g., ``nagtratrabaho``) AND the cluster-stripped variant
    (e.g., ``nagtatrabaho``) are productive in modern Tagalog (per
    the ``first_cv`` docstring's note "Both forms are attested in
    modern Tagalog; the cluster variant is common in colloquial
    usage"). Generate both so analyzer-time surface lookup accepts
    either.

    Phase 10.J.post-7.4: when the root carries ``also_n_epenthesis``
    and the cell has a vowel-initial suffix operation, both the
    default ``-h-`` variant AND the ``-n-`` variant are generated
    so the analyzer accepts either. ``tuto`` in the ma-...-an
    NVOL DV paradigm: ``natutuhan`` (S&O 1972 §4.21 formal) and
    ``natutunan`` (Zamar 2023 §13.4 modern principal) are both
    listed in Handbok of Tagalog Verbs (Bayot 1973) §VIII.

    ``also_medial_vowel_syncope`` (Phase 10.X.pre-1) does the same for
    ``binigayan`` (formal) and ``binigyan`` (Zamar 2023 §13.4 modern
    principal); syncope is a per-root choice (S&O 1972 §4.21).
    ``also_high_vowel_deletion`` (#285) does it for ``bilihin`` and
    ``bilhin``, and ``also_no_o_raise`` (#319) for ``suutan`` and ``suotan``.

    A doubled root whose first copy ends in a raised *o* (``redup_o_raise``)
    may keep the *o* too (#319): ``tulung-tulong``, ``tulong-tulong``.

    A loan with several ``redup_syllables`` (#285) gets one variant for
    each in a ``cv_redup`` cell: ``nagdya-jogging``, ``nagjo-jogging``.

    Before a sonorant, *-in-* is both a prefix and an infix, for every
    root and without a flag (#318): the Handbook of Tagalog Verbs lists
    ``nilinis`` and ``linilinis``, ``nilagyan`` and ``linalagyan``.

    In other cells, a root without a variant flag has one variant.
    """
    flags = set(root.sandhi_flags)
    variants: list[str] = [_generate_one(root, cell, flags)]

    def add(flags: set[str], syllable: str = "") -> None:
        variant = _generate_one(root, cell, flags, syllable)
        if variant not in variants:
            variants.append(variant)

    for syllable in root.redup_syllables[1:]:
        add(flags, syllable)

    if "cluster_redup" in flags and any(
        op.op == "cv_redup" for op in cell.operations
    ):
        add(flags - {"cluster_redup"})

    # *Linaktawan* beside *nilaktawan*, and *nginitian*, the usual form,
    # beside *ningitian*.
    if any(op.op == "infix" and op.value == "in" for op in cell.operations):
        add(flags | {_INFIX_IN})

    # *Pagkadating*, usual in speech, beside *pagkarating*.
    if "also_no_d_to_r" in flags:
        add(flags - {"d_to_r"})

    # *Patayo-tayo* (Zamar 2023 §5.3.2) and *taon-taon* (S&O 1972) beside
    # *patayu-tayo* and *taun-taon*, whose spelling is the lemma of both.
    if "redup_o_raise" in flags and any(
        op.op == "redup_root" for op in cell.operations
    ):
        add(flags - {"redup_o_raise"})

    # Each other ``also_`` flag adds the variant made with its per-call
    # flag and keeps the default form.
    if _has_suffix(cell):
        for also_flag, call_flag in _SUFFIX_VARIANT_FLAGS.items():
            if also_flag in flags:
                add(flags | {call_flag})

    return variants


def _apply(
    op: Operation, base: str, flags: set[str], root_citation: str = ""
) -> str:
    if op.op == "cv_redup":
        return cv_reduplicate(base, cluster_redup="cluster_redup" in flags)
    if op.op == "cv2_redup":
        # Phase 10.J.post-8.5.5: first-2-syllable redup
        # (``baluktot`` → ``balubaluktot``). Per-root opt-in via
        # ``affix_class: [adj_cv2_redup]`` (or any other cell
        # naming this op); gated to attested marked-intensive
        # ADJ stems. See :func:`cv2_reduplicate`.
        return cv2_reduplicate(base)
    if op.op == "foot_redup":
        return foot_reduplicate(base, raise_o="redup_o_raise" in flags)
    if op.op == "kani_redup":
        # Phase 5n.C.3 Commit 5 (§18 L31): distributive-possessive
        # redup for 3rd-person DAT pronouns. ``kanya`` (2-syl) →
        # ``kanyakanya`` via full redup; ``kaniya`` / ``kanila``
        # (3-syl) → first copy truncated to 2 syllables +
        # full base (``kanikaniya`` / ``kanikanila``).
        return kani_reduplicate(base)
    if op.op == "redup_root":
        # Phase 5n.C.3 Commit 6 (§18 L31): full-root reduplication.
        # Appends the original root citation to the current base.
        # The canonical X-X reduplication op across the redup family:
        #
        #   * Post-prefix (L37 ADJ intensives): ``ganda`` after ``ma-``
        #     prefix (giving ``maganda``) → ``maganda`` + ``ganda`` =
        #     ``magandaganda`` (the prefix lands on the first copy only
        #     because redup_root runs last).
        #   * No-prefix (Phase 10.A-D bare X-X): the base is just the
        #     citation, so ``araw`` → ``arawaraw``, ``bahay`` →
        #     ``bahaybahay``, ``isa`` → ``isaisa``, ``daan`` →
        #     ``daandaan``.
        #
        # The hyphen-merge tokenizer pre-pass collapses canonical
        # hyphenated input (``maganda-ganda`` / ``araw-araw``) to the
        # single-token form this op generates.
        #
        # Phase 10.A/10.D: per-root ``redup_o_raise`` sandhi flag
        # raises the first-copy's stem-final /o/ to /u/ before the
        # citation is appended (``taon`` → ``taun`` + ``taon`` =
        # ``tauntaon``; ``libo`` → ``libu`` + ``libo`` = ``libulibo``).
        # Same /o/→/u/ rule as suffixation (S&O 1972 §4.21): once the
        # stem-final /o/ is no longer word-final, it raises. Per-root
        # opt-in (not default): native vowel-final stems (``taon`` /
        # ``libo``) opt in; closed-syllable Spanish loans (``milyon``
        # → ``milyonmilyon``) and the wh-PRON redup (``ano`` →
        # ``anoano``, canonical per S&O 1972) opt out. Phase 10.D
        # folded the former bespoke ``full_redup`` op (always-raise)
        # into this single op + per-root flag; ``full_redup`` /
        # ``full_reduplicate`` were removed (card_redup was their
        # sole user).
        if not root_citation:
            raise ValueError(
                "redup_root op requires root_citation context "
                "(generate_form passes it; standalone callers "
                "must pass it explicitly)"
            )
        first_copy = raise_final_o(base) if "redup_o_raise" in flags else base
        return first_copy + root_citation
    if op.op == "infix":
        return infix_after_first_consonant(
            base, op.value, always_infix=_INFIX_IN in flags,
        )
    if op.op == "suffix":
        return attach_suffix(
            base,
            op.value,
            high_vowel_deletion="high_vowel_deletion" in flags,
            a_deletion="a_deletion" in flags,
            no_o_raise="no_o_raise" in flags,
            no_h_epenthesis="no_h_epenthesis" in flags,
            n_epenthesis="n_epenthesis" in flags,
            medial_vowel_syncope="medial_vowel_syncope" in flags,
        )
    if op.op == "prefix":
        # Phase 10.Y: orthographic hyphen at the prefix-base boundary
        # for closed-CC prefixes (``mag``/``nag``/``pag`` family +
        # ``maka``/``naka``/``paki`` family) attaching to a vowel-
        # initial base. ``mag`` + ``aral`` → ``mag-aral`` (not
        # ``magaral``). CV-final prefixes (``ma``/``na``/``pa``/``ka``/
        # ``i``/``si``) plain-concatenate as before. Policy lives in
        # :mod:`tgllfg.morph.prefix_policy`; flipping the policy is a
        # single-module edit.
        if should_hyphenate(op.value, base):
            return op.value + "-" + base
        return op.value + base
    if op.op == "nasal_substitute":
        return nasal_substitute(base)
    if op.op == "nasal_assim_prefix":
        # *Kasing-* always changes before /l/ (*kasinlaki*), *mang-* and
        # *pang-* only on some roots.
        if "ng_to_n" in flags or (op.value.endswith("sing") and base[0] == "l"):
            return op.value.removesuffix("ng") + "n" + base
        return nasal_assim_prefix(op.value, base)
    raise ValueError(f"unknown operation: {op.op!r}")


# === Phase 10.Y: surface-index dual-key helper ===========================

def _add_analysis(
    index: dict[str, list[MorphAnalysis]],
    surface: str,
    analysis: MorphAnalysis,
) -> None:
    """Add ``analysis`` unless it is there already. Two cells can make the
    same form: *nakakakain* repeats either the prefix or the root."""
    found = index.setdefault(surface, [])
    if analysis not in found:
        found.append(analysis)


# What a gerund says about the time, by its prefix (S&O 1972 §6.8). *Pagkaka-*
# isn't used that way.
_TIME_GERUNDS = {"pag": "TEMP_WHEN", "pagka": "TEMP_AFTER"}


def _gerund(
    root: Root, cell: ParadigmCell, lemma: str
) -> MorphAnalysis | None:
    """The reading of *pagdating* as a verb: ``Umalis siya pagdating ni Ana.``
    "He left when Ana arrived" (#332). None if the cell makes another word.

    It has the features of the root's actor-voice verbs, but no aspect
    (S&O 1972 §3.26). See :mod:`tgllfg.cfg.time_clauses`.
    """
    if cell.base_pos != "VERB" or cell.feats.get("NOMINALIZED") is not True:
        return None
    last = cell.operations[-1] if cell.operations else None
    if last is None or last.op != "prefix" or last.value not in _TIME_GERUNDS:
        return None
    return MorphAnalysis(
        lemma=lemma,
        pos="GERUND",
        feats={
            "CTRL_CLASS": "NONE",
            **root.feats,
            "LEMMA": lemma,
            "VOICE": "AV",
            "TR": root.transitivity,
            "APPL": "NONE",
            "CAUS": "NONE",
            "SUBORD_TYPE": _TIME_GERUNDS[last.value],
        },
        gloss=root.gloss,
        affix_class=cell.affix_class,
    )


def _dual_index_surface(
    index: dict[str, list[MorphAnalysis]],
    surface: str,
    analysis: MorphAnalysis,
) -> None:
    """Index ``analysis`` under ``surface``. If the surface is a
    hyphenated CC-final-prefix + vowel-init form whose prefix is in
    the :data:`DUAL_KEYED_PREFIXES` family (``naka-upo`` /
    ``paki-abot`` / ``maka-akyat``), ALSO index under the hyphen-
    stripped form (``nakaupo`` / ``pakiabot`` / ``makaakyat``) so
    legacy hyphenless input continues to resolve. Surfaces from the
    :data:`HYPHENATED_ONLY_PREFIXES` family (``mag-aral`` /
    ``nag-uusap``) index under the hyphenated key ONLY (the
    disambiguation lever for ``alit`` "quarrel" vs ``galit``
    "anger"). Non-hyphenated surfaces and hyphenated non-prefix-V
    surfaces (compounds like ``tabing-dagat`` after the multi-word
    pre-pass) index under the single key. The set membership tests
    are constant-time frozenset lookups; the helper adds at most
    one extra key per affected surface."""
    _add_analysis(index, surface, analysis)
    if "-" not in surface:
        return
    prefix = surface.split("-", 1)[0]
    if prefix in DUAL_KEYED_PREFIXES:
        stripped = surface.replace("-", "")
        if stripped != surface:
            _add_analysis(index, stripped, analysis)


# === Analyzer state =======================================================

@dataclass
class _Index:
    """Surface-keyed lookup tables built once per analyzer instance.
    All list-valued tables permit multiple analyses per surface (e.g.
    ``na`` is both the linker and the aspectual 2P enclitic, and
    ``kuwarto`` carries both "room" and "quarter-of-hour" NOUN readings
    — Phase 5f closing deferral on multiple lex entries per ``(lemma,
    pos)`` tuple). Phase 5g adds the ``adjectives`` table for
    productively-derived ADJ surfaces (``maganda``, ``matanda``, etc.)."""
    verb_forms: dict[str, list[MorphAnalysis]] = field(default_factory=dict)
    nouns: dict[str, list[MorphAnalysis]] = field(default_factory=dict)
    adjectives: dict[str, list[MorphAnalysis]] = field(default_factory=dict)
    particles: dict[str, list[MorphAnalysis]] = field(default_factory=dict)
    pronouns: dict[str, MorphAnalysis] = field(default_factory=dict)


class Analyzer:
    """Tagalog morphological analyzer driven by the lexicon in
    ``data``. It also holds the argument frames and the clitic priorities
    of that lexicon, for the later steps of the parser."""

    def __init__(self, data: MorphData) -> None:
        self._data = data
        self.entries_by_lemma = entries_by_lemma(data.frames)
        self.clitic_priorities = {
            c.surface: c.priority for c in data.clitic_priorities
        }
        self._index = _Index()
        self._build_index()

    @classmethod
    def from_default(cls) -> "Analyzer":
        """Construct an analyzer using the backend selected by
        ``TGLLFG_LEX_BACKEND`` (default ``yaml``). When the env var
        is unset or set to ``yaml``, this is the legacy YAML path.
        Set it to ``db`` to load from a Postgres lexicon at
        ``DATABASE_URL`` (Phase 3+)."""
        from tgllfg.lex.loader import resolve_morph_data

        return cls(resolve_morph_data())

    def analyze_one(self, token: Token) -> list[MorphAnalysis]:
        """Return all analyses for a single token, in enumeration order:
        digit-form cardinal, particles, pronouns, verb forms,
        adjectives, nouns. Falls back to a single ``_UNK`` analysis if
        nothing matches. Order here is presentational — the ranker
        decides priority among the multi-analysis output.
        """
        n = token.norm
        out: list[MorphAnalysis] = []
        if _DIGIT_RE.match(n):
            value = int(n)
            out.append(MorphAnalysis(
                lemma=n,
                pos="NUM",
                feats={
                    "CARDINAL": True,
                    "CARDINAL_VALUE": n,
                    "DIGIT_FORM": True,
                    "NUM": "SG" if value == 1 else "PL",
                },
            ))
        if n in self._index.particles:
            out.extend(self._index.particles[n])
        if n in self._index.pronouns:
            out.append(self._index.pronouns[n])
        if n in self._index.verb_forms:
            out.extend(self._index.verb_forms[n])
        if n in self._index.adjectives:
            out.extend(self._index.adjectives[n])
        if n in self._index.nouns:
            out.extend(self._index.nouns[n])
        if _PLACEHOLDER_LETTER_RE.match(token.surface):
            # Placeholder letter (R&G "Speaker A" / math X/Y/Z,
            # uppercase or lowercase). Emit a bare NOUN with only
            # LEMMA — no SUBCLASS, so it doesn't claim PERSON /
            # PLACE / etc. **Additive**: this analysis is appended
            # even when other analyses exist (e.g., ``Y`` has a
            # specific ``PART[MINUTE_OP=Y]`` time-formatting use);
            # the chart picks whichever composes. Matches both
            # cases (regex includes uppercase + lowercase) so
            # ``a`` / ``A`` both surface as placeholders. ``n`` is
            # lower-cased; ``token.surface`` preserves the original
            # casing if downstream consumers care.
            out.append(MorphAnalysis(
                lemma=n,
                pos="NOUN",
                feats={"LEMMA": n},
            ))
        if not out:
            out.append(MorphAnalysis(lemma=n, pos="_UNK", feats={}))
        return out

    def analyze(self, tokens: list[Token]) -> list[list[MorphAnalysis]]:
        """Return the analyses of each token. A word whose capital marks
        a name is guessed to be one if the lexicon doesn't have it as a
        noun (ADR-0029); ``GUESS`` tells it from a lexicon entry."""
        out = [self.analyze_one(t) for t in tokens]
        for start, end in find_names(tokens, out):
            if end - start == 1 and all(a.pos != "NOUN" for a in out[start]):
                name = tokens[start].surface.lower()
                out[start] = [MorphAnalysis(
                    lemma=name,
                    pos="NOUN",
                    feats={"LEMMA": name, "GUESS": "NAME"},
                )]
        return out

    def name_spans(self, tokens: list[Token]) -> list[tuple[int, int]]:
        """The token ranges that are names, for
        :func:`tgllfg.text.merge_names`."""
        return find_names(tokens, [self.analyze_one(t) for t in tokens])

    def is_verb_root(self, norm: str) -> bool:
        """True iff ``norm`` is the citation form of a verb root."""
        return any(
            r.pos == "VERB" and r.citation == norm for r in self._data.roots
        )

    def is_known_surface(self, norm: str) -> bool:
        """True iff a non-_UNK analysis exists for ``norm`` (lower-cased
        surface)."""
        idx = self._index
        return (
            norm in idx.particles
            or norm in idx.pronouns
            or norm in idx.verb_forms
            or norm in idx.adjectives
            or norm in idx.nouns
        )

    def multiword_norms(self) -> set[str]:
        """The lowercased joined norms of every registered MWE, for the
        :func:`tgllfg.text.merge_multiword_compounds` pre-pass to recognize."""
        return {mwe.norm for mwe in self._data.mwes}

    # --- Index construction -----------------------------------------------

    def _build_index(self) -> None:
        for p in self._data.particles:
            feats: dict[str, object] = dict(p.feats)
            if p.is_clitic:
                # Phase 4 §7.3: ``is_clitic`` (boolean) drives
                # pre-parse clitic placement; it is invisible to the
                # grammar because only str-valued feats are emitted as
                # lex equations / category-pattern features.
                feats["is_clitic"] = True
            if p.clitic_class:
                # ``CLITIC_CLASS`` (string, e.g. "2P") *is* exposed to
                # the grammar so rules can match ``PART[CLITIC_CLASS=2P]``
                # for the Wackernagel-cluster attachment.
                feats["CLITIC_CLASS"] = p.clitic_class
            # Phase 4 §7.8: default DEM=NO on DET/ADP entries that
            # don't explicitly mark DEM. The standalone-demonstrative
            # NP rule expects ``DEM=YES``; without the sentinel,
            # plain ``ang`` / ``ng`` / ``sa`` would also match under
            # the parser's non-conflict matcher.
            if p.pos in ("DET", "ADP"):
                feats.setdefault("DEM", False)
            # Phase 5e Commit 3: ADV / PREP particles auto-carry
            # LEMMA so the grammar's `(↑) = ↓1` percolation in
            # `AdvP → ADV` and `PP → PREP NP[CASE=DAT]` exposes the
            # head's lemma at the AdvP / PP f-structure (mirroring
            # the noun pattern from Phase 5c §8 follow-on Commit 6).
            #
            # Phase 5n.B Commit 1 (§18 L42 + L52) extends the auto-
            # LEMMA pattern to ``Q`` so the Phase 5n.B Commit 1
            # predicative-Q clause rule (S → Q[VAGUE=YES] NP[CASE=
            # NOM]) can lift ``Q_LEMMA`` from bare vague-Q heads
            # (``marami`` / ``konti`` / ``kakaunti`` / ``karamihan``)
            # that don't carry an explicit ``LEMMA`` feat in YAML.
            # Wh-Q lex entries (``magkano`` / ``alin`` / ``ilan``-wh)
            # already declare ``LEMMA`` explicitly per Phase 5j
            # Commit 7's orthographic-variant convention; the
            # ``setdefault`` is a no-op on those.
            if p.pos in ("ADV", "PREP", "Q"):
                feats.setdefault("LEMMA", p.surface)
            # Phase 5j Commit 7: orthographic-variant collapse.
            # When a particle entry's ``LEMMA`` feat differs from
            # its surface (e.g., ``surface: pwede``,
            # ``feats: {LEMMA: puwede}``), the LEMMA feat names the
            # canonical lemma and the analysis's ``lemma`` field
            # adopts it. Variants then route to the same
            # ``LexicalEntry`` in ``core/lexicon.py`` keyed by
            # canonical lemma — no entry duplication. For the
            # majority of entries where ``LEMMA == surface`` (or
            # no LEMMA feat is set), this is a no-op: the
            # canonical lemma equals the surface.
            canonical_lemma = feats.get("LEMMA", p.surface)
            if not isinstance(canonical_lemma, str):
                canonical_lemma = p.surface
            self._index.particles.setdefault(p.surface.lower(), []).append(
                MorphAnalysis(
                    lemma=canonical_lemma,
                    pos=p.pos,
                    feats=feats,
                )
            )
            # Phase 6.I Commit 2 (§18 L105): PART-base paradigm cells
            # fire on particles with non-empty affix_class. The
            # ``adv_redup`` cell (data/tgl/paradigms.yaml) derives
            # productive ``pa-X-X`` ADV-FREQUENCY surfaces from base
            # ADV roots like ``minsan`` (→ ``paminsanminsan`` with
            # canonical hyphenated LEMMA ``paminsan-minsan``).
            if p.affix_class:
                self._index_particle_paradigms(p)
        for pn in self._data.pronouns:
            feats = dict(pn.feats)
            if pn.is_clitic:
                feats["is_clitic"] = True
            # Phase 5n.A Commit 4 (§18 L74): orthographic-variant
            # collapse extended from the particles branch (Phase 5j
            # Commit 7) to pronouns. When a pronoun entry's ``LEMMA``
            # feat differs from its surface (e.g., ``surface: nya``,
            # ``feats: {LEMMA: niya}``), the LEMMA feat names the
            # canonical lemma and the analysis's ``lemma`` field
            # adopts it. Variants then route to the same canonical
            # lemma — no entry duplication. For the majority of
            # entries where ``LEMMA == surface`` (or no LEMMA feat is
            # set), this is a no-op.
            canonical_lemma = feats.get("LEMMA", pn.surface)
            if not isinstance(canonical_lemma, str):
                canonical_lemma = pn.surface
            self._index.pronouns[pn.surface.lower()] = MorphAnalysis(
                lemma=canonical_lemma,
                pos="PRON",
                feats=feats,
            )
            # Phase 5n.C.3 Commit 5 (§18 L31): PRON-base paradigm
            # cells fire on pronouns with non-empty affix_class.
            # The ``kani_redup`` cell (data/tgl/paradigms.yaml)
            # derives distributive-possessive Q surfaces from
            # 3rd-person DAT pronouns. Derived surfaces are indexed
            # into the particles table (since the cell flips
            # ``pos: Q``); the bare PRON entry continues to be
            # looked up via the pronouns table.
            if pn.affix_class:
                self._index_pronoun_paradigms(pn)
        for name in self._data.names:
            norm = name.name.lower()
            self._index.nouns.setdefault(norm, []).append(MorphAnalysis(
                lemma=norm,
                pos="NOUN",
                feats={"LEMMA": norm},
                gloss=name.gloss or name.name,
            ))
        for r in self._data.roots:
            if r.pos == "VERB":
                self._index_verb_paradigms(r)
                # Phase 9.X.pre-4.7: VERB→NOUN/ADJ POS-flip cells
                # (pag- gerund, ka- nominalization, pang- instrument,
                # etc.) fire here. The guard in
                # _index_paradigm_via_base_pos skips same-POS cells
                # (cell.pos == "") so this doesn't double-index the
                # standard verb-paradigm output already handled by
                # _index_verb_paradigms above.
                self._index_paradigm_via_base_pos(r)
            elif r.pos == "NOUN":
                # Phase 5c §8 follow-on (Commit 6): expose the noun
                # lemma + per-root feats on the MorphAnalysis. The
                # multi-OBL classifier consults LEMMA / SEM_CLASS to
                # disambiguate sa-NPs (palengke → OBL-LOC,
                # bata → OBL-BEN, etc.) when multiple OBL-θ roles
                # compete for multiple sa-NPs. Previously feats was
                # hardcoded empty.
                noun_feats: dict[str, object] = {**r.feats}
                noun_feats.setdefault("LEMMA", r.citation)
                # Phase 5n.A Commit 4 (§18 L74): orthographic-variant
                # collapse extended from the particles branch. If the
                # NOUN root declares a ``LEMMA`` feat that differs
                # from its citation, the analysis's ``lemma`` field
                # adopts the canonical name (e.g., a future
                # ``citation: kwarto, feats: {LEMMA: kuwarto}`` entry
                # would yield analyses with lemma=kuwarto, routing
                # all spelling variants to one canonical entry).
                canonical_lemma = noun_feats.get("LEMMA", r.citation)
                if not isinstance(canonical_lemma, str):
                    canonical_lemma = r.citation
                noun_analysis = MorphAnalysis(
                    lemma=canonical_lemma,
                    pos="NOUN",
                    feats=noun_feats,
                    gloss=r.gloss,
                )
                self._index.nouns.setdefault(r.citation.lower(), []).append(
                    noun_analysis,
                )
                # Phase 9.X.c31: also index under the hyphen-stripped
                # form. The tokenizer's ``-`` → empty normalization
                # (see text/tokenizer.py) means a citation like
                # ``mag-aaral`` is looked up as ``magaaral``; without
                # this dual-indexing the NOUN reading is unreachable
                # for hyphenated citations.
                # Except ``may-ari`` "owner" (#284): without its hyphen it
                # is ``mayari`` "be finished".
                first, hyphen, _ = r.citation.lower().partition("-")
                citation_no_hyphen = r.citation.lower().replace("-", "")
                if hyphen and first != "may":
                    self._index.nouns.setdefault(
                        citation_no_hyphen, []
                    ).append(noun_analysis)
                # Phase 5n.C.3 Commit 1: NOUN-base paradigm cells
                # (``card_redup``, ``tig_distrib``, ``tag_season``,
                # ``kani-``) fire here. Cells live in
                # ``data/tgl/paradigms.yaml`` with ``base_pos: NOUN``.
                self._index_paradigm_via_base_pos(r)
            elif r.pos == "ADJ":
                # Phase 5h §4.2: dispatch on affix_class. Roots with a
                # non-empty list go through the productive paradigm
                # (``ma_adj`` family — Phase 5g + 5h Commits 1, 2);
                # roots with an empty list (``pareho``,
                # ``magkapareho``, ``magkaiba`` — non-productive
                # equative-identity predicates) get the bare citation
                # indexed directly. The two paths are kept separate
                # because the legacy ``_affix_class_match`` treats an
                # empty cell_class as a wildcard, which would otherwise
                # cause a bare-cell with ``affix_class: ""`` to fire on
                # every root including the productive ``ma_adj`` ones.
                if r.affix_class:
                    self._index_adjective_paradigms(r)
                # Phase 10.E.1: index the bare citation as a standalone
                # ADJ surface unless the affix_class includes a prefix-
                # deriving class whose bare form is not itself an adjective
                # (``ma_adj``, ``naka_resultative``). ``adj_redup`` is
                # additive — the bare adjective (``pula``, ``puti``)
                # survives alongside its reduplication — so adj_redup-only
                # roots stay bare-indexed; ``[ma_adj, adj_redup]`` does not.
                if not (set(r.affix_class) - _ADDITIVE_ADJ_AFFIX_CLASSES):
                    self._index_adjective_bare_root(r)
                # Phase 5n.C.3 Commit 1: ADJ-base paradigm cells
                # (Phase 5n.C.3 L37 reduplicated intensives, L38
                # archaic ``kasing-`` reduplication) fire here too.
                # Cells live in ``data/tgl/paradigms.yaml`` with
                # ``base_pos: ADJ``; the operation-execution engine
                # is shared with verb / noun paradigms.
                self._index_paradigm_via_base_pos(r)
            elif r.pos == "NUM":
                # Phase 5n.C.3 Commit 3 (§18 L31): NUM-pos roots
                # (cardinal numerals 1-10 from
                # ``data/tgl/numerals.yaml``) only drive paradigm
                # cells — bare-NUM lookup continues to come from
                # the matching ``particles.yaml`` entries. The
                # ``tig_distrib`` cell with ``base_pos: NUM`` fires
                # here and produces ``tigisa`` / ``tigdalawa`` /
                # etc., indexed into the particles table.
                self._index_paradigm_via_base_pos(r)

        # Phase 14.final.post-12: index each fixed multi-word expression under
        # its joined norm (``oras pilipino``, ``parang kailan lang``), routed to
        # the POS-appropriate table. The pre-parse ``merge_multiword_compounds``
        # pass collapses the surface span into one token carrying this norm, so
        # ``analyze_one``'s table lookup finds the MWE analysis directly.
        for mwe in self._data.mwes:
            mwe_feats: dict[str, object] = dict(mwe.feats)
            mwe_feats.setdefault("LEMMA", mwe.surface)
            mwe_lemma = mwe_feats.get("LEMMA", mwe.surface)
            if not isinstance(mwe_lemma, str):
                mwe_lemma = mwe.surface
            mwe_analysis = MorphAnalysis(
                lemma=mwe_lemma, pos=mwe.pos, feats=mwe_feats, gloss=mwe.gloss,
            )
            if mwe.pos == "NOUN":
                self._index.nouns.setdefault(mwe.norm, []).append(mwe_analysis)
            elif mwe.pos == "ADJ":
                self._index.adjectives.setdefault(mwe.norm, []).append(mwe_analysis)
            elif mwe.pos in ("VERB", "V"):
                self._index.verb_forms.setdefault(mwe.norm, []).append(mwe_analysis)
            else:  # ADV / PART / DET / Q / … → the particles table
                self._index.particles.setdefault(mwe.norm, []).append(mwe_analysis)

    def _index_pronoun_paradigms(self, pn) -> None:  # type: ignore[no-untyped-def]
        """Phase 5n.C.3 Commit 5: iterate paradigm cells with
        ``base_pos: PRON`` against the pronoun, indexing derived
        surfaces. Surfaces are routed by ``cell.pos`` (default
        PRON): a Q-pos cell routes to the particles table (the
        ``kani_redup`` cell flips PRON → Q for the distributive-
        possessive quantifier output).
        """
        for cell in self._data.paradigm_cells:
            if cell.base_pos != "PRON":
                continue
            if not _affix_class_match(cell.affix_class, pn.affix_class):
                continue
            # Construct a synthetic Root from the Pronoun so
            # generate_form can apply the cell's operations.
            from .paradigms import Root as _Root
            synthetic = _Root(
                citation=pn.surface,
                pos="PRON",
                feats=dict(pn.feats),
                affix_class=list(pn.affix_class),
            )
            surface = generate_form(synthetic, cell).lower()
            feats: dict[str, object] = {**pn.feats}
            for k, v in cell.feats.items():
                feats[k] = v
            # LEMMA defaults to the source pronoun's surface (or its
            # canonical LEMMA feat per Phase 5n.A Commit 4
            # orthographic-variant convention).
            canonical_lemma = feats.get("LEMMA", pn.surface)
            if not isinstance(canonical_lemma, str):
                canonical_lemma = pn.surface
            out_pos = cell.pos or "PRON"
            analysis = MorphAnalysis(
                lemma=canonical_lemma,
                pos=out_pos,
                feats=feats,
            )
            if out_pos == "PRON":
                # Stay in pronouns table for PRON-typed derivations
                # (none in the current seed; reserved for future).
                self._index.pronouns[surface] = analysis
            else:
                # POS-flipped derivations (Q for kani_redup,
                # potentially others) land in particles where the
                # grammar looks up Q / DET / etc.
                self._index.particles.setdefault(surface, []).append(analysis)

    def _index_particle_paradigms(self, p) -> None:  # type: ignore[no-untyped-def]
        """Phase 6.I Commit 2 (§18 L105): iterate paradigm cells with
        ``base_pos`` matching the particle's ``pos`` (typically ADV),
        indexing derived surfaces. Mirrors
        :meth:`_index_pronoun_paradigms` for the PART namespace.

        LEMMA construction for cells whose final op is ``redup_root``
        inserts a hyphen between the pre-redup base and the redup'd
        copy (``paminsan`` + ``-`` + ``minsan`` = ``paminsan-minsan``)
        to preserve the canonical hyphenated form. Other cells fall
        through to the source particle's LEMMA / surface default.
        """
        for cell in self._data.paradigm_cells:
            if cell.base_pos != p.pos:
                continue
            if not _affix_class_match(cell.affix_class, p.affix_class):
                continue
            from .paradigms import Root as _Root
            synthetic = _Root(
                citation=p.surface,
                pos=p.pos,
                feats=dict(p.feats),
                affix_class=list(p.affix_class),
            )
            surface = generate_form(synthetic, cell).lower()
            feats: dict[str, object] = {**p.feats}
            for k, v in cell.feats.items():
                feats[k] = v
            # Canonical LEMMA for redup_root-final cells: the
            # pre-redup base hyphenated with the root citation
            # (``paminsan-minsan``). For other cells, fall through
            # to the source particle's LEMMA feat or surface.
            if cell.operations and cell.operations[-1].op == "redup_root":
                pre_redup_root = _Root(
                    citation=p.surface,
                    pos=p.pos,
                    feats=dict(p.feats),
                    affix_class=list(p.affix_class),
                )
                pre_redup_cell = type(cell)(  # shallow clone w/o last op
                    **{
                        **{
                            f.name: getattr(cell, f.name)
                            for f in cell.__dataclass_fields__.values()
                        },
                        "operations": list(cell.operations[:-1]),
                    }
                )
                pre_redup_base = generate_form(
                    pre_redup_root, pre_redup_cell
                )
                canonical_lemma = f"{pre_redup_base}-{p.surface}"
            else:
                canonical_lemma_obj = feats.get("LEMMA", p.surface)
                canonical_lemma = (
                    canonical_lemma_obj
                    if isinstance(canonical_lemma_obj, str)
                    else p.surface
                )
            # Stamp LEMMA into feats so downstream consumers see the
            # canonical form (mirrors the existing particle-loading
            # convention at the top of this method's caller).
            feats["LEMMA"] = canonical_lemma
            out_pos = cell.pos or p.pos
            analysis = MorphAnalysis(
                lemma=canonical_lemma,
                pos=out_pos,
                feats=feats,
            )
            self._index.particles.setdefault(surface, []).append(analysis)

    def _index_paradigm_via_base_pos(self, root: Root) -> None:
        """Index paradigm cells in ``paradigm_cells`` whose
        ``base_pos`` matches ``root.pos``. Phase 5n.C.3 Commit 1
        infrastructure for non-verbal derivations (NOUN-root
        ``card_redup`` / ``tig_distrib`` / ``tag_season`` / ``kani-``;
        ADJ-root ``redup_root`` intensives / ``kasing-`` redup).

        Routes generated surfaces to the POS-appropriate index
        (``nouns`` / ``adjectives``). If the cell declares ``pos:``,
        that overrides the base ``root.pos`` for both the
        MorphAnalysis ``pos`` field and the destination index —
        mirroring :meth:`_index_pronoun_paradigms`'s ``cell.pos``
        routing (Phase 5n.C.3 Commit 5). Phase 8.C uses this to
        route the new ``pinaka_adj_from_n`` cell (``base_pos: NOUN,
        pos: ADJ``) so ``pinakapuno`` lands in the adjectives index
        as well as the nouns one.

        Per-root + per-cell feats are merged with cell.feats winning
        over root.feats (mirrors the VERB / ADJ-paradigm convention);
        LEMMA defaults to ``root.citation`` if not explicitly set.
        """
        for cell in self._data.paradigm_cells:
            if cell.base_pos != root.pos:
                continue
            # Phase 9.X.pre-4.7: when called from the VERB-root
            # branch, skip same-POS (cell.pos == "") cells — those
            # are the standard verbal-paradigm cells already
            # processed by :meth:`_index_verb_paradigms`. Only
            # POS-flip cells (e.g., pag-gerund's `pos: NOUN`) fire
            # here. NOUN/ADJ/NUM root paths don't have a parallel
            # indexer, so this guard only triggers for VERB roots.
            if cell.base_pos == "VERB" and not cell.pos:
                continue
            if not _affix_class_match(cell.affix_class, root.affix_class):
                continue
            feats: dict[str, object] = {**root.feats}
            for k, v in cell.feats.items():
                feats[k] = v
            # Phase 10.A: opt-in canonical-hyphenated LEMMA for
            # ``redup_root``-final cells (parallel to the always-on
            # behavior in :meth:`_index_particle_paradigms` for
            # particle-base cells). The first copy is what running
            # the cell minus its last op produces, plus the same
            # per-root sandhi the live op applies (currently only
            # ``redup_o_raise`` for taon → taun).
            if (
                cell.lemma_redup_hyphen
                and cell.operations
                and cell.operations[-1].op == "redup_root"
            ):
                pre_redup_cell = type(cell)(
                    **{
                        **{
                            f.name: getattr(cell, f.name)
                            for f in cell.__dataclass_fields__.values()
                        },
                        "operations": list(cell.operations[:-1]),
                    }
                )
                first_copy = generate_form(root, pre_redup_cell)
                if "redup_o_raise" in root.sandhi_flags:
                    first_copy = raise_final_o(first_copy)
                feats["LEMMA"] = f"{first_copy}-{root.citation}"
            else:
                feats.setdefault("LEMMA", root.citation)
            canonical_lemma = feats.get("LEMMA", root.citation)
            if not isinstance(canonical_lemma, str):
                canonical_lemma = root.citation
            out_pos = cell.pos or root.pos
            analysis = MorphAnalysis(
                lemma=canonical_lemma,
                pos=out_pos,
                feats=feats,
                gloss=root.gloss,
            )
            gerund = _gerund(root, cell, canonical_lemma)
            for surface in map(str.lower, _generate_form_variants(root, cell)):
                if out_pos == "NOUN":
                    _dual_index_surface(self._index.nouns, surface, analysis)
                    if gerund is not None:
                        _dual_index_surface(self._index.nouns, surface, gerund)
                elif out_pos == "ADJ":
                    _dual_index_surface(self._index.adjectives, surface, analysis)
                elif out_pos == "VERB":
                    # Phase 10.J.post-12.12: NOUN → VERB POS-flip cells
                    # (the new ``makipag_n`` AV-INTERACTION cell whose
                    # base is a derived ka-N noun: ``kaibigan`` →
                    # ``makipagkaibigan``; ``kasundo`` → ``makipagkasundo``).
                    # Routes the derived surface into the verb_forms index
                    # so the analyzer's lookup finds it alongside standard
                    # paradigm-generated verb forms.
                    _dual_index_surface(self._index.verb_forms, surface, analysis)
                elif out_pos == "NUM":
                    # Phase 5n.C.3 Commit 3: derived NUM surfaces are
                    # indexed into the particles table — this is where
                    # ``analyze_one`` looks up NUM particles (cardinal
                    # numerals are loaded from particles.yaml). Mirrors
                    # the existing particles dispatch for bare-numeral
                    # lookup; the derived analyses carry the same
                    # pos="NUM" so grammar consumers see no distinction.
                    self._index.particles.setdefault(surface, []).append(analysis)
                elif out_pos == "ADV":
                    # Phase 9.X.post-1: ADJ → ADV POS-flip cells (e.g.,
                    # the ``pa_direct`` directional adverb cell for
                    # ``pa + baba → pababa`` / ``pa + taas → pataas``)
                    # route to the particles table — same dispatch as the
                    # closed-class ADV entries loaded directly from
                    # particles.yaml.
                    self._index.particles.setdefault(surface, []).append(analysis)
                else:
                    # PRON / other POS-bases would extend here; ignored
                    # for now (no PRON-root paradigms in the seed).
                    pass

    def _index_adjective_bare_root(self, root: Root) -> None:
        """Index the bare citation as ADJ for non-productive roots.

        Phase 5h §4.2: ADJ entries declared with ``affix_class: []``
        (e.g., ``pareho`` "same/alike", ``magkapareho`` "alike",
        ``magkaiba`` "different") have no productive ``ma-`` /
        ``pinaka-`` / ``napaka-`` / ``kasing-`` / ``sing-`` derivation
        — the bare citation IS the adjectival surface. Lemma policy:
        ``LEMMA == root.citation``, surface == citation.lower(). The
        intrinsic ``PREDICATIVE: YES`` flag matches the productive
        cells so the same Phase 5g predicative-adj clause rule fires
        on these surfaces unchanged. Per-root ``feats`` (``EQUATIVE``,
        ``COMP_DEGREE``) ride into every generated MorphAnalysis via
        ``setdefault`` — same merge convention as
        :meth:`_index_adjective_paradigms`.
        """
        # Phase 5n.A Commit 4 (§18 L74): build feats so root.feats's
        # ``LEMMA`` (if any) wins over the citation default. Order:
        #   1. start from root.feats (may carry LEMMA + SEM_CLASS etc.)
        #   2. setdefault intrinsic ``PREDICATIVE: True`` (overridable
        #      by root.feats; future cell.feats override too).
        #   3. setdefault ``LEMMA: root.citation`` as fallback.
        feats: dict[str, object] = {**root.feats}
        feats.setdefault("PREDICATIVE", True)
        feats.setdefault("LEMMA", root.citation)
        canonical_lemma = feats.get("LEMMA", root.citation)
        if not isinstance(canonical_lemma, str):
            canonical_lemma = root.citation
        analysis = MorphAnalysis(
            lemma=canonical_lemma,
            pos="ADJ",
            feats=feats,
            gloss=root.gloss,
        )
        # The tokenizer may drop the hyphen of *pang-opisina*, as it does in
        # a noun (#318).
        citation = root.citation.lower()
        for key in dict.fromkeys((citation, citation.replace("-", ""))):
            self._index.adjectives.setdefault(key, []).append(analysis)

    def _index_adjective_paradigms(self, root: Root) -> None:
        """Index the surfaces produced by every matching adjective cell.

        Phase 5g §12.1: ADJ-pos roots productively derive surfaces via
        adjective-paradigm cells (the seed is ``ma-`` prefixation;
        Phase 5h adds ``pinaka-``, ``napaka-``, ``kasing-``, ``sing-``).
        Every derived surface carries the intrinsic ``PREDICATIVE: YES``
        feature, the analytical commitment that lets the predicative-adj
        clause rule fire on a feature rather than a POS.

        The bare-root surface (e.g., ``ganda`` for the root that
        produces ``maganda``) is intentionally NOT indexed as ADJ —
        bare roots are nouns ("beauty") in this analysis, and the
        paradigm-driven derivation is what produces the adjectival
        surface. Non-productive ADJ entries (``pareho``,
        ``magkapareho``, ``magkaiba``) take the
        :meth:`_index_adjective_bare_root` path instead and DO have
        their citation indexed.
        """
        for cell in self._data.adjective_cells:
            if not _affix_class_match(cell.affix_class, root.affix_class):
                continue
            surfaces = map(str.lower, _generate_form_variants(root, cell))
            # Phase 5n.A Commit 4 (§18 L74): same merge order as
            # _index_adjective_bare_root + cell.feats override step.
            # Order:
            #   1. start from root.feats (may carry LEMMA / SEM_CLASS).
            #   2. apply cell.feats — per-cell overrides win
            #      (Phase 5g/5h precedent for COMP_DEGREE etc.).
            #   3. setdefault PREDICATIVE: YES (intrinsic fallback).
            #   4. setdefault LEMMA: root.citation (fallback).
            # The cell can override LEMMA in principle, though no
            # current cell does.
            feats: dict[str, object] = {**root.feats}
            for k, v in cell.feats.items():
                feats[k] = v
            feats.setdefault("PREDICATIVE", True)
            feats.setdefault("LEMMA", root.citation)
            canonical_lemma = feats.get("LEMMA", root.citation)
            if not isinstance(canonical_lemma, str):
                canonical_lemma = root.citation
            for surface in surfaces:
                _dual_index_surface(
                    self._index.adjectives,
                    surface,
                    MorphAnalysis(
                        lemma=canonical_lemma,
                        pos="ADJ",
                        feats=feats,
                        gloss=root.gloss,
                    ),
                )

    def _index_verb_paradigms(self, root: Root) -> None:
        for cell in self._data.paradigm_cells:
            # Phase 5n.C.3 Commit 1: filter to VERB-base cells only.
            # Non-verbal cells (base_pos: NOUN / ADJ / PRON) fire via
            # :meth:`_index_paradigm_via_base_pos` below.
            if cell.base_pos != "VERB":
                continue
            # Phase 10.E.3.post-2: skip POS-flip cells — base_pos VERB
            # with a target ``pos`` (the v_casual_redup / v_iter_redup
            # VERB→ADJ cells, ``naka_resultative``, ``pag_gerund``).
            # Those are indexed into their target index by
            # :meth:`_index_paradigm_via_base_pos`; without this guard
            # they were *also* indexed here as spurious ``VOICE=''``
            # VERBs. Symmetric complement to that method's
            # ``base_pos == "VERB" and not cell.pos`` skip.
            if cell.pos:
                continue
            if cell.transitivity and cell.transitivity != root.transitivity:
                continue
            if not _affix_class_match(cell.affix_class, root.affix_class):
                continue
            surfaces = _generate_form_variants(root, cell)
            feats: dict[str, object] = {
                "VOICE": cell.voice,
                "ASPECT": cell.aspect,
                "MOOD": cell.mood,
            }
            if root.transitivity:
                feats["TR"] = root.transitivity
            # Per-cell lex feats (Phase 4 §7.7): APPL and CAUS values
            # ride from the paradigm cell into the MorphAnalysis. Cell
            # feats win over root feats for the same key (the cell is
            # the more specific source — a single verb root can
            # generate forms across multiple applicative variants).
            for k, v in cell.feats.items():
                feats[k] = v
            # Per-root lex feats (Phase 4 §7.6): CTRL_CLASS et al.
            # ride into every generated form so the parser's
            # category-pattern matcher can discriminate control
            # verbs (V[CTRL_CLASS=INTRANS] vs V[CTRL_CLASS=TRANS])
            # at the rule level.
            #
            # Phase 5n.A Commit 3 audit (§18 L91 closure): this
            # ``setdefault`` loop projects the root's ``feats:`` block
            # uniformly across every paradigm cell that fires for the
            # root's affix_class. There is no per-cell or per-affix-
            # class filtering — if a cell didn't already set the key
            # via the cell.feats loop above, the root value lands.
            # Tests in test_phase5n_paradigm_feats_projection.py pin
            # the uniform behaviour against future regressions
            # (SAY_CLASS=YES on every sabi cell; ASK_CLASS=YES on
            # every tanong cell; CTRL_CLASS uniform on payag /
            # pilit / utos).
            for k, v in root.feats.items():
                feats.setdefault(k, v)
            # Default CTRL_CLASS=NONE on verbs not declared as a
            # control class. Without this, the grammar's
            # ``V[CTRL_CLASS=PSYCH]`` (etc.) patterns would fire on
            # ANY verb under the parser's non-conflict matcher
            # (shared keys must agree; missing keys don't conflict).
            # The sentinel value ensures non-control verbs are
            # ruled out at rule-match time.
            feats.setdefault("CTRL_CLASS", "NONE")
            # Same sentinel pattern for APPL / CAUS: non-applicative
            # / non-causative verbs need a NONE default so the
            # grammar's ``V[APPL=BEN]`` etc. don't fire on plain
            # verbs.
            feats.setdefault("APPL", "NONE")
            feats.setdefault("CAUS", "NONE")
            # Phase 5n.A Commit 4 (§18 L74): orthographic-variant
            # collapse for paradigm-derived VERB surfaces. If the
            # root declares a ``LEMMA`` feat that differs from its
            # citation, the analysis's ``lemma`` field adopts the
            # canonical name on every inflected cell — so a future
            # alt-spelling root (e.g.,
            # ``citation: kwento, feats: {LEMMA: kuwento}``) routes
            # all of its mag-/in-/an-/i-/maka-derived surfaces back
            # to one canonical lemma.
            canonical_lemma = feats.get("LEMMA", root.citation)
            if not isinstance(canonical_lemma, str):
                canonical_lemma = root.citation
            analysis = MorphAnalysis(
                lemma=canonical_lemma,
                pos="VERB",
                feats=feats,
                gloss=root.gloss,
                affix_class=cell.affix_class,
            )
            # Phase 10.J.post-7.1 / post-7.4: ``surfaces`` is the list
            # of variants from ``_generate_form_variants`` — single
            # entry by default, two entries when ``cluster_redup`` is
            # set on a ``cv_redup`` cell (both cluster-preserved and
            # cluster-stripped variants indexed), or when
            # ``also_n_epenthesis`` is set on a vowel-initial-suffix
            # cell (both ``-h-`` and ``-n-`` epenthesis variants
            # indexed — ``natutuhan`` / ``natutunan``).
            for surface in (s.lower() for s in surfaces):
                _dual_index_surface(self._index.verb_forms, surface, analysis)
            # Use the primary (cluster-preserved when applicable)
            # surface as the canonical handle for the downstream
            # moderative/iterative-redup index that follows.
            surface = surfaces[0].lower()
            # Phase 10.E.3.post-2: inflected moderative / iterative redup.
            # For a basic AV form (``um`` / ``mag``) of a root opted into
            # the bare V-stem redup cells, also emit the doubled surface —
            # the inflected first member + the bare root (the ``redup_root``
            # semantics: the voice/aspect affix rides the first copy only) —
            # as a VERB carrying the same voice / aspect + ``REDUP=FULL`` and
            # the root's ``REDUP_SEM`` class. Reviewer 2026-05-26: aspect
            # sits on the first member only; the construction is AV-primary
            # (non-AV is lexically licensed, not productively generated).
            # The opt-in is shared with the bare cells, so a CASUAL / ITER
            # root automatically gains its inflected forms, and the voice
            # inventory (``um`` vs ``mag``) follows the root's own cells.
            redup_sem = (
                "CASUAL"
                if "v_casual_redup" in root.affix_class
                else "ITER"
                if "v_iter_redup" in root.affix_class
                else None
            )
            #
            # A root with ``v_infl_redup`` has the doubled inflected forms
            # in the object voice too, and not the bare doubled root:
            # *amuy-amuyin*, *pinagdugtung-dugtong* (#318). What they mean
            # depends on the root, so they have no ``REDUP_SEM``.
            both_voices = "v_infl_redup" in root.affix_class
            if (
                (redup_sem is not None or both_voices)
                and cell.voice == "AV"
                and cell.affix_class in ("um", "mag")
            ) or (
                both_voices
                and cell.voice == "OV"
                and cell.affix_class in ("in_oblig", "pag_in_ov")
            ):
                redup_feats = dict(feats)
                redup_feats["REDUP"] = "FULL"
                if redup_sem is not None:
                    redup_feats["REDUP_SEM"] = redup_sem
                _dual_index_surface(
                    self._index.verb_forms,
                    _double_inflected(root, cell, surface),
                    MorphAnalysis(
                        lemma=canonical_lemma,
                        pos="VERB",
                        feats=redup_feats,
                        gloss=root.gloss,
                    ),
                )


def _double_inflected(root: Root, cell: ParadigmCell, surface: str) -> str:
    """The doubled form of the inflected `surface`. The prefixes are on the
    first copy of the root, and a suffix is on the second: ``lumakad`` →
    ``lumakadlakad``, ``aamuyin`` → ``aamuyamuyin``."""
    raises = "redup_o_raise" in root.sandhi_flags
    suffixes = [op for op in cell.operations if op.op == "suffix"]
    if not suffixes:
        return (raise_final_o(surface) if raises else surface) + root.citation
    last = _generate_one(
        root, replace(cell, operations=suffixes), set(root.sandhi_flags)
    ).lower()
    copy = raise_final_o(root.citation) if raises else root.citation
    return surface.removesuffix(last) + copy + last


def _affix_class_match(cell_class: str, root_classes: list[str]) -> bool:
    """Filter rule: a cell with a non-empty affix_class only fires for
    roots whose affix_class list contains it. A cell with no
    affix_class (the default for the original AV/OV/DV/IV-um/in/an/i
    paradigms) fires for any root — this preserves backward
    compatibility with the seed authored before affix_class existed."""
    if not cell_class:
        return True
    return cell_class in root_classes


# === Module-level entry point ============================================

_default_analyzer: Analyzer | None = None


def _get_default() -> Analyzer:
    global _default_analyzer
    if _default_analyzer is None:
        _default_analyzer = Analyzer.from_default()
    return _default_analyzer


def analyze_tokens(tokens: list[Token]) -> list[list[MorphAnalysis]]:
    """Public entry point: analyze a list of tokens against the
    default seed lexicon. Backward-compatible with the prototype's
    signature."""
    return _get_default().analyze(tokens)


__all__ = [
    "Analyzer",
    "analyze_tokens",
    "generate_form",
]
