# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/same_actor.py

"""Verbs of trying, planning, fearing and being glad before a second verb,
whose actor is the same person (#332).

These have ``CTRL_CLASS=INTRANS``: *subukan*, *balakin*, *isipin*, *sikapin*,
*matakot*, *matuwa*, *pumayag*, *umiwas*. The clause has the function of what
is tried or feared:

* the subject outside the actor voice, as in *Binalak ko ang gawain*. The one
  who tries is ``OBJ-AGENT``, and also acts in the clause: ``Binalak kong
  umalis.``
* the ``XCOMP`` in actor voice: ``Nagbalak akong umalis.``

The rules for those two are in :mod:`tgllfg.cfg.control`. Here are the clauses
in which the person follows both verbs (``Sinubukang dumiin si Tomas sa
dyins.``), a pronoun of the second verb comes first (``Sinubukan niya akong
hulihin.``), someone else acts (``Pumayag siyang umalis si Juan.``), or
something is asked about (``Ano ang binabalak mong gawin?``).

``OTHER_ACTOR`` marks the verbs after which someone else can act. Verbs of
saying (``SAY_CLASS``) such as *isipin* can have such a clause too, in
:mod:`tgllfg.cfg.reported_speech`. *Sikapin*, *subukan* and *iwasan* can't.

References: Schachter & Otanes 1972 pp. 157-159 and 391-392; Kroeger 1991
§4.5.1 (who can act), §4.6 (*Natatakot si Pedrong tanungin ng pulis*), §6.3.4
(the person after both verbs) and ch. 7 (questions). Schachter & Otanes
have the person after both verbs only with a second verb in actor voice.
Kroeger also has ``Nagbalak bisitahin ni Maria ang kapatid niya.``
"""

from itertools import product

from ._helpers import _eqs, _i_and_you
from .grammar import Rule

_TRY = "V[CTRL_CLASS=INTRANS]"
_AV = "(↓1 VOICE) =c 'AV'"
_NOT_AV = "(↓1 VOICE) ≠ 'AV'"
_LINKERS = ("PART[LINK=NA]", "PART[LINK=NG]")
# *Na* can be left out after a consonant
_MAYBE_LINKED: tuple[list[str], ...] = ([], *([link] for link in _LINKERS))
# *Nang* has a LEMMA, and the linkers *na* and *-ng* don't: ``Natakot siya
# nang umalis si Ana.``
_NOT_NANG = "¬ (↓{} LEMMA)"

# An action without the one who acts, and with that person, whose function
# follows (see cfg/wanting.py)
_NO_ACTOR = (("S_GAP_NA", "OBJ-AGENT"), ("S_GAP_NA_CAUSER", "OBJ-CAUSER"))
_WITH_ACTOR = (("S_GAP", "OBJ-AGENT"), ("S_GAP_CAUSER", "OBJ-CAUSER"))


def _pronoun_first_rules() -> list[Rule]:
    """``Sinubukan niya akong hulihin.``, ``Sinubukan ka niyang hulihin.``,
    ``Ikinagagalak kitang makilala.`` The *ang* phrase of the second verb is a
    pronoun, and stands with the other one (Kroeger 6:57c)."""
    rules = []
    for link, (action, actor) in product(_LINKERS, _NO_ACTOR):
        acts = f"(↑ SUBJ {actor}) = (↑ OBJ-AGENT)"
        for order, person, whom in (
            (["NP[CASE=GEN]", "NP[CASE=NOM]"], 2, 3),
            (["NP[CASE=NOM]", "NP[CASE=GEN]"], 3, 2),
        ):
            rules.append(Rule("S", [_TRY, *order, link, action], _eqs(
                _NOT_AV, _NOT_NANG.format(4),
                f"(↑ OBJ-AGENT) = ↓{person}", "(↑ SUBJ) = ↓5", acts,
                f"(↑ SUBJ REL-PRO) = ↓{whom}", f"¬ (↓{whom} MARKER)",
            )))
        rules.append(Rule("S", [_TRY, "PRON[KITA]", link, action], _eqs(
            _NOT_AV, _NOT_NANG.format(3), "(↑ SUBJ) = ↓4", acts,
            *_i_and_you("↑ OBJ-AGENT", "↑ SUBJ SUBJ"),
        )))
    return rules


def _person_after_action_rules() -> list[Rule]:
    """``Natuksong bumili ng kotse si Manuel.``, ``Binalak bisitahin ni Maria
    ang kapatid niya.`` The linker can be left out after a consonant, and
    *nang* can be *na* "already" and the linker: ``Nagsimula nang umiyak ang
    bata.``"""
    actions = (
        ("S", "SUBJ", ("(↓{0} VOICE) =c 'AV'", "(↓{0} MOOD) ≠ 'NVOL'")),
        ("S_WANTED_BY_AGENT", "OBJ-AGENT", ()),
        ("S_WANTED_BY_CAUSER", "OBJ-CAUSER", ()),
    )
    rules = []
    for link, (action, actor, conditions) in product(_MAYBE_LINKED, actions):
        i = len(link) + 2
        rules += [
            Rule("S", [_TRY, *link, action], _eqs(
                voice, f"(↑ {clause}) = ↓{i}",
                f"(↑ {person}) = (↑ {clause} {actor})",
                f"(↓{i} {actor} CASE)",
                *(c.format(i) for c in conditions),
            ))
            for voice, person, clause in (
                (_AV, "SUBJ", "XCOMP"), (_NOT_AV, "OBJ-AGENT", "SUBJ"),
            )
        ]
    return rules


