# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/reported_speech.py

"""What somebody says, thinks, asks or hears (#332).

* ``Sabi ni Nanay, "Kumain ka!"`` The words *sabi ni Nanay* are a quotation
  tag, and the quoted clause is what they are about.
* ``Ang totoo ay umalis si Ana.`` The clause is the predicate.
* ``Akala ko umalis ka.`` *Akala*, *alam* and *isip* without a linker.
* ``Sinabi na umalis si Ana.``, ``Tinanong si Ben kung umalis si Ana.`` Verbs
  of saying and asking.
* ``Narinig ko ang balita na umalis si Juan.`` What a noun is about.
* ``Mabuti kung aalis kayo.`` What would be good.
* ``Ayon kanino darating siya?``, ``Depende sa panahon.``

``CONTENT`` marks the nouns that a clause can spell out: *sabi*, *tanong*,
*balita*, *pag-asa*, *problema*.

References: Schachter & Otanes 1972 §3.28 (quotation tags, clauses after
verbs of saying and perceiving, and clauses as predicates); Ramos & Cena 1990
pp. 153-166 (clauses as subjects, and after *balita* and *bagay*); Zamar 2023
pp. 142-144 (*na* and *kung*) and 166-167 (*kung* after a noun). S&O say that
*sabi niya* never has a linker, but ``Sabi niyang umalis siya.`` is common on
Tatoeba.
"""

from itertools import product

from ._helpers import _eqs, _i_and_you
from .grammar import Rule

_COMMA = "PUNCT[PUNCT_CLASS=COMMA]"
_COLON = "PUNCT[PUNCT_CLASS=COLON]"
_AY = "PART[LINK=AY]"
_IS_NOUN = "(↑ PRED) = 'NOUN(↑ FORM)'"
# *Ang* and a description without a noun
_WHAT_IS = ["(↑) = ↓1", "(↑ PRED) = 'PRO'", "↓2 ∈ (↑ ADJ)"]
_IS_CLAUSE = "(↑ PRED) = 'BE-CLAUSE <SUBJ, COMP>'"
_ANG = "DET[CASE=NOM, DEM=false]"


def _said_clause_rules() -> list[Rule]:
    """``SaidClause``: what is said, after *na*, *-ng* or *kung*. The *nang* of
    ``Isinulat niya nang maganda ang aklat.`` has a LEMMA, and starts none."""
    return [
        *(
            Rule("SaidClause", [f"PART[LINK={link}]", "S_DECL_COMP"], [
                "(↑) = ↓2", "¬ (↓1 LEMMA)",
            ])
            for link in ("NA", "NG")
        ),
        Rule("SaidClause", ["S_INTERROG_COMP"], ["(↑) = ↓1"]),
    ]


