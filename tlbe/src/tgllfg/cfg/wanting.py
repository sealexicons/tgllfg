# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/wanting.py

"""Clauses about wanting something, or wanting to do it (#330).

Most of the module is about clauses with a gap.

``Ano ang gusto mong kainin?`` "What do you want to eat?" asks about the
thing eaten, which belongs to the second verb. The clause after *ang* is
a relative clause with its gap one clause down. There are two kinds:

* ``S_GAP_WANTED``: the gap is in the action. ``REL-PRO`` is the subject
  of the ``XCOMP`` (*gusto mong kainin*, where the one who wants also
  acts) or of the ``COMP`` (*gusto ni Maria na gawin ni Juan*, where
  someone else acts).
* ``S_GAP_WANTER``: the gap is the one who wants (*gustong kumain*). It is
  also the one who agrees or avoids (*pumayag na kumain*), or is forced or
  ordered (*inutusan kong kumain*).

*Dapat* "should", *puwede* and *maaari* "can" and *kailangan* "need" have
the same clauses (``Ano ang dapat kong gawin?``). Of these, only *kailangan*
has a frame in which someone else acts.

``S_GAP`` can't be used for them, because its gap is always its own
subject. The simple questions (``Ano ang gusto mo?``) use ``S_GAP``; see
the STATIVE_PRED rule in :mod:`tgllfg.cfg.extraction`. The clauses with
no gap (``Gusto kong kumain.``) are in :mod:`tgllfg.cfg.control`, except
the one where the person follows the action: ``Gustong kumain ni Maria.``
(:func:`_person_after_action_rules`).

The other clauses with no gap are those where someone else acts
(:func:`_someone_else_acts_rules`), where a phrase of the action comes
before the linker (:func:`_before_linker_rules`), and where the one who
doesn't want is the *ang* phrase (:func:`_ayaw_rules`).

References: Schachter & Otanes 1972 §4.21, types 4 to 7; Kroeger 1991 ch. 6.
"""

from itertools import product

from ._helpers import _eqs
from .grammar import Rule

_WANT = "V[CTRL_CLASS=PSYCH]"
_MODAL = "V[CTRL_CLASS=MODAL]"  # dapat, puwede, maaari, kailangan
_LINKERS = ("PART[LINK=NA]", "PART[LINK=NG]")
_MAY = "PART[EXISTENTIAL, POLARITY=POS]"
_WALA = "PART[EXISTENTIAL, POLARITY=NEG]"

# What comes before the action if the person doesn't: the word and its
# linker. After these words, which end in a consonant, *na* can be left out:
# ``Ano ang ayaw gawin ni Dexter?``
_WANT_ACTION: tuple[tuple[str, ...], ...] = (
    *((_WANT, link) for link in _LINKERS),
    *(
        (f"V[CTRL_CLASS=PSYCH, LEMMA={lemma}]",)
        for lemma in ("ayaw", "ibig", "nais")
    ),
)
_MODAL_ACTION: tuple[tuple[str, ...], ...] = (
    *((_MODAL, link) for link in _LINKERS),
    ("V[CTRL_CLASS=MODAL, LEMMA=dapat]",),
)

# An action without the one who acts, and with that person, whose function
# follows. *Pakainin* "feed" has an OBJ-CAUSER, and its own categories, so that
# other verbs don't get every tree twice.
_NO_ACTOR = (("S_GAP_NA", "OBJ-AGENT"), ("S_GAP_NA_CAUSER", "OBJ-CAUSER"))
_WITH_ACTOR = (("S_GAP", "OBJ-AGENT"), ("S_GAP_CAUSER", "OBJ-CAUSER"))


def _acts_on_gap(actor: str) -> tuple[str, str]:
    """The one who wants also acts, and the gap is the thing wanted."""
    return (
        f"(↑ XCOMP {actor}) = (↑ SUBJ)",
        "(↑ REL-PRO) = (↑ XCOMP SUBJ)",
    )


# What *may gusto* "has a liking for" is about, and its function
_LIKED = (("NP[CASE=GEN]", "OBJ"), ("NP[CASE=DAT]", "OBL-GOAL"))

# *Nang* has a LEMMA, and the linkers *na* and *-ng* don't
_NOT_NANG = "¬ (↓{} LEMMA)"


