# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/set_words.py

"""Words with a rule of their own (#332).

* ``Muntik na akong malunod.`` "I almost drowned."
* ``Kahit manawari'y manalo ka.`` "May you win."
* ``Dili nga ba't titser siya?``, ``Diyata't titser siya?`` "He's a teacher,
  then?", ``sa Linggo, o dili kaya sa Lunes`` "or else on Monday" and
  ``Kumain-dili ka.`` "You hardly eat."
* ``Kadinig-dinig ko, umalis na siya.`` "I just happened to hear that he has
  left."

:func:`~tgllfg.clitics.placement.reorder_clitics` puts the pronouns after
*muntik* behind the verb that they belong to, *dili* of ``Kumain-dili`` in
front of its clause, and leaves the particles of these words where they are.

References: Schachter & Otanes 1972 §7.6 (*dili nga ba't*, *diyata't*), §7.16
and §7.19 (*dili*); Ramos & Cena 1990 pp. 142-143 (*kahit manawari*,
*kadinig-dinig ko*). None of them has *muntik na*, and Kroeger 1991 and Zamar
2023 have none of these words.
"""

from itertools import product

from ._helpers import _AT, _COMMA
from .grammar import Rule

_PARTICLE = "PART[CLITIC_CLASS=2P]"
_OPENER = "PART[DISCOURSE_POS=SENTENCE_INITIAL]"


def _almost_rules() -> list[Rule]:
    """``Muntik nang malunod ang bata.``, and ``ang batang muntik nang
    malunod``.

    The event is the ``XCOMP``, not the main clause: it didn't happen. As with
    *mukha* "seem", nobody is an argument of *muntik* itself. What follows is
    an action, so it has an aspect.
    """
    rules = [
        Rule("Almost", ["PART[LEMMA=muntik]"], ["(↑) = ↓1"]),
        Rule("Almost", ["Almost", _PARTICLE], ["(↑) = ↓1", "↓2 ∈ (↑ ADJ)"]),
    ]
    for link in ("NA", "NG"):
        for clause, gap in (
            ("S", []), ("S_GAP", ["(↑ REL-PRO) = (↓3 REL-PRO)"]),
        ):
            rules.append(Rule(
                clause, ["Almost", f"PART[LINK={link}]", clause], [
                    "(↑) = ↓1", "(↑ PRED) = 'ALMOST <XCOMP> SUBJ'",
                    "(↑ XCOMP) = ↓3", "(↑ SUBJ) = (↑ XCOMP SUBJ)",
                    "(↓3 ASPECT)", *gap,
                ],
            ))
    return rules


def _wish_rules() -> list[Rule]:
    """``Kahit manawari'y manalo ka.``, ``Sana'y manalo ka.``"""
    return [
        Rule(_OPENER, ["PART[LEMMA=kahit]", "PART[LEMMA=manawari]"], [
            "(↑) = ↓2",
        ]),
        Rule("S", ["PART[LEMMA=sana]", "PART[LINK=AY]", "S"], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJ)", "(↑ COUNTERFACTUAL) = true",
        ]),
    ]


def _dili_rules() -> list[Rule]:
    ba = "PART[QUESTION, CLITIC_CLASS=2P]"
    tag = "(↑ Q_TYPE) = 'TAG'"
    return [
        # The same as *hindi ba't*, in :mod:`tgllfg.cfg.side_by_side`
        Rule("S[Q_TYPE=TAG]", ["PART[LEMMA=dili]", ba, _AT, "S"], [
            "(↑) = ↓4", "↓2 ∈ (↑ ADJ)", tag,
        ]),
        Rule("S[Q_TYPE=TAG]", [
            "PART[LEMMA=dili]", "PART[EMPHATIC]", ba, _AT, "S",
        ], ["(↑) = ↓5", "↓2 ∈ (↑ ADJ)", "↓3 ∈ (↑ ADJ)", tag]),
        *(
            Rule("S[Q_TYPE=TAG]", ["PART[LEMMA=diyata]", between, "S"], [
                "(↑) = ↓3", "↓1 ∈ (↑ ADJ)", tag,
            ])
            for between in (_COMMA, _AT)
        ),
        Rule("PART[COORD=OR]", [
            "PART[LEMMA=o]", "PART[LEMMA=dili]", "PART[LEMMA=kaya]",
        ], [
            "(↑ COORD) = 'OR'", "(↑ UNCERTAIN) = true",
            "(↑ LEMMA) = 'o_kaya'",
        ]),
        # ``sa Linggo, o kaya sa Lunes``. Not *ang* with *si*: in ``Si Ben ang
        # gawin nating presidente, o kaya si Ana``, Ana goes with Ben.
        *(
            Rule(f"NP[CASE={case}, COORD=OR]", [
                f"NP[CASE={case}]", _COMMA, "PART[COORD=OR]",
                f"NP[CASE={case}]",
            ], [
                "↓1 ∈ (↑ CONJUNCTS)", "↓4 ∈ (↑ CONJUNCTS)",
                "(↑ COORD) = 'OR'", f"(↑ CASE) = '{case}'",
                "(↑ NUM) = ↓1 NUM", "(↓3 LEMMA) =c 'o_kaya'",
                *(["(↓1 MARKER) =c ↓4 MARKER"] if case == "NOM" else []),
            ])
            for case in ("NOM", "GEN", "DAT")
        ),
        # ``Kumain-dili ka.``, placed as ``dili - kumain ka``
        Rule("S", [
            "PART[LEMMA=dili]", "PUNCT[PUNCT_CLASS=HYPHEN]", "S",
        ], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)", "(↓1 ADV_TYPE) = 'FREQUENCY'",
            "(↓3 VOICE) =c 'AV'",
        ]),
    ]


def _happened_to_rules() -> list[Rule]:
    """``Kadinig-dinig ko, ...`` and ``Kasabi-sabi ba nama'y ...``. The rules
    for a word such as *katunayan* before a clause do the rest."""
    return [
        Rule(_OPENER, ["PART[DISCOURSE_POS=BEFORE_GEN]", "NP[CASE=GEN]"], [
            "(↑ DISCOURSE) = ↓1 DISCOURSE", "(↑ LEMMA) = ↓1 LEMMA",
            "(↑ DISCOURSE_POS) = 'SENTENCE_INITIAL'", "(↑ POSS) = ↓2",
        ]),
        *(
            Rule(word, [word, *after], ["(↑) = ↓1", equation])
            for word, (after, equation) in product((
                "PART[DISCOURSE_POS=SENTENCE_INITIAL, DISCOURSE=SAY]",
                "PART[DISCOURSE_POS=SENTENCE_INITIAL, DISCOURSE=ASK]",
            ), (
                ([_PARTICLE], "↓2 ∈ (↑ ADJ)"),
                # ``Kasabi-sabi ba naman niya, ...``
                (["NP[CASE=GEN]"], "(↑ POSS) = ↓2"),
            ))
        ),
    ]


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for *muntik*, *manawari*, *dili* and the like."""
    rules += _almost_rules()
    rules += _wish_rules()
    rules += _dili_rules()
    rules += _happened_to_rules()
