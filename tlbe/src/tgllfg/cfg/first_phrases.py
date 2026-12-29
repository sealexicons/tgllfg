# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/first_phrases.py

"""A time, place or other phrase before the clause (#334).

* Without a comma or *ay*, it is the ``FOCUS`` of the clause: ``Kahapon siya
  kumain.`` "It was yesterday that she ate", ``Dito siya kumain.``, ``Kay Maria
  siya sumulat.``, ``Dahil sa iyo ako nahuli.`` Schachter & Otanes 1972 §7.2
  call this "emphatic inversion" and Kroeger 1991 ch. 5 §4.3.1 "Adjunct
  Fronting", in which "the fronted element bears the Focus function". An *ang*
  or *ng* phrase of the verb can't come first like that (Kroeger 1991 ch. 2
  §4.1.3), nor can one with *tungkol* and its kind (Schachter & Otanes 1972
  §7.2).
* *Hindi* and the phrase are one (Kroeger 1991 ch. 5 (39c)), so *hindi* denies
  the phrase and not the clause: ``Hindi kahapon bumili si David.``, ``Hindi
  dito umuulan.``
* With a comma or *ay*, it is the ``TOPIC``. The rules are in
  :mod:`tgllfg.cfg.clause` and :mod:`tgllfg.cfg.extraction`; here are those for
  a clause that has a topic of its own (``Bukas, ang bata ay tatakbo.``,
  ``Kahapon, alas otso, kumain ako.``), where a time is only an adjunct, and
  for an adjective without a subject (``Dito ay mainit.``).

``FirstPhrase`` is a phrase that can be the focus. A pronoun follows all of it,
and not its first word (:mod:`tgllfg.clitics.placement`). Whether *hindi* and a
topic are in the right place is for :mod:`tgllfg.lmt.first_phrases` to say.
"""

from itertools import product

from ..core.feats import (
    PARTS_OF_DAY, TIME_CLASSES, UNLINKED_ADVERBS, UNLINKED_FREQUENCIES,
)
from ._helpers import _COMMA, _NOT_A_PRONOUN
from .grammar import Rule

_HEAD = "(↑) = ↓1"
_ANG, _SA = "NP[CASE=NOM]", "NP[CASE=DAT]"
_AY = "PART[LINK=AY]"
_AY_CLAUSE = "S[FRONT=ANG]"
_SA_MARKER = "ADP[CASE=DAT, MARKER=SA, DEM=false]"

# The clause after the phrase. A time as the predicate is left out: ``Alas otso
# bukas ang miting.``
_ANY = ["(↓{0} SUBJ)", "¬ (↓{0} ADV_LEMMA)", "¬ (↓{0} PRED-PP)"]
_VERB = ["(↓{0} VOICE)"]
# *hindi*, and not *huwag* or *wala*
_NOT_WALA = ["¬ (↓1 MOOD)", "¬ (↓1 EXISTENTIAL)"]
_PREPOSITIONS = (
    "BENEFICIARY", "SOURCE", "REASON", "GOAL", "NEAR", "ACCORDING", "AFTER",
    "BEFORE",
)


def _numbered_time_rules() -> list[Rule]:
    """For ``Isang araw, ang bata ay tumakbo.`` With ``N`` and an equation for
    each ``SEM_CLASS``, every number would have six times as many trees."""
    return [
        Rule("NumberedTime", ["NUM[CARDINAL]", "PART[LINK=NG]", f"NOUN[{kind}]"], [
            "(↑) = ↓3", "(↑ PRED) = 'NOUN(↑ FORM)'",
            "(↑ CARDINAL_VALUE) = ↓1 CARDINAL_VALUE",
        ])
        for kind in (*(f"SEM_CLASS={c}" for c in TIME_CLASSES), "EVENT")
    ]


