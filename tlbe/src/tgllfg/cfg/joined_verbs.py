# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/joined_verbs.py

"""Verbs that *at* and the like join, with phrases they share (#332).

* The shared phrase comes last: ``Kumain at uminom ang bata.``, ``Niluto at
  kinain ko ang isda.``, ``Huhugasan ko at pupunasan mo ang mga plato.``
* It comes in the first clause: ``Kumain ang bata at uminom.``

They share the *ang* phrase. Only if a verb with the actor in a *ng* phrase
comes first, and the second has its actor as the *ang* phrase, is it that
actor: in ``Hinalikan ni David si Linda at umalis.`` David left.

References: Schachter & Otanes 1972 §7.19; Kroeger 1991 §2.8, (28) to (31),
and ch. 5, note 58; Ramos & Cena 1990 pp. 150-152. Kroeger has two rules here:
clauses share their *ang* phrase, and in a story the one who acts goes on
acting. His (31) has *at saka* "and then". With *kaya* "so" only the first rule
holds: in ``Tinukso ni Juan ang bata, kaya umiyak.`` the child cried (Schachter
& Otanes §6.16).
"""

from collections.abc import Iterable
from itertools import product

from ._helpers import _NG_ACTOR, _no_ng_actor
from .grammar import Rule

_COMMA = "PUNCT[PUNCT_CLASS=COMMA]"


def _joined(
    rhs: list[str], coord: str, clauses: Iterable[int], *equations: str
) -> Rule:
    """The clauses at these places in `rhs`, joined."""
    return Rule("S", rhs, [
        *(f"↓{i} ∈ (↑ CONJUNCTS)" for i in clauses),
        f"(↑ COORD) = '{coord}'",
        *(["(↑ Q_TYPE) = 'ALTERNATIVE'"] if coord == "OR" else []),
        *equations,
    ])


def _shares_ang(gap: int, whole: int) -> tuple[str, ...]:
    """The clause at `gap` has the *ang* phrase of the one at `whole`."""
    return (
        f"(↓{gap} REL-PRO) = (↓{whole} SUBJ)",
        *([f"(↓{whole} VOICE)"] if whole > gap else []),
        f"(↓{whole} SUBJ CASE)",
        f"(↑ SUBJ) = (↓{whole} SUBJ)",
        f"¬ (↓{whole} COORD)",
        # ``Kapag umuulan ay umuuwi siya at natutulog.``: both, when it rains
        f"¬ (↓{whole} TOPIC)",
    )


def _shares_actor(gap: int, whole: int) -> tuple[str, ...]:
    return (
        f"(↓{gap} OBJ-AGENT) = (↓{whole} {_NG_ACTOR})",
        f"(↓{gap} OBJ-AGENT CASE)",
    )


def _phrase_last_rules() -> list[Rule]:
    """``Kumain at uminom ang bata.``, ``Kumanta, sumayaw, at tumawa ang mga
    bata.`` The last clause has a verb, unlike *Juan ang pansit* "the noodles
    are Juan" in ``Kinain nina Lito at Juan ang pansit.``"""
    rules = []
    for gap in ("S_GAP", "S_GAP_NA"):
        # ``kumanta, sumayaw,``
        many = f"{gap}_LIST"
        rules += [
            Rule(many, [gap, _COMMA], [
                "↓1 ∈ (↑ CONJUNCTS)", "(↑ REL-PRO) = (↓1 REL-PRO)",
                *_same_actor(gap, 1),
            ]),
            Rule(many, [many, gap, _COMMA], [
                "(↑) = ↓1", "↓2 ∈ (↑ CONJUNCTS)",
                "(↑ REL-PRO) = (↓2 REL-PRO)", *_same_actor(gap, 2),
            ]),
        ]
        for coord, before in product(("AND", "OR"), ([], [gap])):
            at = f"PART[COORD={coord}]"
            if before:
                rules.append(_joined(
                    [gap, at, "S"], coord, (1, 3), *_shares_ang(1, 3),
                    *_fits(gap, 1, 3),
                ))
            last = len(before) + 3
            rules.append(_joined(
                [many, *before, at, "S"], coord, range(2, last + 1, 2)
                if before else (last,),
                "(↑) = ↓1", *_shares_ang(1, last), *_fits(gap, 1, last),
                *(_shares_ang(2, last)[:1] if before else ()),
                *(_fits(gap, 2, last) if before else ()),
            ))
    # Each has its own actor: ``Huhugasan ko at pupunasan mo ang mga plato.``
    for coord in ("AND", "OR"):
        rules.append(_joined(
            ["S_GAP", f"PART[COORD={coord}]", "S"], coord, (1, 3),
            *_shares_ang(1, 3), "(↓1 OBJ-AGENT CASE)",
        ))
    return rules


