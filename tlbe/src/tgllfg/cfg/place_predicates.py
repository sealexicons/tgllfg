# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/place_predicates.py

"""A place, a time or a *para sa* phrase as the predicate (#289, #334).

* *Wala* "not at" is used where *nasa* is (Schachter & Otanes 1972 §7.14)::

      Wala siya sa bahay.             "She isn't at home."
      Wala siya.                      not here, or not at an understood place
      Ang bata ay wala sa bahay.
      Sino ang wala sa bahay?
      ang batang wala sa bahay

  A pronoun comes second, so :mod:`tgllfg.clitics.placement` leaves it behind
  *wala*. It must stand alone: ``Wala akong nakita.`` is "I saw nothing", not
  "I, who saw, am not here".

  A time can stand anywhere behind *wala*: ``Wala siya kahapon sa bahay.``,
  ``Wala ka sa Sabado.`` "you won't be here on Saturday". Every *sa* phrase is
  read both as the place and as the time, and :mod:`tgllfg.lmt.place_predicates`
  rejects the wrong one. With an equation for each class of time nouns there
  would be five times as many rules. The place comes first in ``Wala sa bahay
  ang bata.``, for which :mod:`tgllfg.cfg.negation` has the rule.

* Any such phrase can follow *ay* (Zamar 2023 §11.1.2), and so can *hindi* and
  the phrase (§11.4.3)::

      Ang kaarawan ko ay sa Biyernes.
      Ang kaarawan ko ay hindi sa Biyernes.
      Ang isda ay para sa bata.
      Ang miting ay bukas.

  The analysis is the one of ``Sa Biyernes ang kaarawan ko.``, for which
  :mod:`tgllfg.cfg.clause` and :mod:`tgllfg.cfg.time_phrases` have the rules.

* It can follow *ang*, with nothing for it to describe (Schachter & Otanes 1972
  §3.24): ``Alin ang sa iyo?``, ``Pinag-usapan nila ang tungkol sa giyera.``

* A phrase with a preposition describes a noun too, behind a linker (§3.14):
  ``telegramang para sa iyo``.

The phrase without its subject isn't an ``S_GAP``, as other clauses like that
are, but has categories of its own for each of these places. Otherwise, *ang
kanyang bahay* would start with "the one that is hers", *para sa aking bahay*
could be "a house for me", and *walang bisikleta* an absent bicycle.
"""

from itertools import product

from .grammar import Rule

_ANG, _NG, _SA = "NP[CASE=NOM]", "NP[CASE=GEN]", "NP[CASE=DAT]"
_AY = "PART[LINK=AY]"
_SA_MARKER = "ADP[CASE=DAT, MARKER=SA, DEM=false]"
_HINDI = "PART[POLARITY=NEG]"
_WALA = "PART[EXISTENTIAL, POLARITY=NEG]"
_IS_WALA = ["(↓1 EXISTENTIAL) =c true", "(↓1 POLARITY) =c 'NEG'"]
_IS_HINDI = "¬ (↓{0} MOOD)", "¬ (↓{0} EXISTENTIAL)"

_HEAD = "(↑) = ↓1"
_ADJUNCT = "↓{} ∈ (↑ ADJUNCT)"
_PLACE = "(↑ LOC) = ↓{}", "¬ (↓{} WH)"
_UNDERSTOOD = "(↑ LOC PRED) = 'PRO'"
_GAP = "(↑ SUBJ) = (↑ REL-PRO)"
_PREDICATIVE = "(↑ PREDICATIVE) = true"
_BE_LOC = [
    "(↑ PRED) = 'BE-LOC <SUBJ>'", _PREDICATIVE,
    "(↑ CLAUSE_TYPE) = 'LOCATIVE_CLEFT'",
]


