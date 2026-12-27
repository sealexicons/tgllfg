# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/morph/sandhi.py

"""Phonological rewrites applied during paradigm generation.

The Phase 2 baseline covered vowel-hiatus repair, first-CV onset
location (with the orthographic ``ng`` digraph), nasal substitution
under ``mang-``/``pang-``, and the rule that vowel-initial bases take
``-um-``/``-in-`` as a prefix rather than an infix. Phase 2C adds the
five rules that were previously documented as deferred:

* **o → u stem-vowel raising** on suffixation. Automatic: when a
  suffix is attached, the last /o/ in the stem (the final-syllable
  vowel) raises to /u/. ``inom + -in → inumin``,
  ``putol + -in → putulin``. Schachter & Otanes 1972 §4.21.
* **/d/ → /r/ intervocalic alternation**. Per-root opt-in via the
  ``d_to_r`` sandhi flag. Applied as a post-processor after all other
  operations: ``dating + cv_redup → dadating → darating``.
* **High-vowel deletion variant** of suffix attachment. Per-root
  opt-in via the ``high_vowel_deletion`` sandhi flag. Stems ending
  in /i/ or /u/ + a vowel-initial suffix delete the stem-final
  vowel and keep the epenthesised /h/: ``bili + -in → bilhin``
  rather than the formal ``bilihin``.
* **Sonorant-initial -in- → ni-** prefix variant. Automatic: when
  the realis ``-in-`` infix targets a base beginning with a
  sonorant (m, n, ng, l, r, w, y, h), it surfaces as the ``ni-``
  prefix. ``linis + -in- → nilinis``. The analyzer also accepts the
  infix (``lininis``): see ``_generate_form_variants``.
* **ma- non-volitional / stative** (``MOOD: NVOL``) is added at the
  paradigm level — see ``data/tgl/paradigms.yaml`` for the new
  ``ma`` affix-class cells.

Citations: Schachter & Otanes 1972 §4.21 (vowel hiatus / deletion;
o→u raising); §3.5 (sandhi); Kroeger 1993 §4.4 (mang- distributive,
nasal substitution); Ramos & Bautista 1986 paradigm tables.
"""

VOWELS: frozenset[str] = frozenset("aeiouAEIOU")
SONORANTS: frozenset[str] = frozenset("mnlrwyMNLRWY")


def is_vowel(c: str) -> bool:
    return c in VOWELS


def is_sonorant_initial(base: str) -> bool:
    """Return True if ``base`` begins with a sonorant consonant
    (m, n, ng-as-/ŋ/, l, r, w, y).

    /h/ is *not* counted: although phonetically a sonorant in some
    analyses, the realis -in- infix surfaces normally on /h/-initial
    bases (``hampas + -in- → hinampas``, not ``*ninampas``).
    """
    if not base:
        return False
    if base[:2].lower() == "ng":
        return True
    return base[0] in SONORANTS


