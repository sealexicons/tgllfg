# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/place_words.py

"""Where someone or something is from, about where it is, and where a trip goes
(#334).

* *Galing*, *buhat* and *mula* "from" with their *sa* phrase are a predicate
  (Schachter & Otanes 1972 §4.20). The subject can also stand between the two
  (Kroeger 1991 ch. 5 (44), (47))::

      Galing sa Maynila siya.         rule in :mod:`tgllfg.cfg.clause`
      Galing siya sa Maynila.
      Saan ka galing?
      Sa Pilipinas galing ang mga damit ko.
      Galing Osaka ang lolo ko.       also without *sa*

  All have the same f-structure, with the preposition's phrase in ``PRED-PP``.

* *May* after *nasa* or *sa* makes the place approximate (Schachter & Otanes
  1972 §4.19, §6.9)::

      Nasa may simbahan ang babae.    "The woman is somewhere near the church."
      Nakita ko sila sa may teatro.

  After *sa* the noun must be one for a place, because *sa may sakit* is "to
  the sick".

* A phrase behind a noun such as *biyahe* says where the trip goes or starts::

      Mahaba ang biyahe papunta sa Cebu.

  It could also belong to the clause, so :mod:`tgllfg.lmt.trips` compares the
  two readings.

* ``Sa aling bahay ang miting?`` is ``Sa bahay ang miting.`` as a question.
"""

from ._helpers import _SA_MARKER
from .grammar import Rule

_ANG, _SA = "NP[CASE=NOM]", "NP[CASE=DAT]"
_PRONOUN = "PRON[CASE=NOM]"
_SA_WH = "NP[CASE=DAT, WH=true]"
_WHERE = "ADV[WH, ADV_TYPE=LOCATION]"
_GALING = "PREP[PREP_TYPE=SOURCE, LEMMA=galing]"
_NASA = "PART[LOC_EXISTENTIAL]"

_PREDICATIVE = "(↑ PREDICATIVE) = true"


def _source_rules() -> list[Rule]:
    def rule(lhs: str, rhs: list[str], *equations: str) -> Rule:
        """`rhs` has the preposition, the subject and the place, in any
        order."""
        at = {part: i for i, part in enumerate(rhs, 1)}
        source = at.get(_GALING) or at["PREP[PREP_TYPE=SOURCE]"]
        subject = at.get(_ANG) or at[_PRONOUN]
        [place] = {1, 2, 3} - {source, subject}
        return Rule(lhs, rhs, [
            "(↑ PRED) = 'BE-PP <SUBJ>'", _PREDICATIVE,
            f"(↑ SUBJ) = ↓{subject}", f"(↑ PRED-PP) = ↓{source}",
            f"(↑ PRED-PP OBJ) = ↓{place}", *equations,
        ])

    rules = [
        rule("S", ["PREP[PREP_TYPE=SOURCE]", _ANG, _SA], "¬ (↓3 WH)"),
        # ``Galing dati si Ben sa Maynila.`` (Kroeger 1991 ch. 5 (44b))
        Rule("S", ["PREP[PREP_TYPE=SOURCE]", "MidTime", _ANG, _SA], [
            "(↑ PRED) = 'BE-PP <SUBJ>'", _PREDICATIVE, "(↑ SUBJ) = ↓3",
            "(↑ PRED-PP) = ↓1", "(↑ PRED-PP OBJ) = ↓4", "↓2 ∈ (↑ ADJUNCT)",
            "¬ (↓4 WH)",
        ]),
        Rule("PP[PREP_TYPE=SOURCE]", [_GALING, "N[N_CORE]"], [
            "(↑) = ↓1", "(↑ OBJ) = ↓2",
        ]),
    ]
    for order in ([_GALING, _ANG], [_PRONOUN, _GALING]):
        rules += [
            rule("S", [_SA, *order], "(↑ FOCUS) = ↓1", "¬ (↓1 WH)"),
            rule(
                "S[Q_TYPE=WH]", [_SA_WH, *order],
                "(↑ Q_TYPE) = 'WH'", "(↑ WH_LEMMA) = ↓1 WH_LEMMA",
            ),
            rule(
                "S[Q_TYPE=WH]", [_WHERE, *order],
                "(↑ Q_TYPE) = 'WH'", "(↑ WH_LEMMA) = ↓1 LEMMA",
            ),
        ]
    return rules


def _near_rules(rules: list[Rule]) -> list[Rule]:
    """*Nasa may*, with copies of the rules for *nasa*, and *sa may*."""
    return [
        Rule("NearPlace", ["PART[EXISTENTIAL, LEMMA=may]", "N"], [
            "(↑) = ↓2", "(↑ APPROX) = true",
        ]),
        *(
            Rule(rule.lhs, [_NASA, "NearPlace", *rule.rhs[2:]],
                 list(rule.equations))
            for rule in rules if rule.rhs[:2] == [_NASA, "N"]
        ),
        Rule(_SA, [_SA_MARKER, "NearPlace"], [
            "(↑) = ↓1", "(↑) = ↓2", "(↓2 PLACE) =c true",
        ]),
    ]


def _trip_rules() -> list[Rule]:
    """The noun is a lexical category, so that a phrase such as *mula sa
    bangko* isn't tried with every other noun."""
    return [
        Rule("N", ["NOUN[TRIP]", *owner, f"PP[PREP_TYPE={kind}]"], [
            "(↑) = ↓1", "(↑ PRED) = 'NOUN(↑ FORM)'",
            f"↓{len(owner) + 2} ∈ (↑ ADJUNCT)", "(↓1 TRIP) =c true",
            *(["(↑ POSS) = ↓2"] if owner else []),
        ])
        for owner in ([], ["NP[CASE=GEN]"])
        for kind in ("GOAL", "SOURCE")
    ]


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for *galing*, *nasa may* and trips."""
    rules += _source_rules()
    rules += _near_rules(rules)
    rules += _trip_rules()
    rules.append(Rule("S[Q_TYPE=WH]", [_SA_WH, _ANG], [
        "(↑ PRED) = 'BE-LOC <SUBJ>'", _PREDICATIVE,
        "(↑ CLAUSE_TYPE) = 'LOCATIVE_CLEFT'", "(↑ SUBJ) = ↓2", "(↑ LOC) = ↓1",
        "(↑ Q_TYPE) = 'WH'", "(↑ WH_LEMMA) = ↓1 WH_LEMMA", "(↓1 PRED)",
    ]))