def _phrase_rules() -> list[Rule]:
    # Two phrases would become one, if the clause has a focus too: ``Noong
    # Lunes [alas otso siya kumain].``, ``Kahapon [dito siya kumain].``
    rules = [
        Rule("FirstPhrase", [phrase], [_HEAD, _NOT_A_PRONOUN])
        for phrase in ("DayP", "ClockTime")
    ]
    rules += [
        Rule("FirstPhrase", [f"PP[{kind}]"], [
            _HEAD, "¬ (↓1 SEM_CLASS)", "¬ (↓1 ADV_TYPE)", _NOT_A_PRONOUN,
            "¬ (↓1 OBJ WH)",
        ])
        for kind in (
            "TIME_FRAME=PERIODIC", "TIME_FRAME=PAST",
            *(f"PREP_TYPE={kind}" for kind in _PREPOSITIONS),
        )
    ]
    rules.append(Rule("FirstPhrase", [_SA], [_HEAD, "¬ (↓1 WH)"]))
    # ``Sa ngayon wala akong oras.`` "for now"
    rules.append(Rule(
        "FirstPhrase", [_SA_MARKER, "ADV[ADV_TYPE=TIME, DEIXIS_TIME=PRES]"],
        ["(↑) = ↓2", "(↑ CASE) = 'DAT'", "(↑ MARKER) = ↓1 MARKER"],
    ))
    # *taun-taon* "every year", *madalas* and *magdamag*, but not *lagi* or
    # *bigla*, which need a linker (cfg/linked_adverbs.py)
    rules += [
        Rule("FirstPhrase", [adverb], [_HEAD])
        for adverb in (
            *(f"ADV[ADV_TYPE=FREQUENCY, FREQ_VALUE={value}]"
              for value in UNLINKED_FREQUENCIES),
            *(f"ADV[LEMMA={lemma}]" for lemma in UNLINKED_ADVERBS),
        )
    ]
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
    """The phrase is an adjunct too. It becomes an oblique if the verb asks for
    one, like any *sa* phrase."""
    rules = []
    for hindi, later, (phrase, clause) in product(
        ([], ["PART[POLARITY=NEG]"]), ([], ["LaterTime"]),
        (("FirstPhrase", _ANY), ("PartOfDay", _VERB)),
    ):
        first = len(hindi) + 1
        last = first + len(later) + 1
        rules.append(Rule(
            "S", [*hindi, phrase, *later, "S"],
            [
                f"(↑) = ↓{last}",
                f"(↑ FOCUS) = ↓{first}",
                *(f"↓{i} ∈ (↑ ADJUNCT)" for i in range(first, last)),
                *([
                    f"(↓{first} POLARITY) = 'NEG'", *_NOT_WALA,
                ] if hindi else []),
                *(e.format(last) for e in clause),
            ],
        ))
    return rules


def _gap_rules() -> list[Rule]:
    """The same in a clause without its subject: ``Kami'y dito kakain.``
    (Schachter & Otanes 1972 §7.2), ``Sino ang dito nakatira?``"""
    return [
        Rule("S_GAP", [*hindi, "FirstPhrase", "S_GAP"], [
            f"(↑) = ↓{len(hindi) + 2}",
            f"(↑ FOCUS) = ↓{len(hindi) + 1}",
            f"↓{len(hindi) + 1} ∈ (↑ ADJUNCT)",
            *(["(↓2 POLARITY) = 'NEG'", *_NOT_WALA] if hindi else []),
        ])
        for hindi in ([], ["PART[POLARITY=NEG]"])
    ]


def _question_rules() -> list[Rule]:
    """``Sa ano mo ibabalot ang regalo?``, ``Para kanino mo binili ito?``"""
    return [
        Rule("S[Q_TYPE=WH]", [phrase, "S"], [
            "(↑) = ↓2", "(↑ Q_TYPE) = 'WH'", f"(↑ WH_LEMMA) = {word}",
            "↓1 ∈ (↑ ADJUNCT)", *has_word, *(e.format(2) for e in _VERB),
        ])
        for phrase, word, has_word in (
            ("NP[CASE=DAT, WH=true]", "↓1 WH_LEMMA", []),
            *(
                (f"PP[PREP_TYPE={kind}]", "↓1 OBJ LEMMA",
                 ["(↓1 OBJ WH) =c true"])
                for kind in _PREPOSITIONS if kind != "ACCORDING"
            ),
        )
    ]


def _weather_rules() -> list[Rule]:
    """An adjective without a subject: ``Dito mainit.``, ``Sa Maynila ay hindi
    mainit.`` A weather verb is an ``S``."""
    return [
        Rule("SurroundingsClause", ["WeatherPred"], [
            _HEAD, "(↓1 ADJ_LEMMA)",
        ]),
        Rule("SurroundingsClause", ["PART[POLARITY=NEG]", "WeatherPred"], [
            "(↑) = ↓2", "(↓2 ADJ_LEMMA)", "(↑ POLARITY) = 'NEG'", *_NOT_WALA,
        ]),
        Rule("S", ["FirstPhrase", "SurroundingsClause"], [
            "(↑) = ↓2", "(↑ FOCUS) = ↓1", "↓1 ∈ (↑ ADJUNCT)",
        ]),
        Rule("S", ["PART[POLARITY=NEG]", "FirstPhrase", "SurroundingsClause"], [
            "(↑) = ↓3", "(↑ FOCUS) = ↓2", "↓2 ∈ (↑ ADJUNCT)",
            "(↓2 POLARITY) = 'NEG'", *_NOT_WALA,
        ]),
        *(
            Rule("S", ["FirstPhrase", mark, "SurroundingsClause"], [
                "(↑) = ↓3", "(↑ TOPIC) = ↓1", "↓1 ∈ (↑ ADJUNCT)",
            ])
            for mark in (_COMMA, _AY)
        ),
    ]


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
    rules.append(Rule("S", ["FirstPhrase", _COMMA, "ClockTime", _COMMA, "S"], [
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
    """Append the rules for a phrase before the clause. This comes last, because
    it also marks the clauses with *ay* among `rules`."""
    _mark_ay_clauses(rules)
    rules += _numbered_time_rules()
    rules += _phrase_rules()
    rules += _focus_rules()
    rules += _gap_rules()
    rules += _question_rules()
    rules += _weather_rules()
    rules += _outer_time_rules()