def _verb_rules() -> list[Rule]:
    """Verbs of saying, thinking and perceiving with a clause (#318; R&C 1990
    p. 159), and verbs of asking with a question::

        Nalasahan ni Marcial na maasim ang sinigang.
        Sinabi sa akin ni Mario na umalis si Ana.
        Nagtanong siya kung sino ang umalis.

    The clause has the function of the thing said or perceived. That is the
    subject outside the actor voice (*Nalasahan ko ang sinigang.*) and the
    object in it. A verb that never has an object takes the clause as its
    COMP: *Naniwala siya na umalis si Ana.*

    ``SAY_CLASS`` marks the verbs that take a clause with a linker or a
    question with *kung*, and ``ASK_CLASS`` those that take only a question.
    """
    ng_actor = "NP[CASE=GEN]"
    ang_actor = "NP[CASE=NOM]"
    # The verb, its actor and the actor's function, and the clause's function
    frames = [
        *(
            (f"VOICE={voice}, CAUS=NONE", ng_actor, "OBJ-AGENT", "SUBJ")
            for voice in ("OV", "DV", "IV")
        ),
        # *nakita*, *narinig*, *napansin*: the lexicon calls these actor
        # voice, though the thing perceived is the subject
        ("VOICE=AV, MOOD=NVOL, TR=TR, CAUS=NONE", ng_actor, "OBJ", "SUBJ"),
        ("VOICE=AV, TR=TR, CAUS=NONE", ang_actor, "SUBJ", "OBJ"),
        ("VOICE=AV, TR=INTR, CAUS=NONE", ang_actor, "SUBJ", "COMP"),
    ]
    clauses = [("SAY_CLASS", "SaidClause"), ("ASK_CLASS", "S_INTERROG_COMP")]
    told = "NP[CASE=DAT]"
    rules = []
    for (verb, actor, actor_gf, clause_gf), (verb_class, clause) in product(
        frames, clauses
    ):
        head = f"V[{verb}, {verb_class}]"
        # The subject of *sabihan* is who is told (see _told_rules)
        nobody_told = ["(↓1 CTRL_CLASS) ≠ 'TRANS'"] if "DV" in verb else []
        for people in ([actor], [actor, told], [told, actor]):
            rhs = [head, *people, clause]
            rules.append(Rule("S", rhs, _eqs(
                *nobody_told,
                f"(↑ {actor_gf}) = ↓{rhs.index(actor) + 1}",
                f"(↑ {clause_gf}) = ↓{len(rhs)}",
                *(
                    f"↓{i} ∈ (↑ ADJUNCT)"
                    for i, category in enumerate(rhs, 1) if category == told
                ),
            )))
        for people in ([], [told]):
            to = ["↓2 ∈ (↑ ADJUNCT)"] if people else []
            rhs = [head, *people, clause]
            if actor_gf == "OBJ-AGENT":
                # ``Sinabi na umalis si Ana.`` "It was said that Ana left."
                rules.append(Rule("S", rhs, _eqs(
                    *nobody_told, "(↑ OBJ-AGENT PRED) = 'PRO'",
                    f"(↑ {clause_gf}) = ↓{len(rhs)}", *to,
                )))
            elif actor == ang_actor:
                # ``Siya ang nagsabi na umalis si Ana.``
                rules.append(Rule("S_GAP", rhs, _eqs(
                    "(↑ SUBJ) = (↑ REL-PRO)",
                    f"(↑ {clause_gf}) = ↓{len(rhs)}", *to,
                )))
    return rules


def _told_rules() -> list[Rule]:
    """The *ang* phrase is who is told or asked: ``Sinabihan ko si Pedro na
    umalis si Ana.``, ``Tinanong si Ben kung umalis si Ana.``"""
    rules = []
    for verb, clause in (
        ("VOICE=DV, CAUS=NONE, SAY_CLASS", "SaidClause"),
        ("VOICE=DV, CAUS=NONE, ASK_CLASS", "S_INTERROG_COMP"),
        ("VOICE=OV, CAUS=NONE, ASK_CLASS", "S_INTERROG_COMP"),
    ):
        for people, teller in (
            (["NP[CASE=GEN]", "NP[CASE=NOM]"], "(↑ OBJ-AGENT) = ↓2"),
            (["NP[CASE=NOM]", "NP[CASE=GEN]"], "(↑ OBJ-AGENT) = ↓3"),
            (["NP[CASE=NOM]"], "(↑ OBJ-AGENT PRED) = 'PRO'"),
        ):
            rhs = [f"V[{verb}]", *people, clause]
            who = rhs.index("NP[CASE=NOM]") + 1
            rules.append(Rule("S", rhs, _eqs(
                f"(↑ SUBJ) = ↓{who}", teller, f"(↑ COMP) = ↓{len(rhs)}",
                f"¬ (↓{who} CONTENT)",
            )))
        # ``Tinanong kita kung umalis si Ana.`` "I asked you ..."
        rules.append(Rule("S", [f"V[{verb}]", "PRON[KITA]", clause], _eqs(
            *_i_and_you("↑ OBJ-AGENT", "↑ SUBJ"), "(↑ COMP) = ↓3",
        )))
    return rules