def first_cv(s: str, *, cluster_redup: bool = False) -> str:
    """Return the first CV (or just V) of ``s``: the chunk used as the
    target of CV-reduplication.

    The first consonant alone (skipping any rest of an onset cluster)
    plus the first vowel: ``kain`` → ``ka``, ``bili`` → ``bi``,
    ``alis`` → ``a``, ``trabaho`` → ``ta`` (skipping the ``r`` of the
    onset cluster, per the standard Tagalog redup rule). Vowel-initial
    bases redup just the leading vowel.

    The orthographic digraph ``ng`` is treated as a single consonant
    /ŋ/, so a base like ``nguha`` (the post-nasal-substitution form
    of ``kuha``) reduplicates to ``ngunguha`` rather than the
    erroneous ``nunguha``.

    Per Phase 9.X.c6 ``cluster_redup`` opt-in: stems with a Cr/Cl
    obstruent-liquid onset cluster (typically Spanish loans like
    ``trabaho`` / ``plantsa`` / ``prutas`` / ``problema``) preserve
    the cluster in redup: ``trabaho`` → ``tra`` (not ``ta``),
    yielding ``nagtratrabaho`` rather than the standard
    ``nagtatrabaho``. Both forms are attested in modern Tagalog;
    the cluster variant is common in colloquial usage. Per-root
    opt-in via ``sandhi_flags: [cluster_redup]``.
    """
    if not s:
        return ""
    if is_vowel(s[0]):
        return s[0]
    # Digraph ng (one consonant /ŋ/).
    if s[:2].lower() == "ng":
        for i in range(2, len(s)):
            if is_vowel(s[i]):
                return s[:2] + s[i]
        return s[:2]
    # Cluster onset (Cr / Cl) — preserve the whole cluster + first
    # vowel when ``cluster_redup`` is set.
    if (
        cluster_redup
        and len(s) >= 3
        and not is_vowel(s[1])
        and s[1].lower() in "rl"
    ):
        for i in range(2, len(s)):
            if is_vowel(s[i]):
                return s[:2] + s[i]
        return s[:2]
    # Single-letter consonant onset.
    for i in range(1, len(s)):
        if is_vowel(s[i]):
            return s[0] + s[i]
    return s  # all consonants — degenerate


def infix_after_first_consonant(
    base: str, infix: str, *, always_infix: bool = False,
) -> str:
    """Insert ``infix`` after the first consonant of ``base``.

    Four structural exceptions:

    * Vowel-initial bases prepend ``infix`` (the standard Tagalog rule
      for ``-um-`` / ``-in-`` on vowel-initial roots).
    * The orthographic digraph ``ng`` is treated as a single consonant
      /ŋ/, so ``ngiti + -um- → ngumiti`` (not the erroneous
      ``*numgiti``).
    * Sonorant-initial bases — **excluding /m/** — take the realis
      ``-in-`` as a ``ni-`` *prefix* rather than an infix. This is
      automatic for the ``in`` infix value; ``-um-`` is unaffected.
      ``linis + -in- → nilinis``; ``nakaw + -in- → ninakaw``.
    * Per Phase 9.X.pre-4.3: /m/-initial bases behave like regular
      consonant-initial bases for ``-in-`` infixation: ``mahal +
      -in- → minahal``, ``maneho + -in- → minaneho``,
      ``marka + -in-an → minarkahan``, ``masid + -in-an →
      minasdan``. While /m/ is phonetically a sonorant, in
      Tagalog -in- morphology it patterns with the obstruents —
      attested across the four m-initial in_oblig/an_oblig VERB
      roots in the lex. /l/, /n/, /r/, /w/, /y/ still take the
      ni- prefix variant.

    With ``always_infix``, ``-in-`` is an infix in a sonorant-initial base
    too: ``laktawan`` → ``linaktawan``, ``ngitian`` → ``nginitian`` (#318).
    """
    if not base:
        return infix
    if is_vowel(base[0]):
        return infix + base
    if (
        infix == "in"
        and not always_infix
        and is_sonorant_initial(base)
        and base[0].lower() != "m"
    ):
        return "ni" + base
    if base[:2].lower() == "ng":
        return base[:2] + infix + base[2:]
    return base[0] + infix + base[1:]


def raise_final_o(stem: str) -> str:
    """Raise the final-syllable /o/ of ``stem`` to /u/.

    Walks back from the end of the stem to the last vowel; if it is
    ``o`` (or ``O``), replace it with ``u`` (or ``U``); otherwise
    return the stem unchanged. Phase 2C automatic rule, applied at
    suffix-attachment time only — bare-stem and reduplicated-stem
    surfaces keep their /o/ unless an opt-in flag (Phase 10.A
    ``redup_o_raise`` for ``redup_root``) extends the rule.
    """
    for i in range(len(stem) - 1, -1, -1):
        ch = stem[i]
        if ch in VOWELS:
            if ch == "o":
                return stem[:i] + "u" + stem[i + 1 :]
            if ch == "O":
                return stem[:i] + "U" + stem[i + 1 :]
            return stem
    return stem