def _fed_or_given_rules() -> list[Rule]:
    """Clauses about whoever is fed or given something.

    * ``S_GAP_NA_CAUSER``: *pakainin*, *pakainin ng isda*, *pakainin sa bahay*
      and *hindi pakainin*, without the one who feeds. ``S_GAP_NA`` in
      :mod:`tgllfg.cfg.extraction` is the same for other verbs.
    * ``S_GAP_CAUSER``: *pakainin ni Maria*, *pakainin ni Maria ng isda*, with
      that person. After *gusto* only; elsewhere these clauses are ``S_GAP``.
    * ``S_GAP`` with the person and what is fed or given: *pinakain mo ng
      isda*, *bigyan ng pera ni Maria*. *Bigyan ni Maria ng pera* is in
      :mod:`tgllfg.cfg.extraction` too.
    """
    ng, sa = "NP[CASE=GEN]", "NP[CASE=DAT]"
    rules = [
        Rule(gap, ["PART[POLARITY=NEG]", gap], [
            "(↑) = ↓2", "(↑ POLARITY) = 'NEG'",
        ])
        for gap in ("S_GAP_NA_CAUSER", "S_GAP_CAUSER")
    ]
    person, thing = "(↑ {}) = ↓{}", "(↑ OBJ-PATIENT) = ↓{}"
    is_ng, place = "(↓{} MARKER) =c 'NG'", "↓{} ∈ (↑ ADJUNCT)"

    def clause(gap: str, verb: str, phrases: list[str], *rest: str) -> Rule:
        return Rule(gap, [verb, *phrases], _eqs(
            "(↑ SUBJ) = (↑ REL-PRO)", *rest,
        ))

    def with_thing(gap: str, verb: str, actor: str) -> list[Rule]:
        """With what is fed or given, in both orders."""
        return [
            clause(gap, verb, [ng, ng], person.format(actor, i),
                   thing.format(j), is_ng.format(j))
            for i, j in ((2, 3), (3, 2))
            # The first order of *bigyan* is in extraction.py
            if (actor, i) != ("OBJ-AGENT", 2)
        ]

    for voice in ("OV", "DV"):
        verb, actor = f"V[VOICE={voice}, CAUS=DIRECT]", "OBJ-CAUSER"
        rules += [
            clause("S_GAP_NA_CAUSER", verb, []),
            clause("S_GAP_NA_CAUSER", verb, [ng],
                   thing.format(2), is_ng.format(2)),
            clause("S_GAP_NA_CAUSER", verb, [sa], place.format(2)),
            clause("S_GAP_CAUSER", verb, [ng], person.format(actor, 2)),
            clause("S_GAP_CAUSER", verb, [ng, sa],
                   person.format(actor, 2), place.format(3)),
            *with_thing("S_GAP_CAUSER", verb, actor),
            *with_thing("S_GAP", verb, actor),
        ]
    rules += with_thing("S_GAP", "V[VOICE=DV, CAUS=NONE]", "OBJ-AGENT")
    return rules


def _wanted_rules() -> list[Rule]:
    """``S_GAP_WANTED``: the question is about what is wanted."""
    gap = "S_GAP_WANTED"
    rules = []

    # The one who wants also acts: ``gusto mong kainin``
    for word, link, (verb, actor) in product(
        (_WANT, _MODAL), _LINKERS, _NO_ACTOR
    ):
        rules.append(Rule(gap, [word, "NP[CASE=GEN]", link, verb], _eqs(
            "(↑ SUBJ) = ↓2",
            "(↑ XCOMP) = ↓4",
            *_acts_on_gap(actor),
            _NOT_NANG.format(3),
        )))
    for head, (clause, actor) in product(
        (*_WANT_ACTION, *_MODAL_ACTION), _WITH_ACTOR
    ):
        # ``gustong gawin ni Miriam``, like ``gusto ni Miriam na gawin``.
        # The person must be expressed.
        action = len(head) + 1
        rules.append(Rule(gap, [*head, clause], _eqs(
            f"(↑ XCOMP) = ↓{action}",
            *_acts_on_gap(actor),
            f"(↓{action} {actor} CASE)",
        )))
    for head, (verb, actor) in product(_MODAL_ACTION, _NO_ACTOR):
        # ``Ano ang dapat gawin?`` "What should be done?"
        rules.append(Rule(gap, [*head, verb], _eqs(
            f"(↑ XCOMP) = ↓{len(head) + 1}",
            "(↑ SUBJ PRED) = 'PRO'",
            *_acts_on_gap(actor),
        )))
    for head in _WANT_ACTION:
        action = len(head) + 1
        # ``ibig mangyari ng Presidente`` "what the President wants to
        # happen". Nobody acts, so *ng Presidente* can only be the one who
        # wants.
        rules.append(Rule(
            gap, [*head, "V[VOICE=AV, TR=INTR]", "NP[CASE=GEN]"], _eqs(
                f"(↑ SUBJ) = ↓{action + 1}",
                f"(↑ COMP) = ↓{action}",
                "(↑ REL-PRO) = (↑ COMP SUBJ)",
                f"(↓{action} PRED) =c 'YARI <SUBJ>'",
            ),
        ))

    # Someone else acts: ``gusto ni Maria na gawin ni Juan``, ``gusto mong
    # kumanta``. The one who acts must be expressed, or be the gap.
    for word, link, (clause, gate) in product((_WANT, _MODAL), _LINKERS, (
        *((clause, f"(↓4 {actor} CASE)") for clause, actor in _WITH_ACTOR),
        ("S_GAP", "(↓4 VOICE) =c 'AV'"),
    )):
        rules.append(Rule(gap, [word, "NP[CASE=GEN]", link, clause], _eqs(
            "(↑ SUBJ) = ↓2",
            "(↑ COMP) = ↓4",
            "(↑ REL-PRO) = (↑ COMP SUBJ)",
            _NOT_NANG.format(3),
            gate,
        )))
    return rules


def _wanter_rules() -> list[Rule]:
    """``S_GAP_WANTER``: the question is about the one who wants."""
    gap = "S_GAP_WANTER"
    return [
        *(
            Rule(gap, [*head, "S_XCOMP"], _eqs(
                "(↑ SUBJ) = (↑ REL-PRO)",
                f"(↑ XCOMP) = ↓{len(head) + 1}",
                "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
            ))
            for head in (*_WANT_ACTION, *_MODAL_ACTION)
        ),
        # ``Sino ang may gusto ng litson?`` (Kroeger 1991), ``Sino ang may
        # gusto kay Maria?``
        *(
            Rule(gap, [_MAY, _WANT, liked], [
                "(↑ PRED) = ↓2 PRED",
                "(↑ SUBJ) = (↑ REL-PRO)",
                f"(↑ {function}) = ↓3",
            ])
            for liked, function in _LIKED
        ),
    ]