def _quote_rules() -> list[Rule]:
    """``Sinabi ni Nanay, "Kumain ka!"``: the words themselves. After
    ``Nagsabi siya sa akin, "Wala akong pera."`` they need quotation marks:
    in ``Nagbasa siya, umalis si Ana.`` the second clause is no quote."""
    said = [
        Rule("S", [f"V[{verb_class}]", *people, *pause, "S"], _eqs(
            "(↑ OBJ-AGENT) = ↓2",
            f"(↑ SUBJ) = ↓{len(people) + len(pause) + 2}",
            "(↓1 VOICE) ≠ 'AV'",
            *(["↓3 ∈ (↑ ADJUNCT)"] if len(people) == 2 else []),
        ))
        for verb_class in ("SAY_CLASS", "ASK_CLASS")
        for people in (["NP[CASE=GEN]"], ["NP[CASE=GEN]", "NP[CASE=DAT]"])
        for pause in ([_COMMA], [_COLON], ["PART[LINK=NG]", _COLON])
    ]
    said += [
        Rule("S", [f"V[VOICE=AV, {verb_class}]", *people, _COMMA, "S"], _eqs(
            "(↑ SUBJ) = ↓2", f"(↑ OBJ) = ↓{len(people) + 3}",
            f"(↓{len(people) + 3} QUOTED) =c true",
            *(["↓3 ∈ (↑ ADJUNCT)"] if len(people) == 2 else []),
        ))
        for verb_class in ("SAY_CLASS", "ASK_CLASS")
        for people in (["NP[CASE=NOM]"], ["NP[CASE=NOM]", "NP[CASE=DAT]"])
    ]
    return said


def _tag_rules() -> list[Rule]:
    """``Sabi niya, umalis si Ana.``, ``"Umuwi ka," sigaw niya.``, ``Ang
    problema ay umalis si Ana.`` The noun is what the sentence is about, and
    the clause is its predicate."""
    rules = [
        Rule("SpeechTag", ["NOUN[CONTENT]", "NP[CASE=GEN]"], [
            "(↑) = ↓1", "(↑ POSS) = ↓2", _IS_NOUN,
        ]),
        # ``"Kaluluwa," sabi niya sa akin.``
        Rule("SpeechTag", ["NOUN[CONTENT]", "NP[CASE=GEN]", "NP[CASE=DAT]"], [
            "(↑) = ↓1", "(↑ POSS) = ↓2", "↓3 ∈ (↑ ADJUNCT)", _IS_NOUN,
        ]),
        Rule("AngTag", [_ANG, "ContentPhrase"], ["(↑) = ↓1", "(↑) = ↓2"]),
        Rule("AngTag", [_ANG, "SaidGap"], [
            *_WHAT_IS, "(↓2 REL-PRO PRED) = 'PRO'",
            "(↓2 REL-PRO CASE) = 'NOM'",
        ]),
        # ``Ang totoo ay umalis si Ana.``
        Rule("AngTag", [_ANG, "ADJ[PREDICATIVE]"], _WHAT_IS),
        *(
            Rule("S", ["SpeechTag", *between, "S"], [
                _IS_CLAUSE, "(↑ SUBJ) = ↓1", f"(↑ COMP) = ↓{len(between) + 2}",
            ])
            for between in ([], [_AY], [_COMMA], [_COLON])
        ),
        Rule("S", ["SpeechTag", "SaidClause"], [
            _IS_CLAUSE, "(↑ SUBJ) = ↓1", "(↑ COMP) = ↓2",
        ]),
        *(
            Rule("S", ["AngTag", between, clause], [
                _IS_CLAUSE, "(↑ SUBJ) = ↓1", "(↑ TOPIC) = ↓1",
                "(↑ COMP) = ↓3", "(↓3 SUBJ)",
            ])
            for between in (_AY, _COMMA)
            for clause in ("S", "S_INTERROG_COMP")
        ),
    ]
    for tag in ("SpeechTag", "AngTag"):
        # ``"Sa palengke," sagot ko.``
        rules.append(Rule("S", ["NP[CASE=DAT]", _COMMA, tag], [
            _IS_CLAUSE, "(↑ COMP) = ↓1", "(↑ SUBJ) = ↓3",
            "(↓3 CONTENT) =c true",
        ]))
        rules.append(Rule("S", ["S", _COMMA, tag], [
            _IS_CLAUSE, "(↑ COMP) = ↓1", "(↑ SUBJ) = ↓3",
            "(↓3 CONTENT) =c true",
        ]))
        # ``"Kumain ka!" sabi ni Nanay.``
        rules.append(Rule("S", ["S", tag], [
            _IS_CLAUSE, "(↑ COMP) = ↓1", "(↑ SUBJ) = ↓2",
            "(↓2 CONTENT) =c true", "(↓1 QUOTED) =c true",
        ]))
    return rules


