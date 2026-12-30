#!/usr/bin/env python3
# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Phase 4 §7.10: generate the coverage corpus.

Produces ``tests/tgllfg/data/coverage_corpus.yaml`` — ~500 Tagalog
sentences tagged with the construction they exercise and the
expected parsing outcome (``parse`` / ``fragment`` / ``fail``).
The corpus drives the §7.10 coverage benchmark; see
:mod:`tests.tgllfg.test_coverage_phase4` for the harness and
``docs/coverage.md`` for the rendered results.

Most sentences are produced by combinatorial expansion across
templates × anchor verbs × NPs. A small set of hand-authored
"classic" examples (drawn from Schachter & Otanes 1972 and
Kroeger 1993) is appended at the end.

**Don't run it: it is out of date.** The YAML file has been edited by
hand since, and this script overwrites it: 640 of its 1,461 sentences
would be lost (#336).
"""

import sys
from pathlib import Path
from typing import Any

import yaml

from tgllfg.morph.analyzer import _get_default

# Where the generated YAML lives.
_OUT = (
    Path(__file__).resolve().parent.parent
    / "tests" / "tgllfg" / "data" / "coverage_corpus.yaml"
)


# === Lexical pools ========================================================

# Anchor verbs with their available voices (from data/tgl/lexicon/).
# Each entry: lemma → list of (voice, AV-form, OV-form, DV-form, IV-form, surface).
# We use surface forms directly to avoid round-tripping through morph.

# Verb forms are looked up from the morph engine at corpus-
# generation time so the table stays in sync with paradigms.yaml.
# A reverse-lookup table maps (lemma, voice, aspect) → surface for
# the anchor verbs we use in templates.

def _build_verb_form_index() -> dict[str, dict[str, dict[str, str]]]:
    """Walk the morph engine's pre-generated index and produce a
    nested ``{lemma: {voice: {aspect: surface}}}`` table for the
    anchor verbs."""
    analyzer = _get_default()
    anchor_verbs = {"kain", "bili", "basa", "sulat", "gawa", "tapon"}
    out: dict[str, dict[str, dict[str, str]]] = {}
    for surface, analyses in analyzer._index.verb_forms.items():
        for ma in analyses:
            if ma.lemma not in anchor_verbs:
                continue
            voice = ma.feats.get("VOICE")
            aspect = ma.feats.get("ASPECT")
            appl = ma.feats.get("APPL")
            caus = ma.feats.get("CAUS")
            # Only the bare voice cells (APPL=NONE/CONVEY, CAUS=NONE)
            # — applicative and causative variants live in their
            # own template sections.
            if caus not in (None, "NONE"):
                continue
            if appl not in (None, "NONE", "CONVEY"):
                continue
            if not voice or not aspect or aspect == "RECPFV":
                # RECPFV not used in core templates; skip.
                continue
            out.setdefault(ma.lemma, {}).setdefault(voice, {})[aspect] = surface
    return out


_VERB_FORMS = _build_verb_form_index()


# Intransitive AV verbs (the morph engine generates the same way).
def _build_intr_form_index() -> dict[str, dict[str, str]]:
    analyzer = _get_default()
    intr_verbs = {"takbo", "tulog", "uwi"}
    out: dict[str, dict[str, str]] = {}
    for surface, analyses in analyzer._index.verb_forms.items():
        for ma in analyses:
            if ma.lemma not in intr_verbs:
                continue
            if ma.feats.get("VOICE") != "AV":
                continue
            if ma.feats.get("CAUS") not in (None, "NONE"):
                continue
            aspect = ma.feats.get("ASPECT")
            if not aspect or aspect == "RECPFV":
                continue
            # Prefer IND over NVOL for the corpus.
            if ma.feats.get("MOOD") not in (None, "IND"):
                continue
            out.setdefault(ma.lemma, {})[aspect] = surface
    return out


_INTR_VERBS_RAW = _build_intr_form_index()
# Use the morph-derived versions (kept in same shape as before).
_INTR_VERBS = _INTR_VERBS_RAW

# Intransitive AV verbs (all only have AV).
_INTR_VERBS: dict[str, dict[str, str]] = {
    "takbo": {"PFV": "tumakbo",   "IPFV": "tumatakbo",   "CTPL": "tatakbo"},
    "tulog": {"PFV": "natulog",   "IPFV": "natutulog",   "CTPL": "matutulog"},
    "uwi":   {"PFV": "umuwi",     "IPFV": "umuuwi",      "CTPL": "uuwi"},
}

# NPs (already in the seed lexicon).
_NOM_NPS: list[str] = ["ang aso", "ang bata", "ang nanay", "ang lalaki",
                        "ang babae", "ang ina", "si Maria", "si Juan",
                        "si Pedro"]
_GEN_NPS: list[str] = ["ng aso", "ng bata", "ng nanay", "ng lalaki",
                        "ng isda", "ni Maria", "ni Juan", "ni Pedro"]


def _linker_form(host: str) -> str:
    """Glue ``-ng`` after vowel-final hosts, ``na`` after
    consonant-final hosts. Handles bare nouns and ``ang/si/ni``-
    headed NPs."""
    head_word = host.rstrip(".").split()[-1]
    if head_word and head_word[-1] in "aeiou":
        return host + "ng"
    return host + " na"
_DAT_NPS: list[str] = ["sa aso", "sa bata", "sa nanay", "sa Maria",
                        "kay Juan", "kay Pedro"]

_PRON_NOM: list[str] = ["ako", "ka", "siya", "kami", "kayo", "sila"]
_PRON_GEN: list[str] = ["ko", "mo", "niya", "namin", "ninyo", "nila"]


# === Template-based generation ============================================


def _add(
    out: list[dict[str, Any]],
    text: str,
    construction: str,
    expected: str = "parse",
    *,
    source: str | None = None,
    notes: str | None = None,
) -> None:
    """Append one corpus entry, capitalizing the surface."""
    rec: dict[str, Any] = {
        "text": _capitalize(text),
        "construction": construction,
        "expected": expected,
    }
    if source:
        rec["source"] = source
    if notes:
        rec["notes"] = notes
    out.append(rec)


def _capitalize(s: str) -> str:
    """Capitalize the first letter of the sentence; preserve the
    rest. Append a period if missing."""
    if not s:
        return s
    s = s[0].upper() + s[1:]
    if not s.endswith((".", "?", "!")):
        s += "."
    return s


def _voice_aspect_corpus() -> list[dict[str, Any]]:
    """§7.1 + §7.2: voice × aspect coverage. Generates intransitive
    AV (V + NOM-NP), transitive AV (V + NOM + GEN), and OV/DV/IV
    transitives (with the GEN-marked agent and NOM-marked pivot)."""
    out: list[dict[str, Any]] = []

    # Intransitive AV: V NOM
    for lemma, forms in _INTR_VERBS.items():
        for asp, surface in forms.items():
            for nom in _NOM_NPS[:4]:
                _add(out, f"{surface} {nom}",
                     "voice/aspect: AV-intransitive",
                     "parse")

    # Transitive AV: V NOM GEN
    for lemma in ("kain", "bili", "basa", "sulat", "gawa"):
        for asp in ("PFV", "IPFV", "CTPL"):
            forms = _VERB_FORMS[lemma]
            if "AV" not in forms:
                continue
            verb = forms["AV"][asp]
            for nom in _NOM_NPS[:3]:
                for gen in _GEN_NPS[:3]:
                    _add(out, f"{verb} {nom} {gen}",
                         "voice/aspect: AV-transitive",
                         "parse")

    # OV: V GEN NOM (or NOM GEN — both grammatical)
    for lemma in ("kain", "bili", "basa", "sulat", "gawa", "tapon"):
        for asp in ("PFV", "IPFV", "CTPL"):
            forms = _VERB_FORMS[lemma]
            if "OV" not in forms:
                continue
            verb = forms["OV"][asp]
            for nom in _NOM_NPS[:2]:
                for gen in _GEN_NPS[:2]:
                    _add(out, f"{verb} {gen} {nom}",
                         "voice/aspect: OV-transitive",
                         "parse")

    # DV: V GEN NOM
    for lemma in ("kain", "sulat"):
        for asp in ("PFV", "IPFV", "CTPL"):
            forms = _VERB_FORMS[lemma]
            if "DV" not in forms:
                continue
            verb = forms["DV"][asp]
            for nom in _NOM_NPS[:2]:
                for gen in _GEN_NPS[:2]:
                    _add(out, f"{verb} {gen} {nom}",
                         "voice/aspect: DV-transitive",
                         "parse")

    # IV
    for lemma in ("sulat", "tapon"):
        for asp in ("PFV", "IPFV", "CTPL"):
            forms = _VERB_FORMS[lemma]
            if "IV" not in forms:
                continue
            verb = forms["IV"][asp]
            for nom in _NOM_NPS[:2]:
                for gen in _GEN_NPS[:2]:
                    _add(out, f"{verb} {gen} {nom}",
                         "voice/aspect: IV-transitive",
                         "parse")

    return out


def _negation_corpus() -> list[dict[str, Any]]:
    """§7.2: negation composition with hindi (declarative NEG)."""
    out: list[dict[str, Any]] = []
    for lemma in ("kain", "bili", "basa"):
        for asp in ("PFV", "IPFV"):
            verb = _VERB_FORMS[lemma]["AV"][asp]
            for nom in _NOM_NPS[:3]:
                _add(out, f"hindi {verb} {nom}",
                     "negation: hindi declarative",
                     "parse")
            verb_ov = _VERB_FORMS[lemma]["OV"][asp]
            for nom, gen in zip(_NOM_NPS[:3], _GEN_NPS[:3]):
                _add(out, f"hindi {verb_ov} {gen} {nom}",
                     "negation: hindi + transitive",
                     "parse")
    # huwag (imperative NEG)
    for lemma in ("kain", "basa"):
        verb = _VERB_FORMS[lemma]["AV"]["PFV"]
        for nom in _NOM_NPS[:2]:
            _add(out, f"huwag {verb} {nom}",
                 "negation: huwag imperative",
                 "parse")
    return out


def _clitic_corpus() -> list[dict[str, Any]]:
    """§7.3: Wackernagel clitic placement — pronominal SUBJ /
    OBJ in clitic position; aspectual ``na`` / ``pa`` / ``ba``."""
    out: list[dict[str, Any]] = []
    # AV transitive with clitic SUBJ
    for lemma in ("kain", "bili"):
        for asp in ("PFV", "IPFV"):
            verb = _VERB_FORMS[lemma]["AV"][asp]
            for pron in _PRON_NOM[:4]:
                for gen in _GEN_NPS[:2]:
                    _add(out, f"{verb} {pron} {gen}",
                         "clitic: pron-NOM as SUBJ",
                         "parse")

    # OV transitive with clitic OBJ (ng-marked agent)
    for lemma in ("kain", "basa"):
        for asp in ("PFV", "IPFV"):
            verb = _VERB_FORMS[lemma]["OV"][asp]
            for pron in _PRON_GEN[:4]:
                for nom in _NOM_NPS[:2]:
                    _add(out, f"{verb} {pron} {nom}",
                         "clitic: pron-GEN as OBJ",
                         "parse")

    # Adverbial enclitics
    for lemma in ("kain", "basa"):
        verb = _VERB_FORMS[lemma]["OV"]["PFV"]
        for adv in ("na", "pa", "ba"):
            for nom in _NOM_NPS[:2]:
                _add(out, f"{verb} {adv} {_GEN_NPS[0]} {nom}",
                     f"clitic: adv enclitic {adv}",
                     "parse")

    # Combined pron + adv
    for verb in (_VERB_FORMS["kain"]["OV"]["PFV"],):
        for adv in ("na", "ba"):
            for pron, nom in zip(_PRON_GEN[:3], _NOM_NPS[:3]):
                _add(out, f"{verb} {pron} {adv} {nom}",
                     "clitic: cluster pron + adv",
                     "parse")

    # Phase 5e Commit 20: kita clitic fusion (1sg-GEN actor +
    # 2sg-NOM SUBJ in a single token). Bare frames across OV / DV
    # / IV / pa-OV; with-PATIENT frames for 3-arg ditransitives
    # and causatives; negation; adv enclitic interaction.
    _add(out, "kinain kita",
         "clitic: kita fusion (OV bare)",
         "parse")
    _add(out, "binasahan kita",
         "clitic: kita fusion (DV bare)",
         "parse")
    _add(out, "ipinaggawa kita",
         "clitic: kita fusion (IV-BEN bare)",
         "parse")
    _add(out, "pinakain kita",
         "clitic: kita fusion (pa-OV bare; CAUSER 1sg / CAUSEE 2sg)",
         "parse")
    _add(out, "sinulatan kita ng liham",
         "clitic: kita fusion (DV 3-arg with PATIENT)",
         "parse")
    _add(out, "ipinaggawa kita ng silya",
         "clitic: kita fusion (IV-BEN 3-arg with PATIENT)",
         "parse")
    _add(out, "pinakain kita ng kanin",
         "clitic: kita fusion (pa-OV 3-arg with PATIENT)",
         "parse")
    _add(out, "hindi kita kinain",
         "clitic: kita fusion + NEG (kita hoisted to post-V cluster)",
         "parse")
    _add(out, "kinain na kita",
         "clitic: kita fusion + adv enclitic (na ALREADY)",
         "parse")

    # Phase 5e Commit 21: SOC mood (hortative) with `tayo`
    # 1pl-INCL pivot. The bare mag- + base form (no redup, no
    # realis) emits MOOD=SOC; `tayo` as the SUBJ gives the
    # canonical "let's X" reading. Intransitive + transitive
    # shapes; SOC composes with adv enclitics and DAT adjuncts.
    _add(out, "magsayaw tayo",
         "clitic: SOC hortative (intransitive)",
         "parse")
    _add(out, "magkanta tayo",
         "clitic: SOC hortative (intransitive)",
         "parse")
    _add(out, "magpasyal tayo",
         "clitic: SOC hortative (intransitive)",
         "parse")
    _add(out, "magkape tayo",
         "clitic: SOC hortative (canonical denominal mag-NOUN)",
         "parse")
    _add(out, "maglinis tayo ng kuwarto",
         "clitic: SOC hortative (transitive with overt OBJ)",
         "parse")
    _add(out, "maglaba tayo ng damit",
         "clitic: SOC hortative (transitive)",
         "parse")
    _add(out, "magsulat tayo ng liham",
         "clitic: SOC hortative (transitive)",
         "parse")
    _add(out, "magsayaw tayo na",
         "clitic: SOC hortative + adv enclitic (na ALREADY)",
         "parse")
    _add(out, "magsayaw tayo sa kuwarto",
         "clitic: SOC hortative + DAT adjunct",
         "parse")

    return out


def _ay_inversion_corpus() -> list[dict[str, Any]]:
    """§7.4: ay-inversion. Pivot SUBJ fronting (Phase 4 §7.4) plus
    pa-causative actor-fronting (Phase 5e Commit 1)."""
    out: list[dict[str, Any]] = []
    for lemma in ("kain", "bili", "basa"):
        for asp in ("PFV", "IPFV"):
            verb = _VERB_FORMS[lemma]["AV"][asp]
            for nom in _NOM_NPS[:3]:
                _add(out, f"{nom} ay {verb}",
                     "ay-inversion: SUBJ-fronted intransitive",
                     "parse")
                for gen in _GEN_NPS[:2]:
                    _add(out, f"{nom} ay {verb} {gen}",
                         "ay-inversion: SUBJ-fronted transitive",
                         "parse")
    # Negation under ay
    for nom in _NOM_NPS[:3]:
        _add(out, f"{nom} ay hindi {_VERB_FORMS['kain']['AV']['PFV']}",
             "ay-inversion: with NEG",
             "parse")

    # Phase 5e Commit 1: pa-OV / pa-DV (CAUS=DIRECT) actor-fronting.
    # The fronted GEN-NP is the CAUSER; the inner SUBJ pivot
    # (CAUSEE for pa-OV, LOCATION/RECIPIENT for pa-DV) stays overt.
    for caus_form in ("pinakain", "pinabasa", "pinainom"):
        _add(out, f"ng nanay ay {caus_form} ang bata",
             f"ay-inversion: pa-OV actor-fronting ({caus_form})",
             "parse")
    # 3-arg pa-OV with overt PATIENT.
    _add(out, "ng nanay ay pinakain ang bata ng kanin",
         "ay-inversion: 3-arg pa-OV actor-fronting",
         "parse")
    # pa-DV (pa-...-an) actor-fronting.
    for dv_form in ("pinakainan", "pinabasahan", "pinainuman"):
        _add(out, f"ng nanay ay {dv_form} ang bata",
             f"ay-inversion: pa-DV actor-fronting ({dv_form})",
             "parse")
    # Inner negation under pa-causative actor-fronting.
    _add(out, "ng nanay ay hindi pinakain ang bata",
         "ay-inversion: pa-OV actor-fronting + NEG",
         "parse")

    # Phase 5e Commit 2: multi-GEN-NP ay-fronting. Fronts one of
    # the two GEN-NPs in a Phase 5b 3-arg multi-GEN frame; the
    # other GEN-NP is retained in the inner clause along with the
    # NOM pivot.
    # IV 3-arg with OBJ-AGENT extracted (PATIENT retained).
    _add(out, "ng nanay ay ipinaggawa ang kapatid ng silya",
         "ay-inversion: IV-BEN 3-arg AGENT-fronted",
         "parse")
    _add(out, "ng nanay ay ipinambili ang pera ng isda",
         "ay-inversion: IV-INSTR 3-arg AGENT-fronted",
         "parse")
    _add(out, "ng bata ay ikinasulat ang gutom ng isda",
         "ay-inversion: IV-REASON 3-arg AGENT-fronted",
         "parse")
    # IV 3-arg with OBJ-PATIENT extracted (AGENT retained).
    _add(out, "ng silya ay ipinaggawa ang kapatid ng nanay",
         "ay-inversion: IV-BEN 3-arg PATIENT-fronted",
         "parse")
    _add(out, "ng isda ay ipinambili ang pera ng nanay",
         "ay-inversion: IV-INSTR 3-arg PATIENT-fronted",
         "parse")
    # pa-OV-direct 3-arg with OBJ-PATIENT extracted (CAUSER retained).
    _add(out, "ng kanin ay pinakain ng nanay ang bata",
         "ay-inversion: pa-OV 3-arg PATIENT-fronted",
         "parse")
    _add(out, "ng libro ay pinabasa ng nanay ang bata",
         "ay-inversion: pa-OV 3-arg PATIENT-fronted (basa)",
         "parse")
    # Negation under multi-GEN ay-fronting.
    _add(out, "ng nanay ay hindi ipinaggawa ang kapatid ng silya",
         "ay-inversion: IV-BEN 3-arg AGENT-fronted + NEG",
         "parse")

    # Phase 5e Commit 3: AdvP / PP ay-fronting. Lifts the §7.4
    # "Out-of-scope" item that required a categorial-inventory
    # expansion (ADV / PREP POS, AdvP / PP non-terminals).
    # Temporal AdvP fronting.
    for adv in ("kahapon", "ngayon", "bukas", "mamaya"):
        _add(out, f"{adv} ay tumakbo si Maria",
             f"ay-inversion: AdvP fronted ({adv})",
             "parse")
    # AdvP with negated inner clause.
    _add(out, "kahapon ay hindi tumakbo si Maria",
         "ay-inversion: AdvP fronted + NEG",
         "parse")
    # AdvP with transitive inner.
    _add(out, "kahapon ay kumain ang aso ng isda",
         "ay-inversion: AdvP fronted + transitive inner",
         "parse")
    # PP fronting: para / tungkol / mula / dahil.
    _add(out, "para sa bata ay binili niya ang libro",
         "ay-inversion: PP fronted (para)",
         "parse")
    _add(out, "tungkol sa nanay ay sumulat ang bata",
         "ay-inversion: PP fronted (tungkol)",
         "parse")
    _add(out, "mula sa bahay ay tumakbo si Maria",
         "ay-inversion: PP fronted (mula)",
         "parse")
    _add(out, "dahil sa gutom ay kumain ang bata",
         "ay-inversion: PP fronted (dahil)",
         "parse")
    return out


def _relativization_corpus() -> list[dict[str, Any]]:
    """§7.5: SUBJ-only relativization; both `na` and `-ng` linker
    variants."""
    out: list[dict[str, Any]] = []
    # Vowel-final hosts: -ng linker glued: bata-ng kumain
    for matrix_v in ("tumakbo", "natulog"):
        for rc_lemma in ("kain", "bili", "basa"):
            rc_verb = _VERB_FORMS[rc_lemma]["AV"]["PFV"]
            for head in ("bata", "babae", "lalaki", "ina"):
                for gen in _GEN_NPS[:2]:
                    _add(out, f"{matrix_v} ang {head}ng {rc_verb} {gen}",
                         "relativization: -ng linker, AV RC",
                         "parse")
    # Consonant-final hosts: standalone na linker (libro)
    for matrix_v in ("tumakbo",):
        for rc_lemma in ("basa", "kain"):
            rc_verb = _VERB_FORMS[rc_lemma]["OV"]["PFV"]
            for gen in _GEN_NPS[:2]:
                _add(out, f"{matrix_v} ang libro na {rc_verb} {gen}",
                     "relativization: na linker, OV RC",
                     "parse")
    # OBJ-relativization is rejected (SUBJ-only restriction). The
    # parser does still emit fragments for the partial NP / RC
    # spans, so the expected outcome is ``fragment`` rather than
    # ``fail``.
    for rc_verb in ("kinain", "binili"):
        _add(out, f"tumakbo ang batang {rc_verb} ang isda",
             "relativization: OBJ-rel rejected (SUBJ-only)",
             "fragment",
             notes="Tagalog SUBJ-only restriction; full parse fails, sub-spans surface as fragments")

    # Phase 5e Commit 4: multi-pronoun RC composition. Phase 5d
    # Commit 10's `_is_post_embedded_v_pron` Wackernagel exception
    # plus existing relativization compose to handle a matrix-
    # cluster PRON and an embedded RC-actor PRON in one sentence.
    for matrix_pron, rc_pron in [
        ("ko", "niya"),    # 1sg-GEN matrix + 3sg-GEN RC
        ("mo", "niya"),    # 2sg-GEN matrix + 3sg-GEN RC
        ("niya", "ko"),    # 3sg-GEN matrix + 1sg-GEN RC
    ]:
        _add(out, f"nakita {matrix_pron} ang batang kinain {rc_pron}",
             "relativization: multi-pronoun RC (matrix + embedded)",
             "parse")
    # Inner-NEG inside the RC.
    _add(out, "nakita ko ang batang hindi kinain niya",
         "relativization: multi-pronoun RC + inner NEG",
         "parse")

    # Phase 5e Commit 5: headless / free relatives. ``ang/ng/sa`` +
    # S_GAP forms an NP without an overt head noun; the headless
    # head's PRED is 'PRO' and the gapped clause sits in ADJ.
    _add(out, "tumakbo ang tumakbo",
         "relativization: headless RC (AV-INTR matrix + AV-INTR RC)",
         "parse")
    _add(out, "tumakbo ang kumain ng isda",
         "relativization: headless RC (AV-tr RC)",
         "parse")
    _add(out, "tumakbo ang kinain ng aso",
         "relativization: headless RC (OV-tr RC, patient pivot)",
         "parse")
    _add(out, "nakita ko ang tumakbo",
         "relativization: headless RC in OBJ position",
         "parse")
    _add(out, "tumakbo ang hindi kumain ng isda",
         "relativization: headless RC + inner NEG",
         "parse")

    # Phase 5e Commit 6: ``na`` linker disambiguation after PRON.
    # The PRON ``ko`` / ``mo`` / ``niya`` is the NP-internal
    # possessor of the head NOUN; the standalone ``na`` is the
    # linker introducing the RC, not the 2P aspectual clitic.
    _add(out, "tumakbo ang bata ko na kumain",
         "relativization: post-poss-PRON na linker (1sg)",
         "parse")
    _add(out, "tumakbo ang bata mo na kumain",
         "relativization: post-poss-PRON na linker (2sg)",
         "parse")
    _add(out, "tumakbo ang bata niya na kumain",
         "relativization: post-poss-PRON na linker (3sg)",
         "parse")
    _add(out, "tumakbo ang bata ko na kumain ng isda",
         "relativization: post-poss-PRON na linker + transitive RC",
         "parse")
    _add(out, "tumakbo ang bata ko na kinain ng aso",
         "relativization: post-poss-PRON na linker + OV RC",
         "parse")
    _add(out, "tumakbo ang bata ko na hindi kumain",
         "relativization: post-poss-PRON na linker + NEG-skip",
         "parse")

    # Phase 5e Commit 18: possessive-linker RC with consonant-final
    # PRON. The four consonant-final GEN pronouns (``natin`` /
    # ``namin`` / ``ninyo`` / ``nila``) cannot fuse with the bound
    # ``-ng`` linker; they take the standalone ``na`` linker
    # instead. The wrap rule's dual binding (POSS = OBJ-AGENT) is
    # the same as Phase 5d Commit 6's ``-ng`` form. Vowel-final
    # PRON + standalone ``na`` (``aklat ko na kinain``) also lifts
    # via the same LINK=NA branch.
    for pron in ("namin", "natin", "ninyo", "nila"):
        _add(out, f"lumakad ang bata {pron} na binasa",
             "relativization: poss-linker RC, consonant-final PRON (na)",
             "parse")
    _add(out, "kumain ang bata ng libro namin na binasa",
         "relativization: poss-linker RC in OBJ position (consonant-final PRON)",
         "parse")
    _add(out, "lumakad ang bata namin na hindi binasa",
         "relativization: poss-linker RC + inner NEG (consonant-final PRON)",
         "parse")
    # Vowel-final PRON + standalone ``na`` (alongside the existing
    # fused ``-ng`` form).
    for pron in ("ko", "mo", "niya"):
        _add(out, f"lumakad ang bata {pron} na kinain",
             "relativization: poss-linker RC, vowel-final PRON + standalone na",
             "parse")
    # Consonant-final HEAD NP — the most-motivating surface, since
    # neither head nor PRON can take the bound ``-ng`` linker.
    _add(out, "lumakad ang kapatid namin na binasa",
         "relativization: poss-linker RC, consonant-final head + consonant-final PRON",
         "parse")
    # Non-AV voice variants — Phase 5d Commit 6 supports OV / DV / IV
    # via S_GAP_NA but only OV was exercised. Pin DV (``binasahan``)
    # and IV (``ipinaggawa`` bare; ``ipinagsulat`` with DAT adjunct).
    _add(out, "lumakad ang bata namin na binasahan",
         "relativization: poss-linker RC, DV variant (binasahan)",
         "parse")
    _add(out, "lumakad ang bata namin na ipinaggawa",
         "relativization: poss-linker RC, IV bare (ipinaggawa)",
         "parse")
    _add(out, "lumakad ang bata namin na ipinagsulat sa kapatid",
         "relativization: poss-linker RC, IV + DAT adjunct (ipinagsulat)",
         "parse")

    # Phase 5e Commit 19: possessive-linker RC with non-pronominal
    # possessor — common nouns (``ng batang binasa``) and proper
    # nouns (``ni Juan na binasa``). Same dual-binding shape as
    # Commit 18, generalized by widening the wrap rule's second
    # daughter from ``PRON[CASE=GEN]`` to ``NP[CASE=GEN]``.
    _add(out, "lumakad ang libro ng batang binasa",
         "relativization: poss-linker RC, common-noun possessor (NG)",
         "parse")
    _add(out, "lumakad ang libro ng asong kinain",
         "relativization: poss-linker RC, common-noun possessor (different head)",
         "parse")
    _add(out, "lumakad ang libro ni juan na binasa",
         "relativization: poss-linker RC, proper-noun possessor (NI)",
         "parse")
    _add(out, "lumakad ang libro ni maria na binasa",
         "relativization: poss-linker RC, proper-noun possessor (NI)",
         "parse")
    _add(out, "kumain ang aso ng libro ng batang binasa",
         "relativization: poss-linker RC, NOUN possessor in OBJ position",
         "parse")
    _add(out, "lumakad ang libro ng batang hindi binasa",
         "relativization: poss-linker RC + inner NEG (NOUN possessor)",
         "parse")
    _add(out, "lumakad ang libro ng batang ipinaggawa",
         "relativization: poss-linker RC, NOUN possessor + IV variant",
         "parse")
    return out


def _control_corpus() -> list[dict[str, Any]]:
    """§7.6: control verbs — psych, intransitive, transitive."""
    out: list[dict[str, Any]] = []
    # Psych: gusto, ayaw, kaya — GEN experiencer + complement
    for psych in ("gusto", "ayaw", "kaya"):
        for pron in ("ko", "mo", "niya", "namin", "nila"):
            for verb in ("kumain", "bumili", "natulog"):
                # vowel-final pronouns get -ng linker; CV-final get na
                pn_form = pron + "ng" if pron.endswith(
                    ("a", "e", "i", "o", "u")
                ) else pron + " na"
                _add(out, f"{psych} {pn_form} {verb}",
                     f"control: psych {psych}",
                     "parse")
            _add(out, f"{psych} {pron + 'ng' if pron.endswith(('a','e','i','o','u')) else pron + ' na'} kumain ng isda",
                 f"control: psych {psych} + transitive XCOMP",
                 "parse")

    # Intransitive: pumayag
    for nom in ("siya", "ako", "kami"):
        for verb in ("kumain", "tumakbo", "natulog"):
            pn_form = nom + "ng" if nom.endswith(
                ("a", "e", "i", "o", "u")
            ) else nom + " na"
            _add(out, f"pumayag {pn_form} {verb}",
                 "control: intransitive (pumayag)",
                 "parse")

    # Transitive OV: pinilit. Use the head-aware linker so
    # consonant-final NPs (``ang nanay``) use the standalone ``na``
    # rather than the (ungrammatical) ``nanayng``.
    for forcer in _GEN_NPS[:3]:
        for forcee in _NOM_NPS[:3]:
            _add(out, f"pinilit {forcer} {_linker_form(forcee)} kumain ng isda",
                 "control: transitive OV (pinilit)",
                 "parse")
    # Transitive DV: inutusan
    for orderer in _GEN_NPS[:2]:
        for orderee in ("si Maria", "si Juan"):
            _add(out, f"inutusan {orderer} {orderee} na umuwi",
                 "control: transitive DV (inutusan)",
                 "parse")

    # Negation under control: outer + inner
    for psych in ("gusto", "ayaw"):
        _add(out, f"hindi {psych} kong kumain",
             f"control: outer NEG + {psych}",
             "parse")
        _add(out, f"{psych} kong hindi kumain",
             f"control: inner NEG + {psych}",
             "parse")

    # Phase 5e Commit 8: control / raising composition pinning.
    # Existing Phase 5c §7.6 follow-on Commit 5 (raising at S level)
    # plus Phase 5d Commit 7 (raising at S_XCOMP level) compose
    # naturally; this adds explicit corpus coverage.
    # Control under raising — RAISING (linker form):
    _add(out, "mukhang gusto ng batang kumain",
         "control: control under mukha-raising (psych)",
         "parse")
    _add(out, "mukhang pumayag ang batang kumain",
         "control: control under mukha-raising (intrans)",
         "parse")
    _add(out, "bakang gusto ng batang kumain",
         "control: control under baka-raising (psych)",
         "parse")
    # Control under raising — RAISING_BARE (no linker):
    _add(out, "parang gusto ng batang kumain",
         "control: control under parang-raising (bare)",
         "parse")
    _add(out, "tila gusto ng batang kumain",
         "control: control under tila-raising (bare)",
         "parse")
    # TRANS control + raising in XCOMP:
    _add(out, "pinilit ng nanay ang batang mukhang umuwi",
         "control: TRANS + raising in XCOMP (mukha)",
         "parse")
    _add(out, "pinilit ng nanay ang batang parang umuwi",
         "control: TRANS + raising in XCOMP (parang)",
         "parse")
    # Negation composition:
    _add(out, "mukhang hindi gusto ng batang kumain",
         "control: control under raising + middle NEG",
         "parse")
    _add(out, "mukhang gusto ng batang hindi kumain",
         "control: control under raising + inner NEG",
         "parse")

    # Phase 5e Commit 9: nested-control composition with multi-arg
    # innermost. Phase 5c §7.6 Commit 3 nested-S_XCOMP rules
    # compose with Phase 5d Commit 8 (pa-OV under control) and
    # Commit 9 (IV multi-GEN under control); this adds explicit
    # corpus coverage.
    # Nested pa-OV under control:
    _add(out, "gusto kong pumayag na pakakainin ang bata",
         "control: nested pa-OV under control (psych+intrans)",
         "parse")
    _add(out, "gusto kong pumayag na pakakainin ang bata ng kanin",
         "control: nested 3-arg pa-OV under control",
         "parse")
    _add(out, "pumayag akong gustong pakakainin ang bata",
         "control: nested pa-OV under control (intrans+psych)",
         "parse")
    _add(out, "gusto kong gustong pakakainin ang bata",
         "control: nested pa-OV under psych+psych",
         "parse")
    # IV multi-GEN under nested control:
    _add(out, "gusto kong pumayag na ipaggagawa ang silya ng nanay",
         "control: nested IV-BEN 3-arg under control",
         "parse")
    _add(out, "gusto kong pumayag na ipaggagawa ang kapatid",
         "control: nested IV-BEN 2-arg under control",
         "parse")
    # Negation in nested compositions:
    _add(out, "gusto kong pumayag na hindi pakakainin ang bata",
         "control: nested pa-OV + innermost NEG",
         "parse")
    _add(out, "gusto kong hindi pumayag na pakakainin ang bata",
         "control: nested pa-OV + middle NEG",
         "parse")

    # Phase 5e Commit 10: 3-arg pa-DV (with overt PATIENT). New
    # lex profile + multi-GEN top-level rules + S_XCOMP rules
    # under control + S_GAP_OBJ_CAUSER / S_GAP_OBJ_PATIENT
    # extensions for ay-fronting.
    # Top-level 3-arg pa-DV across the three NP-order permutations:
    _add(out, "pinakainan ng nanay ng kanin ang bata",
         "causative: 3-arg pa-DV (GEN-GEN-NOM)",
         "parse")
    _add(out, "pinakainan ng nanay ang bata ng kanin",
         "causative: 3-arg pa-DV (GEN-NOM-GEN)",
         "parse")
    _add(out, "pinakainan ang bata ng nanay ng kanin",
         "causative: 3-arg pa-DV (NOM-GEN-GEN)",
         "parse")
    # Other anchor verbs:
    _add(out, "pinabasahan ng nanay ng libro ang bata",
         "causative: 3-arg pa-DV (basa)",
         "parse")
    # 3-arg pa-DV under control:
    _add(out, "gusto kong pakakainan ang bata ng kanin",
         "control: 3-arg pa-DV under psych control",
         "parse")
    _add(out, "pumayag akong pakakainan ang bata ng kanin",
         "control: 3-arg pa-DV under intrans control",
         "parse")
    # 3-arg pa-DV ay-fronting:
    _add(out, "ng nanay ay pinakainan ang bata ng kanin",
         "ay-inversion: 3-arg pa-DV CAUSER-fronted",
         "parse")
    _add(out, "ng kanin ay pinakainan ng nanay ang bata",
         "ay-inversion: 3-arg pa-DV PATIENT-fronted",
         "parse")

    # Phase 5e Commit 11: 3-arg plain DV (CAUS=NONE) ditransitives.
    # New intrinsic profile + sulat DV 3-arg lex entry + 3
    # multi-GEN-NP grammar rules.
    _add(out, "sinulatan ng nanay ng liham ang anak",
         "causative: 3-arg DV plain (GEN-GEN-NOM, sulat)",
         "parse")
    _add(out, "sinulatan ang anak ng nanay ng liham",
         "causative: 3-arg DV plain (NOM-GEN-GEN, sulat)",
         "parse")
    _add(out, "sinulatan ng nanay ang anak ng liham",
         "causative: 3-arg DV plain (GEN-NOM-GEN, sulat)",
         "parse")
    # IPFV aspect:
    _add(out, "sinusulatan ng nanay ng liham ang anak",
         "causative: 3-arg DV plain IPFV",
         "parse")

    # Phase 5e Commit 12: mag-...-an reciprocal / social.
    # New affix class with PFV / IPFV / CTPL cells; the lex's
    # MOOD=SOC discriminator distinguishes the reciprocal PRED
    # ("EAT-TOGETHER") from the plain AV reading ("EAT").
    _add(out, "nagkainan sila",
         "causative: mag-...-an reciprocal (kain PFV)",
         "parse")
    _add(out, "nagkakainan sila",
         "causative: mag-...-an reciprocal (kain IPFV)",
         "parse")
    _add(out, "magkakainan sila",
         "causative: mag-...-an reciprocal (kain CTPL)",
         "parse")
    _add(out, "nagbilihan sila",
         "causative: mag-...-an reciprocal (bili PFV)",
         "parse")
    _add(out, "hindi nagkainan sila",
         "causative: mag-...-an reciprocal + NEG",
         "parse")

    # Phase 5e Commit 14: AV mang- retain pattern. Per-base
    # affix class mang_retain admits the retain-consonant
    # variant alongside the default drop pattern. Both forms
    # parse to the same lex PRED (BUY <SUBJ>).
    _add(out, "nambili ang nanay",
         "voice/aspect: mang- retain (bili PFV)",
         "parse")
    _add(out, "nambibili ang nanay",
         "voice/aspect: mang- retain (bili IPFV)",
         "parse")
    _add(out, "mambibili ang nanay",
         "voice/aspect: mang- retain (bili CTPL)",
         "parse")
    return out


def _applicative_causative_corpus() -> list[dict[str, Any]]:
    """§7.7: ipag- benefactive applicative + pa-causatives."""
    out: list[dict[str, Any]] = []
    # ipag- benefactive
    for ben_form, ben_lemma in [
        ("ipinaggawa", "gawa"), ("ipinaggagawa", "gawa"), ("ipaggagawa", "gawa"),
        ("ipinagsulat", "sulat"), ("ipinagbili", "bili"),
    ]:
        for gen in _GEN_NPS[:3]:
            for nom in _NOM_NPS[:3]:
                _add(out, f"{ben_form} {gen} {nom}",
                     f"applicative: ipag- benefactive ({ben_lemma})",
                     "parse")
    # pa-...-in monoclausal causative OV
    for caus_form, caus_lemma in [
        ("pinakain", "kain"), ("pinakakain", "kain"), ("pakakainin", "kain"),
        ("pinabasa", "basa"), ("pinainom", "inom"),
    ]:
        for gen in _GEN_NPS[:3]:
            for nom in _NOM_NPS[:3]:
                _add(out, f"{caus_form} {gen} {nom}",
                     f"causative: pa-...-in OV monoclausal ({caus_lemma})",
                     "parse")
    # magpa- biclausal causative AV
    for caus_form, caus_lemma in [
        ("nagpakain", "kain"), ("nagpapakain", "kain"), ("magpapakain", "kain"),
        ("nagpabasa", "basa"), ("nagpainom", "inom"),
    ]:
        for nom in _NOM_NPS[:3]:
            _add(out, f"{caus_form} {nom} na kumain",
                 f"causative: magpa- AV biclausal ({caus_lemma})",
                 "parse")
            _add(out, f"{caus_form} {nom} na kumain ng isda",
                 "causative: magpa- AV biclausal + transitive XCOMP",
                 "parse")
    # ipang- instrumental applicative (Phase 5c §7.7 follow-on
    # Commit 4 lifted the deferral via the new ``nasal_assim_prefix``
    # sandhi op).
    for s in ("ipinambili ng titser ang panulat",):
        _add(out, s, "applicative: ipang- (instrumental, IV-INSTR)", "parse")

    # Phase 5e Commit 24: IV-REASON CTPL "short" form. The new
    # paradigm cell makes ``ikakain`` analyse as IV-REASON CTPL
    # alongside its existing IV-CONVEY CTPL reading; ``ikasulat``
    # gets a new IV-REASON CTPL surface (distinct from the IV-
    # CONVEY ``isusulat``).
    _add(out, "ikakain ko ang isda",
         "applicative: ika- (REASON, IV-REASON CTPL short form)",
         "parse")
    _add(out, "ikasulat ko ang liham",
         "applicative: ika- (REASON, IV-REASON CTPL short form for sulat)",
         "parse")
    _add(out, "ikakakain ko ang isda",
         "applicative: ika- (REASON, IV-REASON CTPL long form, regression)",
         "parse")
    return out


def _demonstrative_possessive_corpus() -> list[dict[str, Any]]:
    """§7.8: demonstratives, possessives, quantifier float."""
    out: list[dict[str, Any]] = []
    # Standalone demonstratives
    for verb in ("kumain", "tumakbo", "natulog"):
        for dem in ("ito", "iyan", "iyon"):
            _add(out, f"{verb} {dem}",
                 "demonstrative: standalone NOM",
                 "parse")
    # Demonstrative as OBJ (GEN)
    for verb in ("kumain", "bumasa"):
        for dem_g in ("nito", "niyan", "niyon"):
            for nom in _NOM_NPS[:2]:
                _add(out, f"{verb} {nom} {dem_g}",
                     "demonstrative: GEN demonstrative as OBJ",
                     "parse")
    # Phase 5e Commit 16: pre-modifier demonstrative with linker
    # (``itong bata`` "this child"). The dem precedes the head N
    # via the linker — bound ``-ng`` on PROX (vowel-final dem),
    # standalone ``na`` on MED / DIST (consonant-final dem).
    # Three cases × three deixis × representative bases.
    # PROX (bound ``-ng``).
    for verb in ("kumain", "tumakbo", "natulog"):
        for dem_n, n in (("itong", "bata"), ("itong", "babae")):
            _add(out, f"{verb} {dem_n} {n}",
                 "demonstrative: pre-modifier NOM PROX (-ng linker)",
                 "parse")
    # MED / DIST (standalone ``na``).
    for verb in ("kumain", "tumakbo"):
        for dem in ("iyan", "iyon"):
            _add(out, f"{verb} {dem} na bata",
                 f"demonstrative: pre-modifier NOM "
                 f"{'MED' if dem == 'iyan' else 'DIST'} (na linker)",
                 "parse")
    # GEN pre-mod (OV — pre-mod dem is OBJ-AGENT).
    _add(out, "kinain nitong bata ang isda",
         "demonstrative: pre-modifier GEN PROX (-ng linker)",
         "parse")
    _add(out, "kinain niyon na bata ang isda",
         "demonstrative: pre-modifier GEN DIST (na linker)",
         "parse")
    # Pre + post stacking on same N (R&B 1986 examples).
    _add(out, "kumain itong batang ito",
         "demonstrative: pre + post-mod stacking",
         "parse")
    # Phase 5e Commit 17: dem on a relativized head. The
    # post-mod-dem rule (Phase 5d Commit 3) and the §7.5 RC rule
    # already compose; this commit lifted the latent disambiguator
    # bug that prevented the standalone ``na`` from staying in
    # place between the dem and the RC. NOM-headed dem-on-RC.
    for verb in ("tumakbo", "natulog"):
        for dem in ("ito", "iyan", "iyon"):
            _add(out, f"{verb} ang batang {dem} na kumain",
                 f"demonstrative: post-mod {dem} on RC'd head "
                 f"({'PROX' if dem == 'ito' else 'MED' if dem == 'iyan' else 'DIST'})",
                 "parse")
    _add(out, "tumakbo ang batang ito na kumain ng isda",
         "demonstrative: post-mod dem on RC'd head, transitive RC",
         "parse")
    _add(out, "tumakbo ang lalaki na ito na kumain",
         "demonstrative: post-mod (na linker) on RC'd head",
         "parse")
    # GEN-headed (in OV-actor position).
    _add(out, "kinain ng batang nito na kumain ang isda",
         "demonstrative: GEN post-mod dem on RC'd OV-actor head",
         "parse")
    # Pre-mod + RC (Phase 5e Commit 16 + Phase 4 §7.5; pin in corpus).
    _add(out, "tumakbo itong batang kumain",
         "demonstrative: pre-mod + RC composition",
         "parse")
    # Possessive: ng-NP modifier
    for verb in ("kumain", "bumili"):
        for nom in _NOM_NPS[:3]:
            for gen_owner in ("ng nanay", "ng bata", "ng lalaki"):
                _add(out, f"{verb} {nom} ng isda {gen_owner}",
                     "possessive: ng-NP modifier on OBJ",
                     "parse")
    # Quantifier float
    for verb in ("kumain", "tumakbo"):
        for nom in _NOM_NPS[:3]:
            for q in ("lahat", "iba"):
                _add(out, f"{verb} {nom} {q}",
                     f"quantifier: floated {q}",
                     "parse")
    return out


def _robustness_corpus() -> list[dict[str, Any]]:
    """§7.9: failure cases that should produce fragments."""
    out: list[dict[str, Any]] = []
    # Incomplete NP
    _add(out, "kumain ng aso ang", "robustness: incomplete NP", "fragment")
    # Mid-sentence garbage: xyzqwerty is stripped as _UNK, leaving
    # ``kumain ng aso`` — no NOM-NP, so no full parse, but ng-aso
    # fragments out.
    _add(out, "kumain xyzqwerty ng aso", "robustness: garbage word",
         "fragment",
         notes="xyzqwerty stripped, but residue lacks NOM-NP")
    # No verb
    _add(out, "aso ang isda", "robustness: no verb", "fail",
         notes="no V → no rule predictions; no fragments either")
    # Half-built clause: ng with no following noun → no completed
    # NP rule; no fragments either.
    _add(out, "kumain ng", "robustness: incomplete GEN-NP", "fail",
         notes="ng without N produces no completed NP states")
    return out


def _classic_corpus() -> list[dict[str, Any]]:
    """Hand-authored "classic" Tagalog example sentences from the
    literature. Format: (text, construction, expected, source).

    The Ramos & Goulet 1981 sentences were mined from
    ``data/tgl/dictionaries/intermediate-tagalog-...txt`` (the
    OCR'd companion text of the bundled PDF) by filtering
    candidates whose vocabulary is fully in the seed lexicon.
    Page numbers are omitted — the .txt loses page boundaries in
    OCR. Future enrichment can hand-correlate citations to the
    physical pages."""
    return [
        {"text": "Kumain ang aso ng isda.",
         "construction": "classic: AV transitive (Kroeger)",
         "expected": "parse",
         "source": "Kroeger 1993 §1"},
        {"text": "Kinain ng aso ang isda.",
         "construction": "classic: OV transitive (Kroeger)",
         "expected": "parse",
         "source": "Kroeger 1993 §1"},
        {"text": "Sumulat si Juan kay Maria.",
         "construction": "classic: AV with DAT recipient",
         "expected": "parse",
         "source": "Schachter & Otanes 1972"},
        {"text": "Sinulatan ni Juan si Maria.",
         "construction": "classic: DV — Maria=pivot",
         "expected": "parse",
         "source": "Schachter & Otanes 1972"},
        {"text": "Isinulat ni Juan ang liham.",
         "construction": "classic: IV — liham=pivot",
         "expected": "parse",
         "source": "Schachter & Otanes 1972"},
        {"text": "Gusto kong kumain ng isda.",
         "construction": "classic: psych control (Kroeger)",
         "expected": "parse",
         "source": "Kroeger 1993 §6"},
        {"text": "Pumayag siyang kumain.",
         "construction": "classic: intransitive control",
         "expected": "parse",
         "source": "Schachter & Otanes 1972"},
        {"text": "Pinakain ng nanay ang bata.",
         "construction": "classic: monoclausal causative",
         "expected": "parse",
         "source": "Schachter & Otanes 1972 §5.34"},
        {"text": "Si Maria ay kumain.",
         "construction": "classic: ay-inversion",
         "expected": "parse",
         "source": "Schachter & Otanes 1972"},
        {"text": "Tumakbo ang batang kumain.",
         "construction": "classic: relativization",
         "expected": "parse",
         "source": "Kroeger 1993 §1"},
        {"text": "Kumain na ang aso.",
         "construction": "classic: aspectual na",
         "expected": "parse",
         "source": "Schachter & Otanes 1972 §6.7"},
        {"text": "Hindi kumain ang aso.",
         "construction": "classic: declarative negation",
         "expected": "parse",
         "source": "Schachter & Otanes 1972"},
        # === Ramos & Goulet 1981, Intermediate Tagalog =============
        # Sentences mined from the OCR'd companion .txt by filtering
        # for fully-seed-vocabulary candidates that the Phase 4
        # grammar parses successfully. Source citation is the book
        # as a whole; page-level cross-reference deferred.
        {"text": "Aalis na ako.",
         "construction": "rg: AV-CTPL with na-clitic",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Hindi ka nakita ng kaibigan mo.",
         "construction": "rg: NEG + OV (kita)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Bumili siya ng bahay.",
         "construction": "rg: AV transitive (bili)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Kumain ka na ba?",
         "construction": "rg: question with adv enclitics na/ba",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Dumating na siya.",
         "construction": "rg: AV-PFV (dating) with na",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Kumakanta siya.",
         "construction": "rg: AV-IPFV (kanta)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Nauhaw ang aso.",
         "construction": "rg: AV-PFV NVOL (uhaw)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Nagdaan na ba ang bus?",
         "construction": "rg: question with na/ba (daan)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Kumain na ako.",
         "construction": "rg: aspectual na",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Umabot ka ng kanin.",
         "construction": "rg: AV transitive imperative-like (abot)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Yayaman siya.",
         "construction": "rg: AV-CTPL (yaman)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Umiyak ang bata.",
         "construction": "rg: AV intransitive (iyak)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Hindi umiiyak ang bata.",
         "construction": "rg: NEG + AV-IPFV intransitive",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Siya ay tumakbo.",
         "construction": "rg: ay-inversion (takbo)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Pumunta ka na.",
         "construction": "rg: AV-PFV imperative-like (punta)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Pupunta ka ba?",
         "construction": "rg: AV-CTPL question (punta)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Umalis siya.",
         "construction": "rg: AV intransitive (alis)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Dumating siya.",
         "construction": "rg: AV-PFV (dating)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Hinuli niya ang manok.",
         "construction": "rg: OV-PFV (huli) + niya",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
        {"text": "Nakita niya ang manok.",
         "construction": "rg: OV-PFV NVOL (kita)",
         "expected": "parse",
         "source": "Ramos & Goulet 1981"},
    ]


def _comparative_corpus() -> list[dict[str, Any]]:
    """Phase 5e Commit 26: comparative ``parang`` (``parang + N
    + ang-NP``, "X is like Y"). Distinct from the evidential
    ``parang + clause`` reading (Phase 5d Commit 1)."""
    out: list[dict[str, Any]] = []
    for std, comparee in [
        ("aso", "ang bata"),
        ("bata", "ang nanay"),
        ("nanay", "ang bata"),
        ("aso", "si Juan"),
        ("aso", "ang isda"),
    ]:
        _add(out, f"parang {std} {comparee}",
             "comparative: parang + N + ang-NP",
             "parse")
    # NEG composition
    _add(out, "hindi parang aso ang bata",
         "comparative: parang + N + ang-NP, NEG",
         "parse")
    # Numeral-modified standard
    _add(out, "parang isang aso ang bata",
         "comparative: parang + isang + N + ang-NP",
         "parse")
    return out


def _cardinal_corpus() -> list[dict[str, Any]]:
    """Phase 5f Commit 1: native cardinal NP-internal modifier (1-10).

    Cardinal + linker + N. Vowel-final cardinals (isa, dalawa,
    tatlo, lima, pito, walo, sampu) take the bound ``-ng`` linker;
    consonant-final ones (apat, anim, siyam) take the standalone
    ``na``.
    """
    out: list[dict[str, Any]] = []
    cards = [
        "isang", "dalawang", "tatlong", "apat na", "limang",
        "anim na", "pitong", "walong", "siyam na", "sampung",
    ]
    for surface in cards:
        _add(out, f"kumain ako ng {surface} isda",
             "cardinal: NUM + linker + N as OBJ", "parse")
    for surface in ("isang", "dalawang", "apat na", "anim na"):
        _add(out, f"kumakanta ang {surface} bata",
             "cardinal: NUM + linker + N as SUBJ", "parse")
    _add(out, "tumakbo ang sampung aso",
         "cardinal: NUM + linker + N as SUBJ", "parse")
    _add(out, "pumunta ako sa tatlong kuwarto",
         "cardinal: NUM + linker + N as DAT adjunct", "parse")
    _add(out, "pumunta ako sa apat na bahay",
         "cardinal: NUM + linker + N as DAT adjunct", "parse")
    # Phase 5f Commit 2: Spanish-borrowed cardinals 1-10. Same
    # syntactic distribution as native; sweep across all 10 in OBJ
    # plus a couple of representative SUBJ / parang fixtures.
    spanish = [
        "unong", "dos na", "tres na", "kuwatrong", "singkong",
        "sais na", "siyeteng", "otsong", "nuwebeng", "dies na",
    ]
    for surface in spanish:
        _add(out, f"kumain ako ng {surface} isda",
             "cardinal-spanish: NUM + linker + N as OBJ", "parse")
    _add(out, "kumakanta ang dos na bata",
         "cardinal-spanish: NUM + linker + N as SUBJ", "parse")
    _add(out, "tumakbo ang sais na aso",
         "cardinal-spanish: NUM + linker + N as SUBJ", "parse")
    _add(out, "parang dos na aso ang bata",
         "cardinal-spanish: parang + Spanish cardinal + N + ang-NP",
         "parse")
    # Phase 5f Commit 3: compound cardinals 11-1000. Hand-authored
    # single-token forms; same syntactic distribution as simple
    # cardinals.
    compounds = [
        "labingisang", "labindalawang", "labintatlong",
        "labingapat na", "labinlimang", "labinganim na",
        "labimpitong", "labingwalong", "labinsiyam na",
        "dalawampung", "tatlumpung", "apatnapung", "limampung",
        "animnapung", "pitumpung", "walumpung", "siyamnapung",
        "sandaan na", "sanlibong",
    ]
    for surface in compounds:
        _add(out, f"kumain ako ng {surface} isda",
             "cardinal-compound: NUM + linker + N as OBJ", "parse")
    _add(out, "kumakanta ang dalawampung bata",
         "cardinal-compound: NUM + linker + N as SUBJ", "parse")
    _add(out, "tumakbo ang sandaan na aso",
         "cardinal-compound: NUM + linker + N as SUBJ", "parse")
    _add(out, "pumunta ako sa sanlibong kuwarto",
         "cardinal-compound: NUM + linker + N as DAT adjunct", "parse")
    _add(out, "parang dalawampung aso ang bata",
         "cardinal-compound: parang + compound cardinal + N + ang-NP",
         "parse")
    _add(out, "parang sandaan na aso ang bata",
         "cardinal-compound: parang + compound cardinal + N + ang-NP",
         "parse")
    # Phase 5f Commit 4: predicative cardinals — NUM as matrix
    # predicate with NOM-NP pivot.
    _add(out, "dalawa sila",
         "cardinal-predicative: cardinal + PRON-clitic NOM SUBJ", "parse")
    _add(out, "lima kami",
         "cardinal-predicative: cardinal + PRON-clitic NOM SUBJ", "parse")
    _add(out, "tatlo tayo",
         "cardinal-predicative: cardinal + PRON-clitic NOM SUBJ", "parse")
    _add(out, "tatlo ang anak ko",
         "cardinal-predicative: cardinal + NOM-NP SUBJ with possessor",
         "parse")
    _add(out, "lima ang isda",
         "cardinal-predicative: cardinal + NOM-NP SUBJ", "parse")
    _add(out, "isa ang bata",
         "cardinal-predicative: cardinal NUM=SG + NOM-NP SUBJ", "parse")
    _add(out, "dalawampu ang bata",
         "cardinal-predicative: compound cardinal + NOM-NP SUBJ",
         "parse")
    _add(out, "sandaan ang aklat",
         "cardinal-predicative: compound cardinal + NOM-NP SUBJ",
         "parse")
    _add(out, "dos sila",
         "cardinal-predicative: Spanish cardinal + PRON-clitic SUBJ",
         "parse")
    _add(out, "singko ang isda",
         "cardinal-predicative: Spanish cardinal + NOM-NP SUBJ",
         "parse")
    _add(out, "hindi tatlo ang anak ko",
         "cardinal-predicative: NEG composition with predicative cardinal",
         "parse")
    # Phase 5f Commit 5: maka- multiplicative adverbials.
    maka_cards = [
        ("makaisa",   "1"),
        ("makalawa",  "2"),
        ("makatlo",   "3"),
        ("makaapat",  "4"),
        ("makalima",  "5"),
        ("makaanim",  "6"),
        ("makapito",  "7"),
        ("makawalo",  "8"),
        ("makasiyam", "9"),
        ("makasampu", "10"),
    ]
    for surface, _ in maka_cards:
        _add(out, f"tumakbo ako {surface}",
             "cardinal-multiplicative: maka-cardinal as clause-final FREQUENCY adjunct",
             "parse")
    _add(out, "kumain ang bata makatlo",
         "cardinal-multiplicative: maka-cardinal with full NOM-NP SUBJ",
         "parse")
    _add(out, "hindi tumakbo si juan makalawa",
         "cardinal-multiplicative: NEG composition with maka-cardinal",
         "parse")
    # Phase 5f Commit 6: decimals + percentages.
    _add(out, "dos punto singko ang isda",
         "cardinal-decimal: Spanish-borrowed decimal in predicative position",
         "parse")
    _add(out, "tatlo punto lima ang isda",
         "cardinal-decimal: native-decimal predicative", "parse")
    _add(out, "apat punto anim ang aso",
         "cardinal-decimal: native-decimal predicative", "parse")
    _add(out, "kuwatro punto otso ang isda",
         "cardinal-decimal: Spanish-decimal predicative", "parse")
    _add(out, "dalawampu punto singko ang isda",
         "cardinal-decimal: compound-integer + simple-fractional",
         "parse")
    _add(out, "sandaan punto lima ang isda",
         "cardinal-decimal: 100.5 predicative", "parse")
    _add(out, "sanlibo punto apat ang isda",
         "cardinal-decimal: 1000.4 predicative", "parse")
    _add(out, "bumili ako ng dalawampung porsiyento",
         "cardinal-percent: percentage as cardinal-modified OBJ NP",
         "parse")
    _add(out, "bumili ako ng sandaan na porsiyento",
         "cardinal-percent: 100% percentage as cardinal-modified OBJ NP",
         "parse")
    _add(out, "bumili ako ng singkong porsiyento",
         "cardinal-percent: 5% percentage as cardinal-modified OBJ NP",
         "parse")
    # Phase 5f Commit 7: ordinals 1st-10th.
    ordinals = [
        ("una",        "unang"),
        ("ikalawa",    "ikalawang"),
        ("pangalawa",  "pangalawang"),
        ("ikatlo",     "ikatlong"),
        ("ikaapat",    "ikaapat na"),
        ("ikalima",    "ikalimang"),
        ("ikaanim",    "ikaanim na"),
        ("ikapito",    "ikapitong"),
        ("ikawalo",    "ikawalong"),
        ("ikasiyam",   "ikasiyam na"),
        ("ikasampu",   "ikasampung"),
    ]
    for _, surface in ordinals:
        _add(out, f"bumili ako ng {surface} aklat",
             "ordinal: NUM[ORDINAL=YES] + linker + N as OBJ", "parse")
    _add(out, "tumakbo ang unang aso",
         "ordinal: ORDINAL + linker + N as SUBJ", "parse")
    _add(out, "pumunta ako sa ikatlong kuwarto",
         "ordinal: ORDINAL + linker + N as DAT adjunct", "parse")
    # Phase 5f Commit 8: fractions (compositional via existing
    # cardinal / ordinal NP-modifier rules).
    _add(out, "bumili ako ng dalawang kalahati",
         "fraction: cardinal + kalahati (2/2)", "parse")
    _add(out, "bumili ako ng tatlong kalahati",
         "fraction: cardinal + kalahati (3/2)", "parse")
    _add(out, "bumili ako ng apat na kapat",
         "fraction: cardinal + kapat (4/4)", "parse")
    _add(out, "bumili ako ng tatlong kapat",
         "fraction: cardinal + kapat (3/4)", "parse")
    _add(out, "bumili ako ng isang kalahati",
         "fraction: SG cardinal + kalahati (1/2)", "parse")
    _add(out, "bumili ako ng ikalawang bahagi",
         "fraction: ordinal + bahagi (1/2 = 2nd part)", "parse")
    _add(out, "bumili ako ng ikatlong bahagi",
         "fraction: ordinal + bahagi (1/3 = 3rd part)", "parse")
    _add(out, "bumili ako ng ikaapat na bahagi",
         "fraction: ordinal + bahagi (1/4 = 4th part)", "parse")
    _add(out, "bumili ako ng dalawang medya",
         "fraction: cardinal + Spanish medya", "parse")
    # Phase 5f Commit 9: arithmetic predicates (Group D).
    _add(out, "dalawa dagdag tatlo ay lima",
         "arithmetic: addition (2+3=5)", "parse")
    _add(out, "apat dagdag lima ay siyam",
         "arithmetic: addition (4+5=9)", "parse")
    _add(out, "lima dagdag lima ay sampu",
         "arithmetic: addition (5+5=10)", "parse")
    _add(out, "sampu bawas tatlo ay pito",
         "arithmetic: subtraction (10-3=7)", "parse")
    _add(out, "walo bawas lima ay tatlo",
         "arithmetic: subtraction (8-5=3)", "parse")
    _add(out, "dalawa beses tatlo ay anim",
         "arithmetic: multiplication (2*3=6)", "parse")
    _add(out, "lima beses dalawa ay sampu",
         "arithmetic: multiplication (5*2=10)", "parse")
    _add(out, "anim hati sa dalawa ay tatlo",
         "arithmetic: division (6/2=3) with sa-marked divisor",
         "parse")
    _add(out, "sampu hati sa lima ay dalawa",
         "arithmetic: division (10/5=2)", "parse")
    # Phase 5f Commit 10: clock-time NOUNs (Group E item 1).
    clock_times = [
        "alauna", "alasdos", "alastres", "alaskuwatro", "alassingko",
        "alassais", "alassiyete", "alasotso", "alasnuwebe", "alasdies",
        "alasonse", "alasdose",
    ]
    for ct in clock_times:
        _add(out, f"pumunta ako sa {ct}",
             "clock-time: alas-N as DAT adjunct", "parse")
    _add(out, "kumain ako sa alauna",
         "clock-time: alas-N as DAT adjunct (different verb)", "parse")
    _add(out, "natulog ako sa alasdose",
         "clock-time: alas-N at midnight (NVOL ABIL)", "parse")
    # Phase 5f Commit 11: time-of-day NOUNs + native time deictics.
    _add(out, "pumunta ako sa alasotso ng umaga",
         "time-of-day: clock + ng + umaga modifier", "parse")
    _add(out, "pumunta ako sa alasotso ng hapon",
         "time-of-day: clock + ng + hapon modifier", "parse")
    _add(out, "pumunta ako sa alastres ng tanghali",
         "time-of-day: clock + ng + tanghali modifier", "parse")
    _add(out, "pumunta ako sa alasdose ng gabi",
         "time-of-day: clock + ng + gabi modifier (existing NOUN)",
         "parse")
    _add(out, "pumunta ako sa umaga",
         "time-of-day: bare time NOUN as DAT adjunct", "parse")
    _add(out, "kumain ako sa hapon",
         "time-of-day: bare time NOUN as DAT adjunct", "parse")
    _add(out, "kanina ay pumunta ako",
         "time-deictic: kanina ay-fronted", "parse")
    _add(out, "kamakalawa ay kumain ako",
         "time-deictic: kamakalawa ay-fronted", "parse")
    # Phase 5f Commit 12: minute composition.
    _add(out, "pumunta ako sa alasotso y singko",
         "minute: clock + y + cardinal (8:05)", "parse")
    _add(out, "pumunta ako sa alasotso y medya",
         "minute: clock + y + medya (8:30)", "parse")
    _add(out, "pumunta ako sa alasotso menos singko",
         "minute: clock + menos + cardinal (7:55)", "parse")
    _add(out, "pumunta ako sa alauna y medya",
         "minute: clock + y + medya (1:30)", "parse")
    _add(out, "pumunta ako sa alasdose menos singko",
         "minute: clock + menos + cardinal (11:55)", "parse")
    _add(out, "pumunta ako sa alasotso y dies",
         "minute: clock + y + cardinal (8:10)", "parse")
    _add(out, "pumunta ako sa alasotso menos dies",
         "minute: clock + menos + cardinal (7:50)", "parse")
    # Phase 5f Commit 13: dates (Group F).
    days_short = ["lunes", "martes", "miyerkules", "huwebes",
                  "biyernes", "sabado", "linggo"]
    for day in days_short:
        _add(out, f"pumunta ako sa {day}",
             "date: sa + day-of-week as DAT adjunct", "parse")
    months_sample = ["enero", "pebrero", "marso", "agosto", "disyembre"]
    for day in days_short[:3]:
        _add(out, f"pumunta ako tuwing {day}",
             "date: tuwing + day-of-week as PP", "parse")
    for month in months_sample:
        _add(out, f"pumunta kami noong {month}",
             "date: noong + month as PP", "parse")
    _add(out, "pumunta ako tuwing umaga",
         "date: tuwing + TIME as PP", "parse")
    _add(out, "pumunta ako noong umaga",
         "date: noong + TIME as PP", "parse")
    _add(out, "pumunta ako sa ikalimang araw ng enero",
         "date: ordinal + araw + ng + month (date formula)", "parse")
    _add(out, "pumunta ako sa unang araw ng disyembre",
         "date: ordinal + araw + ng + month (date formula)", "parse")
    _add(out, "tuwing lunes ay pumunta ako",
         "date: tuwing-PP ay-fronted", "parse")
    # Phase 5f Commit 13: mga time approximation (bundled with
    # dates above; section was originally numbered Commit 14 in
    # the plan but landed in the bundled Commit 13 commit).
    _add(out, "pumunta ako sa mga alasotso",
         "mga: time approximation (around 8 o'clock)", "parse")
    _add(out, "pumunta ako sa mga alauna",
         "mga: time approximation (around 1 o'clock)", "parse")
    _add(out, "pumunta ako sa mga alasdose",
         "mga: time approximation (around 12 o'clock)", "parse")
    _add(out, "kumain ako sa mga alasotso",
         "mga: time approximation with kain verb", "parse")
    # Phase 5f Commit 14: seasons (Group G).
    seasons = ["taginit", "tagulan", "taglamig", "tagaraw", "taggutom"]
    for s in seasons:
        _add(out, f"pumunta ako sa {s}",
             f"season: sa + {s} as DAT adjunct", "parse")
    for s in seasons:
        _add(out, f"pumunta ako tuwing {s}",
             f"season: tuwing + {s} as PERIODIC PP", "parse")
    for s in seasons:
        _add(out, f"pumunta kami noong {s}",
             f"season: noong + {s} as PAST PP", "parse")
    _add(out, "tuwing tagulan ay pumunta ako",
         "season: tuwing-PP ay-fronted", "parse")
    # Phase 5f Commit 15: vague cardinals (Group H1 item 1).
    vague_vowel = [("marami", "many"), ("kaunti", "few"),
                   ("konti", "few"), ("kakaunti", "very-few")]
    vague_cons = [("ilan", "few"), ("iilan", "few"),
                  ("karamihan", "most")]
    for lemma, _ in vague_vowel:
        _add(out, f"kumain ako ng {lemma}ng isda",
             f"vague: {lemma}-ng + N (OBJ)", "parse")
    for lemma, _ in vague_cons:
        _add(out, f"pumunta ako sa {lemma} na bata",
             f"vague: {lemma} + na + N (DAT)", "parse")
    _add(out, "kumakain ang maraming bata",
         "vague: marami in SUBJ", "parse")
    _add(out, "kumakain ang karamihan na bata",
         "vague: karamihan + na in SUBJ", "parse")
    # Phase 5f Commit 16: approximators (Group H1 item 2).
    for approx in ("halos", "humigitkumulang"):
        _add(out, f"bumili ako ng {approx} sampung aklat",
             f"approx: {approx} + cardinal NP-modifier (OBJ)", "parse")
    _add(out, "bumili ako ng mga sampung aklat",
         "approx: broader mga + cardinal NP-modifier", "parse")
    _add(out, "kumakain ang mga tatlong bata",
         "approx: broader mga + cardinal in SUBJ", "parse")
    _add(out, "kumakain ang halos lahat ng bata",
         "approx: halos + lahat partitive", "parse")
    _add(out, "bumili ako ng halos maraming aklat",
         "approx: halos + vague-Q linker", "parse")
    _add(out, "kumakain ang halos sampung bata",
         "approx: halos + cardinal in SUBJ", "parse")
    _add(out, "bumili ako ng halos apat na aklat",
         "approx: halos + consonant-final cardinal (apat na)", "parse")
    # Phase 5f Commit 17: numeric comparatives (Group H1 item 3).
    for comp, gloss in (("higit", "more-than"), ("kulang", "less-than")):
        _add(out, f"bumili ako ng {comp} sa sampung aklat",
             f"comparator: {comp} sa NUM ({gloss})", "parse")
    _add(out, "bumili ako ng hindi bababa sa sampung aklat",
         "comparator: hindi bababa sa NUM (at-least)", "parse")
    _add(out, "bumili ako ng hindi hihigit sa sampung aklat",
         "comparator: hindi hihigit sa NUM (at-most)", "parse")
    _add(out, "kumakain ang higit sa sampung bata",
         "comparator: higit in SUBJ", "parse")
    _add(out, "bumili ako ng higit sa apat na aklat",
         "comparator: higit + consonant-final cardinal (apat na)", "parse")
    # Phase 5f Commit 18: collective numerals (Group H2 item 4).
    _add(out, "bumili ako ng isang pares ng sapatos",
         "collective: pares + GEN-NP (one pair of shoes)", "parse")
    _add(out, "bumili ako ng isang dosena ng itlog",
         "collective: dosena + GEN-NP (one dozen eggs)", "parse")
    _add(out, "bumili ako ng isang dosenang itlog",
         "collective: dosena + linker (measure-N rule)", "parse")
    _add(out, "bumili ako ng isang pares na sapatos",
         "collective: pares + na linker", "parse")
    _add(out, "bumili ako ng daandaan na aklat",
         "collective: daandaan (hundreds) + na", "parse")
    _add(out, "bumili ako ng libulibong tao",
         "collective: libulibo (thousands) + -ng", "parse")
    # Phase 5f Commit 19: distributive tig- (Group H2 item 5).
    distrib_vowel = [("tigisa", "1"), ("tigdalawa", "2"),
                     ("tigtatlo", "3"), ("tiglima", "5"),
                     ("tigpito", "7"), ("tigsampu", "10")]
    distrib_cons = [("tigapat", "4"), ("tiganim", "6"),
                    ("tigsiyam", "9")]
    for lemma, _ in distrib_vowel:
        _add(out, f"bumili ako ng {lemma}ng aklat",
             f"distrib: {lemma} + -ng + N", "parse")
    for lemma, _ in distrib_cons:
        _add(out, f"bumili ako ng {lemma} na aklat",
             f"distrib: {lemma} + na + N", "parse")
    _add(out, "kumakain ang tigisang bata",
         "distrib: tigisa in SUBJ", "parse")
    _add(out, "tigisa sila",
         "distrib: tigisa as predicative-cardinal", "parse")
    # Phase 5f Commit 20: universal bawat / kada (Group H2 item 6).
    _add(out, "kumakain ang bawat bata",
         "universal: bawat in NOM SUBJ", "parse")
    _add(out, "kumain ako ng bawat aklat",
         "universal: bawat in GEN OBJ", "parse")
    _add(out, "pumunta ako sa bawat bata",
         "universal: bawat in DAT ADJUNCT", "parse")
    _add(out, "bawat bata ay kumakain",
         "universal: bawat bare-NOM ay-fronted", "parse")
    _add(out, "kumakain ang kada bata",
         "universal: kada (colloquial) in NOM SUBJ", "parse")
    _add(out, "kada bata ay kumakain",
         "universal: kada bare-NOM ay-fronted", "parse")
    # Phase 5f Commit 21: distributive-possessive (Group H3 item 7).
    for q in ("kanikaniya", "kanyakanya"):
        _add(out, f"bumili ako ng {q}ng aklat",
             f"distrib-poss: {q} + linker + N (GEN OBJ)", "parse")
    _add(out, "pumunta ako sa kanyakanyang bahay",
         "distrib-poss: kanyakanya + linker + N (DAT)", "parse")
    _add(out, "kanyakanyang aklat ay binili nila",
         "distrib-poss: kanyakanya bare-NOM ay-fronted", "parse")
    _add(out, "kanikaniyang aklat ay binili nila",
         "distrib-poss: kanikaniya bare-NOM ay-fronted", "parse")
    # Phase 5f Commit 22: wholes buo / buong (Group H3 item 8).
    _add(out, "kumakain ang buong bata",
         "whole: buo + linker + N (NOM SUBJ)", "parse")
    _add(out, "kumain ako ng buong araw",
         "whole: buo + linker + N (GEN OBJ)", "parse")
    _add(out, "pumunta ako sa buong pamilya",
         "whole: buo + linker + N (DAT)", "parse")
    _add(out, "buong pamilya ay kumakain",
         "whole: buo bare-NOM ay-fronted (pamilya)", "parse")
    _add(out, "buong bata ay kumakain",
         "whole: buo bare-NOM ay-fronted (bata)", "parse")
    # Phase 5f Commit 23: dual pareho / kapwa (Group H3 item 9).
    _add(out, "kumain sila pareho",
         "dual: pareho float (clause-final, PRON SUBJ)", "parse")
    _add(out, "kumain sila kapwa",
         "dual: kapwa float (formal)", "parse")
    _add(out, "kumain ang bata pareho",
         "dual: pareho float with nominal SUBJ", "parse")
    _add(out, "kumain ang bata kapwa",
         "dual: kapwa float with nominal SUBJ", "parse")
    return out


def _all_corpus() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    out.extend(_voice_aspect_corpus())
    out.extend(_negation_corpus())
    out.extend(_clitic_corpus())
    out.extend(_ay_inversion_corpus())
    out.extend(_relativization_corpus())
    out.extend(_control_corpus())
    out.extend(_applicative_causative_corpus())
    out.extend(_demonstrative_possessive_corpus())
    out.extend(_comparative_corpus())
    out.extend(_cardinal_corpus())
    out.extend(_robustness_corpus())
    out.extend(_classic_corpus())
    return out


_HEADER = (
    "# Copyright (c) 2025-2026 G & R Associates LLC\n"
    "# SPDX-License-Identifier: MIT OR Apache-2.0\n"
    "\n"
)


def main() -> None:
    corpus = _all_corpus()
    print(f"Generated {len(corpus)} sentences", file=sys.stderr)
    _OUT.parent.mkdir(parents=True, exist_ok=True)
    with _OUT.open("w", encoding="utf-8") as fh:
        fh.write(_HEADER)
        yaml.safe_dump(
            corpus, fh,
            default_flow_style=False, allow_unicode=True, sort_keys=False,
        )
    print(f"Wrote {_OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
