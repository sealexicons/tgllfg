# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lexicon.py

"""The :class:`LexicalEntry` of each verb analysis.

Hand-written argument frames are in ``data/tgl/lexicon/`` (the BASE
entries) and come with the rest of the lexicon, from either backend.
:func:`lookup_lexicon` pairs them with analyses, and makes an entry for a
verb that has none. The named intrinsic profiles that the frames refer to
are here too.
"""

from .common import LexicalEntry, MorphAnalysis


# === Phase 5 §8 intrinsic profiles =========================================
#
# Per-voice ``[±r, ±o]`` intrinsic profiles for the Phase 4 anchor
# patterns. Keyed by the canonical pattern name; values are the
# intrinsic-classification dicts ready to pass to ``LexicalEntry``.
# Each profile pins exactly one role at ``[-r, -o]`` (the pivot for
# that voice form); non-pivot ng-NPs are ``[+r, +o]`` (typed OBJ-θ via
# the BK truth table) and non-pivot sa-NPs are ``[+r, -o]`` (typed OBL-θ).
#
# Multi-GEN-NP frames (3-arg applicatives / causatives) are
# documented in ``tests/tgllfg/test_lmt_voice_mappings.py`` but not
# realized in the BASE entries — Phase 5b (the §7.7 multi-GEN-NP
# deferral) brings them online. The OBL-X reclassification pass
# (sa-marked recipients/locations on motion / ditransitive verbs)
# is implemented in :mod:`tgllfg.lmt.oblique_classifier`; ``lakad``
# below is its first BASE consumer.

# Plain-voice transitive profiles. Same shape regardless of which
# patient-like role is named (PATIENT vs THEME).
_AV_TR_AGENT_PATIENT: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (False, False),
    "PATIENT": (False, True),
}
_AV_TR_AGENT_THEME: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (False, False),
    "THEME": (False, True),
}
_OV_TR_AGENT_PATIENT: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "PATIENT": (False, False),
}
_OV_TR_AGENT_THEME: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "THEME": (False, False),
}
_DV_TR_AGENT_RECIPIENT: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "RECIPIENT": (False, False),
}
_IV_TR_AGENT_CONVEYED: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "CONVEYED": (False, False),
}

# Intransitive profiles (one role only, the pivot).
_AV_INTR_ACTOR: dict[str, tuple[bool | None, bool | None]] = {
    "ACTOR": (False, False),
}
_AV_INTR_AGENT: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (False, False),
}
# Phase 9.X.c36: OV-impersonal absolutive — patient is the sole
# argument and takes SUBJ; the agent is discourse-suppressed.
# Surfaces in headless-RC constructions like ``ang inaani`` "the
# (thing) being harvested" where the AGENT is unexpressed.
_OV_INTR_PATIENT: dict[str, tuple[bool | None, bool | None]] = {
    "PATIENT": (False, False),
}

