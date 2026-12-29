# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/time_predicates.py

"""What time or day it is: a sentence without a subject (#334).

* ``Alas dos na.``, ``Gabi na.`` The rules for a clock time or a part of the day
  alone are in :mod:`tgllfg.cfg.clause`. *Na*, *pa* or a time such as *ngayon*
  goes with it "more or less obligatorily" (Schachter & Otanes 1972 §7.21).
  So a clause can only be joined to a clock time with *na* or *pa*: ``Alas otso
  na at umalis siya.`` In ``nang alas otso at umalis siya``, the time says when
  something else happened.
* ``Lunes na.``, ``Lunes ngayon.``, ``Ngayon ay Lunes.`` A day needs one of
  them here, because *Lunes* alone would make a clause out of every day in a
  list.
* ``bago mag-alas singko``, ``Mag-aalas dos na.`` *Mag-* makes a verb of the
  time, for one that is still to come (Schachter & Otanes 1972 §6.15 (4.a),
  §7.21). :func:`tgllfg.text.multiword.split_clock_prefix` takes it off.
"""

from itertools import product

from ._helpers import _COMMA
from .grammar import Rule

_HEAD = "(↑) = ↓1"
_PARTICLES = tuple(
    f"PART[CLITIC_CLASS=2P, ASPECT_PART={aspect}]"
    for aspect in ("ALREADY", "STILL")
)
_IS_TIME = "(↓{} ADV_TYPE) =c 'TIME'"


def _day_rules() -> list[Rule]:
    rules = [
        Rule("DayName", [f"NOUN[SEM_CLASS={kind}]"], [
            _HEAD, "(↑ PRED) = 'BE-TIME'", "(↑ PREDICATIVE) = true",
        ])
        for kind in ("DAY", "MONTH", "SEASON")
    ]
    rules += [
        Rule("DayNow", ["DayName", particle], [_HEAD, "↓2 ∈ (↑ ADJ)"])
        for particle in _PARTICLES
    ]
    rules += [
        Rule("S", ["DayNow"], [_HEAD]),
        Rule("S", ["DayName", "AdvP"], [
            _HEAD, "↓2 ∈ (↑ ADJUNCT)", _IS_TIME.format(2),
        ]),
        *(
            Rule("S", ["AdvP", "PART[LINK=AY]", day], [
                "(↑) = ↓3", "(↑ TOPIC) = ↓1", "↓1 ∈ (↑ ADJUNCT)",
                _IS_TIME.format(1),
            ])
            for day in ("DayName", "DayNow")
        ),
    ]
    return rules


def _joined_rules() -> list[Rule]:
    rules = [
        Rule("S_CLOCK_NOW", [clause, particle], [_HEAD, "↓2 ∈ (↑ ADJ)"])
        for clause, particle in (
            *(("S_CLOCK", particle) for particle in _PARTICLES),
            ("S_CLOCK_NOW", "PART[CLITIC_CLASS=2P]"),
        )
    ]
    for coord, comma, clauses in product(
        ("AND", "BUT", "SO"), ([], [_COMMA]),
        (("S_CLOCK_NOW", "S"), ("S", "S_CLOCK_NOW")),
    ):
        first, second = clauses
        last = len(comma) + 3
        clause = 1 if first == "S" else last
        rules.append(Rule(
            "S", [first, *comma, f"PART[COORD={coord}]", second], [
                "↓1 ∈ (↑ CONJUNCTS)", f"↓{last} ∈ (↑ CONJUNCTS)",
                f"(↑ COORD) = '{coord}'", f"¬ (↓{clause} TIME_VALUE)",
            ],
        ))
    # ``Alas singko pa lang, madilim na.`` (cfg/side_by_side.py)
    for first, second in (("S_CLOCK_NOW", "S"), ("S", "S_CLOCK_NOW")):
        clause = 1 if first == "S" else 3
        rules.append(Rule("S", [first, _COMMA, second], [
            "↓1 ∈ (↑ CONJUNCTS)", "↓3 ∈ (↑ CONJUNCTS)", "(↑ COORD) = 'JUXT'",
            f"¬ (↓{clause} TIME_VALUE)", f"¬ (↓{clause} COORD)",
        ]))
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for times and days as the predicate."""
    rules += _day_rules()
    rules += _joined_rules()
    rules.append(Rule("S", ["PART[PFX=MAG]", "S_CLOCK"], [
        "(↑) = ↓2", "(↑ ASPECT) = ↓1 ASPECT", "(↑ MOOD) = ↓1 MOOD",
    ]))


__all__ = ["register_rules"]
