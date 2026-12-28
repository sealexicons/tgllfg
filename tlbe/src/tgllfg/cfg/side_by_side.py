# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/side_by_side.py

"""Clauses side by side, and what comes before or after a clause (#332).

* ``Kumain ako, wala siya.`` Only a comma joins the clauses.
* ``Si Maria, kumain ng gulay.`` The *ang* phrase comes first.
* ``Pupunta ka, hindi ba?`` A question after a statement.
* ``Mabuti na lang at umalis si Ben.`` A remark, and the fact after *at*.
* ``Umalis ako kasama si Ana.`` Who else takes part.
* ``B: Umalis siya.`` Who says it.

:func:`~tgllfg.lmt.side_by_side.check_side_by_side` rejects two clauses that
another word joins, such as *kaya*, and
:func:`~tgllfg.clitics.placement.reorder_clitics` keeps the particles of each
clause apart.

References: Schachter & Otanes 1972 §7.19 (a pause for all but the last *at*),
§7.2 (the *ang* phrase before a pause), §7.6 (*hindi ba*, *ano*) and §7.20
(*at* after a remark); Kroeger 1991 §4.1.3 (what comes before a pause is
outside the clause, so pronouns stay behind the verb); Ramos & Cena 1990
pp. 113-117 (*mabuti at*; *na* and *pa* in two clauses with only a comma);
Zamar 2023 p. 30 (*kasama ng*).
"""

from ._helpers import _no_ng_actor
from .grammar import Rule

_COMMA = "PUNCT[PUNCT_CLASS=COMMA]"
_AT = "PART[COORD=AND, LEMMA=at]"


def _joined(rhs: list[str], coord: str) -> Rule:
    """The clauses in `rhs`, joined. None of them is joined already, and none
    is just *hindi* "no", *wala* "nothing", *salamat* "thanks" or a clock
    time."""
    clauses = [i for i, daughter in enumerate(rhs, 1) if daughter == "S"]
    return Rule("S", rhs, [
        *(f"↓{i} ∈ (↑ CONJUNCTS)" for i in clauses),
        f"(↑ COORD) = '{coord}'",
        *(["(↑ Q_TYPE) = 'ALTERNATIVE'"] if coord == "OR" else []),
        *(
            f"¬ (↓{i} {feat})" for i in clauses for feat in (
                "COORD", "ANSWER", "ELLIPSIS", "FRAGMENT_HOST", "TIME_VALUE",
            )
        ),
    ])


def _comma_rules() -> list[Rule]:
    """``Kumain ako, wala siya.``, ``Kumanta si Ana, sumayaw si Ben at
    natulog si Carla.``"""
    two = ["S", _COMMA, "S"]
    return [
        _joined(two, "JUXT"),
        _joined([*two, _COMMA, "S"], "JUXT"),
        *(
            _joined([*two, *pause, f"PART[COORD={coord}]", "S"], coord)
            for coord in ("AND", "OR") for pause in ([], [_COMMA])
        ),
    ]


def _and_what_is_more_rules() -> list[Rule]:
    """``Mayaman na siya, guwapo pa.``, ``Mura na, matibay pa.`` "and what's
    more" (Ramos & Cena 1990, p. 116). Without *na* and *pa* there would be an
    *at*. The *pa* of the first pattern is on the whole, and
    :mod:`tgllfg.lmt.side_by_side` looks for both."""
    rules = [
        Rule("S", ["S", _COMMA, gap], [
            "↓1 ∈ (↑ CONJUNCTS)", "↓3 ∈ (↑ CONJUNCTS)", "(↑ COORD) = 'JUXT'",
            "(↓3 REL-PRO) = (↓1 SUBJ)", "(↓1 SUBJ CASE)",
            "(↑ SUBJ) = (↓1 SUBJ)", "¬ (↓1 COORD)", "¬ (↓1 TOPIC)", *actor,
        ])
        for gap in ("S_GAP", "PRED_GAP")
        for actor in (_no_ng_actor("↓1"),)
    ]
    rules.append(Rule("S", [
        "PRED_GAP", "PART[CLITIC_CLASS=2P]", _COMMA,
        "PRED_GAP", "PART[CLITIC_CLASS=2P]",
    ], [
        "↓1 ∈ (↑ CONJUNCTS)", "↓4 ∈ (↑ CONJUNCTS)", "(↑ COORD) = 'JUXT'",
        "(↑ SUBJ PRED) = 'PRO'", "(↓1 REL-PRO) = (↑ SUBJ)",
        "(↓4 REL-PRO) = (↑ SUBJ)", "↓2 ∈ (↓1 ADJ)", "↓5 ∈ (↓4 ADJ)",
        "(↓2 ASPECT_PART) =c 'ALREADY'", "(↓5 ASPECT_PART) =c 'STILL'",
    ]))
    return rules