# Applicative / causative profiles (Phase 4 §7.7). The pivot rotates
# to BENEFICIARY / CAUSEE / CAUSER per voice; AGENT or non-pivot
# CAUSER demotes to OBJ-θ.
_IV_BEN_AGENT_BENEFICIARY: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "BENEFICIARY": (False, False),
}
# Phase 5c §7.7 follow-on: ipang- instrumental and ika- reason
# applicatives. The pivot rotates to INSTRUMENT / REASON; AGENT
# demotes to typed OBJ-AGENT. Same intrinsic shape as IV-BEN.
_IV_INSTR_AGENT_INSTRUMENT: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "INSTRUMENT": (False, False),
}
_IV_REASON_AGENT_REASON: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "REASON": (False, False),
}
# Phase 5b: three-arg IV-BEN with explicit PATIENT in addition to
# AGENT and BENEFICIARY. Both AGENT and PATIENT are [+r, +o] →
# typed OBJ-θ (OBJ-AGENT and OBJ-PATIENT, distinct GFs).
_IV_BEN_AGENT_PATIENT_BENEFICIARY: dict[
    str, tuple[bool | None, bool | None]
] = {
    "AGENT": (True, True),
    "PATIENT": (True, True),
    "BENEFICIARY": (False, False),
}
# Phase 5d Commit 4: three-arg IV-INSTR / IV-REASON variants
# parallel to Phase 5b's three-arg IV-BEN. Both AGENT and
# PATIENT demote to typed OBJ-θ; INSTRUMENT / REASON takes the
# pivot SUBJ slot.
_IV_INSTR_AGENT_PATIENT_INSTRUMENT: dict[
    str, tuple[bool | None, bool | None]
] = {
    "AGENT": (True, True),
    "PATIENT": (True, True),
    "INSTRUMENT": (False, False),
}
_IV_REASON_AGENT_PATIENT_REASON: dict[
    str, tuple[bool | None, bool | None]
] = {
    "AGENT": (True, True),
    "PATIENT": (True, True),
    "REASON": (False, False),
}
_OV_CAUS_DIRECT: dict[str, tuple[bool | None, bool | None]] = {
    "CAUSER": (True, True),
    "CAUSEE": (False, False),
}
# Phase 5d Commit 2: pa-...-an DV causative — pivot is the
# location / recipient of the caused event rather than the
# causee. CAUSER demotes to OBJ-CAUSER; LOCATION takes SUBJ.
_DV_CAUS_DIRECT: dict[str, tuple[bool | None, bool | None]] = {
    "CAUSER": (True, True),
    "LOCATION": (False, False),
}
# Phase 5b: three-arg pa-OV-direct with explicit PATIENT alongside
# CAUSER and CAUSEE-pivot. Both CAUSER and PATIENT are [+r, +o] →
# typed OBJ-θ (OBJ-CAUSER and OBJ-PATIENT, distinct GFs).
_OV_CAUS_DIRECT_THREE_ARG: dict[
    str, tuple[bool | None, bool | None]
] = {
    "CAUSER": (True, True),
    "PATIENT": (True, True),
    "CAUSEE": (False, False),
}
# Phase 5e Commit 10: three-arg pa-DV (pa-...-an) with explicit
# PATIENT alongside CAUSER and LOCATION-pivot. Mirrors the 3-arg
# pa-OV profile but with LOCATION (the recipient / locative) as
# the SUBJ-mapped role rather than CAUSEE. Both CAUSER and PATIENT
# are [+r, +o] → typed OBJ-θ.
_DV_CAUS_DIRECT_THREE_ARG: dict[
    str, tuple[bool | None, bool | None]
] = {
    "CAUSER": (True, True),
    "PATIENT": (True, True),
    "LOCATION": (False, False),
}
# Phase 5e Commit 11: three-arg plain DV (CAUS=NONE) with
# explicit PATIENT alongside AGENT and RECIPIENT-pivot. Mirrors
# the 3-arg pa-DV profile but with AGENT instead of CAUSER and
# RECIPIENT instead of LOCATION (semantically the same — DV's
# broad voice category covers location / recipient / dative —
# but role-named for non-causative DV ditransitives like
# ``Sinulatan ng nanay ng letra ang anak`` "Mother wrote a
# letter to the child").
_DV_TR_AGENT_PATIENT_RECIPIENT_THREE_ARG: dict[
    str, tuple[bool | None, bool | None]
] = {
    "AGENT": (True, True),
    "PATIENT": (True, True),
    "RECIPIENT": (False, False),
}
# Indirect (biclausal) causative: CAUSER pivot, EVENT stipulated as
# XCOMP via gf_defaults — the LMT bridge ``stipulated_gfs_for`` picks
# it up. The EVENT role itself has no [±r, ±o] (off the truth table).
_AV_CAUS_INDIRECT: dict[str, tuple[bool | None, bool | None]] = {
    "CAUSER": (False, False),
    "EVENT": (None, None),
}
# Phase 8.H: flat 3-arg AV-CAUS-INDIRECT companion to the
# biclausal profile above. S&O 1972 §10.4 documents both shapes
# for ``magpa-``: the biclausal-control form ``Nagpakain ako
# kumain ng kanin sa kanila.`` (with overt embedded V) and the
# monoclausal flat form ``Nagpapakain sila ng kendi sa kanila.``
# (audit hit S&O page 410 sent-593) where the embedded event's
# arguments surface as matrix NP daughters. The flat profile
# replaces the XCOMP-stipulated EVENT role with explicit PATIENT
# and CAUSEE thematic roles. PATIENT maps to OBJ (no semantic
# restriction; standard OBJ from the unrestricted-objective
# [+r=False, +o=True] truth-table cell); CAUSEE maps to a typed
# OBL-CAUSEE oblique (CAUSEE is restricted to this oblique slot;
# parallel to OBL-LOC / OBL-RECIP in DV ditransitives).
_AV_CAUS_INDIRECT_FLAT: dict[str, tuple[bool | None, bool | None]] = {
    "CAUSER": (False, False),
    "PATIENT": (False, True),
    "CAUSEE": (True, False),
}
# Phase 9.T.3: 2-arg AV-CAUS-INDIRECT companion to the flat 3-arg
# profile. ``Nagpakain siya ng kendi.`` (8.H pin) — CAUSER + PATIENT
# only, no overt CAUSEE. Structurally identical to a plain TR AV
# (AGENT + PATIENT) at the f-structure level; the semantic
# distinction (CAUSER vs AGENT) surfaces only in the PRED template
# (``CAUSE-EAT`` vs ``EAT``). The CAUSEE is implicit/recoverable
# from context but not syntactically realized.
_AV_CAUS_INDIRECT_2ARG: dict[str, tuple[bool | None, bool | None]] = {
    "CAUSER": (False, False),
    "PATIENT": (False, True),
}

