# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/time_clauses.py

"""Clauses that say when, in which the one who acts is a *ng* phrase (#332).

* ``Umalis siya pagdating ni Ana.`` "He left when Ana arrived." The verb is
  a gerund: *pag-* (``TEMP_WHEN``) or, for an action that is over, *pagka-*
  (``TEMP_AFTER``). It has the subject and object of the actor-voice verb,
  though its subject is a *ng* phrase. The analyzer gives these words a
  ``GERUND`` reading beside the noun of *ang pagdating ni Ana*.
* ``Umalis siya pagkatapos kumain ni Ana.`` After *pagkatapos* the actor of
  an actor-voice verb is a *ng* phrase too, but after *matapos* it is an *ang*
  phrase. Other voices have the case they always have.

``S_GERUND`` and ``S_NG_ACTOR`` are the two clauses. Who acts must be in the
clause: ``pagkatapos kumain ng isda`` doesn't make the fish eat.

Two more uses of these words are here: *pagkatapos ng klase* "after class", and
*pagkatapos* by itself, "then".

References: Schachter & Otanes 1972 §3.26 (gerunds), §6.8 (gerunds for the
time) and §6.15 (*matapos*, *pagkatapos*); Zamar 2023 §5.3.3 and §8.9, who
counts *pagka-* words as verbs; Kroeger 1991 §3.3 (a gerund before *ay*).
"""

from ._helpers import _COMMA, _cannot_be_owned, _eqs
from .grammar import Rule

_PAGKATAPOS = "PART[COMP_TYPE=TEMP_AFTER, LEMMA=pagkatapos]"
_MATAPOS = "PART[COMP_TYPE=TEMP_AFTER, LEMMA=matapos]"
_AFTER = "(↑ SUBORD_TYPE) = 'TEMP_AFTER'"


def _somebody(phrase: str) -> tuple[list[str], ...]:
    """Constraints on a *ng* phrase for a person. Make one rule for each."""
    pronoun, _demonstrative, name = _cannot_be_owned(phrase)
    return (
        [*pronoun, f"¬ ({phrase} CARDINAL_VALUE)"],
        name,
        [f"({phrase} SEM_CLASS) =c 'PERSON'"],
        # *ni Ana at ni Ben*, but not *ng isda at ng kanin*:
        # :mod:`tgllfg.lmt.shared_subjects`
        [f"({phrase} COORD)", f"¬ ({phrase} HUMAN)"],
    )


def _thing(phrase: str) -> tuple[str, ...]:
    """Constraints on a *ng* phrase for a thing. *Pagkakain namin ng mga
    kaibigan ko* is about a meal with friends."""
    return (f"({phrase} PRED)", f"¬ ({phrase} SEM_CLASS)", f"¬ ({phrase} HUMAN)")


def _basic_or_done(clause: str) -> tuple[list[str], ...]:
    """Constraints on what comes after "after": a completed or basic verb, or
    no verb. An action that goes on or is still to come doesn't fit."""
    return (
        [f"({clause} ASPECT) =c 'PFV'"],
        [f"({clause} ASPECT) =c 'CTPL'", f"({clause} MOOD) ≠ 'IND'"],
        [f"¬ ({clause} ASPECT)"],
    )


def _ng_subject_rules(clause: str, verb: str, *extras: str) -> list[Rule]:
    """The clause of `verb` with its subject in a *ng* phrase."""
    subject, thing = "(↑ SUBJ) = ↓{}", "(↑ OBJ) = ↓{}"
    ng = "NP[CASE=GEN]"
    rules = [Rule(clause, [f"{verb}, TR=INTR]", ng], _eqs(
        subject.format(2), *extras,
    ))]
    for person in _somebody("↓2"):
        rules.append(Rule(clause, [f"{verb}, TR=TR]", ng], _eqs(
            subject.format(2), *person, *extras,
        )))
        rules.append(Rule(clause, [f"{verb}, TR=TR]", ng, ng], _eqs(
            subject.format(2), thing.format(3), *person, *_thing("↓3"),
            *extras,
        )))
    # ``pagkatapos kumain ng hapunan ng mga bata``
    for person in _somebody("↓3"):
        rules.append(Rule(clause, [f"{verb}, TR=TR]", ng, ng], _eqs(
            subject.format(3), thing.format(2), *person, *_thing("↓2"),
            *extras,
        )))
    return rules