def _ordered_rules() -> list[Rule]:
    """``S_GAP_WANTER`` with *pumayag*, *umiwas*, *pilitin* and *utusan*:
    ``Sino ang pumayag na umalis?``, ``Sino ang inutusan mong umalis?``,
    ``Sino ang napilitang umalis?`` And ``S_GAP_NA``, where the one who
    orders is said earlier: ``Sino ang gusto mong utusang umalis?``

    ``ang batang pumayag na umalis`` also has a rule in
    :mod:`tgllfg.cfg.extraction`, with ``S_XCOMP[SUBJ_GAP=true]``.
    """
    rules = []
    for link in _LINKERS:
        for head, equations in (
            (["V[CTRL_CLASS=INTRANS, VOICE=AV]"], ()),
            (["V[CTRL_CLASS=TRANS]", "NP[CASE=GEN]"], ("(↑ OBJ-AGENT) = ↓2",)),
            (["V[CTRL_CLASS=TRANS]"], ("(↑ OBJ-AGENT PRED) = 'PRO'",)),
        ):
            clause = len(head) + 2
            rules.append(Rule("S_GAP_WANTER", [*head, link, "S_XCOMP"], _eqs(
                "(↑ SUBJ) = (↑ REL-PRO)",
                f"(↑ XCOMP) = ↓{clause}",
                "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
                *equations,
                _NOT_NANG.format(clause - 1),
            )))
        rules.append(Rule(
            "S_GAP_NA", ["V[CTRL_CLASS=TRANS]", link, "S_XCOMP"], _eqs(
                "(↑ SUBJ) = (↑ REL-PRO)",
                "(↑ XCOMP) = ↓3",
                "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
                _NOT_NANG.format(2),
            ),
        ))
    return rules


def _phrases_with(gap: str) -> list[Rule]:
    """Where a clause with this gap can stand. The same places as for
    ``S_GAP`` in :mod:`tgllfg.cfg.extraction`."""
    rules = [
        Rule(gap, ["PART[POLARITY=NEG]", gap], [
            "(↑) = ↓2", "(↑ POLARITY) = 'NEG'",
        ]),
        # ``Ang libro ay gusto kong bilhin.``
        Rule("S", ["NP[CASE=NOM]", "PART[LINK=AY]", gap], [
            "(↑) = ↓3",
            "(↑ TOPIC) = ↓1",
            "(↓3 REL-PRO) = ↓1",
        ]),
    ]
    for case in ("NOM", "GEN", "DAT"):
        marker = ("DET" if case == "NOM" else "ADP") + f"[CASE={case}, DEM=false]"
        # ``ang gusto mong kainin``, ``ang mga gusto mong kainin``
        for plural in ([], ["PART"]):
            clause = f"↓{len(plural) + 2}"
            rules.append(Rule(f"NP[CASE={case}]", [marker, *plural, gap], [
                "(↑ PRED) = 'PRO'",
                f"(↑ CASE) = '{case}'",
                "(↑ MARKER) = ↓1 MARKER",
                f"{clause} ∈ (↑ ADJ)",
                f"({clause} REL-PRO PRED) = 'PRO'",
                f"({clause} REL-PRO CASE) = '{case}'",
                # *Ni Juan* after ``ang gusto ni Maria na gawin`` is the one
                # who acts, and not an owner
                "¬ (↑ POSS)",
                *(["(↑ NUM) = 'PL'", "(↓2 PLURAL_MARKER) =c true"]
                  if plural else []),
            ]))
    for link in _LINKERS:
        # ``May batang gustong kumain.``
        rules.append(Rule("N", ["N", link, gap], [
            "(↑) = ↓1",
            "↓3 ∈ (↑ ADJ)",
            "(↓3 REL-PRO PRED) = (↓1 PRED)",
            "(↑ N_RC) = true",
        ]))
    return rules


def _noun_and_wanted_rules() -> list[Rule]:
    """``ang librong gusto kong bilhin``, ``ang gusto kong bilhing libro``.

    ``S_GAP_WANTER`` isn't needed here: *ang batang gustong kumain* uses the
    ``S_XCOMP`` rule in :mod:`tgllfg.cfg.extraction`, and *may batang gustong
    kumain* the last rule in :func:`_phrases_with`.
    """
    rules = []
    for link in _LINKERS:
        for case in ("NOM", "GEN", "DAT"):
            noun = f"NP[CASE={case}]"
            rules.append(Rule(noun, [noun, link, "S_GAP_WANTED"], [
                "(↑) = ↓1",
                "↓3 ∈ (↑ ADJ)",
                "(↓3 REL-PRO PRED) = (↓1 PRED)",
                "(↓3 REL-PRO CASE) = (↓1 CASE)",
                # Not a pronoun: ``marami tayong dapat gawin`` isn't about
                # "us who should be made"
                "(↓1 LEMMA)",
            ]))
        # Before the noun, the person can only be a pronoun, or nobody in
        # particular (*ang dapat gawing trabaho*). In ``dapat gawin ng
        # nanalong manok``, *nanalo* describes the chicken.
        for gate in (
            ["¬ (↓1 SUBJ PRED)", "¬ (↓1 SUBJ COORD)"],
            ["(↓1 SUBJ PRED) =c 'PRO'", "¬ (↓1 SUBJ CASE)"],
        ):
            rules.append(Rule("N", ["S_GAP_WANTED", link, "N"], [
                "(↑) = ↓3",
                "↓1 ∈ (↑ ADJ)",
                "(↓1 REL-PRO PRED) = (↓3 PRED)",
                *gate,
            ]))
    return rules


