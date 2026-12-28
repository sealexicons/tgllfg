# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/other_actor.py

"""Verbs of letting, telling, helping, inviting and expecting before a second
verb, whose actor is somebody else (#332).

There are two kinds:

* ``CTRL_CLASS=TRANS``: *hayaan*, *payagan*, *utusan*, *pilitin*, *tulungan*,
  *anyayahan*, *sabihan*. The *ang* phrase is who is let or told, and also acts
  in the clause, the ``XCOMP``: ``Hayaan mo siyang umalis.`` The rules for that
  order are in :mod:`tgllfg.cfg.control`.
* ``RAISES``: *asahan*, *pag-usapan*, *pag-isipan*, *pag-akalaan*,
  *pagbintangan*. The *ang* phrase is that of the clause, whether it acts or
  not: ``Inasahan siya ni Lindang mahalikan ng pangulo.`` The president kisses
  her, and it is this that Linda expected.

Here are the clauses in which the person follows both verbs (``Hayaan mong
bumili ng kendi ang bata.``), those with nobody told (``Hayaan mo na.``),
those after *may* (``May inutusan akong bumili ng tinapay.``), and all those
of the second kind.

References: Schachter & Otanes 1972 pp. 393-396; Kroeger 1991 §2.4 (raising),
§4.6 (*Hinimok ni Maria si Juang suriin ng bagong doktor*) and ch. 6, examples
62-64 (the persons after both verbs). Kroeger finds it odd if neither verb is
in actor voice then (*Inutusang bilhin ni Maria ang bigas ng Nanay*), so there
is no rule for that. With a pronoun it is fine: ``Hayaan mong gawin ito ni
Tom.``
"""

from itertools import product

from ._helpers import _eqs, _i_and_you
from .grammar import Rule

_TOLD = "V[CTRL_CLASS=TRANS]"
_TRIED = "V[CTRL_CLASS=INTRANS]"
_RAISES = "V[VOICE=DV, RAISES]"
_LINKERS = ("PART[LINK=NA]", "PART[LINK=NG]")
_NG, _ANG = "NP[CASE=GEN]", "NP[CASE=NOM]"
_NOBODY = "(↑ OBJ-AGENT PRED) = 'PRO'"
# *Nang* has a LEMMA, and the linkers *na* and *-ng* don't
_NOT_NANG = "¬ (↓{} LEMMA)"
# *Ni Maria* or *ng nanay*, as in ``Inutusan siyang kumain ng doktor.``
_IS_PERSON = (
    ("(↓{} MARKER) =c 'NI'",),
    ("(↓{} SEM_CLASS) =c 'PERSON'", "(↓{} MARKER) =c 'NG'"),
)
# "Let": the verbs that can be said without what is let be
_LET = ("HAYA", "BAYA")


def _person_after_action_rules() -> list[Rule]:
    """``Hayaan mong bumili ng kendi ang bata.``, ``Pinilit ng nars na inumin
    ni Marcela ang gamot.``, ``Inutusang umalis si Maria.``"""
    rules = []
    actions = (
        ("S", "SUBJ", ("(↓{0} VOICE) =c 'AV'", "(↓{0} MOOD) ≠ 'NVOL'")),
        ("S_WANTED_BY_AGENT", "OBJ-AGENT", ()),
        ("S_WANTED_BY_CAUSER", "OBJ-CAUSER", ()),
    )
    for link, (action, actor, conditions) in product(_LINKERS, actions):
        for teller, by in (
            ([_NG], "(↑ OBJ-AGENT) = ↓2"), ([], _NOBODY),
        ):
            if action != "S" and not teller:
                continue
            i = len(teller) + 3
            rules.append(Rule("S", [_TOLD, *teller, link, action], _eqs(
                by, _NOT_NANG.format(i - 1), f"(↑ XCOMP) = ↓{i}",
                f"(↑ SUBJ) = (↑ XCOMP {actor})", f"(↓{i} {actor} CASE)",
                *(c.format(i) for c in conditions),
            )))
        if action != "S":
            continue
        for is_person in _IS_PERSON:
            # ``Inutusang bumili ng bigas ng Nanay si Maria.``
            rules.append(Rule("S", [_TOLD, link, "S_XCOMP", _NG, _ANG], _eqs(
                _NOT_NANG.format(2), "(↑ XCOMP) = ↓3", "(↑ OBJ-AGENT) = ↓4",
                "(↑ SUBJ) = ↓5", "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
                "(↓3 VOICE) =c 'AV'", *(c.format(4) for c in is_person),
            )))
            # ``Inutusan siyang kumain ng doktor.``
            rules.append(Rule("S", [_TOLD, _ANG, link, "S_XCOMP", _NG], _eqs(
                _NOT_NANG.format(3), "(↑ SUBJ) = ↓2", "(↑ XCOMP) = ↓4",
                "(↑ OBJ-AGENT) = ↓5", "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
                "(↓4 VOICE) =c 'AV'", *(c.format(5) for c in is_person),
            )))
    return rules