def _more_phrases_rules(clause: str) -> list[Rule]:
    """Where, when and how, at the end of the clause: ``pagdating ko sa
    Pilipinas kahapon``."""
    return [
        *(
            Rule(clause, [clause, phrase], [
                "(↑) = ↓1", "↓2 ∈ (↑ ADJUNCT)", *restriction,
            ])
            for phrase, restriction in (
                ("NP[CASE=DAT]", []),
                ("AdvP", ["(↓2 ADV_TYPE) =c 'TIME'"]),
                ("PP", []),
            )
        ),
        Rule(clause, [clause, "PART[LINK=NA, LEMMA=nang]", "ADJ[PREDICATIVE]"], [
            "(↑) = ↓1", "↓3 ∈ (↑ ADJ)", "(↓3 PREDICATIVE) =c true",
        ]),
    ]


def _gerund_rules() -> list[Rule]:
    """``pagdating ni Ana``, and ``pagdating na pagdating ni Ana`` "as soon
    as Ana arrives"."""
    rules = _ng_subject_rules(
        "S_GERUND", "GERUND[VOICE=AV",
        "(↑ SUBORD_TYPE) = ↓1 SUBORD_TYPE",
        "(↑ SUBORD_VARIANT) = ↓1 SUBORD_VARIANT",
    )
    rules += _more_phrases_rules("S_GERUND")
    rules.append(Rule("SubordClause", ["S_GERUND"], ["(↑) = ↓1"]))
    for link in ("NA", "NG"):
        for transitivity in ("TR", "INTR"):
            verb = f"GERUND[VOICE=AV, TR={transitivity}"
            rules.append(Rule(
                f"{verb}, SUBORD_VARIANT=IMMEDIATE]",
                [f"{verb}]", f"PART[LINK={link}]", f"{verb}]"],
                [
                    "(↑) = ↓1",
                    "(↑ SUBORD_VARIANT) = 'IMMEDIATE'",
                    "(↓1 LEMMA) = (↓3 LEMMA)",
                    "(↓1 SUBORD_TYPE) = (↓3 SUBORD_TYPE)",
                ],
            ))
    return rules


def _after_rules() -> list[Rule]:
    """*Pagkatapos* and *matapos* before a verb."""
    rules = []
    # *Na* may come between: ``pagkatapos na kumain ni Ana``
    for link in ([], ["PART[LINK=NA]"]):
        body = f"↓{len(link) + 2}"
        for restriction in _basic_or_done(body):
            rules.append(Rule(
                "SubordClause", ["PART[COMP_TYPE=TEMP_AFTER]", *link, "S"],
                [f"(↑) = {body}", _AFTER, *restriction],
            ))
        rules.append(Rule(
            "SubordClause", [_PAGKATAPOS, *link, "S_NG_ACTOR"],
            [f"(↑) = {body}", _AFTER],
        ))
    for verb in (
        "V[VOICE=AV, ASPECT=PFV", "V[VOICE=AV, ASPECT=CTPL, MOOD=SOC",
        "V[VOICE=AV, ASPECT=CTPL, MOOD=ABIL",
    ):
        rules += _ng_subject_rules("S_NG_ACTOR", verb)
    rules += _more_phrases_rules("S_NG_ACTOR")

    # A pronoun before the verb: ``pagkatapos niyang kumain``
    me, him = "PRON[CASE=GEN]", "PRON[CASE=NOM]"
    fits = _basic_or_done("↓4")
    for after, voice in (
        (_PAGKATAPOS, []),
        (_MATAPOS, ["(↓4 VOICE) ≠ 'AV'"]),  # *matapos niyang kainin*
    ):
        for restriction in fits:
            rules.append(Rule(
                "SubordClause", [after, me, "PART[LINK=NG]", "S_XCOMP"],
                [
                    "(↑) = ↓4", "(↑ REL-PRO) = ↓2", _AFTER,
                    *restriction, *voice,
                ],
            ))
    # ``matapos siyang kumain``, and in the other voices ``pagkatapos siyang
    # tulungan ni Ana``. In ``matapos ko siyang tulungan``, *ko* is already
    # after the verb: clitic placement puts it there.
    for after, voice in (
        (_PAGKATAPOS, ["(↓4 VOICE) ≠ 'AV'"]), (_MATAPOS, []),
    ):
        for restriction in fits:
            rules.append(Rule(
                "SubordClause", [after, him, "PART[LINK=NG]", "S_GAP"],
                [
                    "(↑) = ↓4", "(↑ REL-PRO) = ↓2", _AFTER,
                    *restriction, *voice,
                ],
            ))
    return rules