def _wanted_or_liked_rules() -> list[Rule]:
    """The clauses that :func:`_may_rules` and :func:`_have_rules` use, where
    the one who wants or likes is an *ang* phrase.

    ``S_GAP_MAY_WANTED`` (``gustong bilhin si Maria``) and ``S_GAP_MAY_LIKED``
    (``gusto si Maria``) have the person. ``S_GAP_NA_WANTED`` (``gustong
    bilhin``), ``S_GAP_NA_MODAL`` (``dapat gawin``) and ``S_GAP_NA_LIKED``
    (``gusto``) don't. A clause with the person isn't built from one without,
    because the ranker prefers smaller trees.
    """
    ang = "NP[CASE=NOM]"
    rules = []
    for without, heads in (
        ("S_GAP_NA_WANTED", _WANT_ACTION), ("S_GAP_NA_MODAL", _MODAL_ACTION)
    ):
        for head, (verb, actor) in product(heads, _NO_ACTOR):
            action = len(head) + 1
            equations = [f"(↑ XCOMP) = ↓{action}", *_acts_on_gap(actor)]
            rules += [
                Rule(without, [*head, verb], _eqs(*equations)),
                Rule("S_GAP_MAY_WANTED", [*head, verb, ang], _eqs(
                    f"(↑ SUBJ) = ↓{action + 1}", *equations,
                )),
            ]
    equations = [
        "(↑ PRED) = 'ADJ <SUBJ, OBJ-AGENT>'",
        "(↑ SUBJ) = (↑ REL-PRO)",
        "(↑ ADJ_LEMMA) = ↓1 LEMMA",
        "(↑ PREDICATIVE) = true",
        "(↑ STATIVE_PRED) = true",
        # Here *kailangan* is the noun "need"
        "(↓1 LEMMA) ≠ 'kailangan'",
    ]
    return [
        *rules,
        Rule("S_GAP_NA_LIKED", ["ADJ[STATIVE_PRED]"], equations),
        Rule("S_GAP_MAY_LIKED", ["ADJ[STATIVE_PRED]", ang], [
            *equations, "(↑ OBJ-AGENT) = ↓2",
        ]),
    ]


def _may_rules() -> list[Rule]:
    """*May* "there is" before *gusto* (S&O §4.23, p. 278).

    ``May gusto akong kainin.`` "There's something I want to eat." Here the
    one who wants is an *ang* phrase, as in ``May kinain ako.``
    """
    gap = "S_GAP_MAY_WANTED"
    liked = "S_GAP_MAY_LIKED"
    exists = [
        "(↑ PRED) = 'EXIST <SUBJ>'",
        "(↑ CLAUSE_TYPE) = 'EXISTENTIAL'",
        "(↑ POLARITY) = 'POS'",
        "↓2 ∈ (↑ SUBJ ADJ)",
    ]
    something = ["(↑ SUBJ PRED) = 'PRO'", "(↓2 REL-PRO PRED) = 'PRO'"]
    # Each clause, and the function of the one who wants or likes in it
    has = [
        (clause, ["(↑ HAVE) = true", f"(↑ SUBJ POSSESSOR) = (↓2 {person})"])
        for clause, person in ((gap, "SUBJ"), (liked, "OBJ-AGENT"))
    ]
    rules = [
        *(
            Rule("S", [_MAY, clause], [*exists, *something, *possessor])
            for clause, possessor in has
        ),
        # ``May gustong kumain.`` "Someone wants to eat."
        Rule("S", [_MAY, "S_GAP_WANTER"], [*exists, *something]),
        # ``May gusto si Juan kay Maria.`` "Juan likes Maria."
        *(
            Rule("S", [_MAY, _WANT, "NP[CASE=NOM]", phrase], [
                "(↑ PRED) = ↓2 PRED",
                "(↑ SUBJ) = ↓3",
                f"(↑ {function}) = ↓4",
            ])
            for phrase, function in _LIKED
        ),
    ]
    for link in _LINKERS:
        for word, (verb, actor) in product((_WANT, _MODAL), _NO_ACTOR):
            rules.append(Rule(
                gap, [word, "NP[CASE=NOM]", link, verb], _eqs(
                    "(↑ SUBJ) = ↓2",
                    "(↑ XCOMP) = ↓4",
                    *_acts_on_gap(actor),
                ),
            ))
        # ``May gusto akong kaining isda.``, ``May gusto akong isda.``
        for clause, possessor in has:
            rules.append(Rule("S", [_MAY, clause, link, "N"], [
                *exists,
                *possessor,
                "(↑ SUBJ) = ↓4",
                "(↓2 REL-PRO PRED) = (↓4 PRED)",
            ]))
    return rules