def _same_actor(gap: str, clause: int) -> tuple[str, ...]:
    if gap == "S_GAP":
        return _no_ng_actor(f"↓{clause}")
    return (f"(↑ OBJ-AGENT) = (↓{clause} OBJ-AGENT)",)


def _fits(gap: str, clause: int, whole: int) -> tuple[str, ...]:
    """In ``Pumunta at binili niya ang isda.`` the fish didn't go."""
    if gap == "S_GAP":
        return (*_no_ng_actor(f"↓{clause}"), *_no_ng_actor(f"↓{whole}"))
    return _shares_actor(clause, whole)


def _phrase_first_rules() -> list[Rule]:
    """``Kumain ang bata at uminom.``, ``Niluto ko ang isda at kinain.``"""
    rules = []
    # In ``Gusto kong matulog at kumain.`` both are wanted: S_XCOMP
    no_ng_actor = ["¬ (↓1 XCOMP)", *_no_ng_actor("↓1")]
    ng_actor = "(↓1 OBJ-AGENT CASE)"
    for coord, pause in product(("AND", "OR", "BUT", "SO"), ([], [_COMMA])):
        at = [*pause, f"PART[COORD={coord}]"]
        gap = len(at) + 2
        last = f"↓{gap}"

        def add(clause: str, *equations: str) -> None:
            rules.append(_joined(
                ["S", *at, clause], coord, (1, gap), *equations,
            ))

        for clause in ("S_GAP", "PRED_GAP"):
            # In ``Kumain kayo ng kendi at matatamis.`` the adjective is
            # about more food, and in ``Matalino siya at mabait.`` about her
            is_food = clause == "PRED_GAP" and at == ["PART[COORD=AND]"]
            add(clause, *_shares_ang(gap, 1), *no_ng_actor,
                *(["¬ (↓1 VOICE)"] if is_food else []))
            if coord == "SO":
                for person in (
                    "(↓1 SUBJ HUMAN) =c true",
                    "(↓1 SUBJ SEM_CLASS) =c 'PERSON'",
                ):
                    add(clause, *_shares_ang(gap, 1), ng_actor, person)
        if coord == "AND":
            # Lights fall and people sleep, and both verbs have *na-*
            add("S_GAP", f"({last} REL-PRO) = (↓1 {_NG_ACTOR})",
                f"({last} REL-PRO CASE)", "¬ (↓1 COORD)", f"({last} VOICE) =c 'AV'",
                f"({last} MOOD) ≠ 'NVOL'")
            add("S_GAP", *_shares_ang(gap, 1), ng_actor,
                f"({last} OBJ-AGENT CASE)")
            add("S_GAP_NA", *_shares_ang(gap, 1), *_shares_actor(gap, 1))
        if coord in ("AND", "OR"):
            # ``Kumain siya, uminom, at natulog.``
            rules.append(_joined(
                ["S", _COMMA, "S_GAP", *at, "S_GAP"], coord,
                (1, 3, gap + 2), *_shares_ang(3, 1),
                f"(↓{gap + 2} REL-PRO) = (↓1 SUBJ)", *no_ng_actor,
            ))
    return rules


def _after_pagkatapos_rules() -> list[Rule]:
    """``pagkatapos kumain at uminom ni Ana``"""
    return [
        Rule("S_NG_ACTOR", ["S_GAP", f"PART[COORD={coord}]", "S_NG_ACTOR"], [
            "↓1 ∈ (↑ CONJUNCTS)", "↓3 ∈ (↑ CONJUNCTS)",
            f"(↑ COORD) = '{coord}'",
            "(↓1 REL-PRO) = (↓3 SUBJ)", "(↓1 VOICE) =c 'AV'",
        ])
        for coord in ("AND", "OR")
    ]


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for verbs that share a phrase."""
    rules += _phrase_last_rules()
    rules += _phrase_first_rules()
    rules += _after_pagkatapos_rules()
