# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/time_phrases.py

"""Time phrases with *noong* "in the past" and *tuwing* "every" (#334).

``PP[TIME_FRAME=PAST|PERIODIC]`` is *noong* or *tuwing* and the name of a
time, which is its ``OBJ``. ``TimeName`` is one name and ``TimeNames`` one or
several:

* a day, month, season or part of the day: *noong Lunes*, *tuwing umaga*;
* a feast or another event (``EVENT``): *noong eleksiyon*, *tuwing piyesta*;
* a time and what it belongs to: *tuwing araw ng Pasko*, *noong katapusan ng
  buwan*, *tuwing Lunes ng umaga*;
* a time with a number: *noong unang panahon*, *noong 1990*;
* several times: *tuwing Lunes, Miyerkules at Biyernes*.

``PeriodName`` is *araw*, *buwan*, *taon* or *oras*. *Noong araw* is "in the
old days", but "every day" is *araw-araw* and not *tuwing araw*. After *tuwing*
such a word needs an owner or an ordinal: *tuwing buwan ng Agosto*.

A time that is the predicate says when an event is: ``Tuwing Hunyo ang
piyesta.``

The rules for a time at the end of a clause are in :mod:`tgllfg.cfg.discourse`
and those for one after the verb in :mod:`tgllfg.cfg.between_phrases`. Clauses
with the same words, as *noong bata siya*, are in
:mod:`tgllfg.cfg.subordination`.

References: Schachter & Otanes 1972 §6.8 (*noong*, *tuwing*, and times as
"pseudo-predicates") and §3.28 (*araw ng Lunes*); Zamar 2023 §9.1.1.
"""

from itertools import product

from ._helpers import _COMMA, _LINKERS, _NOT_A_PRONOUN
from .grammar import Rule

_FRAMES = ("PERIODIC", "PAST")
_NG = "NP[CASE=GEN]"
_HEAD = "(↑) = ↓1"
_IS_EVENT = "(↓1 EVENT) =c true"
_OWNER = "(↑ POSS) = ↓2"


def _is(daughter: str, sem_class: str) -> str:
    return f"({daughter} SEM_CLASS) =c '{sem_class}'"


def _name_rules() -> list[Rule]:
    """One time."""
    owned: list[tuple[str, ...]] = [
        # araw ng Pasko, buwan ng Agosto
        (_is("↓1", "PERIOD"), _OWNER),
        # katapusan ng buwan, kaarawan ni Ana
        (_IS_EVENT, _OWNER),
        ("(↓1 LEMMA) =c 'panahon'", _OWNER),
        # umaga ng piyesta, umaga ng Lunes
        (_is("↓1", "TIME"), _OWNER, "(↓2 EVENT) =c true",
         "(↓1 LEMMA) ≠ 'panahon'"),
        (_is("↓1", "TIME"), _OWNER, _is("↓2", "DAY"),
         "(↓1 LEMMA) ≠ 'panahon'"),
        # a-katorse ng Pebrero, unang Lunes ng buwan
        (_is("↓1", "DAY"), _OWNER, _is("↓2", "MONTH")),
        (_is("↓1", "DAY"), _OWNER, _is("↓2", "PERIOD")),
        # Lunes ng umaga, like *bukas ng umaga*
        (_is("↓1", "DAY"), "(↑ TIME_N) = ↓2", _is("↓2", "TIME")),
    ]
    rules = [
        Rule("TimeName", ["N"], [_HEAD, kind])
        for kind in (
            *(_is("↓1", c) for c in ("DAY", "TIME", "MONTH", "SEASON")),
            _IS_EVENT,
        )
    ]
    rules.append(Rule("PeriodName", ["N"], [_HEAD, _is("↓1", "PERIOD")]))
    rules += [Rule("TimeName", ["N", _NG], [_HEAD, *eqs]) for eqs in owned]
    # ``noong unang panahon``, ``tuwing ikalawang Lunes``
    rules += [
        Rule("TimeName", ["NUM[ORDINAL]", linker, name], [
            "(↑) = ↓3", "(↑ ORDINAL_VALUE) = ↓1 ORDINAL_VALUE",
        ])
        for linker, name in product(_LINKERS, ("TimeName", "PeriodName"))
    ]
    # ``noong makalawa`` "the day before yesterday"
    rules.append(Rule("TimeName", ["ADV[ADV_TYPE=FREQUENCY]"], [
        _HEAD, "(↓1 LEMMA) =c 'makalawa'",
    ]))
    return rules


