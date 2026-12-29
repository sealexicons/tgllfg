# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/between_phrases.py

"""A time or a place between a verb and its phrases (#334).

* A time can stand before the *ang* phrase or any other phrase (Schachter &
  Otanes 1972 §2.15)::

      Sumulat kahapon ng liham kay Maria si Juan.
      Sumulat ng liham kahapon kay Maria si Juan.
      Sumulat ng liham kay Maria kahapon si Juan.

* So can a *sa* phrase: ``Ibinigay niya sa bata ang pera.``, ``Binisita sa
  palasyo ni Juan ang hari.`` "Juan visited the king in the palace" (Kroeger
  1991, ch. 5, (7b)).

A rule for each place in each order of phrases would make hundreds. Instead,
``V_MID`` is a verb and what follows it up to a time, so far without a *ng* or
*ang* phrase, ``V_NG_MID`` has a *ng* phrase, ``V_ANG_MID`` an *ang* phrase, and
``V_BOTH_MID`` both.
``S_MID`` is the whole clause. A time at the end of the clause is not one of
these: see :mod:`tgllfg.cfg.discourse`.

The *ng* phrase is the object of an actor-voice verb. In the other voices it is
the one who acts, or who makes somebody act, and those have categories of their
own (``_AGENT``, ``_CAUSER``).
"""

from ._helpers import _cannot_be_owned, _eqs
from .grammar import Rule

_ANG, _NG, _SA = "NP[CASE=NOM]", "NP[CASE=GEN]", "NP[CASE=DAT]"

# The end of the category name, the verb, and the function of the *ng* phrase
_ACTOR = (("_AGENT", "OBJ-AGENT"), ("_CAUSER", "OBJ-CAUSER"))
_VOICES = (("", "V[VOICE=AV]", "OBJ"), *(
    (kind, f"V_OTHER{kind}", function) for kind, function in _ACTOR
))

_HEAD = "(↑) = ↓1"
_ADJUNCT = "↓{} ∈ (↑ ADJUNCT)"
_GAP = "(↑ REL-PRO)"
_HOW = ("PART[LINK=NA, LEMMA=nang]", "ADJ[PREDICATIVE]")


def _time_rules() -> list[Rule]:
    """``MidTime``: *kahapon*, *uli*, *noong Lunes* or *nang alas otso*."""
    return [
        Rule("MidTime", [phrase], [_HEAD, *restriction])
        for phrase, restriction in (
            ("AdvP", ["(↓1 ADV_TYPE) =c 'TIME'"]),
            ("AdvP", ["(↓1 ADV_TYPE) =c 'FREQUENCY'"]),
            ("PP[TIME_FRAME=PERIODIC]", []),
            ("PP[TIME_FRAME=PAST]", []),
            ("NangTime", []),
        )
    ] + [
        # After *kahapon*, *ng umaga* belongs to the time
        Rule("NgAfterTime", [_NG], [_HEAD, restriction])
        for restriction in (
            "¬ (↓1 SEM_CLASS)", "(↓1 SEM_CLASS) =c 'PERSON'",
        )
    ]


def _verb_rules() -> list[Rule]:
    """The verb, and the verb with what comes before the last time."""
    rules = [
        Rule(f"V_OTHER{kind}", [verb], [_HEAD])
        for kind, verbs in (
            ("_AGENT", ("V[VOICE=OV, CAUS=NONE]", "V[VOICE=DV, CAUS=NONE]",
                        "V[VOICE=IV]")),
            ("_CAUSER", ("V[VOICE=OV, CAUS=DIRECT]",
                         "V[VOICE=DV, CAUS=DIRECT]")),
        )
        for verb in verbs
    ]
    for kind, verb, function in _VOICES:
        ng = f"(↑ {function}) = ↓2"
        rules += [
            Rule(f"V_MID{kind}", [verb, "MidTime"], _eqs(_ADJUNCT.format(2))),
            Rule(f"V_MID{kind}", [verb, _SA, "MidTime"], _eqs(
                _ADJUNCT.format(2), _ADJUNCT.format(3),
            )),
            Rule(f"V_NG_MID{kind}", [verb, _NG, "MidTime"], _eqs(
                ng, _ADJUNCT.format(3),
            )),
            Rule(f"V_NG_MID{kind}", [verb, _NG, _SA, "MidTime"], _eqs(
                ng, _ADJUNCT.format(3), _ADJUNCT.format(4),
            )),
            Rule(f"V_ANG_MID{kind}", [verb, _ANG, "MidTime"], _eqs(
                "(↑ SUBJ) = ↓2", _ADJUNCT.format(3),
            )),
            # ``Kumain nang mabilis kahapon ang bata.``, ``Kumain kahapon nang
            # mabilis ang bata.``
            Rule(f"V_MID{kind}", [verb, *_HOW, "MidTime"], _eqs(
                "↓3 ∈ (↑ ADJ)", _ADJUNCT.format(4),
            )),
            *(
                Rule(f"{head}{kind}", [f"{head}{kind}", *_HOW], [
                    _HEAD, "↓3 ∈ (↑ ADJ)",
                ])
                for head in ("V_MID", "V_NG_MID")
            ),
        ]
    # In actor voice, cfg/clause.py has the rules for a place without a time
    for kind, verb, function in _VOICES[1:]:
        given = "(↑ OBJ-PATIENT) = ↓{0}", "(↓{0} MARKER) =c 'NG'"
        rules.append(Rule(f"V_NG_MID{kind}", [verb, _NG, _SA], _eqs(
            f"(↑ {function}) = ↓2", _ADJUNCT.format(3),
        )))
        # ``Ipagpabili mo ng prutas sa kasambahay ang lola.``
        rules.append(Rule(f"V_NG_MID{kind}", [verb, _NG, _NG, _SA], _eqs(
            f"(↑ {function}) = ↓2", *(e.format(3) for e in given),
            _ADJUNCT.format(4),
        )))
        # ``Ipagpabili mo kay Ben ng prutas ang lola.``
        for place in _cannot_be_owned("↓3"):
            rules.append(Rule(f"V_NG_MID{kind}", [verb, _NG, _SA, _NG], _eqs(
                f"(↑ {function}) = ↓2", _ADJUNCT.format(3),
                *(e.format(4) for e in given), *place,
            )))
        rules.append(Rule("V_BOTH_MID", [verb, _NG, _ANG, "MidTime"], _eqs(
            f"(↑ {function}) = ↓2", "(↑ SUBJ) = ↓3", _ADJUNCT.format(4),
        )))
    return rules