def _moment_rules() -> list[Rule]:
    """``Oras na makita ko siya, aalis ako.``, ``Aalis ako sa sandaling
    makita ko siya.`` "the moment that" (Schachter & Otanes §6.15; Ramos &
    Cena 1990, p. 132)."""
    return [
        Rule("SubordClause", [*sa, "NOUN", f"PART[LINK={link}]", "S"], [
            f"(↑) = ↓{len(sa) + 3}",
            "(↑ SUBORD_TYPE) = 'TEMP_WHEN'",
            "(↑ SUBORD_VARIANT) = 'IMMEDIATE'",
            f"(↓{len(sa) + 1} LEMMA) =c '{noun}'",
        ])
        for sa, noun, link in (
            ([], "oras", "NA"),
            (["ADP[CASE=DAT, MARKER=SA]"], "oras", "NA"),
            (["ADP[CASE=DAT, MARKER=SA]"], "sandali", "NG"),
        )
    ]


def _noun_rules() -> list[Rule]:
    """``pagkatapos ng klase``, ``matapos ang klase``, ``bago ang klase``."""
    rules = [
        Rule(
            f"PP[PREP_TYPE={kind}]",
            [f"PREP[PREP_TYPE={kind}, LEMMA={word}]", f"NP[CASE={case}]"],
            # A pronoun with a verb is the clause ``pagkatapos niyang kumain``
            ["(↑) = ↓1", "(↑ OBJ) = ↓2", *restriction],
        )
        for word, kind, case in (
            ("pagkatapos", "AFTER", "GEN"),
            ("matapos", "AFTER", "NOM"),
            ("bago", "BEFORE", "NOM"),
        )
        for restriction in (["(↓2 PRED)"], ["¬ (↓2 PRED)", "¬ (↓2 ADJ)"])
    ]
    # ``pagkatapos na pagkatapos ng klase`` "right after class"
    word = "PREP[PREP_TYPE=AFTER, LEMMA=pagkatapos]"
    rules.append(Rule(
        "PP[PREP_TYPE=AFTER]", [word, "PART[LINK=NA]", word, "NP[CASE=GEN]"],
        ["(↑) = ↓1", "(↑ OBJ) = ↓4", "(↑ SUBORD_VARIANT) = 'IMMEDIATE'"],
    ))
    # *Noon* is "then", and here also "that": ``pagkatapos noon`` "after that"
    rules.append(Rule(
        "PP[PREP_TYPE=AFTER]", [word, "ADV[LEMMA=noon]"],
        [
            "(↑) = ↓1",
            "(↑ OBJ PRED) = 'PRO'",
            "(↑ OBJ CASE) = 'GEN'",
            "(↑ OBJ DEIXIS) = 'DIST'",
        ],
    ))
    return rules


def _then_rules() -> list[Rule]:
    """*Pagkatapos* and *tapos* "then" between two clauses, or *pagkatapos*
    after one. Before a clause they are like other openers (*samakatuwid*),
    in :mod:`tgllfg.cfg.discourse`."""
    rules = [
        Rule(clause, ["PART[DISCOURSE=THEN]", *pause, "S"], [
            f"(↑) = ↓{len(pause) + 2}", "↓1 ∈ (↑ ADJUNCT)",
        ])
        for clause, pause in (
            ("S_THEN", []),
            ("S_THEN", ["PART[LINK=AY]"]),
            ("S_THEN[PUNCT_CLASS=COMMA]", [_COMMA]),
        )
    ]
    # ``Kakain kami pagkatapos, aalis kami.``: one comma is enough
    for between, clause in (([_COMMA], "S_THEN"), ([], "S_THEN[PUNCT_CLASS=COMMA]")):
        rules.append(Rule("S", ["S", *between, clause], [
            "↓1 ∈ (↑ CONJUNCTS)",
            f"↓{len(between) + 2} ∈ (↑ CONJUNCTS)",
            "(↑ COORD) = 'AND'",
        ]))
    rules.append(Rule("S", ["S", "PART[DISCOURSE=THEN, LEMMA=pagkatapos]"], [
        "(↑) = ↓1", "↓2 ∈ (↑ ADJUNCT)",
    ]))
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for clauses that say when."""
    rules += _gerund_rules()
    rules += _after_rules()
    rules += _noun_rules()
    rules += _moment_rules()
    rules += _then_rules()