def _have_rules() -> list[Rule]:
    """*Mayroon* "there is", *wala* "there isn't" and *marami* "many" before
    *gusto*, with a linker.

    * ``Mayroon akong gustong bilhin.`` "There's something I want to buy."
    * ``Wala akong gustong bilhing libro.``, ``Wala akong librong gustong
      bilhin.`` "There's no book I want to buy."
    * ``Walang gustong bilhin si Maria.``
    * ``Walang gustong kumain.`` "Nobody wants to eat."

    *Mayroon akong dapat gawin* and *Marami akong dapat gawin* have rules in
    :mod:`tgllfg.cfg.clause`, so *dapat* is only here after *wala*.
    """
    me = "PRON[CASE=NOM]"
    something = "(↑ SUBJ PRED) = 'PRO'"
    rules = []
    for (word, facts), link in product((
        (_MAY, ["(↑ POLARITY) = 'POS'"]),
        (_WALA, ["(↑ POLARITY) = 'NEG'"]),
        ("Q", ["(↑ QUANT) = ↓1 QUANT", "¬ (↓1 DUAL)"]),
    ), _LINKERS):
        exists = [
            "(↑ PRED) = 'EXIST <SUBJ>'",
            "(↑ CLAUSE_TYPE) = 'EXISTENTIAL'",
            *facts,
        ]

        def described(clause: int, noun: int | None = None) -> list[str]:
            """The clause describes the noun, or something."""
            return [
                f"↓{clause} ∈ (↑ SUBJ ADJ)",
                *((something, f"(↓{clause} REL-PRO PRED) = 'PRO'")
                  if noun is None else
                  (f"(↑ SUBJ) = ↓{noun}",
                   f"(↓{clause} REL-PRO PRED) = (↓{noun} PRED)")),
            ]

        def has(clause: int, person: str) -> list[str]:
            return [
                "(↑ HAVE) = true",
                f"(↑ SUBJ POSSESSOR) = (↓{clause} {person})",
            ]

        # ``Walang gustong kumain.``
        rules.append(Rule("S", [word, link, "S_GAP_WANTER"], [
            *exists, *described(3),
        ]))
        if word == _WALA:
            # ``Walang dapat gawin.`` "There's nothing that should be done."
            rules.append(Rule("S", [word, link, "S_GAP_NA_MODAL"], [
                *exists, *described(3), "(↓3 SUBJ PRED) = 'PRO'",
            ]))
        for clause, person in (
            ("S_GAP_MAY_WANTED", "SUBJ"), ("S_GAP_MAY_LIKED", "OBJ-AGENT"),
        ):
            # ``Walang gustong bilhin si Maria.``, ``Wala ka bang gusto?``
            rules.append(Rule("S", [word, link, clause], [
                *exists, *described(3), *has(3, person),
            ]))
            # ``Wala ka bang gustong kaining isda?``
            rules += [
                Rule("S", [word, link, clause, noun_link, "N"], [
                    *exists, *described(3, 5), *has(3, person),
                ])
                for noun_link in _LINKERS
            ]
        for clause, person in (
            ("S_GAP_NA_WANTED", "SUBJ"),
            ("S_GAP_NA_MODAL", "SUBJ"),
            ("S_GAP_NA_LIKED", "OBJ-AGENT"),
        ):
            mine = [f"(↓4 {person}) = ↓2", *has(4, person)]
            if clause == "S_GAP_NA_MODAL" and word != _WALA:
                mine.append("(↓4 PRED) ≠ 'DAPAT <SUBJ, XCOMP>'")
            # ``Mayroon akong gustong bilhin.`` The rule for *Mayroon akong
            # gusto* is in clause.py.
            if clause != "S_GAP_NA_LIKED" or word == _WALA:
                rules.append(Rule("S", [word, me, link, clause], [
                    *exists, *described(4), *mine,
                ]))
            if clause == "S_GAP_NA_MODAL":
                continue
            for noun_link in _LINKERS:
                # ``Mayroon akong gustong bilhing libro.``
                rules.append(Rule("S", [word, me, link, clause, noun_link, "N"], [
                    *exists, *described(4, 6), *mine,
                ]))
                # ``Mayroon akong librong gustong bilhin.``
                rules.append(Rule("S", [word, me, link, "N", noun_link, clause], [
                    *exists,
                    *described(6, 4),
                    f"(↓6 {person}) = ↓2",
                    *has(6, person),
                ]))
        if word == _MAY:
            # ``May libro akong gustong bilhin.``
            rules.append(Rule("S", [word, "N", me, link, "S_GAP_NA_WANTED"], [
                *exists, *described(5, 2), "(↓5 SUBJ) = ↓3", *has(5, "SUBJ"),
            ]))
    return rules


# The categories ``S_WANTED_BY_...``, and the function of the person in them
_ACTORS = (
    ("SUBJ", "SUBJ"), ("AGENT", "OBJ-AGENT"), ("CAUSER", "OBJ-CAUSER"),
)