def _gap_rules() -> list[Rule]:
    """The phrase without its subject."""
    located = [*_BE_LOC, _GAP, "(↑ LOC) = ↓1"]
    rules = [
        Rule(gap, [phrase], equations)
        for gap, phrase in (("SaGap", _SA), ("MarkedSaGap", "MarkedSa"))
        for equations in (
            [*located, "(↓1 PRED)", "¬ (↓1 WH)"],
            # ``Ang libro ay akin.``
            [
                "(↑ PRED) = 'BE-DAT <SUBJ>'", _PREDICATIVE, _GAP,
                "(↑ POSSESSOR) = ↓1", "¬ (↓1 PRED)", "¬ (↓1 WH)",
                "¬ (↓1 CARDINAL_VALUE)", "¬ (↓1 TIME_VALUE)",
            ],
        )
    ]
    # ``Ang miting ay sa 2020.``, ``Ang miting ay sa alas otso.``
    rules.append(Rule("SaGap", ["SaNumber"], located))
    rules += [
        Rule("SaNumber", [_SA_MARKER, number], [
            "(↑ CASE) = 'DAT'", "(↑ MARKER) = ↓1 MARKER", *equations,
        ])
        for number, equations in (
            ("NUM[DIGIT_FORM]", [
                "(↑ CARDINAL_VALUE) = ↓2 CARDINAL_VALUE",
                "(↓2 DIGIT_FORM) =c true",
            ]),
            # *Ala una* and the like are nouns, and have the rule above
            ("ClockTime", ["(↑) = ↓2", "¬ (↓2 PRED)"]),
        )
    ]
    rules += [
        Rule("PrepGap", [f"PP[PREP_TYPE={kind}]"], [
            "(↑ PRED) = 'BE-PP <SUBJ>'", _PREDICATIVE, _GAP,
            "(↑ PRED-PP) = ↓1", "¬ (↓1 OBJ WH)",
        ])
        for kind in ("SOURCE", "BENEFICIARY", "TOPIC", "REASON")
    ]
    rules += [
        Rule("AwayGap", ["Wala", *when], [
            _HEAD, _GAP, _UNDERSTOOD, *([_ADJUNCT.format(2)] if when else []),
        ])
        for when in ([], [_SA])
    ]
    for place, sa in (("AfterAy", "SaGap"), ("AfterAng", "MarkedSaGap")):
        rules += [
            Rule(place, [gap], [_HEAD]) for gap in (sa, "PrepGap", "AwayGap")
        ]
        rules += [
            Rule(place, [_HINDI, gap], [
                "(↑) = ↓2", "(↑ POLARITY) = 'NEG'",
                *(e.format(1) for e in _IS_HINDI),
            ])
            for gap in (sa, "PrepGap")
        ]
    return rules


def _marked_sa_rules(rules: list[Rule]) -> list[Rule]:
    """``MarkedSa`` is a *sa* phrase that does start with *sa* or *kay*, unlike
    *kanya*: copies of the rules for *sa* and a pronoun or a noun, and for its
    owner."""
    copies = []
    for rule in rules:
        rhs = rule.rhs
        if rule.lhs != _SA:
            continue
        if rhs[0].startswith("ADP[CASE=DAT") and rhs[1:] in (
            ["N"], ["PRON[CASE=DAT]"], ["PART[PLURAL_MARKER=true]", "N"],
            ["PRON[CASE=DAT]", "PART[LINK=NA]", "N"],
            ["PRON[CASE=DAT]", "PART[LINK=NG]", "N"],
        ):
            copies.append(Rule("MarkedSa", list(rhs), list(rule.equations)))
        elif rhs == [_SA, _NG]:
            copies.append(Rule("MarkedSa", ["MarkedSa", _NG], list(rule.equations)))
    return copies