def _topic_rules() -> list[Rule]:
    """``Si Maria, kumain ng gulay.``, ``Bawat bata, kumain.``, ``Ang relos,
    isang libo lang.`` Only the *ang* phrase of the clause may come before the
    comma like this. ``Si Juan, malaki ang ulo.`` is another pattern."""
    def topic(gap: str, *equations: str) -> Rule:
        return Rule("S", ["NP[CASE=NOM]", _COMMA, gap], [
            "(↑) = ↓3", "(↑ TOPIC) = ↓1", "(↓3 REL-PRO) = ↓1", "¬ (↓1 WH)",
            *equations,
        ])

    is_subject = "(↓3 REL-PRO) =c (↓3 SUBJ)"
    return [
        topic("S_GAP", is_subject, "¬ (↓1 UNIV)"),
        topic("S_GAP", is_subject, "(↓1 UNIV) =c true", "(↑ DISTRIB) = true"),
        topic("S_GAP_PREDADJ"),
        topic("S_GAP_WANTED"),
        topic("S_GAP_WANTER"),
        # Another noun is mostly somebody who is spoken to: ``Ikaw pala,
        # Tony.``, ``Ang gara ng kotse mo, Pare.``
        Rule("S", ["NP[CASE=NOM]", _COMMA, "N"], [
            "(↑ PRED) = 'BE-N <SUBJ>'", "(↑ SUBJ) = ↓1", "(↑ TOPIC) = ↓1",
            "(↑ CARDINAL_VALUE) = ↓3 CARDINAL_VALUE",
            "(↑ N_LEMMA) = ↓3 LEMMA", "(↑ PREDICATIVE) = true",
            "¬ (↓1 WH)", "(↓3 CARDINAL_VALUE)",
        ]),
    ]


def _answer_rules() -> list[Rule]:
    """``Pupunta ka, hindi ba?``, ``Hindi ba, titser na si Maria?``, ``Hindi
    ba't malamig sa Alaska?``, ``Nagtatrabaho si Juan, ano?`` and ``Hindi,
    matutuwa sila.``"""
    ba = "PART[QUESTION, CLITIC_CLASS=2P]"
    tag = "(↑ Q_TYPE) = 'TAG'"
    return [
        Rule("S[Q_TYPE=TAG]", ["S", _COMMA, "PRON", ba], [
            "(↑) = ↓1", "↓4 ∈ (↑ ADJ)", tag, "(↓3 ANSWER) =c 'NEG'",
        ]),
        *(
            Rule("S[Q_TYPE=TAG]", ["PRON", ba, between, "S"], [
                "(↑) = ↓4", "↓2 ∈ (↑ ADJ)", tag, "(↓1 ANSWER) =c 'NEG'",
            ])
            for between in (_COMMA, _AT)
        ),
        Rule("S[Q_TYPE=TAG]", ["S", _COMMA, "PRON"], [
            "(↑) = ↓1", "↓3 ∈ (↑ ADJ)", tag, "(↓3 LEMMA) =c 'ano'",
        ]),
        Rule("S", ["PRON", _COMMA, "S"], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)", "(↓1 ANSWER) =c 'NEG'",
        ]),
    ]


def _opener_rules() -> list[Rule]:
    """``Sige na, sumayaw na kayo.``: the first *na* belongs to *sige*."""
    return [
        Rule(word, [word, "PART[CLITIC_CLASS=2P]"], [
            "(↑) = ↓1", "↓2 ∈ (↑ ADJ)",
        ])
        for word in (
            "PART[INTERJ]",
            "PART[DISCOURSE_POS=SENTENCE_INITIAL, DISCOURSE=GO_AHEAD]",
        )
    ]