def _done_to_rules() -> list[Rule]:
    """``Hinimok ni Maria si Juang suriin ng bagong doktor.`` The doctor acts,
    and Juan is who is examined (Kroeger 4:49)."""
    verb = "V[CTRL_CLASS=TRANS, OTHER_ACTOR]"
    return [
        Rule("S", [verb, *people, link, "S_GAP"], _eqs(
            f"(↑ OBJ-AGENT) = ↓{people.index(_NG) + 2}",
            f"(↑ SUBJ) = ↓{people.index(_ANG) + 2}",
            _NOT_NANG.format(4), "(↑ XCOMP) = ↓5",
            "(↑ SUBJ) = (↑ XCOMP SUBJ)", "(↓5 OBJ-AGENT CASE)",
        ))
        for people, link in product(([_NG, _ANG], [_ANG, _NG]), _LINKERS)
    ]


def _i_told_you_rules() -> list[Rule]:
    """``Sinabihan kitang umalis.``, ``Inaasahan kitang umalis.``"""
    people = _i_and_you("↑ OBJ-AGENT", "↑ SUBJ")
    return [
        Rule("S", [verb, "PRON[KITA]", link, clause], _eqs(
            *people, _NOT_NANG.format(3), "(↑ XCOMP) = ↓4", acts,
        ))
        for link in _LINKERS
        for verb, clause, acts in (
            (_TOLD, "S_XCOMP", "(↑ SUBJ) = (↑ XCOMP REL-PRO)"),
            (_RAISES, "RaisedPred", "(↑ SUBJ) = (↑ XCOMP SUBJ)"),
        )
    ]


def _let_be_rules() -> list[Rule]:
    """``Hayaan mo na.``, and ``Hayaan mong ang bata ang magtali ng sapatos
    niya.``, where the clause has no verb of its own to share a person with."""
    rules = []
    for verb in _LET:
        let = f"(↓1 PRED) =c '{verb} <SUBJ, OBJ-AGENT>'"
        rules.append(Rule("S", [_TOLD, _NG], _eqs(
            let, "(↑ OBJ-AGENT) = ↓2", "¬ (↓2 MARKER)",
            "(↑ SUBJ PRED) = 'PRO'",
        )))
        rules += [
            Rule("S", [_TOLD, _NG, link, "S_DECL_COMP"], _eqs(
                let, "(↑ OBJ-AGENT) = ↓2", _NOT_NANG.format(3),
                "(↑ SUBJ) = ↓4", "¬ (↓4 VOICE)",
            ))
            for link in _LINKERS
        ]
    return rules