# Control profiles (Phase 4 §7.6). COMPLEMENT is XCOMP-stipulated.
_PSYCH_CONTROL: dict[str, tuple[bool | None, bool | None]] = {
    "EXPERIENCER": (False, False),
    "COMPLEMENT": (None, None),
}
# *Gusto ko ng isda* (#287): the thing wanted is a plain object.
_PSYCH_OBJECT: dict[str, tuple[bool | None, bool | None]] = {
    "EXPERIENCER": (False, False),
    "THEME": (False, True),
}
# *Gusto ko sa bahay*, *Ayaw ko kay Pedro* (#330).
_PSYCH_GOAL: dict[str, tuple[bool | None, bool | None]] = {
    "EXPERIENCER": (False, False),
    "GOAL": (True, False),
}
_INTRANS_CONTROL: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (False, False),
    "COMPLEMENT": (None, None),
}
_OV_TRANS_CONTROL: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "PATIENT": (False, False),
    "COMPLEMENT": (None, None),
}
_DV_TRANS_CONTROL: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "RECIPIENT": (False, False),
    "COMPLEMENT": (None, None),
}
# Phase 5c §7.6 follow-on (Commit 5): raising verbs declare a
# non-thematic SUBJ outside the angle-bracketed PRED template
# (``SEEM <XCOMP> SUBJ``), so the only thematic role is
# COMPLEMENT (the proposition). The matrix's SUBJ is filled by
# structure-sharing with the embedded XCOMP.SUBJ via the grammar's
# raising binding, NOT by mapping a thematic role.
_RAISING: dict[str, tuple[bool | None, bool | None]] = {
    "COMPLEMENT": (None, None),
}

# The same with somebody who expects or says it: *Inasahan ko siyang umalis*
_AGENT_RAISING: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "COMPLEMENT": (None, None),
}

