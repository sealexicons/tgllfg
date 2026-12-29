# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/first_phrases.py

"""A time before the clause (#334).

* Without a comma or *ay*, it is the ``FOCUS`` of the clause: ``Kahapon siya
  kumain.`` "It was yesterday that she ate". Schachter & Otanes 1972 §7.2 call
  this "emphatic inversion" and Kroeger 1991 §4.3.1 "Adjunct Fronting", in
  which "the fronted element bears the Focus function". *Hindi* and the time
  are one phrase (Kroeger 1991 ch. 5 (39c)), so *hindi* denies the time and not
  the clause: ``Hindi kahapon bumili si David.``
* With a comma or *ay*, it is the ``TOPIC``. The rules are in
  :mod:`tgllfg.cfg.clause` and :mod:`tgllfg.cfg.extraction`; here are those for
  a clause that has a topic of its own: ``Bukas, ang bata ay tatakbo.``,
  ``Kahapon, alas otso, kumain ako.`` The time is then only an adjunct.

``FirstTime`` is a time that can be the focus. A pronoun follows all of it, and
not its first word (:mod:`tgllfg.clitics.placement`).
"""

from itertools import product

from ..core.feats import PARTS_OF_DAY, TIME_CLASSES
from ._helpers import _COMMA, _LINKERS, _NOT_A_PRONOUN
from .grammar import Rule

_HEAD = "(↑) = ↓1"
_ANG, _NG, _SA = "NP[CASE=NOM]", "NP[CASE=GEN]", "NP[CASE=DAT]"
_AY = "PART[LINK=AY]"
_AY_CLAUSE = "S[FRONT=ANG]"
_SA_MARKER = "ADP[CASE=DAT, MARKER=SA, DEM=false]"

# The clause after a time: with a verb, or any other with a subject. A time as
# the predicate is left out: ``Alas otso bukas ang miting.``
_VERB = ["(↓{0} VOICE)"]
_NO_VERB = [
    "(↓{0} SUBJ)", "¬ (↓{0} VOICE)", "¬ (↓{0} ADV_LEMMA)", "¬ (↓{0} PRED-PP)",
]


def _noun_rules() -> list[Rule]:
    """``TimeNoun``: the noun after *sa* and what belongs to it. With ``N`` or
    ``NP`` and an equation for each ``SEM_CLASS``, every *sa* phrase would
    have six times as many trees."""
    kinds = (*(f"SEM_CLASS={c}" for c in TIME_CLASSES), "EVENT")
    return [
        *(
            Rule("TimeNoun", [f"NOUN[{kind}]"], [
                _HEAD, "(↑ PRED) = 'NOUN(↑ FORM)'",
            ])
            for kind in kinds
        ),
        # *sa katapusan ng buwan*, and *sa Lunes ng umaga* like *bukas ng umaga*
        Rule("TimeNoun", ["TimeNoun", _NG], [
            _HEAD, "(↑ POSS) = ↓2", "¬ (↓1 DAY_VALUE)",
        ]),
        Rule("TimeNoun", ["TimeNoun", _NG], [
            _HEAD, "(↑ TIME_N) = ↓2", "(↓1 DAY_VALUE)",
            "(↓2 SEM_CLASS) =c 'TIME'",
        ]),
        # *sa araw na ito*
        *(
            Rule("TimeNoun", ["TimeNoun", linker, "DET[CASE=NOM, DEM]"], [
                _HEAD, "(↑ DEIXIS) = ↓3 DEIXIS",
            ])
            for linker in _LINKERS
        ),
        # *sa unang araw*, *sa isang buwan*
        Rule("TimeNoun", ["NUM[ORDINAL]", "PART[LINK=NG]", "TimeNoun"], [
            "(↑) = ↓3", "(↑ ORDINAL_VALUE) = ↓1 ORDINAL_VALUE",
        ]),
        Rule("NumberedTime", ["NUM[CARDINAL]", "PART[LINK=NG]", "TimeNoun"], [
            "(↑) = ↓3", "(↑ CARDINAL_VALUE) = ↓1 CARDINAL_VALUE",
        ]),
    ]