def _person_after_action_rules() -> list[Rule]:
    """``Gustong kumain ni Maria.``, ``Ayaw pumunta ng bata sa doktor.``

    The one who wants can follow the action (S&O §4.21, type 6), unless it
    is a pronoun. The three categories are the action with that person, who
    is the subject in actor voice, ``OBJ-CAUSER`` with *pakainin* "feed", and
    ``OBJ-AGENT`` in the others.

    In ``Ayaw kumain ng isda.`` the *ng* phrase is the object.
    :func:`tgllfg.lmt.wanting.check_wanting` rejects the fish as the one who
    wants, and a pronoun too. Doing that here would need a rule for each kind of
    person, and copies of every tree.
    """
    ng, ang, sa = "NP[CASE=GEN]", "NP[CASE=NOM]", "NP[CASE=DAT]"
    transitive = "V[VOICE=AV, TR=TR]"
    frames: list[tuple[str, list[str], list[str]]] = [
        ("SUBJ", ["V[VOICE=AV]", ng], ["(↑ SUBJ) = ↓2"]),
        ("SUBJ", [transitive, ng, ng], ["(↑ SUBJ) = ↓2", "(↑ OBJ) = ↓3"]),
        ("SUBJ", [transitive, ng, ng], ["(↑ OBJ) = ↓2", "(↑ SUBJ) = ↓3"]),
    ]
    for actor, verb, has_given in (
        ("AGENT", "V[VOICE=OV, CAUS=NONE]", False),
        ("AGENT", "V[VOICE=DV, CAUS=NONE]", True),
        ("AGENT", "V[VOICE=IV]", False),
        ("CAUSER", "V[VOICE=OV, CAUS=DIRECT]", True),
        ("CAUSER", "V[VOICE=DV, CAUS=DIRECT]", True),
    ):
        acts, given = f"(↑ OBJ-{actor}) = ↓{{}}", "(↑ OBJ-PATIENT) = ↓{}"
        frames += [
            # ``Ayaw bilhin ni Maria ang kotse.``
            (actor, [verb, ng, ang], [acts.format(2), "(↑ SUBJ) = ↓3"]),
            (actor, [verb, ang, ng], ["(↑ SUBJ) = ↓2", acts.format(3)]),
            # ``Gustong ibigay ni Maria sa bata ang pera.``
            (actor, [verb, ng, sa, ang], [
                acts.format(2), "↓3 ∈ (↑ ADJUNCT)", "(↑ SUBJ) = ↓4",
            ]),
        ]
        if has_given:
            # ``Gustong bigyan ni Maria ng pera ang bata.``, ``Gustong pakainin
            # ni Maria ng isda ang bata.``
            frames += [
                (actor, [verb, *order], [
                    acts.format(person),
                    given.format(thing),
                    f"(↑ SUBJ) = ↓{subject}",
                    f"(↓{thing} MARKER) =c 'NG'",
                ])
                for order, person, thing, subject in (
                    ([ng, ng, ang], 2, 3, 4),
                    ([ng, ang, ng], 2, 4, 3),
                    ([ang, ng, ng], 3, 4, 2),
                    # ``Gustong bigyan ng libro ng guro ang bata.`` The check
                    # looks at who can want something.
                    ([ng, ng, ang], 3, 2, 4),
                )
            ]
    rules = []
    for actor, rhs, equations in frames:
        rules += [
            Rule(f"S_WANTED_BY_{actor}", rhs, _eqs(*equations)),
            Rule(f"S_WANTED_BY_{actor}", [*rhs, "NP[CASE=DAT]"], _eqs(
                *equations, f"↓{len(rhs) + 1} ∈ (↑ ADJUNCT)",
            )),
        ]
    for head, (actor, function) in product(_WANT_ACTION, _ACTORS):
        action = len(head) + 1
        rules.append(Rule("S", [*head, f"S_WANTED_BY_{actor}"], _eqs(
            f"(↑ XCOMP) = ↓{action}",
            f"(↑ SUBJ) = (↑ XCOMP {function})",
        )))
    for link in _LINKERS:
        # ``Gustong pumunta sa tindahan ang nanay.`` The person can be the
        # *ang* phrase too (type 7), but only with a verb in actor voice.
        # *Makita* counts as one in the lexicon, though the *ang* phrase
        # after it is who is seen. *Kaya* does this too: ``Kayang bumili si
        # Manuel ng bagong kotse.`` (Kroeger 6:29b)
        rules.append(Rule("S", [_WANT, link, "S"], _eqs(
            "(↑ XCOMP) = ↓3",
            "(↑ SUBJ) = (↑ XCOMP SUBJ)",
            "(↓3 VOICE) =c 'AV'",
            "(↓3 MOOD) ≠ 'NVOL'",
            "(↓3 SUBJ CASE)",
        )))
    return rules


def _habit_rules() -> list[Rule]:
    """``Ugaling tumakbo si Linda sa umaga.`` "Linda usually runs in the
    morning." (Kroeger 6:30b)

    Before an action, the nouns *ugali* "habit" and *hilig* "liking" work like
    *kaya* and *gusto* (Kroeger 1991 §6.2.1), which Schachter & Otanes don't
    say. ``Ugali ni Linda na tumakbo`` has a rule in :mod:`tgllfg.cfg.clause`;
    here the person follows the action, as in
    :func:`_person_after_action_rules`.
    """
    habit = "NOUN[CTRL_CLASS=HABIT]"
    rules = []
    for link in _LINKERS:
        for action, person, conditions in (
            *((f"S_WANTED_BY_{actor}", function, ())
              for actor, function in _ACTORS),
            ("S", "SUBJ", ("(↓3 VOICE) =c 'AV'", "(↓3 MOOD) ≠ 'NVOL'")),
        ):
            rules.append(Rule("S", [habit, link, action], [
                "(↑ PRED) = 'BE-N <SUBJ, XCOMP>'",
                "(↑ N_LEMMA) = ↓1 LEMMA",
                "(↑ PREDICATIVE) = true",
                "(↑ XCOMP) = ↓3",
                f"(↑ SUBJ) = (↑ XCOMP {person})",
                f"(↓3 {person} CASE)",
                *conditions,
            ]))
    return rules


def _no_linker_rules() -> list[Rule]:
    """``Gusto ni Bob mangisda.``, ``Ano ang gusto ni Feng gawin?``

    *Na* can be left out between the person and the action, unless the person
    is a pronoun (S&O p. 268). It is left out after a consonant (Zamar 2023),
    but nothing here checks that.
    """
    return [
        Rule("S", [_WANT, "NP[CASE=GEN]", "S_XCOMP"], _eqs(
            "(↑ SUBJ) = ↓2",
            "(↑ XCOMP) = ↓3",
            "(↑ SUBJ) = (↑ XCOMP REL-PRO)",
            "(↓2 MARKER)",
        )),
        *(Rule("S_GAP_WANTED", [_WANT, "NP[CASE=GEN]", verb], _eqs(
            "(↑ SUBJ) = ↓2",
            "(↑ XCOMP) = ↓3",
            *_acts_on_gap(actor),
            "(↓2 MARKER)",
        )) for verb, actor in _NO_ACTOR),
    ]


def _someone_else_acts_rules() -> list[Rule]:
    """``Gusto ni Marco na uminom ng gamot si Susan.`` "Marco wants Susan to
    take medicine." (S&O type 5; Kroeger 6:4a)

    The clause after the linker has its own *ang* phrase. It must also say who
    acts, or the one who wants does: ``Gusto kong tawagin si Maria.``
    :func:`tgllfg.lmt.wanting.check_wanting` sees to that. Of the modals, only
    *kailangan* has a frame for this.
    """
    return [
        Rule("S", [word, "NP[CASE=GEN]", link, "S_DECL_COMP"], _eqs(
            "(↑ SUBJ) = ↓2",
            "(↑ COMP) = ↓4",
            *clause,
        ))
        for word, link in product((_WANT, _MODAL), _LINKERS)
        for clause in (
            ("(↓4 SUBJ CASE)", "(↓4 VOICE)"),
            # ``Kailangan kong naroon siya.``
            ("(↓4 SUBJ CASE)", "¬ (↓4 VOICE)"),
            # ``Gusto kong may pera ka.``
            ("(↓4 CLAUSE_TYPE) =c 'EXISTENTIAL'",),
        )
    ]