def _clause_rules() -> list[Rule]:
    """The *ang* phrase, and what else follows the time."""
    given = ["(↑ OBJ-PATIENT) = ↓2", "(↓2 MARKER) =c 'NG'"]
    rules = [
        Rule("S", ["S_MID"], [_HEAD]),
        Rule("S", ["S_MID", _SA], [_HEAD, _ADJUNCT.format(2)]),
        # Nobody is said to act: ``Kinain kahapon ang isda.``
        Rule("S_MID", ["V_MID_AGENT", _ANG], [
            _HEAD, "(↑ SUBJ) = ↓2", "(↑ OBJ-AGENT PRED) = 'PRO'",
        ]),
        Rule("S_MID", ["V_OTHER_AGENT", _SA, _ANG], _eqs(
            _ADJUNCT.format(2), "(↑ SUBJ) = ↓3", "(↑ OBJ-AGENT PRED) = 'PRO'",
        )),
        Rule("S_MID", ["V_MID", _ANG], [_HEAD, "(↑ SUBJ) = ↓2"]),
        Rule("S_MID", ["V_MID", _SA, _ANG], [
            _HEAD, _ADJUNCT.format(2), "(↑ SUBJ) = ↓3",
        ]),
    ]
    for kind, _, function in _VOICES:
        # ``Gustong ibigay sa bata ni Maria ang pera.`` is the same clause
        clauses = ["S_MID", *([f"S_WANTED_BY{kind}"] if kind else [])]
        for clause in clauses:
            rules += [
                Rule(clause, [f"V_MID{kind}", "NgAfterTime", _ANG], [
                    _HEAD, f"(↑ {function}) = ↓2", "(↑ SUBJ) = ↓3",
                ]),
                Rule(clause, [f"V_NG_MID{kind}", _ANG], [
                    _HEAD, "(↑ SUBJ) = ↓2",
                ]),
            ]
            if kind:
                rules += _place_before_actor_rules(
                    clause, f"V_OTHER{kind}", function
                )
        rules += [
            Rule("S_MID", [f"V_MID{kind}", _ANG, "NgAfterTime"], [
                _HEAD, "(↑ SUBJ) = ↓2", f"(↑ {function}) = ↓3",
            ]),
            Rule("S_MID", [f"V_MID{kind}", "NgAfterTime", _SA, _ANG], [
                _HEAD, f"(↑ {function}) = ↓2", _ADJUNCT.format(3),
                "(↑ SUBJ) = ↓4",
            ]),
            Rule("S_MID", [f"V_NG_MID{kind}", _SA, _ANG], [
                _HEAD, _ADJUNCT.format(2), "(↑ SUBJ) = ↓3",
            ]),
            Rule("S_MID", [f"V_ANG_MID{kind}", "NgAfterTime"], [
                _HEAD, f"(↑ {function}) = ↓2",
            ]),
        ]
        if kind:
            # ``Binigyan ko kahapon ng libro si Ana.``
            rules.append(Rule(
                "S_MID", [f"V_NG_MID{kind}", "NgAfterTime", _ANG],
                [_HEAD, *given, "(↑ SUBJ) = ↓3"],
            ))
            # ``Binigyan kahapon ni Ana ng libro ang bata.``, ``Binigyan ako
            # kahapon ni Ana ng libro.``
            thing = ["(↑ OBJ-PATIENT) = ↓3", "(↓3 MARKER) =c 'NG'"]
            rules += [
                Rule("S_MID", [f"V_MID{kind}", "NgAfterTime", _NG, _ANG], [
                    _HEAD, f"(↑ {function}) = ↓2", *thing, "(↑ SUBJ) = ↓4",
                ]),
                Rule("S_MID", [f"V_ANG_MID{kind}", "NgAfterTime", _NG], [
                    _HEAD, f"(↑ {function}) = ↓2", *thing,
                ]),
            ]
    # ``Binigyan ko si Ana kahapon ng libro.``
    rules.append(Rule("S_MID", ["V_BOTH_MID", "NgAfterTime"], [_HEAD, *given]))
    return rules