def _what_was_said_rules() -> list[Rule]:
    """``SaidGap``: *sinabi ni Ben*, *narinig ko* or *itinanong ko sa kanya*
    without what was said, for *ang sinabi ni Ben*."""
    perceived = "VOICE=AV, MOOD=NVOL, TR=TR"
    return [
        Rule("SaidGap", [f"V[{verb}CAUS=NONE, {verb_class}]", *people], _eqs(
            "(↑ SUBJ) = (↑ REL-PRO)", f"(↑ {actor}) = ↓2",
            *(["↓3 ∈ (↑ ADJUNCT)"] if len(people) == 2 else []),
            *(["(↓1 VOICE) ≠ 'AV'"] if not verb else []),
        ))
        for verb, actor in (("", "OBJ-AGENT"), (f"{perceived}, ", "OBJ"))
        for verb_class in ("SAY_CLASS", "ASK_CLASS")
        for people in (["NP[CASE=GEN]"], ["NP[CASE=GEN]", "NP[CASE=DAT]"])
    ]


def _thought_rules() -> list[Rule]:
    """``Akala ko umalis ka.``, ``Alam ko, umalis siya.``, ``Umalis ka, akala
    ko.`` (S&O p. 179)."""
    know = ["V[CTRL_CLASS=KNOW]", "NP[CASE=GEN]"]
    return [
        *(
            Rule("S", [*know, *between, "S"], _eqs(
                "(↑ SUBJ) = ↓2", f"(↑ COMP) = ↓{len(between) + 3}",
            ))
            for between in ([], [_AY], [_COMMA])
        ),
        Rule("S", ["S", _COMMA, *know], [
            "(↑ PRED) = ↓3 PRED", "(↑ SUBJ) = ↓4", "(↑ COMP) = ↓1",
        ]),
    ]


def _noun_rules() -> list[Rule]:
    """``ang balita na umalis si Juan``, ``ang pag-asa ko na umalis siya``,
    ``May balita na umalis si Juan.`` (R&C 1990 pp. 165-166)."""
    whose = [
        (["ContentN"], []), (["ContentN", "NP[CASE=GEN]"], ["(↑ POSS) = ↓2"]),
    ]
    rules = [
        Rule("ContentN", ["NOUN[CONTENT]"], ["(↑) = ↓1", _IS_NOUN]),
        *(
            Rule("ContentN", [
                "ADJ[PREDICATIVE]", f"PART[LINK={link}]", "ContentN",
            ], ["(↑) = ↓3", "↓1 ∈ (↑ ADJ-MOD)"])
            for link in ("NA", "NG")
        ),
    ]
    for noun, owner in whose:
        about = [*owner, f"(↑ COMP) = ↓{len(noun) + 1}"]
        rules += [
            Rule("ContentPhrase", noun, ["(↑) = ↓1", *owner]),
            Rule("AboutClause", [*noun, "SaidClause"], ["(↑) = ↓1", *about]),
        ]
    rules.append(Rule("N", ["AboutClause"], ["(↑) = ↓1", "(↑ N_RC) = true"]))
    rules += [
        Rule(f"NP[CASE={case}]", [marker, "AboutClause"], [
            "(↑) = ↓1", "(↑) = ↓2",
        ])
        for case, marker in (
            ("NOM", _ANG),
            ("GEN", "ADP[CASE=GEN, DEM=false]"),
            ("DAT", "ADP[CASE=DAT, DEM=false]"),
        )
    ]
    return rules


def _how_to_rules() -> list[Rule]:
    """``Alam ko kung paano lumangoy.``, ``kung paanong sumakay sa bus``,
    ``kung saan pupunta``: nobody is said to do it."""
    return [
        Rule("S_INTERROG_COMP", [
            "PART[COMP_TYPE=INTERROG]", "ADV[WH]", *link, "S_GAP",
        ], [
            f"(↑) = ↓{len(link) + 3}", "(↑ COMP_TYPE) = 'INTERROG'",
            "(↑ Q_TYPE) = 'WH'", "(↑ WH_LEMMA) = ↓2 LEMMA",
            "↓2 ∈ (↑ ADJUNCT)", "(↑ SUBJ PRED) = 'PRO'",
            "(↑ VOICE) =c 'AV'",
        ])
        for link in ([], ["PART[LINK=NG]"])
    ]