def attach_suffix(
    base: str,
    suffix: str,
    *,
    high_vowel_deletion: bool = False,
    a_deletion: bool = False,
    no_o_raise: bool = False,
    no_h_epenthesis: bool = False,
    n_epenthesis: bool = False,
    medial_vowel_syncope: bool = False,
) -> str:
    """Append ``suffix`` to ``base`` with vowel-hiatus repair plus
    Phase 2C / 9.X.pre-4 / 10.J.post-7.4 extensions.

    Always:

    * If the stem's final-syllable vowel is /o/, raise it to /u/
      (``inom + -in → inumin``, ``putol + -in → putulin``).

    Default vowel-hiatus repair (h-epenthesis): when the stem ends
    in a vowel and the suffix begins with a vowel, an ``h`` is
    epenthesised: ``basa + -in → basahin``, ``bili + -in → bilihin``.

    Per-root opt-in via ``high_vowel_deletion=True``: stems ending
    in a *high* vowel (/i/ or /u/) instead delete the stem-final
    vowel; the ``h`` survives. ``bili + -in → bilhin``,
    ``buksu + -in → bukshin``. Other vowel-final stems still take
    the standard h-epenthesis. C-final stems concatenate directly.

    Per-root opt-in via ``a_deletion=True`` (Phase 9.X.pre-4 /
    Phase 9.X.c5): stems ending in the *low* vowel /a/ delete the
    stem-final /a/ and the ``h`` does *not* survive. Applies to
    any vowel-initial suffix when the flag is set. ``gawa + -in →
    gawin``; ``gawa + -an → gawan``; ``simula + -an → simulan``
    (PFV-IPFV-CTPL forms ``sinimulan`` / ``sinisimulan`` /
    ``sisimulan``). Per S&O 1972 §4.21, low-vowel deletion is a
    per-root lex choice — Spanish-loan stems and some native
    a-final stems use deletion; other native a-final stems retain
    the h-epenthesis default. Pre-9.X.c5 the flag was gated to
    ``-in`` suffix only; the gate was lifted to support audit-
    attested DV forms.

    Per-root opt-in via ``no_h_epenthesis=True``: the h-epenthesis
    step is skipped, so vowel-final stems concatenate directly with
    vowel-initial suffixes. ``luto + -in → lutuin`` rather than
    the (rarer) ``lutuhin``. R&C 1990 §15 documents the no-h
    pattern for native vowel-final stems whose final vowel underlies
    a glottal stop in the citation form (the engine treats this as
    a per-root lex choice — the orthography masks the glottal).

    Per-root opt-in via ``n_epenthesis=True`` (Phase 10.J.post-7.4):
    the h-epenthesis step is replaced with /n/-epenthesis.
    ``tuto + -an → tutunan`` rather than the (older) ``tutuhan``.
    Variant production: when paired with the ``also_n_epenthesis``
    sandhi flag on a Root (consumed in :mod:`~tgllfg.morph.analyzer`),
    BOTH the default ``-h-`` and the ``-n-`` variants are generated
    so analyzer-time surface lookup accepts either. Handbok of
    Tagalog Verbs (Bayot 1973) §VIII documents ``natutuhan /
    natutunan`` as competing variants in the LV/DV-NVOL paradigm
    of ``tuto``; Zamar 2023 §13.4 lists the ``-n-`` form as the
    modern principal surface.

    Per-root opt-in via ``medial_vowel_syncope=True`` (Phase
    10.J.post-8.5.3): when the stem ends in CVC (final consonant +
    final-syllable vowel + onset consonant of the final syllable),
    the final-syllable vowel deletes before a vowel-initial suffix.
    ``sunod + -in → sundin`` (drops the ``o`` in ``-od``);
    ``sunod + -an → sundan``; ``bukas + -in → buksin``;
    ``bukas + -an → buksan``. The deletion produces a final
    consonant cluster (``-nd``, ``-ks``) that the suffix attaches
    to directly without V+V hiatus repair. S&O 1972 §4.21
    documents the syncope as a per-root lex choice — common in
    stems where the final-syllable vowel is non-historical
    (``sunod`` < ``*sunud``; ``bukas`` < older ``*bukás``). Not all
    CVC-final stems syncopate — opt-in per root.

    Variant production: when paired with the
    ``also_medial_vowel_syncope`` sandhi flag on a Root (consumed
    in :mod:`~tgllfg.morph.analyzer`), BOTH the no-syncope and the
    syncope variants are generated so analyzer-time surface lookup
    accepts either. ``bigay`` in the ``-an`` paradigm:
    ``binigayan`` (no syncope, formal) and ``binigyan`` (syncope,
    modern principal) are both attested per Zamar 2023 §13.4.
    Phase 10.X.pre-1 added this variant-generation flag to mirror
    ``also_n_epenthesis``.

    The deletion / epenthesis-override flags are mutually
    independent — ``high_vowel_deletion`` and ``a_deletion`` apply
    to disjoint stem classes (i/u-final vs a-final);
    ``no_h_epenthesis`` and ``n_epenthesis`` are alternative
    overrides of the h-epenthesis default (if both are set,
    ``n_epenthesis`` wins because it's the more specific lex
    choice). ``medial_vowel_syncope`` applies to C-final stems and
    runs after ``raise_final_o``; the resulting C-final base
    bypasses the V+V hiatus branch entirely.

    Schachter & Otanes 1972 §4.21 documents both the formal
    h-epenthesis pattern and the colloquial deletion variants; the
    flag picks the variant per root.
    """
    if not suffix:
        return base
    if not no_o_raise:
        base = raise_final_o(base)
    if (
        medial_vowel_syncope
        and len(base) >= 3
        and not is_vowel(base[-1])
        and is_vowel(base[-2])
        and not is_vowel(base[-3])
        and is_vowel(suffix[0])
    ):
        # CVC-final stem + V-initial suffix → drop the penultimate
        # vowel (``sunud → sund``, ``bukas → buks``). The
        # ``is_vowel(base[-3])`` False guard restricts to true CVC
        # endings — would over-fire on VVC endings (``baon``) where
        # there's no medial vowel to syncopate.
        base = base[:-2] + base[-1]
    if base and is_vowel(base[-1]) and is_vowel(suffix[0]):
        if high_vowel_deletion and base[-1].lower() in "iu":
            return base[:-1] + "h" + suffix
        if a_deletion and base[-1].lower() == "a":
            return base[:-1] + suffix
        if n_epenthesis:
            return base + "n" + suffix
        if no_h_epenthesis:
            return base + suffix
        return base + "h" + suffix
    return base + suffix