def _several_rules() -> list[Rule]:
    """Joined times, and *Hunyo hanggang Setyembre*."""
    rules = [
        Rule("TimeNames", ["TimeName"], [_HEAD]),
        Rule("TimeList", ["TimeName", _COMMA, "TimeName"], [
            "↓1 ∈ (↑ CONJUNCTS)", "↓3 ∈ (↑ CONJUNCTS)",
        ]),
        Rule("TimeList", ["TimeList", _COMMA, "TimeName"], [
            "(↑ CONJUNCTS) = (↓1 CONJUNCTS)", "↓3 ∈ (↑ CONJUNCTS)",
        ]),
    ]
    for coord in ("AND", "OR"):
        joined = f"(↑ COORD) = '{coord}'"
        rules.append(Rule(
            "TimeNames", ["TimeName", f"PART[COORD={coord}]", "TimeName"],
            ["↓1 ∈ (↑ CONJUNCTS)", "↓3 ∈ (↑ CONJUNCTS)", joined],
        ))
        for comma in ([], [_COMMA]):
            rules.append(Rule(
                "TimeNames",
                ["TimeList", *comma, f"PART[COORD={coord}]", "TimeName"],
                ["(↑ CONJUNCTS) = (↓1 CONJUNCTS)",
                 f"↓{len(comma) + 3} ∈ (↑ CONJUNCTS)", joined],
            ))
    # *Tuwing hapon hanggang gabi* is *tuwing hapon* and a clause with
    # *hanggang* (cfg/subordination.py)
    rules += [
        Rule("TimeNames", ["TimeName", "PART[LEMMA=hanggang]", "TimeName"], [
            "(↑ RANGE_LO) = ↓1", "(↑ RANGE_HI) = ↓3",
            _is("↓1", sem_class), _is("↓3", sem_class),
        ])
        for sem_class in ("DAY", "MONTH")
    ]
    return rules