def _may_rules() -> list[Rule]:
    """``May inutusan akong bumili ng tinapay.``, ``Walang inutusan si Mariang
    bumili ng tinapay.`` The one who orders is an *ang* phrase there, as in
    ``May kinain ako.`` The sentences with ``S_GAP_MAY_LIKED`` are in
    :mod:`tgllfg.cfg.wanting`.

    After *mayroon* and *wala* a pronoun comes first: ``Wala akong inutusang
    bumili ng tinapay.`` The verbs of :mod:`tgllfg.cfg.same_actor` do the same:
    ``May sinubukan akong gawin.``"""
    rules = []
    for link in _LINKERS:
        for verb, clause, *equations in (
            (_TOLD, "S_XCOMP", "(↑ SUBJ) = (↑ REL-PRO)", "(↑ XCOMP) = ↓{}",
             "(↑ SUBJ) = (↑ XCOMP REL-PRO)"),
            (_TRIED, "S_GAP_NA", "(↓1 VOICE) ≠ 'AV'", "(↑ SUBJ) = ↓{}",
             "(↑ SUBJ OBJ-AGENT) = (↑ OBJ-AGENT)",
             "(↑ REL-PRO) = (↑ SUBJ SUBJ)"),
        ):
            rules.append(Rule("S_GAP_MAY_LIKED", [verb, _ANG, link, clause], _eqs(
                "(↑ OBJ-AGENT) = ↓2", _NOT_NANG.format(3),
                *(e.format(4) for e in equations),
            )))
            rules.append(Rule("S_GAP_NA_TOLD", [verb, link, clause], _eqs(
                _NOT_NANG.format(2), *(e.format(3) for e in equations),
            )))
        rules += [
            Rule("S", [f"PART[EXISTENTIAL, POLARITY={polarity}]",
                       "PRON[CASE=NOM]", link, "S_GAP_NA_TOLD"], [
                "(↑ PRED) = 'EXIST <SUBJ>'", "(↑ CLAUSE_TYPE) = 'EXISTENTIAL'",
                f"(↑ POLARITY) = '{polarity}'", "(↑ HAVE) = true",
                "(↑ SUBJ PRED) = 'PRO'", "↓4 ∈ (↑ SUBJ ADJ)",
                "(↓4 REL-PRO PRED) = 'PRO'", "(↓4 OBJ-AGENT) = ↓2",
                "(↑ SUBJ POSSESSOR) = ↓2",
            ])
            for polarity in ("POS", "NEG")
        ]
    return rules


def _raising_rules() -> list[Rule]:
    """``RaisedPred`` is what is expected or said of somebody: *umalis*,
    *mahalikan ng pangulo*, *maganda*, *mabuting guro*, *malapit nang mamatay*.
    """
    rules = [
        Rule("RaisedPred", ["S_GAP"], ["(↑) = ↓1"]),
        Rule("RaisedPred", ["PRED_GAP"], ["(↑) = ↓1"]),
        Rule("RaisedPred", ["ADJ[PREDICATIVE]", "PART[LINK=NA]", "S_GAP"], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJ)", "(↓2 LEMMA) =c 'nang'",
        ]),
        Rule("RaisedPred", ["N"], [
            "(↑ PRED) = 'BE-N <SUBJ>'", "(↑ N_LEMMA) = ↓1 LEMMA",
            "(↑ PREDICATIVE) = true", "(↑ SUBJ) = (↑ REL-PRO)", "¬ (↓1 WH)",
            "(↓1 LEMMA)", "¬ (↓1 N_RC)",
        ]),
    ]
    for link in _LINKERS:
        for people, by in (
            ([_NG, _ANG], "(↑ OBJ-AGENT) = ↓2"),
            ([_ANG, _NG], "(↑ OBJ-AGENT) = ↓3"),
            ([_ANG], _NOBODY),
        ):
            i = len(people) + 3
            rules.append(Rule("S", [_RAISES, *people, link, "RaisedPred"], _eqs(
                by, f"(↑ SUBJ) = ↓{people.index(_ANG) + 2}",
                _NOT_NANG.format(i - 1), f"(↑ XCOMP) = ↓{i}",
                "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
            )))
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for verbs after which somebody else acts."""
    rules += _person_after_action_rules()
    rules += _done_to_rules()
    rules += _i_told_you_rules()
    rules += _let_be_rules()
    rules += _may_rules()
    rules += _raising_rules()