def _position_rules() -> list[Rule]:
    """Where a phrase without its subject can stand."""
    rules = [
        # ``Ang miting ay sa bahay.``
        Rule("S", [_ANG, _AY, "AfterAy"], [
            "(↑) = ↓3", "(↑ TOPIC) = ↓1", "(↑ REL-PRO) = ↓1",
        ]),
    ]
    # ``Alin ang sa iyo?``, ``ang mga para sa bata``
    for several in ([], ["PART[PLURAL_MARKER=true]"]):
        gap = len(several) + 2
        rules.append(Rule(
            _ANG, ["DET[CASE=NOM, DEM=false]", *several, "AfterAng"], [
                "(↑ PRED) = 'PRO'", "(↑ CASE) = 'NOM'",
                "(↑ MARKER) = ↓1 MARKER", f"↓{gap} ∈ (↑ ADJ)",
                f"(↓{gap} REL-PRO PRED) = 'PRO'",
                f"(↓{gap} REL-PRO CASE) = 'NOM'",
                *(["(↑ NUM) = 'PL'"] if several else []),
            ],
        ))
    # ``ang librong para sa bata``, like the relative clauses in
    # cfg/extraction.py
    for link, head in product(("NA", "NG"), ("N", _ANG, _NG, _SA)):
        rules.append(Rule(head, [head, f"PART[LINK={link}]", "PrepGap"], [
            "¬ (↓2 LEMMA)", _HEAD, "↓3 ∈ (↑ ADJ)",
            "(↓3 REL-PRO PRED) = (↓1 PRED)",
            "(↑ N_RC) = true" if head == "N"
            else "(↓3 REL-PRO CASE) = (↓1 CASE)",
        ]))
    # ``Ang miting ay bukas.``, ``Ang miting ay hindi bukas.``
    for hindi in ([], [_HINDI]):
        time = len(hindi) + 3
        rules.append(Rule("S", [_ANG, _AY, *hindi, "ADV[ADV_TYPE=TIME]"], [
            "(↑ PRED) = 'ADV <SUBJ>'", "(↑ SUBJ) = ↓1", "(↑ TOPIC) = ↓1",
            f"(↑ ADV_LEMMA) = ↓{time} LEMMA", f"(↑ ADV_TYPE) = ↓{time} ADV_TYPE",
            _PREDICATIVE, f"(↓{time} ADV_TYPE) =c 'TIME'", f"¬ (↓{time} WH)",
            "¬ (↓1 HUMAN)",
            *(["(↑ POLARITY) = 'NEG'"] if hindi else []),
            *(e.format(3) for e in _IS_HINDI if hindi),
        ]))
    return rules


def _wala_rules() -> list[Rule]:
    """*Wala* and its subject, place and time, in any order but the one with
    the place right behind *wala* and then the subject."""
    rules = [
        Rule("Wala", [_WALA], [*_BE_LOC, "(↑ POLARITY) = 'NEG'", *_IS_WALA]),
        Rule("WalaSubject", ["PRON[CASE=NOM]"], [_HEAD]),
        # ang bata, si Juan, ito
        Rule("WalaSubject", [_ANG], [_HEAD, "(↓1 PRED)"]),
        # si Juan at si Maria
        Rule("WalaSubject", [_ANG], [_HEAD, "(↓1 COORD)"]),
    ]
    time, place = "MidTime", "place"
    sa_time, subject = "sa_time", "WalaSubject"
    orders = [
        [subject, *rest]
        for rest in (
            [], [place], [sa_time], [time, place], [sa_time, place],
            [place, sa_time],
        )
    ] + [
        # A time in front of the subject
        [time, subject], [time, subject, place], [time, place, subject],
        [place, time, subject], [sa_time, subject],
        [sa_time, subject, place], [sa_time, place, subject],
    ]
    for order in orders:
        equations = [_HEAD]
        for position, part in enumerate(order, 2):
            if part == subject:
                equations.append(f"(↑ SUBJ) = ↓{position}")
            elif part == place:
                equations += [e.format(position) for e in _PLACE]
            else:
                equations.append(_ADJUNCT.format(position))
        if place not in order:
            equations.append(_UNDERSTOOD)
        rules.append(Rule(
            "S",
            ["Wala", *(_SA if p in (place, sa_time) else p for p in order)],
            equations,
        ))
    return rules


def _wala_gap_rules() -> list[Rule]:
    """``Sino ang wala sa bahay?``, ``ang batang wala sa bahay``"""
    rules = []
    for before, after in (([], []), (["MidTime"], []), ([_SA], []), ([], [_SA])):
        place = len(before) + 2
        rules.append(Rule("S_GAP", [_WALA, *before, "SaGap", *after], [
            f"(↑) = ↓{place}", "(↑ POLARITY) = 'NEG'", *_IS_WALA,
            *([_ADJUNCT.format(2)] if before else []),
            *([_ADJUNCT.format(3)] if after else []),
        ]))
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for a place, time or *para sa* phrase as the
    predicate."""
    rules += _marked_sa_rules(rules)
    rules += _gap_rules()
    rules += _position_rules()
    rules += _wala_rules()
    rules += _wala_gap_rules()