def _phrase_rules() -> list[Rule]:
    """*Noong* or *tuwing* and the time."""
    rules = []
    for frame in _FRAMES:
        phrase, word = f"PP[TIME_FRAME={frame}]", f"PART[TIME_FRAME={frame}]"
        rules += [
            Rule(phrase, [word, "TimeNames"], [_HEAD, "(↑ OBJ) = ↓2"]),
            # ``noong 1990``
            Rule(phrase, [word, "NUM[CARDINAL]"], [
                _HEAD, "(↑ YEAR) = ↓2 CARDINAL_VALUE",
                "(↓2 DIGIT_FORM) =c true",
            ]),
            # ``noong Sabado o noong Linggo`` (Schachter & Otanes §7.19)
            *(
                Rule(
                    phrase,
                    [word, "TimeName", f"PART[COORD={coord}]", word, "TimeName"],
                    [
                        _HEAD, "↓2 ∈ (↑ OBJ CONJUNCTS)",
                        "↓5 ∈ (↑ OBJ CONJUNCTS)", f"(↑ OBJ COORD) = '{coord}'",
                    ],
                )
                for coord in ("AND", "OR")
            ),
        ]
    phrase, noong = "PP[TIME_FRAME=PAST]", "PART[TIME_FRAME=PAST]"
    rules.append(Rule(phrase, [noong, "PeriodName"], [_HEAD, "(↑ OBJ) = ↓2"]))
    # ``noong minsan`` "once", ``noong nakaraan`` "in the past"
    rules += [
        Rule(phrase, [noong, word], [
            _HEAD, "(↑ OBJ) = ↓2", f"(↓2 LEMMA) =c '{lemma}'",
        ])
        for word, lemma in (
            ("ADV[ADV_TYPE=FREQUENCY]", "minsan"), ("ADJ", "nakaraan"),
        )
    ]
    for name in ("TimeName", "PeriodName"):
        number = "(↑ OBJ CARDINAL_VALUE) = ↓{} CARDINAL_VALUE"
        rules += [
            # ``noong isang linggo`` "last week". Only *isang*: ``noong
            # limang taon siya`` is "when she was five".
            Rule(phrase, [noong, "NUM[CARDINAL]", "PART[LINK=NG]", name], [
                _HEAD, "(↑ OBJ) = ↓4", number.format(2),
                "(↓2 CARDINAL_VALUE) =c '1'",
            ]),
            # ``noong nakaraang dalawang taon`` "the past two years"
            Rule(phrase, [
                noong, "ADJ", "PART[LINK=NG]", "NUM[CARDINAL]",
                "PART[LINK=NG]", name,
            ], [
                _HEAD, "(↑ OBJ) = ↓6", number.format(4),
                "↓2 ∈ (↑ OBJ ADJ-MOD)", "(↓2 LEMMA) =c 'nakaraan'",
            ]),
        ]
    return rules


def _position_rules() -> list[Rule]:
    """The time before a clause and as the predicate."""
    rules = []
    for frame in _FRAMES:
        phrase = f"PP[TIME_FRAME={frame}]"
        # ``Noong Lunes, umalis si Ana.``, like ``Bukas, aalis si Ana.``
        rules.append(Rule("S", [phrase, _COMMA, "S"], [
            "(↑) = ↓3", "(↑ TOPIC) = ↓1", "↓1 ∈ (↑ ADJUNCT)",
            # A second noun before a comma would become one topic with the
            # time: ``Tuwing Lunes, [Martes at Biyernes, umaalis ako].``
            "¬ (↓1 CONJUNCTS)", "¬ (↓1 SEM_CLASS)", "¬ (↓1 ADV_TYPE)",
            _NOT_A_PRONOUN,
        ]))
        # ``Ang piyesta ay hindi tuwing Hunyo.`` Without *ay*, *hindi* is
        # outside the clause.
        for (time, subject), is_event in product(
            ((1, 2), (3, 1), (4, 1)),
            # *ang piyesta*, *iyon*, or *ang piyesta at ang sayawan*. An event
            # isn't a person: ``Noong bata siya`` is a clause.
            (["(↓{0} PRED)", "¬ (↓{0} HUMAN)"], ["(↓{0} COORD)"]),
        ):
            after_ay = subject == 1
            hindi = ["PART[POLARITY=NEG]"] if time == 4 else []
            rules.append(Rule(
                "S",
                ["NP[CASE=NOM]", "PART[LINK=AY]", *hindi, phrase] if after_ay
                else [phrase, "NP[CASE=NOM]"],
                [
                    "(↑ PRED) = 'BE-PP <SUBJ>'",
                    f"(↑ SUBJ) = ↓{subject}",
                    f"(↑ PRED-PP) = ↓{time}",
                    "(↑ PREDICATIVE) = true",
                    *(["(↑ TOPIC) = ↓1"] if after_ay else []),
                    *([
                        "(↑ POLARITY) = 'NEG'", "¬ (↓3 MOOD)",
                        "¬ (↓3 EXISTENTIAL)",
                    ] if hindi else []),
                    *(e.format(subject) for e in is_event),
                ],
            ))
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for *noong* and *tuwing* phrases."""
    rules += _name_rules()
    rules += _several_rules()
    rules += _phrase_rules()
    rules += _position_rules()