# Phase 5 §8: motion-verb profile with sa-marked locative argument.
# ACTOR is the AV pivot; LOCATION is OBL-θ via the [+r, -o]
# truth-table cell. The post-solve oblique classifier rewrites
# ADJUNCT members with CASE=DAT into the typed OBL-LOC slot.
_AV_INTR_ACTOR_LOCATION: dict[str, tuple[bool | None, bool | None]] = {
    "ACTOR": (False, False),
    "LOCATION": (True, False),
}

# Phase 5c §8 follow-on (Commit 6): ditransitive AV with two
# OBL-θ slots (RECIPIENT + LOCATION). Exercises the multi-OBL
# semantic-disambiguation pass — when both ``sa nanay`` (animate)
# and ``sa eskwela`` (place) appear, the classifier matches them
# to ``OBL-RECIP`` and ``OBL-LOC`` respectively regardless of
# surface order, by consulting the LEMMA-keyed semantic table.
_AV_DITRANS_AGENT_THEME_RECIP_LOC: dict[
    str, tuple[bool | None, bool | None]
] = {
    "AGENT": (False, False),
    "THEME": (False, True),
    "RECIPIENT": (True, False),
    "LOCATION": (True, False),
}


_SYNTH_DV_PROFILE: dict[str, tuple[bool | None, bool | None]] = {
    "AGENT": (True, True),
    "GOAL": (False, False),
}


def _synthesize_causative_entries(ma: MorphAnalysis) -> list[LexicalEntry]:
    """Entries for a causative that has none in BASE (#318), with
    the shapes that ``data/tgl/lexicon/causative.yaml`` gives *kain*.

    * *Pinaalis ni Derek si Marvin* (OV, DV): the one made to act, or the
      place, is the subject, and the causer is ``OBJ-CAUSER``. A
      transitive root can have its object too.
    * *Nagpagawa siya ng bahay* (AV): the causer is the subject. The
      object is what is done, or who is made to act if the root is
      intransitive (*Nagpapatulog siya ng bata*).
    * *Ipinakita niya ang bahay* (IV): the grammar gives every ``i-`` form
      a plain ``OBJ-AGENT``.
    """
    pred = f"CAUSE-{ma.lemma.upper()}"
    voice = ma.feats.get("VOICE")
    is_tr = ma.feats.get("TR") == "TR"

    def entry(
        gfs: dict[str, str],
        profile: dict[str, tuple[bool | None, bool | None]],
    ) -> LexicalEntry:
        args = ["SUBJ", *(gf for gf in gfs.values() if gf != "SUBJ")]
        return LexicalEntry(
            lemma=ma.lemma,
            pred=f"{pred} <{', '.join(args)}>",
            a_structure=list(gfs),
            morph_constraints={},
            gf_defaults=gfs,
            intrinsic_classification=profile,
        )

    if voice == "AV":
        affected = "PATIENT" if is_tr else "CAUSEE"
        return [
            entry(
                {"CAUSER": "SUBJ", affected: "OBJ"},
                {"CAUSER": (False, False), affected: (False, True)},
            ),
            entry({"CAUSER": "SUBJ"}, {"CAUSER": (False, False)}),
        ]
    if voice == "IV":
        return [entry(
            {"AGENT": "OBJ-AGENT", "CONVEYED": "SUBJ"}, _IV_TR_AGENT_CONVEYED,
        )]
    pivot, profile, with_object = (
        ("LOCATION", _DV_CAUS_DIRECT, _DV_CAUS_DIRECT_THREE_ARG)
        if voice == "DV"
        else ("CAUSEE", _OV_CAUS_DIRECT, _OV_CAUS_DIRECT_THREE_ARG)
    )
    entries = [entry({"CAUSER": "OBJ-CAUSER", pivot: "SUBJ"}, profile)]
    if is_tr:
        entries.append(entry(
            {"CAUSER": "OBJ-CAUSER", "PATIENT": "OBJ-PATIENT", pivot: "SUBJ"},
            with_object,
        ))
    return entries