def _someone_else_acts_rules() -> list[Rule]:
    """After a verb with ``OTHER_ACTOR``: ``Pumayag siyang umalis si Juan.``,
    ``Ikinagagalak kong umalis si Juan.``, ``Natatakot si Pedrong tanungin ng
    pulis.``"""
    verb = "V[CTRL_CLASS=INTRANS, OTHER_ACTOR]"
    rules = []
    for link in _LINKERS:
        for voice, person, person_gf, clause_gf in (
            (_AV, "NP[CASE=NOM]", "SUBJ", "COMP"),
            (_NOT_AV, "NP[CASE=GEN]", "OBJ-AGENT", "SUBJ"),
        ):
            rules.append(Rule("S", [verb, person, link, "S_DECL_COMP"], _eqs(
                voice, _NOT_NANG.format(3),
                f"(↑ {person_gf}) = ↓2", f"(↑ {clause_gf}) = ↓4",
            )))
        rules.append(Rule("S", [verb, "NP[CASE=NOM]", link, "S_GAP"], _eqs(
            _AV, _NOT_NANG.format(3), "(↑ SUBJ) = ↓2", "(↑ XCOMP) = ↓4",
            "(↑ SUBJ) = (↑ XCOMP SUBJ)", "(↓4 OBJ-AGENT CASE)",
        )))
    return rules


def _question_rules() -> list[Rule]:
    """``S_GAP_WANTED``, as after *gusto*: ``Ano ang sinubukan mong gawin?``,
    ``Ano ang aabangang panoorin ni Ana?``, ``Ano ang balak gawin ni Belen?`` And ``S_GAP_WANTER`` without a linker:
    ``dahil natatakot magkamali``.

    Kroeger's reason (ch. 7) why this is possible is that the clause is the
    subject. The nouns with ``CTRL_CLASS=HABIT`` do the same."""
    gap = "S_GAP_WANTED"
    noun = "NOUN[CTRL_CLASS=HABIT]"
    is_noun = [
        "(↑ PRED) = 'BE-N <SUBJ, XCOMP>'", "(↑ N_LEMMA) = ↓1 LEMMA",
        "(↑ PREDICATIVE) = true",
    ]
    of_verb = ("OBJ-AGENT", "SUBJ", _eqs(_NOT_AV))
    of_noun = ("SUBJ", "XCOMP", is_noun)
    rules = []
    for head, (person, clause, equations) in (
        (_TRY, of_verb), (noun, of_noun)
    ):
        def asks(i: int, actor: str) -> list[str]:
            """The gap is the *ang* phrase of the clause at ``↓i``."""
            return [
                *equations, f"(↑ {clause}) = ↓{i}",
                f"(↑ {clause} {actor}) = (↑ {person})",
                f"(↑ REL-PRO) = (↑ {clause} SUBJ)",
                *([_NOT_NANG.format(i - 1)] if i > 2 else []),
            ]

        for linker, (action, actor) in product(_LINKERS, _NO_ACTOR):
            rules.append(Rule(gap, [head, "NP[CASE=GEN]", linker, action], [
                *asks(4, actor), f"(↑ {person}) = ↓2",
            ]))
        for link, (action, actor) in product(_MAYBE_LINKED, _WITH_ACTOR):
            i = len(link) + 2
            rules.append(Rule(gap, [head, *link, action], [
                *asks(i, actor), f"(↓{i} {actor} CASE)",
            ]))
    rules.append(Rule("S_GAP_WANTER", [_TRY, "S_XCOMP"], _eqs(
        _AV, "(↑ SUBJ) = (↑ REL-PRO)", "(↑ XCOMP) = ↓2",
        "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
    )))
    return rules


def _plan_rules() -> list[Rule]:
    """``ang balak niyang umalis``, ``Wala akong balak na umalis.``, ``May plano
    si Ana na umalis.`` The one who has the plan carries it out. The other words
    with ``CTRL_CLASS=HABIT`` can have such a clause too."""
    noun = "NOUN[CTRL_CLASS=HABIT]"
    is_noun = ["(↑) = ↓1", "(↑ PRED) = 'NOUN(↑ FORM)'"]
    rules = []
    for maybe_link in _MAYBE_LINKED:
        rules.append(Rule("N", [noun, *maybe_link, "S_XCOMP"], [
            *is_noun, f"(↑ XCOMP) = ↓{len(maybe_link) + 2}",
            "(↑ XCOMP REL-PRO) = (↑ POSSESSOR)", "(↑ POSSESSOR CASE)",
            "(↑ N_RC) = true",
        ]))
    for link in _LINKERS:
        rules.append(Rule("N", [noun, "NP[CASE=GEN]", link, "S_XCOMP"], [
            *is_noun, "(↑ POSS) = ↓2", "(↑ XCOMP) = ↓4",
            "(↑ XCOMP REL-PRO) = ↓2",
        ]))
        rules.append(Rule("S", [
            "PART[EXISTENTIAL, POLARITY=POS]", noun, "NP[CASE=NOM]", link,
            "S_XCOMP",
        ], [
            "(↑ PRED) = 'EXIST <SUBJ>'", "(↑ CLAUSE_TYPE) = 'EXISTENTIAL'",
            "(↑ POLARITY) = 'POS'", "(↑ HAVE) = true", "(↑ SUBJ) = ↓2",
            "(↑ SUBJ PRED) = 'NOUN(↑ FORM)'", "(↑ SUBJ POSSESSOR) = ↓3",
            "(↑ SUBJ XCOMP) = ↓5", "(↑ SUBJ XCOMP REL-PRO) = ↓3",
        ]))
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for verbs whose actor also acts in the next clause."""
    rules += _pronoun_first_rules()
    rules += _person_after_action_rules()
    rules += _someone_else_acts_rules()
    rules += _question_rules()
    rules += _plan_rules()