def cv_reduplicate(base: str, *, cluster_redup: bool = False) -> str:
    """Prepend the first CV of ``base`` to itself. ``kain`` →
    ``kakain``; ``alis`` → ``aalis``.

    Per ``cluster_redup`` (Phase 9.X.c6): Cr/Cl onset clusters
    are preserved (``trabaho`` → ``tratrabaho`` instead of
    ``tatrabaho``). See :func:`first_cv` for details.
    """
    return first_cv(base, cluster_redup=cluster_redup) + base


def first_cvcv(s: str) -> str:
    """Return the first CVCV (first two syllables) of ``s``.

    ``baluktot`` → ``balu``; ``mahaba`` → ``maha``; ``matalino``
    → ``mata``. The chunk used by Phase 10.J.post-8.5.5
    :func:`cv2_reduplicate` for first-2-syllable reduplication
    (the marked first-foot redup pattern attested in R&G 1981
    PAG-AARAL/sent-8 ``balubaluktot``).

    Walks C{0,n} onset + V (the first CV), then C{0,n} second-
    onset + V (the second CV), and returns the slice up to the
    second V (inclusive). Vowel-initial bases get just the
    first V + second-onset + V (``alis`` → ``ali``).
    Single-syllable bases return the full base.
    """
    if not s:
        return ""
    # Step 1: skip leading consonants to find first vowel.
    i = 0
    if not is_vowel(s[0]):
        if s[:2].lower() == "ng":
            i = 2
        else:
            i = 1
    while i < len(s) and not is_vowel(s[i]):
        i += 1
    if i >= len(s):
        return s  # all consonants — degenerate
    # Step 2: advance past first vowel; skip consonants to second vowel.
    j = i + 1
    while j < len(s) and not is_vowel(s[j]):
        j += 1
    if j >= len(s):
        return s  # only one vowel — return full base
    return s[: j + 1]