def _place_before_actor_rules(
    clause: str, verb: str, function: str
) -> list[Rule]:
    """``Binisita sa palasyo ni Juan ang hari.``, ``Ibinigay sa akin ng bata
    ang pera.``, and in a relative clause ``Ano ang ibinigay sa iyo ng bata?``
    But in ``Inilagay sa ilalim ng mesa ang libro.`` the *ng* phrase belongs to
    the place."""
    if clause == "S_GAP":
        # *ang isdang niluto sa bahay ni Ana*: a name can be the owner too
        return [
            Rule(clause, [verb, _SA, _NG], _eqs(
                _ADJUNCT.format(2), f"(↑ {function}) = ↓3",
                f"(↑ SUBJ) = {_GAP}", *place,
            ))
            for place in _cannot_be_owned("↓2")
        ]
    is_name = ["(↓3 HUMAN) =c true"]
    return [
        Rule(clause, [verb, _SA, _NG, _ANG], _eqs(
            _ADJUNCT.format(2), f"(↑ {function}) = ↓3", "(↑ SUBJ) = ↓4",
            *restriction,
        ))
        for restriction in (is_name, *(
            ["¬ (↓3 HUMAN)", *place] for place in _cannot_be_owned("↓2")
        ))
    ]


def _gap_rules() -> list[Rule]:
    """The same in a relative clause and after verbs such as *gusto*:
    ``ang batang kumain kahapon ng isda``, ``Gusto kong kainin bukas ang
    isda.``"""
    subject = f"(↑ SUBJ) = {_GAP}"
    rules = []
    for kind, function in _ACTOR:
        verb = f"V_OTHER{kind}"
        rules += _place_before_actor_rules("S_GAP", verb, function)
        # The time behind the one who acts, whom only these verbs mention in a
        # relative clause: ``Ano ang binili mo kahapon sa palengke?``, ``ang
        # batang binigyan ko kahapon ng pera``. In ``Umalis ang batang kumain
        # kahapon.`` the time stays with *umalis*.
        rules += [
            Rule("S_GAP", [verb, _NG, *phrases], _eqs(
                subject, f"(↑ {function}) = ↓2", *equations,
            ))
            for phrases, equations in (
                # cfg/extraction.py has *noong* and *tuwing* at the end
                (["AdvP"], [_ADJUNCT.format(3), "(↓3 ADV_TYPE) =c 'TIME'"]),
                (["AdvP"], [
                    _ADJUNCT.format(3), "(↓3 ADV_TYPE) =c 'FREQUENCY'",
                ]),
                (["NangTime"], [_ADJUNCT.format(3)]),
                (["MidTime", _SA], [_ADJUNCT.format(3), _ADJUNCT.format(4)]),
                (["MidTime", "NgAfterTime"], [
                    _ADJUNCT.format(3), "(↑ OBJ-PATIENT) = ↓4",
                    "(↓4 MARKER) =c 'NG'",
                ]),
            )
        ]
    for kind, function in _ACTOR:
        # ``Si Pedro ay binigyan kahapon ni Ana ng pera.``
        rules.append(Rule("S_GAP", [f"V_MID{kind}", "NgAfterTime", _NG], [
            _HEAD, subject, f"(↑ {function}) = ↓2", "(↑ OBJ-PATIENT) = ↓3",
            "(↓3 MARKER) =c 'NG'",
        ]))
    for place in ([], [_SA]):
        for kind, _, function in _VOICES:
            rules.append(Rule(
                "S_GAP", [f"V_MID{kind}", "NgAfterTime", *place],
                [_HEAD, subject, f"(↑ {function}) = ↓2",
                 *(_ADJUNCT.format(3) for _ in place)],
            ))
        rules.append(Rule(
            "S_XCOMP[SUBJ_GAP=true]", ["V_MID", "NgAfterTime", *place],
            [_HEAD, subject, "(↑ OBJ) = ↓2",
             *(_ADJUNCT.format(3) for _ in place)],
        ))
        for kind, function in _ACTOR:
            rules.append(Rule(
                "S_XCOMP[ACTOR_GAP=true]", [f"V_MID{kind}", _ANG, *place],
                [_HEAD, "(↑ SUBJ) = ↓2", f"(↑ {function}) = {_GAP}",
                 *(_ADJUNCT.format(3) for _ in place)],
            ))
    rules += [
        Rule(clause, ["V_MID", _SA], [_HEAD, subject, _ADJUNCT.format(2)])
        for clause in ("S_GAP", "S_XCOMP[SUBJ_GAP=true]")
    ]
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for a time or place between a verb's phrases."""
    rules += _time_rules()
    rules += _verb_rules()
    rules += _clause_rules()
    rules += _gap_rules()