def _before_linker_rules() -> list[Rule]:
    """A phrase of the action can come before the linker.

    * ``Gusto ko silang mag-aral.`` "I want them to study." The one who acts,
      with a basic verb form in actor voice.
      :func:`tgllfg.lmt.wanting.check_wanting` rejects other forms.
    * ``Gusto ko siyang tawagin.`` "I want to call her." The *ang* phrase,
      if the one who wants also acts. *Gusto ko siyang tawagin ni Maria*
      isn't possible, and neither is *Gusto ako ni Manuel na patayin*. The
      short *ka* does come first: ``Gusto ka niyang tawagin.``
    * ``Gusto akong patayin ni Manuel.`` The same, with the person after the
      action.

    With *dapat*, *puwede* and *maaari*, only pronouns can do this.

    References: Schachter & Otanes 1972 pp. 267-269; Kroeger 1991
    §§2.2.4, 6.2.2, 6.3.3, 6.5.
    """
    ng, ang = "NP[CASE=GEN]", "NP[CASE=NOM]"
    rules = []
    for word, link in product((_WANT, _MODAL), _LINKERS):
        for order, person, actor in (([ng, ang], 2, 3), ([ang, ng], 3, 2)):
            rules.append(Rule("S", [word, *order, link, "S_XCOMP"], _eqs(
                f"(↑ SUBJ) = ↓{person}",
                "(↑ COMP) = ↓5",
                f"(↑ COMP REL-PRO) = ↓{actor}",
                "(↓5 VOICE) =c 'AV'",
                _NOT_NANG.format(4),
            )))
        # ``Gusto ko si Charlie na lutuin niya ang suman.`` *Niya* is Charlie.
        rules.append(Rule("S", [word, ng, ang, link, "S_DECL_COMP"], _eqs(
            "(↑ SUBJ) = ↓2",
            "(↑ COMP) = ↓5",
            "(↑ COMP TOPIC) = ↓3",
            "(↓3 MARKER)",
            "(↓5 OBJ-AGENT CASE)",
            "¬ (↓5 OBJ-AGENT MARKER)",
            "(↓5 SUBJ CASE)",
            _NOT_NANG.format(4),
        )))
    pronoun, not_pronoun = "¬ (↓{} MARKER)", "(↓{} MARKER)"
    # *Na* can be left out after *dapat*: ``Hindi ko siya dapat tawagin.``
    links = [
        *((word, [link]) for word in (_WANT, _MODAL) for link in _LINKERS),
        ("V[CTRL_CLASS=MODAL, LEMMA=dapat]", []),
    ]
    for (word, linker), (verb, function), (clause, _) in (
        (link, without, actor)
        for link in links
        for without, actor in zip(_NO_ACTOR, _WITH_ACTOR, strict=True)
    ):
        acts = f"(↑ XCOMP {function}) = (↑ SUBJ)"
        action = 4 + len(linker)
        for phrase in (
            [()] if word == _WANT else [
                (pronoun.format(3),),
                (not_pronoun.format(3),
                 "(↑ PRED) =c 'KAILANGAN <SUBJ, XCOMP>'"),
            ]
        ):
            rules.append(Rule("S", [word, ng, ang, *linker, verb], _eqs(
                "(↑ SUBJ) = ↓2",
                f"(↑ XCOMP) = ↓{action}",
                acts,
                "(↑ XCOMP REL-PRO) = ↓3",
                *phrase,
            )))
        rules.append(Rule("S", [word, ang, ng, *linker, verb], _eqs(
            "(↑ SUBJ) = ↓3",
            f"(↑ XCOMP) = ↓{action}",
            acts,
            "(↑ XCOMP REL-PRO) = ↓2",
            pronoun.format(2),
            pronoun.format(3),
        )))
        if word != _WANT and clause != "S_GAP":
            # The next rule says nothing about the one who acts. Every clause
            # with that person is an S_GAP too.
            continue
        action -= 1
        for who in (
            # A name or a noun, or people joined by *at*, but not a pronoun
            *([acts, f"(↓{action} {function} {feature})"]
              for feature in ("MARKER", "COORD")),
        ) if word == _WANT else (
            # ``Dapat siyang paluin ng guro.`` "He should be spanked."
            ["(↑ SUBJ) = ↓2"],
        ):
            rules.append(Rule("S", [word, ang, *linker, clause], _eqs(
                f"(↑ XCOMP) = ↓{action}",
                "(↑ XCOMP REL-PRO) = ↓2",
                pronoun.format(2),
                f"(↓{action} VOICE) ≠ 'AV'",
                *who,
            )))
    return rules