def cv2_reduplicate(base: str) -> str:
    """Prepend the first two syllables of ``base`` to itself.

    Phase 10.J.post-8.5.5: ``baluktot`` → ``balu`` + ``baluktot``
    = ``balubaluktot``. Different from :func:`cv_reduplicate`
    (single CV — ``baluktot`` → ``babaluktot``) — the cv2 variant
    is the first-foot / first-2-syllable redup attested as a
    marked intensive in R&G 1981 PAG-AARAL/sent-8. Reviewer
    2026-05-25 rules full-redup (``matalinotalino``) as the
    canonical modern form, so this pattern is per-root opt-in
    via ``affix_class: [adj_cv2_redup]`` — gated to attested
    stems.
    """
    return first_cvcv(base) + base


def foot_reduplicate(base: str, *, raise_o: bool = False) -> str:
    """Prepend a two-syllable copy of ``base`` to itself (S&O 1972 §4.16).

    A base of two syllables is copied whole (``linis`` → ``linislinis``),
    a longer one only up to its second vowel (``paniwala`` →
    ``panipaniwala``). With ``raise_o``, the whole copy has /u/ for its
    last /o/.
    """
    copy = first_cvcv(base)
    if not any(is_vowel(ch) for ch in base[len(copy):]):
        copy = raise_final_o(base) if raise_o else base
    return copy + base


def kani_reduplicate(base: str) -> str:
    """Distributive-possessive reduplication for DAT pronouns.

    Two-syllable bases: full reduplication (``kanya`` →
    ``kanyakanya``).

    Three-or-more-syllable bases: the first copy is truncated to
    its first two syllables, then concatenated with the full
    base. ``kaniya`` → ``kanikaniya``; ``kanila`` → ``kanikanila``.
    Syllables are counted by vowel nuclei.

    Used by the Phase 5n.C.3 ``kani_redup`` paradigm class for
    distributive-possessive Q surfaces (§18 L31): the 3rd-person
    DAT pronouns yield "each one's" / "each their own" Q forms.
    Reference: Schachter & Otanes 1972 §10 (universal
    quantification); R&B 1986 ch.10 (distributive possessive
    pronouns).
    """
    n_vowels = sum(1 for c in base if c.lower() in "aeiou")
    if n_vowels <= 2:
        return base + base
    vowel_count = 0
    truncate_at = 0
    for i, ch in enumerate(base):
        if ch.lower() in "aeiou":
            vowel_count += 1
            if vowel_count == 2:
                truncate_at = i + 1
                break
    return base[:truncate_at] + base


def d_to_r_intervocalic(form: str) -> str:
    """Replace each /d/ in ``form`` with /r/ when it is between two
    vowels. Per-root opt-in via the ``d_to_r`` sandhi flag.

    ``dadating → darating``; ``lakadin → lakarin``. Does not apply
    when the /d/ is word-initial, word-final, or adjacent to a
    consonant — those positions retain /d/.
    """
    if not form:
        return form
    out: list[str] = []
    for i, ch in enumerate(form):
        if ch in ("d", "D") and 0 < i < len(form) - 1:
            if is_vowel(form[i - 1]) and is_vowel(form[i + 1]):
                out.append("r" if ch == "d" else "R")
                continue
        out.append(ch)
    return "".join(out)


