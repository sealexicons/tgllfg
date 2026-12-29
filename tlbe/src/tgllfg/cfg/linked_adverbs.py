# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/linked_adverbs.py

"""*Palagi*, *madalas*, *bigla*, *magdamag* and their kind (#334).

* Before the clause they take a linker: ``Palaging nagluluto si Ana.``,
  ``Biglang umalis ang bisita.``, ``Madalas na kumakain si Ben.`` Schachter &
  Otanes 1972 §7.2 (4) call it "non-emphatic inversion", and Kroeger 1991 ch. 5
  (66)-(69) shows that the adverb describes the verb. The pronouns come before
  the linker (``Palagi kang nasa bahay.``), and
  :mod:`tgllfg.clitics.placement` puts them behind the predicate.
* *Hindi* before the adverb denies it, and *hindi* after it the clause
  (Schachter & Otanes 1972 §7.2): ``Hindi palaging nagsusumbrero si Juan.``
  "not always", ``Palaging hindi nagsusumbrero si Juan.`` "always without".
  :mod:`tgllfg.lmt.first_phrases` rejects the other reading of the first one.
* Behind the verb or one of its phrases, some take the linker (``Umalis na
  bigla ang bisita.``, ``Namimili siyang palagi.``), some *nang* (``Umalis nang
  bigla ang bisita.``), and *madalas* either (Schachter & Otanes 1972 §6.8,
  §6.10).

*Madalas*, *magdamag* and others can also come first without a linker: see
``FirstPhrase`` in :mod:`tgllfg.cfg.first_phrases`.
"""

from itertools import product

from ..core.feats import FREQUENCIES_WITH_LINKER, LINKED_ADVERBS
from ._helpers import _eqs
from .grammar import Rule

_HEAD = "(↑) = ↓1"
_LINKERS = ("PART[LINK=NA]", "PART[LINK=NG]")
_NANG = "PART[LINK=NA, LEMMA=nang]"
_HINDI = "PART[POLARITY=NEG]"
# *hindi*, and not *huwag* or *wala*
_NOT_WALA = ["¬ (↓1 MOOD)", "¬ (↓1 EXISTENTIAL)"]
_BIGLA = "ADV[LEMMA=bigla]"


def _frequency(value: str) -> str:
    return f"ADV[ADV_TYPE=FREQUENCY, FREQ_VALUE={value}]"


def _adverb_rules() -> list[Rule]:
    return [
        Rule(name, [adverb], [_HEAD])
        for name, adverbs in (
            ("LinkedAdv", (
                "ADV[ADV_TYPE=FREQUENCY]",
                *(f"ADV[LEMMA={lemma}]" for lemma in LINKED_ADVERBS),
            )),
            ("LaterLinkedAdv", (
                _BIGLA, *map(_frequency, FREQUENCIES_WITH_LINKER),
            )),
            # not *palagi* (Schachter & Otanes 1972 §6.8 (1g))
            ("NangAdv", (
                _BIGLA, "ADV[LEMMA=magdamag]", "ADV[LEMMA=maghapon]",
                *(
                    _frequency(value) for value in FREQUENCIES_WITH_LINKER
                    if value != "HABITUAL"
                ),
            )),
        )
        for adverb in adverbs
    ]


def _first_rules() -> list[Rule]:
    """The adverb before a clause, before one without its subject (``Si Ana ay
    laging masaya.``), and before what somebody wants: ``Gusto kong laging
    kumain.``"""
    clauses = (
        "S", "S_GAP", "S_GAP_PREDADJ", "S_XCOMP[SUBJ_GAP=true]",
        "S_XCOMP[ACTOR_GAP=true]",
    )
    rules = []
    for clause, link in product(clauses, _LINKERS):
        rules += [
            Rule(clause, ["LinkedAdv", link, clause], [
                "(↑) = ↓3", "↓1 ∈ (↑ ADJ)",
            ]),
            Rule(clause, [_HINDI, "LinkedAdv", link, clause], [
                "(↑) = ↓4", "↓2 ∈ (↑ ADJ)", "(↓2 POLARITY) = 'NEG'",
                *_NOT_WALA,
            ]),
        ]
    # ``ang laging masayang bata``. Without ``PREDICATIVE``, it can't be the
    # predicate of a clause, which has the rule above.
    rules += [
        Rule("ADJ", ["LinkedAdv", link, "ADJ[PREDICATIVE]"], [
            "(↑) = ↓3", "↓1 ∈ (↑ ADJUNCT)",
        ])
        for link in _LINKERS
    ]
    # ``Dapat lagi kang mag-aral.``: with "dapat [lagi -ng mag-aral ka]", what
    # follows could belong to three clauses instead of two
    rules += [
        Rule("S", [
            "V[CTRL_CLASS=MODAL]", "LinkedAdv", f"NP[CASE={case}]", link,
            "S_XCOMP",
        ], _eqs(
            "(↓1 MODAL) =c true", "(↑ SUBJ) = ↓3", "(↑ XCOMP) = ↓5",
            "(↑ SUBJ) = (↑ XCOMP REL-PRO)", "↓2 ∈ (↑ XCOMP ADJ)",
        ))
        for case, link in product(("NOM", "GEN"), _LINKERS)
    ]
    return rules


def _later_rules() -> list[Rule]:
    """The adverb behind the verb, like a time in the middle of the clause, and
    at the end of the clause, where a place can follow."""
    rules = [
        Rule("LaterAdv", [link, adverb], ["(↑) = ↓2"])
        for adverb, links in (
            ("LaterLinkedAdv", _LINKERS), ("NangAdv", (_NANG,)),
        )
        for link in links
    ]
    rules.append(Rule("MidTime", ["LaterAdv"], [_HEAD]))
    rules += [
        Rule(clause, ["S", "LaterAdv"], [
            _HEAD, "↓2 ∈ (↑ ADJUNCT)", "(↓1 VOICE)",
        ])
        for clause in ("S", "S_TIMED")
    ]
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for *palagi*, *bigla* and their kind."""
    rules += _adverb_rules()
    rules += _first_rules()
    rules += _later_rules()


__all__ = ["register_rules"]
