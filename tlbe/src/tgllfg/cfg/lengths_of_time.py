# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/lengths_of_time.py

"""How long something takes: *tatlong oras*, *ilang taon*, *buong araw* (#334).

``LengthOfTime`` is a number or *buo* "whole" with a period or part of the day.
``LENGTH`` marks it, because *tatlong oras* "for three hours" and *kahapon*
"yesterday" are both an ``ADJUNCT``.

* Before the clause it is like *magdamag* "all night": with a linker
  (``Dalawang taon na akong nagtatrabaho.``, ``Buong umagang natulog si Ana.``)
  it is an adjunct, and without one (``Tatlong oras pala naghintay si Ana.``)
  also the focus. See :mod:`tgllfg.cfg.linked_adverbs` and
  :mod:`tgllfg.cfg.first_phrases`. *Nang* in ``Tatlong oras nang kumakain si
  Ana.`` is *na* "already" and the linker, which
  :mod:`tgllfg.clitics.placement` takes apart.
* Behind the verb and at the end of the clause it takes *nang*: ``Natulog siya
  nang tatlong oras.`` With *buo* it can do without: ``Natulog siya buong
  araw.``
* With a subject and a place it is the predicate: ``Dalawang taon na siya sa
  Maynila.`` Without a place, that is somebody's age (cfg/clause.py).
* Before *bago* or *pagkatapos* it is the ``OFFSET``: ``Umalis siya tatlong
  araw pagkatapos ng klase.`` As an adjunct, "two hours after she ate" would say
  that she ate for two hours.

References: Schachter & Otanes 1972 §6.8 (1.a), §6.11 (3) and §7.2 (4); Zamar
2023 §5.2; Ramos & Cena 1990. Kroeger 1991 has no example.
"""

from itertools import product

from ..core.feats import PARTS_OF_DAY
from ._helpers import _COMMA, _LINKERS, _number_of
from .grammar import Rule

_HEAD = "(↑) = ↓1"
_AY = "PART[LINK=AY]"
_HINDI = "PART[POLARITY=NEG]"
# *hindi*, and not *huwag* or *wala*
_NOT_WALA = ["¬ (↓1 MOOD)", "¬ (↓1 EXISTENTIAL)"]
_NANG = "PART[COMP_TYPE=TEMP_WHEN, LEMMA=nang]"
_ANG, _SA = "NP[CASE=NOM]", "NP[CASE=DAT]"
_NA = "PART[CLITIC_CLASS=2P, ASPECT_PART=ALREADY]"
_PRED = "(↑ PRED) = 'NOUN(↑ FORM)'"
_LENGTH = "(↑ LENGTH) = true"

_PERIODS = (
    "NOUN[SEM_CLASS=PERIOD]",
    *(f"NOUN[LEMMA={lemma}]" for lemma in PARTS_OF_DAY),
)
_NUMBER = (*_number_of("↓1"), "(↑ APPROX) = ↓1 APPROX")


def _phrase_rules() -> list[Rule]:
    rules = [Rule("PeriodNoun", [noun], [_HEAD, _PRED]) for noun in _PERIODS]
    # "week", without the features of *Linggo* "Sunday"
    rules.append(Rule("PeriodNoun", ["NOUN[LEMMA=linggo]"], [
        _PRED, "(↑ LEMMA) = ↓1 LEMMA", "(↑ SEM_CLASS) = 'PERIOD'",
    ]))
    for link in _LINKERS:
        rules += [
            Rule("CountedTime", ["NUM[CARDINAL]", link, "PeriodNoun"], [
                "(↑) = ↓3", _LENGTH, *_NUMBER,
            ]),
            # kalahating oras
            Rule("CountedTime", ["NOUN[LEMMA=kalahati]", link, "PeriodNoun"], [
                "(↑) = ↓3", _LENGTH, "(↑ QUANT) = 'HALF'",
            ]),
            *(
                Rule("CountedTime", [f"Q[QUANT={much}]", link, "PeriodNoun"], [
                    "(↑) = ↓3", _LENGTH, f"(↑ QUANT) = '{much}'",
                ])
                for much in ("FEW", "MANY")
            ),
            Rule("AskedTime", ["Q[QUANT=HOW_MANY]", link, "PeriodNoun"], [
                "(↑) = ↓3", _LENGTH, "(↑ QUANT) = 'HOW_MANY'",
                "(↑ WH) = true", "(↑ WH_LEMMA) = ↓1 LEMMA",
            ]),
            *(
                Rule("WholeTime", ["Q[WHOLE=true]", link, period], [
                    "(↑) = ↓3", _LENGTH, "(↑ QUANT) = 'WHOLE'",
                    "(↑ WHOLE) = true",
                ])
                for period in (
                    "PeriodNoun", "ADV[LEMMA=maghapon]", "ADV[LEMMA=magdamag]",
                )
            ),
        ]
    rules += [
        Rule("LengthOfTime", ["CountedTime"], [_HEAD]),
        Rule("LengthOfTime", ["WholeTime"], [_HEAD]),
        # As deep as ``LengthOfTime`` and as the ``FirstPhrase`` above it, so that
        # the question mark decides whether *ilang oras* is "how many hours" or
        # "a few hours" (core/pipeline.py)
        Rule("HowLong", ["AskedTime"], [_HEAD]),
        Rule("HowLongFirst", ["HowLong"], [_HEAD]),
        # isang oras at labinlimang minuto
        Rule("LengthOfTime", ["CountedTime", "PART[COORD=AND]", "CountedTime"], [
            "↓1 ∈ (↑ CONJUNCTS)", "↓3 ∈ (↑ CONJUNCTS)", "(↑ COORD) = 'AND'",
            _LENGTH,
        ]),
        Rule("LaterLength", [_NANG, "LengthOfTime"], ["(↑) = ↓2"]),
        Rule("LaterLength", ["WholeTime"], [_HEAD]),
    ]
    return rules