def _kita_rules() -> list[Rule]:
    """*Kita* is *ko* and *ka* in one word: "I ... you" (S&O §3.3).

    ``Gusto kita.``, ``Mahal kita.``, ``Gusto kitang tawagin.`` "I want to
    call you.", ``Ayaw kitang umalis.`` "I don't want you to leave."
    """
    def i_and_you(me: str, you: str) -> list[str]:
        return [
            f"({path} {feat}) = '{value}'"
            for path, values in ((me, ("1", "SG", "GEN")),
                                 (you, ("2", "SG", "NOM")))
            for feat, value in zip(("PERS", "NUM", "CASE"), values, strict=True)
        ] + ["(↓2 KITA) =c true"]

    rules = [Rule("S", ["ADJ[STATIVE_PRED]", "PRON[KITA]"], [
        "(↑ PRED) = 'ADJ <SUBJ, OBJ-AGENT>'",
        *i_and_you("↑ OBJ-AGENT", "↑ SUBJ"),
        "(↑ ADJ_LEMMA) = ↓1 LEMMA",
        "(↑ PREDICATIVE) = true",
        "(↑ STATIVE_PRED) = true",
    ])]
    for word, link in product((_WANT, _MODAL), _LINKERS):
        rules += [
            *(Rule("S", [word, "PRON[KITA]", link, verb], _eqs(
                "(↑ XCOMP) = ↓4",
                f"(↑ XCOMP {actor}) = (↑ SUBJ)",
                *i_and_you("↑ SUBJ", "↑ XCOMP SUBJ"),
            )) for verb, actor in _NO_ACTOR),
            Rule("S", [word, "PRON[KITA]", link, "S_XCOMP"], _eqs(
                "(↑ COMP) = ↓4",
                "(↓4 VOICE) =c 'AV'",
                *i_and_you("↑ SUBJ", "↑ COMP REL-PRO"),
            )),
        ]
    return rules


def _ayaw_rules() -> list[Rule]:
    """``Ayaw ng mansanas si Juan.`` "Juan doesn't like apples."

    With *ayaw*, the one who doesn't want can be the *ang* phrase (S&O types 4
    and 7; Kroeger ch. 6 note 82). Few speakers allow this with *gusto*, and
    Kroeger rejects *Sino ang gusto ng litson?*

    ``Ayaw ng bata ang isda.`` is the other way round, so
    :func:`tgllfg.lmt.wanting.check_wanting` looks at who can want something.
    """
    ayaw, ang = "V[CTRL_CLASS=PSYCH, LEMMA=ayaw]", "NP[CASE=NOM]"
    rules = []
    for what, function in _LIKED:
        rules += [
            Rule("S", [ayaw, what, ang], _eqs(
                "(↑ SUBJ) = ↓3", f"(↑ {function}) = ↓2",
            )),
            Rule("S", [ayaw, ang, what], _eqs(
                "(↑ SUBJ) = ↓2", f"(↑ {function}) = ↓3",
            )),
            # ``Umiyak ang batang ayaw ng isda.``
            Rule("S_GAP", [ayaw, what], _eqs(
                "(↑ SUBJ) = (↑ REL-PRO)", f"(↑ {function}) = ↓2",
            )),
        ]
    for link in _LINKERS:
        rules += [
            # ``Ayaw silang mangisda.``
            Rule("S", [ayaw, ang, link, "S_XCOMP"], _eqs(
                "(↑ SUBJ) = ↓2",
                "(↑ XCOMP) = ↓4",
                "(↑ XCOMP REL-PRO) = (↑ SUBJ)",
                "(↓4 VOICE) =c 'AV'",
            )),
            # ``Ayaw na mangisda sila.`` For a noun or a name, see
            # :func:`_person_after_action_rules`.
            Rule("S", [ayaw, link, "S"], _eqs(
                "(↑ XCOMP) = ↓3",
                "(↑ SUBJ) = (↑ XCOMP SUBJ)",
                "(↓3 VOICE) =c 'AV'",
                "(↓3 SUBJ CASE)",
                "¬ (↓3 SUBJ MARKER)",
            )),
        ]
    return rules


def _shared_person_rules() -> list[Rule]:
    """Two words that share the person, before or after it: ``Ano ang gusto
    at ayaw ni Taka?``, ``Ano ang binili at kinain mo?``"""
    rules = []
    for coord in ("AND", "OR"):
        joined = [
            "↓3 ∈ (↑ CONJUNCTS)",
            "(↓3 SUBJ) = (↑ SUBJ)",
            "(↑ OBJ-AGENT) = (↓3 OBJ-AGENT)",
            f"(↓2 COORD) =c '{coord}'",
        ]
        conjunction = f"PART[COORD={coord}]"
        rules += [
            Rule("S_GAP", ["S_GAP_NA", conjunction, "S_GAP"], [
                "(↑) = ↓1", *joined, "(↓3 OBJ-AGENT CASE)",
            ]),
            Rule("S_GAP", ["S_GAP", conjunction, "S_GAP_NA"], [
                "(↑) = ↓1", *joined, "(↓1 OBJ-AGENT CASE)",
            ]),
            Rule("S_GAP", ["ADJ[STATIVE_PRED]", conjunction, "S_GAP"], [
                "(↑ PRED) = 'ADJ <SUBJ, OBJ-AGENT>'",
                "(↑ SUBJ) = (↑ REL-PRO)",
                "(↑ ADJ_LEMMA) = ↓1 LEMMA",
                "(↑ PREDICATIVE) = true",
                "(↑ STATIVE_PRED) = true",
                *joined,
                "(↓3 STATIVE_PRED) =c true",
            ]),
        ]
    return rules


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for clauses about wanting."""
    rules += _fed_or_given_rules()
    rules += _wanted_rules()
    rules += _wanter_rules()
    rules += _ordered_rules()
    for gap in ("S_GAP_WANTED", "S_GAP_WANTER"):
        rules += _phrases_with(gap)
    rules += _noun_and_wanted_rules()
    rules += _wanted_or_liked_rules()
    rules += _may_rules()
    rules += _have_rules()
    rules += _person_after_action_rules()
    rules += _habit_rules()
    rules += _no_linker_rules()
    rules += _someone_else_acts_rules()
    rules += _before_linker_rules()
    rules += _kita_rules()
    rules += _ayaw_rules()
    rules += _shared_person_rules()


__all__ = ["register_rules"]