def _synthesize_clause_entries(ma: MorphAnalysis) -> list[LexicalEntry]:
    """Entries for a clause that isn't the verb's object, in actor voice.

    * *Nagbalak akong umalis* (``CTRL_CLASS=INTRANS``): the subject also acts
      in the clause, the ``XCOMP`` (#332).
    * *Naniwala siya na umalis si Ana* (``SAY_CLASS`` without an object, #318)
      and *Natutuwa akong umalis si Ana* (``OTHER_ACTOR``): someone else acts,
      and the clause is the ``COMP``.
    """
    if ma.feats.get("VOICE") != "AV":
        return []
    functions = []
    if ma.feats.get("CTRL_CLASS") == "INTRANS":
        functions.append("XCOMP")
    if ma.feats.get("OTHER_ACTOR") is True or (
        ma.feats.get("SAY_CLASS") is True and ma.feats.get("TR") != "TR"
    ):
        functions.append("COMP")
    return [
        LexicalEntry(
            lemma=ma.lemma,
            pred=f"{ma.lemma.upper()} <SUBJ, {function}>",
            a_structure=["AGENT", "COMPLEMENT"],
            morph_constraints={},
            gf_defaults={"AGENT": "SUBJ", "COMPLEMENT": function},
            intrinsic_classification=_INTRANS_CONTROL,
        )
        for function in functions
    ]


def _synthesize_other_actor_entries(ma: MorphAnalysis) -> list[LexicalEntry]:
    """Entries for a clause in which somebody else acts, outside the actor
    voice (#332).

    * *Hinayaan ko siyang umalis* (``CTRL_CLASS=TRANS``): the *ang* phrase is
      who is let or told, and acts in the clause, the ``XCOMP``.
    * *Inasahan ko siyang umalis* (``RAISES``): the *ang* phrase belongs only
      to the clause, so it is outside the brackets, as after *mukha*.
    """
    if ma.feats.get("VOICE") not in ("OV", "DV"):
        return []
    entries = []
    if ma.feats.get("CTRL_CLASS") == "TRANS":
        entries.append(LexicalEntry(
            lemma=ma.lemma,
            pred=f"{ma.lemma.upper()} <SUBJ, OBJ-AGENT, XCOMP>",
            a_structure=["AGENT", "RECIPIENT", "COMPLEMENT"],
            morph_constraints={},
            gf_defaults={
                "RECIPIENT": "SUBJ", "AGENT": "OBJ-AGENT",
                "COMPLEMENT": "XCOMP",
            },
            intrinsic_classification=_DV_TRANS_CONTROL,
        ))
    if ma.feats.get("RAISES") is True and ma.feats["VOICE"] == "DV":
        entries.append(LexicalEntry(
            lemma=ma.lemma,
            pred=f"{ma.lemma.upper()} <OBJ-AGENT, XCOMP> SUBJ",
            a_structure=["AGENT", "COMPLEMENT"],
            morph_constraints={},
            gf_defaults={"AGENT": "OBJ-AGENT", "COMPLEMENT": "XCOMP"},
            intrinsic_classification=_AGENT_RAISING,
        ))
    return entries