def _remark_rules() -> list[Rule]:
    """``Mabuti na lang at umalis si Ben.``, ``Sayang at wala ka.``, ``Teka
    muna't iinom ako ng kape.`` What follows *at* is a fact, and the word
    before it is what the speaker thinks of it."""
    rules = [
        Rule("Remark", ["ADJ[REMARK]"], ["(↑) = ↓1"]),
        Rule("Remark", ["NOUN[REMARK]"], ["(↑) = ↓1"]),
        # ``Salamat sa Diyos at dumating siya.``
        Rule("Remark", ["NOUN[REMARK]", "NP[CASE=DAT]"], [
            "(↑) = ↓1", "↓2 ∈ (↑ ADJUNCT)", "(↓1 LEMMA) =c 'salamat'",
        ]),
        Rule("Remark", ["Remark", "PART[CLITIC_CLASS=2P]"], [
            "(↑) = ↓1", "↓2 ∈ (↑ ADJ)",
        ]),
        # ``Para ano't pupunta ka pa?`` "What are you going for?"
        Rule("S[Q_TYPE=WH]", [
            "PREP[PREP_TYPE=BENEFICIARY]", "PRON[WH]", _AT, "S",
        ], [
            "(↑) = ↓4", "↓1 ∈ (↑ ADJUNCT)", "(↓1 OBJ) = ↓2",
            "(↓2 LEMMA) =c 'ano'", "(↑ Q_TYPE) = 'WH'",
            "(↑ WH_LEMMA) = ↓2 LEMMA",
        ]),
    ]
    return rules + [
        Rule("S", [opener, _AT, "S"], ["(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)"])
        for opener in ("Remark", "PART[INTERJ]")
    ]


def _kasama_rules() -> list[Rule]:
    """``Umalis ako kasama si Ana.``, ``Umalis ako kasama ng kaibigan ko.``
    "together with" (Zamar 2023, p. 30), and ``Kasama kita.`` "I have you with
    me"."""
    return [
        *(
            Rule("PP[PREP_TYPE=COMPANION]", [
                "PREP[PREP_TYPE=COMPANION]", f"NP[CASE={case}]",
            ], ["(↑) = ↓1", "(↑ OBJ) = ↓2", "¬ (↓2 ADJUNCT)"])
            for case in ("NOM", "GEN")
        ),
        # ``Umalis ako na kasama si Ana.``, ``Kasama si Ana, umalis ako.``
        Rule("S", ["S", "PART[LINK=NA]", "PP[PREP_TYPE=COMPANION]"], [
            "(↑) = ↓1", "↓3 ∈ (↑ ADJUNCT)",
        ]),
        Rule("S", ["PP[PREP_TYPE=COMPANION]", _COMMA, "S"], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)",
        ]),
        # ``Magkakape siya kasama si Mark sa Miyerkules.``: it isn't "Mark on
        # Wednesday"
        *(
            Rule("S", ["S", "PP[PREP_TYPE=COMPANION]", *["NP[CASE=DAT]"] * n], [
                "(↑) = ↓1", *(f"↓{i} ∈ (↑ ADJUNCT)" for i in range(2, n + 3)),
            ])
            for n in (1, 2)
        ),
        Rule("S", ["N", "PRON[KITA]"], [
            "(↑ PRED) = 'BE-N <SUBJ>'", "(↑ N_LEMMA) = ↓1 LEMMA",
            "(↑ PREDICATIVE) = true", "(↓1 KA_PRED) =c true",
            "(↓2 KITA) =c true",
            "(↑ SUBJ PERS) = '2'", "(↑ SUBJ NUM) = 'SG'",
            "(↑ SUBJ CASE) = 'NOM'",
            "(↑ POSS PERS) = '1'", "(↑ POSS NUM) = 'SG'",
            "(↑ POSS CASE) = 'GEN'",
        ]),
    ]


def _label_rule() -> Rule:
    """``B: Umalis siya.``, ``Nanay: Kumain ka na.``"""
    return Rule("S", ["N", "PUNCT[PUNCT_CLASS=COLON]", "S"], [
        "(↑) = ↓3", "(↑ LABEL) = ↓1", "¬ (↓1 WH)",
    ])


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for clauses side by side."""
    rules += _comma_rules()
    rules += _and_what_is_more_rules()
    rules += _topic_rules()
    rules += _answer_rules()
    rules += _opener_rules()
    rules += _remark_rules()
    rules += _kasama_rules()
    rules.append(_label_rule())