def _judgement_rules() -> list[Rule]:
    """``Mabuti kung aalis kayo.``, ``Hindi kayabangan kung totoo iyan.``,
    ``Mahirap na kung aalis kayo.``, ``Sayang kung aalis kayo.`` The clause is
    what is good, or no boast."""
    is_noun = ["(↑ PRED) = 'BE-N <SUBJ>'", "(↑ N_LEMMA) = ↓1 LEMMA",
               "(↑ PREDICATIVE) = true"]
    return [
        Rule("S_COND_COMP", ["PART[COMP_TYPE=COND, LEMMA=kung]", "S"], [
            "(↑) = ↓2", "(↑ COMP_TYPE) = 'COND'", "¬ (↓2 Q_TYPE)",
        ]),
        Rule("Judgement", ["ADJ[PREDICATIVE]"], [
            "(↑ PRED) = 'ADJ <SUBJ>'", "(↑ ADJ_LEMMA) = ↓1 LEMMA",
            "(↑ PREDICATIVE) = true", "(↓1 LEMMA) ≠ 'depende'",
        ]),
        Rule("Judgement", ["N"], [
            *is_noun, "¬ (↓1 WH)", "¬ (↓1 SEM_CLASS)",
            # Not ``Isang oras at labinlimang minuto kung …``, and not
            # *mukhang donya* "looks like a lady"
            "(↓1 LEMMA)", "(↓1 LEMMA) ≠ 'mukha'",
        ]),
        Rule("Judgement", ["PART[INTERJ, LEMMA=sayang]"], is_noun),
        Rule("Judgement", ["Judgement", "PART[CLITIC_CLASS=2P]"], [
            "(↑) = ↓1", "↓2 ∈ (↑ ADJ)",
        ]),
        Rule("S", ["Judgement", "S_COND_COMP"], [
            "(↑) = ↓1", "(↑ SUBJ) = ↓2",
        ]),
    ]


def _according_rules() -> list[Rule]:
    """``Ayon kanino darating siya?``"""
    return [Rule("S[Q_TYPE=WH]", ["PP[PREP_TYPE=ACCORDING]", "S"], [
        "(↑) = ↓2", "(↑ Q_TYPE) = 'WH'", "(↑ WH_LEMMA) = ↓1 OBJ LEMMA",
        "↓1 ∈ (↑ ADJUNCT)", "(↓1 OBJ WH) =c true",
    ])]


def _depende_rules() -> list[Rule]:
    """``Depende sa panahon.``, ``Depende kung aalis siya.``, ``Depende saan
    ang uri ng libangan?``"""
    depends = ["(↑ PRED) = 'ADJ <SUBJ>'", "(↑ ADJ_LEMMA) = ↓1 LEMMA",
               "(↑ PREDICATIVE) = true", "↓2 ∈ (↑ ADJUNCT)",
               "(↓1 LEMMA) =c 'depende'"]
    return [
        *(
            Rule("S", ["ADJ[PREDICATIVE]", what], [
                *depends, "(↑ SUBJ PRED) = 'PRO'",
            ])
            for what in ("NP[CASE=DAT]", "S_INTERROG_COMP")
        ),
        *(
            Rule("S[Q_TYPE=WH]", ["ADJ[PREDICATIVE]", what, "NP[CASE=NOM]"], [
                *depends, "(↑ SUBJ) = ↓3", "(↑ Q_TYPE) = 'WH'",
                "(↑ WH_LEMMA) = ↓2 LEMMA",
            ])
            for what in ("ADV[WH]", "PRON[WH, CASE=DAT]")
        ),
    ]


def register_rules(rules: list[Rule]) -> None:
    """Append the rules for reported speech and thought."""
    rules += _said_clause_rules()
    rules += _verb_rules()
    rules += _told_rules()
    rules += _quote_rules()
    rules += _tag_rules()
    rules += _what_was_said_rules()
    rules += _thought_rules()
    rules += _noun_rules()
    rules += _how_to_rules()
    rules += _judgement_rules()
    rules += _according_rules()
    rules += _depende_rules()