def _time_rules() -> list[Rule]:
    rules = [
        Rule("FirstTime", [phrase], [_HEAD]) for phrase in ("DayP", "ClockTime")
    ]
    # Two times would become one: ``Noong Lunes [alas otso siya kumain].``
    rules += [
        Rule("FirstTime", [f"PP[TIME_FRAME={frame}]"], [
            _HEAD, "¬ (↓1 SEM_CLASS)", "¬ (↓1 ADV_TYPE)",
        ])
        for frame in ("PERIODIC", "PAST")
    ]
    # ``Sa Sabado siya kakain.``, ``Sa Pasko ako aalis.``, ``Sa isang buwan
    # siya aalis.``
    rules += [
        Rule("FirstTime", [_SA_MARKER, time], [
            "(↑) = ↓2", "(↑ CASE) = 'DAT'", "(↑ MARKER) = ↓1 MARKER",
        ])
        for time in ("TimeNoun", "NumberedTime")
    ]
    # ``Sa ngayon wala akong oras.`` "for now"
    rules.append(Rule(
        "FirstTime", [_SA_MARKER, "ADV[ADV_TYPE=TIME, DEIXIS_TIME=PRES]"],
        ["(↑) = ↓2", "(↑ CASE) = 'DAT'", "(↑ MARKER) = ↓1 MARKER"],
    ))
    # *taun-taon* "every year", but not *lagi* or *madalas*, which take a linker
    rules.append(Rule(
        "FirstTime", ["ADV[ADV_TYPE=FREQUENCY, FREQ_VALUE=DISTRIBUTIVE]"],
        [_HEAD],
    ))
    # ``Umaga siya kumain.`` The *nang* of *Kumain siya nang umaga* is gone
    # (Schachter & Otanes 1972 §7.2). Only before a verb: *Magandang hapon,
    # kumusta ka?* is a greeting.
    rules += [
        Rule("PartOfDay", [f"NOUN[LEMMA={lemma}]"], [
            _HEAD, "(↑ PRED) = 'NOUN(↑ FORM)'",
        ])
        for lemma in PARTS_OF_DAY
    ]
    # ``Bukas ng gabi nang alas otso siya aalis.`` (Kroeger 1991 ch. 5 (22a))
    rules += [
        Rule("LaterTime", [phrase], [_HEAD])
        for phrase in ("NangTime", "ClockTime")
    ]
    return rules


def _focus_rules() -> list[Rule]:
    rules = []
    for hindi, later, (time, clause) in product(
        ([], ["PART[POLARITY=NEG]"]), ([], ["LaterTime"]),
        (("FirstTime", _VERB), ("FirstTime", _NO_VERB), ("PartOfDay", _VERB)),
    ):
        first = len(hindi) + 1
        last = first + len(later) + 1
        rules.append(Rule(
            "S", [*hindi, time, *later, "S"],
            [
                f"(↑) = ↓{last}",
                f"(↑ FOCUS) = ↓{first}",
                *(f"↓{i} ∈ (↑ ADJUNCT)" for i in range(first, last)),
                # not ``Bukas [ng gabi, kumain siya].``
                f"¬ (↓{last} TOPIC)",
                *([
                    f"(↓{first} POLARITY) = 'NEG'",
                    "¬ (↓1 MOOD)", "¬ (↓1 EXISTENTIAL)",
                ] if hindi else []),
                *(e.format(last) for e in clause),
            ],
        ))
    return rules


def _outer_time_rules() -> list[Rule]:
    """Before a comma or *ay*, and a clause that has its own topic."""
    # ``NumberedTime`` is for ``Isang araw, ang bata ay tumakbo.``
    rules = [
        Rule("S", [phrase, mark, _AY_CLAUSE], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)",
        ])
        for phrase, mark in (
            *product(("AdvP", "PP", _SA), (_COMMA, _AY)),
            ("NumberedTime", _COMMA), ("ClockTime", _COMMA),
        )
    ]
    # ``Kahapon, alas otso, kumain ako.``
    rules.append(Rule("S", ["FirstTime", _COMMA, "ClockTime", _COMMA, "S"], [
        "(↑) = ↓5", "(↑ TOPIC) = ↓1", _NOT_A_PRONOUN,
        "↓1 ∈ (↑ ADJUNCT)", "↓3 ∈ (↑ ADJUNCT)",
    ]))
    return rules


def _mark_ay_clauses(rules: list[Rule]) -> None:
    """Give a clause that starts with an *ang* phrase and *ay* a category of
    its own, which is still an ``S``. With a plain ``S`` and the equation ``(↓3
    TOPIC)``, every comma after a time would double the trees."""
    for rule in rules:
        if rule.lhs == "S" and rule.rhs[:2] == [_ANG, _AY]:
            rule.lhs = _AY_CLAUSE


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for a time before the clause. This comes last, because
    it also marks the clauses with *ay* among `rules`."""
    _mark_ay_clauses(rules)
    rules += _noun_rules()
    rules += _time_rules()
    rules += _focus_rules()
    rules += _outer_time_rules()