def _first_rules() -> list[Rule]:
    """Before the clause."""
    clauses = (
        "S", "S_GAP", "S_GAP_PREDADJ", "S_XCOMP[SUBJ_GAP=true]",
        "S_XCOMP[ACTOR_GAP=true]",
    )
    rules = []
    for clause, link in product(clauses, _LINKERS):
        rules += [
            Rule(clause, ["LengthOfTime", link, clause], [
                "(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)",
            ]),
            Rule(clause, [_HINDI, "LengthOfTime", link, clause], [
                "(↑) = ↓4", "↓2 ∈ (↑ ADJUNCT)", "(↓2 POLARITY) = 'NEG'",
                *_NOT_WALA,
            ]),
        ]
    # ``Isang araw umalis si Ana.`` "one day": before the length, because it is
    # the likelier meaning
    rules += [
        Rule(
            "FirstPhrase",
            ["NUM[CARDINAL_VALUE=1]", "PART[LINK=NG]", f"NOUN[LEMMA={day}]"],
            [
                "(↑) = ↓3", _PRED, "(↑ CARDINAL_VALUE) = ↓1 CARDINAL_VALUE",
                "(↓1 CARDINAL_VALUE) =c '1'",
            ],
        )
        for day in ("araw", *PARTS_OF_DAY)
    ]
    rules.append(Rule("FirstPhrase", ["LengthOfTime"], [_HEAD]))
    # ``Ilang oras ka natulog?``, ``Ilang taon ka nang nagtuturo?``
    rules += [
        Rule("S[Q_TYPE=WH]", ["HowLong" if link else "HowLongFirst", *link, "S"], [
            f"(↑) = ↓{len(link) + 2}", "(↑ Q_TYPE) = 'WH'",
            "(↑ WH_LEMMA) = ↓1 WH_LEMMA", "↓1 ∈ (↑ ADJUNCT)",
            f"(↓{len(link) + 2} SUBJ)",
        ])
        for link in ([], *([link] for link in _LINKERS))
    ]
    # ``Buong araw ay naglinis ako.``
    rules += [
        Rule("S", [phrase, mark, "S"], [
            "(↑) = ↓3", "(↑ TOPIC) = ↓1", "↓1 ∈ (↑ ADJUNCT)", "(↓3 SUBJ)",
        ])
        for phrase, mark in (("LengthOfTime", _AY), ("WholeTime", _COMMA))
    ]
    return rules


def _later_rules() -> list[Rule]:
    """Behind the verb, like a time in the middle of the clause, and at the end
    of the clause, where a place can follow."""
    return [
        Rule("MidTime", ["LaterLength"], [_HEAD]),
        *(
            Rule(clause, ["S", "LaterLength"], [_HEAD, "↓2 ∈ (↑ ADJUNCT)"])
            for clause in ("S", "S_TIMED")
        ),
    ]


def _predicate_rules() -> list[Rule]:
    """``Tatlong araw na kami rito.``"""
    rules = []
    for length, na in product(("CountedTime", "AskedTime"), ([], [_NA])):
        subject = len(na) + 2
        is_asked = length == "AskedTime"
        rules.append(Rule(
            "S[Q_TYPE=WH]" if is_asked else "S", [length, *na, _ANG, _SA],
            [
                "(↑ PRED) = 'BE-N <SUBJ>'", "(↑ N_LEMMA) = ↓1 LEMMA",
                "(↑ PREDICATIVE) = true", f"(↑ SUBJ) = ↓{subject}",
                f"↓{subject + 1} ∈ (↑ ADJUNCT)",
                "(↑ QUANT) = ↓1 QUANT", *_NUMBER,
                *(["↓2 ∈ (↑ ADJ)"] if na else []),
                *([
                    "(↑ Q_TYPE) = 'WH'", "(↑ WH_LEMMA) = ↓1 WH_LEMMA",
                ] if is_asked else []),
            ],
        ))
    return rules


def _offset_rules() -> list[Rule]:
    """``tatlong araw pagkatapos ng klase``, ``isang oras bago umalis si Ana``"""
    offset = ["(↑) = ↓2", "(↑ OFFSET) = ↓1"]
    return [
        *(
            Rule(phrase, ["CountedTime", phrase], offset)
            for phrase in ("PP[PREP_TYPE=AFTER]", "PP[PREP_TYPE=BEFORE]")
        ),
        *(
            Rule("SubordClause", ["CountedTime", "SubordClause"], [
                *offset, f"(↓2 SUBORD_TYPE) =c '{kind}'",
            ])
            for kind in ("TEMP_AFTER", "TEMP_BEFORE")
        ),
    ]


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for lengths of time."""
    rules += _phrase_rules()
    rules += _first_rules()
    rules += _later_rules()
    rules += _predicate_rules()
    rules += _offset_rules()


__all__ = ["register_rules"]
