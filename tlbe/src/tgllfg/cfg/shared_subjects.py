# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/shared_subjects.py

"""One person or thing in two clauses that is said only once (#332).

``S_LACKING`` is the clause after *bago*, *habang*, *kung* and the like when
its *ang* phrase or the one who acts isn't said. Its equations look out into
the main clause for whoever that is. If only the other clause says it, the main
clause gets it from there: ``Kung mahal ang damit, hindi ko bibilhin.``

* The *ang* phrase of the main clause: ``Umupo si Ben habang naghihintay.``,
  ``Hindi ko bibilhin ang damit kung mahal.`` In ``Tinanong ni Derek si
  Marvin bago umalis.`` Marvin left.
* The actor of the main clause, if the *ang* phrase is a thing and the verb
  has an object, or if it is an action: ``Hinugasan niya ang mga plato bago
  uminom ng kape.``, ``Sinubukan niyang umalis para kumain.``
* The one who acts there, if the clause has an *ang* phrase of its own:
  ``Umuwi siya pagkatapos basahin ang sulat.``

:mod:`tgllfg.lmt.shared_subjects` rejects the parses in which that phrase
doesn't fit. Restrictions here would give a rule for each case, and a tree for
each rule.

References: Schachter & Otanes 1972 §6.14 to §6.18 (the *ang* phrase that both
clauses share is left out of the second); Ramos & Cena 1990 pp. 150-152;
Kroeger 1991 §2.6 (*bago*), §2.8 (joined clauses) and ch. 4, (26) (*para*).
They agree. Only Kroeger has an example in which the actor of the main clause
is a *ng* phrase and acts in the other one too, and there that clause has an
*ang* phrase: *Hinalikan ako ni Rosa para galitin ang asawa ko.*
"""

from itertools import product

from ._helpers import _COMMA, _NG_ACTOR, _eqs
from .grammar import Rule

_MAIN = "((ADJUNCT ↑) {})"

# Words with one clause after them, and what they say about it
_OPENERS = (
    "COND", "CONC", "REAS", "TEMP_BEFORE", "TEMP_WHILE", "TEMP_UNTIL",
    "TEMP_EVERY", "TEMP_AFTER", "PURP",
)


def _shares(own: str, main: str) -> tuple[str, str]:
    """`own` in this clause is `main` in the main one, which has it."""
    return f"(↑ {own}) = {_MAIN.format(main)}", f"(↑ {own} CASE)"


def _lacking_rules() -> list[Rule]:
    """``S_LACKING``. The gap is the *ang* phrase in ``S_GAP`` and
    ``PRED_GAP``, the actor in ``S_XCOMP[ACTOR_GAP=true]``, and both in
    ``S_GAP_NA``."""
    subject, agent = _shares("REL-PRO", "SUBJ"), _shares("REL-PRO", _NG_ACTOR)
    rules = [
        Rule("S_LACKING", [gap], ["(↑) = ↓1", *equations])
        for gap, equations in (
            ("PRED_GAP", subject),
            ("S_GAP", subject),
            # ``dahil natatakot magkamali``
            ("S_GAP_WANTER", subject),
            ("S_GAP", (*agent, "(↓1 VOICE) =c 'AV'")),
            ("S_GAP_NA", (*subject, *_shares("OBJ-AGENT", _NG_ACTOR))),
            ("S_GAP_NA_CAUSER",
             (*subject, *_shares("OBJ-CAUSER", _NG_ACTOR))),
        )
    ]
    # ``para hindi makita ang isda``: the other gaps have *hindi* already
    gap = "S_XCOMP[ACTOR_GAP=true]"
    for equations in (subject, agent):
        rules += [
            Rule("S_LACKING", [gap], ["(↑) = ↓1", *equations]),
            Rule("S_LACKING", ["PART[POLARITY=NEG]", gap], [
                "(↑) = ↓2", "(↑ POLARITY) = 'NEG'", *equations,
            ]),
        ]
    # ``kung gusto mo``: the action of the main clause, which isn't named
    rules.append(Rule("S_LACKING", ["S_GAP[STATIVE_PRED]"], [
        "(↑) = ↓1", "(↑ REL-PRO PRED) = 'PRO'",
    ]))
    # ``Umalis siya dahil pagod na.``, as in ``cfg/clitic.py``
    rules.append(Rule("S_LACKING", ["S_LACKING", "PART[CLITIC_CLASS=2P]"], [
        "(↑) = ↓1", "↓2 ∈ (↑ ADJ)", "(↓2 CLITIC_CLASS) =c '2P'",
        "¬ (↓2 QUESTION)", "¬ (↓2 COUNTERFACTUAL)", "¬ (↓2 REGISTER)",
    ]))
    return rules