def _synthesize_verb_entries(ma: MorphAnalysis) -> list[LexicalEntry]:
    """Phase 4 fallback for verbs not in BASE. Synthesizes a
    voice-aware ``LexicalEntry`` (or list thereof) from the morph
    analysis so any verb the morph engine recognises produces a
    complete f-structure (PRED, a-structure, GF defaults).

    The synthesized PRED is the lemma in upper case, after ``CAUSE-``
    in a causative; argument structure follows the verb's transitivity
    (TR → 2-arg, INTR → 1-arg) and voice. Verbs that take a clause get
    more entries (:func:`_synthesize_clause_entries` and
    :func:`_synthesize_other_actor_entries`). Per-voice GF
    defaults match ``lmt.apply_lmt`` so a-structure mapping is consistent
    with hand-authored entries.

    Phase 5 §8: every synthesized entry also carries an
    ``intrinsic_classification`` matching its voice profile so the
    LMT engine can map roles to GFs for verbs not in BASE. The
    profiles mirror the per-voice anchor patterns (AV pivot →
    AGENT/ACTOR ``[-r, -o]``; non-AV pivot → patient-like role
    ``[-r, -o]``; non-pivots ``[+r, +o]``).

    A transitive verb in actor voice gets two entries, one with an
    object and one without (#283): *Nag-aaral siya ng Tagalog.* and
    *Nag-aaral siya.* are both complete. Completeness and coherence
    then keep the entry that fits the sentence.

    In the other voices a second, ``<SUBJ>``-only entry is made only
    for a root with ``feats: {AV_ABSOL: true}``, for a clause that
    leaves the actor or the patient unsaid (*ang inaani* "what is
    harvested", *Malimutan ko.* "I might forget").
    """
    pred_name = ma.lemma.upper()
    voice = ma.feats.get("VOICE")
    is_tr = ma.feats.get("TR") == "TR"
    av_absolutive = bool(ma.feats.get("AV_ABSOL"))

    if ma.feats.get("CAUS") in ("DIRECT", "INDIRECT"):
        return _synthesize_causative_entries(ma)

    if not is_tr:
        return [LexicalEntry(
            lemma=ma.lemma,
            pred=f"{pred_name} <SUBJ>",
            a_structure=["ACTOR"],
            morph_constraints={},
            gf_defaults={"ACTOR": "SUBJ"},
            intrinsic_classification=_AV_INTR_ACTOR,
        ), *_synthesize_clause_entries(ma)]

    # AV keeps bare OBJ; non-AV uses typed OBJ-AGENT per the
    # Phase 5b OBJ-θ-in-grammar alignment.
    if voice == "AV":
        tr_entry = LexicalEntry(
            lemma=ma.lemma, pred=f"{pred_name} <SUBJ, OBJ>",
            a_structure=["AGENT", "PATIENT"],
            morph_constraints={},
            gf_defaults={"AGENT": "SUBJ", "PATIENT": "OBJ"},
            intrinsic_classification=_AV_TR_AGENT_PATIENT,
        )
        intr_entry = LexicalEntry(
            lemma=ma.lemma,
            pred=f"{pred_name} <SUBJ>",
            a_structure=["ACTOR"],
            morph_constraints={},
            gf_defaults={"ACTOR": "SUBJ"},
            intrinsic_classification=_AV_INTR_ACTOR,
        )
        return [tr_entry, intr_entry, *_synthesize_clause_entries(ma)]
    pred_non_av = f"{pred_name} <SUBJ, OBJ-AGENT>"
    # Who is told or asked: ``Sinabihan ko si Pedro na umalis si Ana.``,
    # ``Tinanong si Ben kung umalis si Ana.`` (#332)
    told = [LexicalEntry(
        lemma=ma.lemma, pred=f"{pred_name} <SUBJ, OBJ-AGENT, COMP>",
        a_structure=["AGENT", "RECIPIENT", "COMPLEMENT"],
        morph_constraints={},
        gf_defaults={
            "RECIPIENT": "SUBJ", "AGENT": "OBJ-AGENT", "COMPLEMENT": "COMP",
        },
        intrinsic_classification=_DV_TRANS_CONTROL,
    )] if ma.feats.get("MOOD") != "NVOL" and (
        voice == "DV" and ma.feats.get("SAY_CLASS") is True
        or voice in ("OV", "DV") and ma.feats.get("ASK_CLASS") is True
    ) else []
    told += _synthesize_other_actor_entries(ma)
    if voice == "DV" and ma.feats.get("GIVE_CLASS") is True:
        # What is taught or asked for: ``Tuturuan mo ako ng Tagalog.``
        told.append(LexicalEntry(
            lemma=ma.lemma,
            pred=f"{pred_name} <SUBJ, OBJ-AGENT, OBJ-PATIENT>",
            a_structure=["AGENT", "PATIENT", "RECIPIENT"],
            morph_constraints={},
            gf_defaults={
                "RECIPIENT": "SUBJ", "AGENT": "OBJ-AGENT",
                "PATIENT": "OBJ-PATIENT",
            },
            intrinsic_classification=_DV_TR_AGENT_PATIENT_RECIPIENT_THREE_ARG,
        ))
    if voice == "DV":
        dv_tr_entry = LexicalEntry(
            lemma=ma.lemma, pred=pred_non_av,
            a_structure=["AGENT", "GOAL"],
            morph_constraints={},
            gf_defaults={"GOAL": "SUBJ", "AGENT": "OBJ-AGENT"},
            intrinsic_classification=_SYNTH_DV_PROFILE,
        )
        if av_absolutive:
            # Phase 9.V.2: DV-NVOL absolutive synthesizes an INTR
            # variant where the experiencer (AGENT) is the sole
            # argument bound to SUBJ. Parallel to the 9.O AV path
            # above. The ma+root+-an paradigm cell on AV_ABSOL-
            # flagged roots (``malimutan`` / ``nalimutan`` for
            # ``limot``) admits the bare-experiencer reading
            # ``Malimutan ko.`` "I (will) forget (it)" with the
            # patient implicit. Closes 9.U Cluster B sent-661 inner
            # SubordClause body ``ko malimutan``.
            dv_intr_entry = LexicalEntry(
                lemma=ma.lemma,
                pred=f"{pred_name} <SUBJ>",
                a_structure=["AGENT"],
                morph_constraints={},
                gf_defaults={"AGENT": "SUBJ"},
                intrinsic_classification=_AV_INTR_ACTOR,
            )
            return [dv_tr_entry, dv_intr_entry, *told]
        return [dv_tr_entry, *told]
    if voice == "IV":
        return [LexicalEntry(
            lemma=ma.lemma, pred=pred_non_av,
            a_structure=["AGENT", "CONVEYED"],
            morph_constraints={},
            gf_defaults={"CONVEYED": "SUBJ", "AGENT": "OBJ-AGENT"},
            intrinsic_classification=_IV_TR_AGENT_CONVEYED,
        )]
    # OV or unknown voice: patient pivot (the OV-shaped fallback).
    ov_tr_entry = LexicalEntry(
        lemma=ma.lemma, pred=pred_non_av,
        a_structure=["AGENT", "PATIENT"],
        morph_constraints={},
        gf_defaults={"PATIENT": "SUBJ", "AGENT": "OBJ-AGENT"},
        intrinsic_classification=_OV_TR_AGENT_PATIENT,
    )
    if voice == "OV" and av_absolutive:
        # Phase 9.X.c36: OV-impersonal absolutive synthesizes an
        # INTR variant where the patient (SUBJ pivot) is the sole
        # argument and the agent is discourse-suppressed. Parallel
        # to the 9.O AV path and the 9.V DV path above. Surfaces
        # in headless-RC constructions like ``ang inaani`` "the
        # (thing) being harvested" (PANAHON sent-9), where the
        # implicit head fills the patient slot and the agent is
        # unexpressed.
        ov_intr_entry = LexicalEntry(
            lemma=ma.lemma,
            pred=f"{pred_name} <SUBJ>",
            a_structure=["PATIENT"],
            morph_constraints={},
            gf_defaults={"PATIENT": "SUBJ"},
            intrinsic_classification=_OV_INTR_PATIENT,
        )
        return [ov_tr_entry, ov_intr_entry, *told]
    return [ov_tr_entry, *told]