# Nasal-substitution table for the mang-/pang-/nang- prefixes. The
# prefix's final ``ng`` adapts its place of articulation to the
# base's initial consonant, which then drops. The keys are the
# initial-consonant set; the values are the substituted nasal.
#
# Citations: Schachter & Otanes 1972 §3.5 (sandhi); Kroeger 1993
# §4.4 (mang- distributive).
_NASAL_SUBSTITUTION: dict[str, str] = {
    "p": "m", "b": "m",
    "t": "n", "d": "n", "s": "n",
    "k": "ng", "g": "ng",
}


def nasal_substitute(base: str) -> str:
    """Apply nasal substitution to ``base`` for ng-final prefixes
    (``mang-`` / ``nang-`` / ``pang-``).

    The base's first consonant is replaced by the homorganic nasal
    that would appear at the prefix-base boundary:

    * ``bili`` → ``mili``  (b → m)
    * ``tahi`` → ``nahi``  (t → n)
    * ``kuha`` → ``nguha`` (k → ng)
    * ``itlog`` → ``ngitlog``  (vowel: ng prepended; Phase 9.X.c54)

    Vowel-initial bases retain the prefix's ``ng`` as part of the
    output (``mang + itlog → mangitlog``, ``nang + itlog →
    nangitlog``); this matches the standard Tagalog mang-paradigm
    behavior on vowel-initial bases (Schachter & Otanes 1972 §5.27).

    Bases beginning with a sonorant (``l``, ``m``, ``n``, ``r``,
    ``h``, ``y``, ``w``) are returned unchanged — those route through
    the separate ``mang_retain`` paradigm. The caller is responsible
    for prepending the prefix head (e.g. ``ma-`` from ``mang-``)
    afterwards.
    """
    if not base:
        return base
    initial = base[0].lower()
    if initial in _NASAL_SUBSTITUTION:
        return _NASAL_SUBSTITUTION[initial] + base[1:]
    if initial in "aeiou":
        # Phase 9.X.c54: vowel-initial bases retain the prefix's
        # ``ng`` digraph as part of the output (mang/nang + V →
        # mangV/nangV). Closes the mang-paradigm gap for vowel-
        # initial roots like ``itlog`` (ANG MANOK sent-38, sent-43).
        return "ng" + base
    return base


def nasal_assim_prefix(prefix: str, base: str) -> str:
    """Prepend ``prefix`` (which must end in the orthographic ``ng``
    digraph) to ``base``, place-assimilating the prefix's final
    nasal to the base's first consonant **without** dropping that
    consonant.

    Distinguished from :func:`nasal_substitute`, which DROPS the
    base's first consonant (the historical mang-/nang-/pang- AV
    distributive pattern: ``mang-`` + ``bili`` → ``mamili``). The
    instrumental applicative ``ipang-`` and analogous formations
    retain the consonant: ``pang-`` + ``bili`` → ``pambili``
    (later → ``ipinambili``). The two patterns coexist on the
    same root in modern Tagalog with different meanings.

    Examples (with ``prefix="pang"``):

    * ``bili``  → ``pambili``   (ng → m, b retained)
    * ``tahi``  → ``pantahi``   (ng → n, t retained)
    * ``kuha``  → ``pangkuha``  (ng → ng [vacuous], k retained)
    * ``ulan``  → ``pangulan``  (vowel-initial, no assimilation)
    * ``lakad`` → ``panglakad`` (sonorant-initial, no assimilation)

    The prefix MUST end in ``"ng"`` (digraph for /ŋ/); the function
    treats the last two characters as the assimilation site.
    """
    if not prefix.endswith("ng"):
        raise ValueError(
            f"nasal_assim_prefix requires an ng-final prefix; got {prefix!r}"
        )
    if not base:
        return prefix
    initial = base[0].lower()
    head = prefix[:-2]  # drop the final "ng"
    nasal = _NASAL_SUBSTITUTION.get(initial, "ng")
    return head + nasal + base


__all__ = [
    "SONORANTS",
    "VOWELS",
    "attach_suffix",
    "cv_reduplicate",
    "d_to_r_intervocalic",
    "first_cv",
    "infix_after_first_consonant",
    "is_sonorant_initial",
    "is_vowel",
    "nasal_assim_prefix",
    "nasal_substitute",
]