def _adjective_rules() -> list[Rule]:
    """``PRED_GAP``: an adjective without what it is about, *mahal* or *hindi
    mahal*."""
    return [
        Rule("PRED_GAP", ["ADJ[PREDICATIVE]"], [
            "(↑ PRED) = 'ADJ <SUBJ>'",
            "(↑ ADJ_LEMMA) = ↓1 LEMMA",
            "(↑ SUBJ) = (↑ REL-PRO)",
            "(↑ PREDICATIVE) = true",
            "(↓1 PREDICATIVE) =c true",
        ]),
        Rule("PRED_GAP", ["PART[POLARITY=NEG]", "PRED_GAP"], [
            "(↑) = ↓2", "(↑ POLARITY) = 'NEG'",
            "¬ (↓1 MOOD)", "¬ (↓1 EXISTENTIAL)",
        ]),
    ]


def _clause_rules() -> list[Rule]:
    """The words that open these clauses."""
    rules = [
        Rule(
            "SubordClause", [f"PART[COMP_TYPE={kind}]", "S_LACKING"],
            ["(↑) = ↓2", f"(↑ SUBORD_TYPE) = '{kind}'"],
        )
        for kind in _OPENERS
    ]
    # *Imbes na*, *sa halip na*, also with a whole clause
    for sa, link, clause in product(
        ([], ["ADP[CASE=DAT, MARKER=SA]"]), ("NA", "NG"), ("S", "S_LACKING"),
    ):
        opener = [*sa, "PART[COMP_TYPE=INSTEAD]", f"PART[LINK={link}]"]
        rules.append(Rule("SubordClause", [*opener, clause], [
            f"(↑) = ↓{len(opener) + 1}",
            "(↑ SUBORD_TYPE) = 'INSTEAD'",
            *(["(↓2 LEMMA) =c 'halip'"] if sa else []),
        ]))
    return rules


def _gerund_rules() -> list[Rule]:
    """``Umalis siya pagdating sa bahay.``, with a verb in the main clause:
    ``Galante siya pagdating sa pera.`` is "when it comes to money"."""
    return [
        Rule("SubordClause", ["GERUND[VOICE=AV]", *place], _eqs(
            "(↑ SUBORD_TYPE) = ↓1 SUBORD_TYPE",
            "(↑ SUBORD_VARIANT) = ↓1 SUBORD_VARIANT",
            _MAIN.format("VOICE"),
            "(↑ SUBJ) = (↑ REL-PRO)",
            *_shares("REL-PRO", "SUBJ"),
            *(["↓2 ∈ (↑ ADJUNCT)"] if place else []),
        ))
        for place in ([], ["NP[CASE=DAT]"])
    ]


def _main_clause_rules() -> list[Rule]:
    """The main clause lacks what the other one has: ``Kung mahal ang damit,
    hindi ko bibilhin.`` Before that clause only an adjective does, and only
    after *kasi* and the like: ``Mura kasi luma ang kotse.``"""
    rules = [
        Rule("S", ["SubordClause", _COMMA, gap], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)",
            "(↑ SUBJ) = (↓1 SUBJ)", "(↓1 SUBJ CASE)",
            *(f"(↑ {actor}) = (↓1 {actor})" for actor in actors),
            *(f"(↓1 {actor} CASE)" for actor in actors),
        ])
        for gap, actors in (
            ("S_GAP", ()), ("PRED_GAP", ()), ("S_GAP_NA", ("OBJ-AGENT",)),
        )
    ]
    rules.append(Rule("S", ["PRED_GAP", "SubordClause"], [
        "(↑) = ↓1", "↓2 ∈ (↑ ADJUNCT)", "(↑ SUBJ) = (↓2 SUBJ)",
        "(↓2 SUBORD_TYPE) =c 'REAS'", "(↓2 ADJ_LEMMA)",
        "(↓2 SUBJ CASE)", "(↓2 SUBJ PRED)", "¬ (↓2 SUBJ SEM_CLASS)",
        "¬ (↓2 SUBJ HUMAN)",
    ]))
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for clauses that share a person or thing."""
    rules += _adjective_rules()
    rules += _lacking_rules()
    rules += _clause_rules()
    rules += _gerund_rules()
    rules += _main_clause_rules()