def _synthesize_verb_entry(ma: MorphAnalysis) -> LexicalEntry:
    """Legacy single-entry synthesis wrapper. Returns the first entry
    from :func:`_synthesize_verb_entries`. Retained for tests /
    external callers that pre-date the multi-entry refactor."""
    return _synthesize_verb_entries(ma)[0]


def _names_a_state(ma: MorphAnalysis, cand_list: list[MorphAnalysis]) -> bool:
    """True for a transitive ability form that also names a state (#283).

    *Nakahanda na ang pagkain* says that the food is ready, not that it
    was able to prepare something. Such a form is a verb only when it
    has an object.
    """
    if ma.feats.get("MOOD") != "ABIL" or ma.feats.get("TR") != "TR":
        return False
    return any(
        other.pos == "ADJ"
        and other.lemma == ma.lemma
        and other.feats.get("RESULTATIVE") is True
        for other in cand_list
    )


def lookup_lexicon(
    mlist: list[list[MorphAnalysis]],
) -> list[list[tuple[MorphAnalysis, LexicalEntry | None]]]:
    """Pair each MorphAnalysis with the compatible LexicalEntry(s) from
    BASE, falling back to a synthesized entry for verbs not in
    BASE. Returns one list per token in lattice form.

    BASE is the entries of the default analyzer's lexicon, so they come
    from the same backend as the analyses.

    Compatibility rule for BASE entries: every key in the entry's
    ``morph_constraints`` must equal the corresponding feature on the
    MorphAnalysis. Missing features on the analysis are not matched
    (so an entry constrained on ``TR=TR`` won't match an analysis
    without a TR feature). For verbs absent from BASE,
    :func:`_synthesize_verb_entry` produces a voice-aware default so
    every recognised verb yields a complete f-structure.
    """
    from ..morph.analyzer import _get_default

    base = _get_default().entries_by_lemma
    out: list[list[tuple[MorphAnalysis, LexicalEntry | None]]] = []
    for cand_list in mlist:
        pairs: list[tuple[MorphAnalysis, LexicalEntry | None]] = []
        for ma in cand_list:
            if ma.pos in ("VERB", "GERUND"):
                entries = [
                    le for le in base.get(ma.lemma, ())
                    if all(
                        ma.feats.get(k) == v
                        for k, v in le.morph_constraints.items()
                    )
                ]
                # Phase 4 §7.10: fall back to synthesis when no BASE
                # entry matches the morph analysis. Previously this
                # only fired for lemmas absent from BASE; verbs in
                # BASE without an entry for the current voice would
                # produce no lex item and the parse would fail. The
                # synthesizer gives them voice-aware default
                # gf-mappings so unauthored voices still parse.
                #
                # Phase 9.O B3.A: ``_synthesize_verb_entries`` may
                # return more than one entry (with and without an
                # object, for a transitive verb in AV).
                if not entries:
                    entries = _synthesize_verb_entries(ma)
                # Phase 9.X.c52: when AV_ABSOL=true is set on the
                # MorphAnalysis (lex feat from verbs.yaml) AND the
                # matching BASE entries don't include a 1-arg
                # ``<SUBJ>``-only variant, synthesize the absolutive
                # INTR variant alongside. This admits the
                # headless-RC and pre-N participial uses
                # (``ang tinatawag``, ``ang tinatawag na monsoon``;
                # PANAHON sent-28) for verbs that are otherwise
                # BASE-matched (which would skip the synth path
                # entirely under the original lookup logic).
                elif (
                    bool(ma.feats.get("AV_ABSOL"))
                    and ma.feats.get("TR") == "TR"
                    and ma.feats.get("VOICE") in {"AV", "OV", "DV"}
                    and not any(le.subject_only for le in entries)
                ):
                    entries += [
                        le for le in _synthesize_verb_entries(ma)
                        if le.subject_only
                    ]
                if _names_a_state(ma, cand_list):
                    entries = [le for le in entries if not le.subject_only]
                pairs.extend((ma, le) for le in entries)
            else:
                pairs.append((ma, None))
        out.append(pairs)
    return out
