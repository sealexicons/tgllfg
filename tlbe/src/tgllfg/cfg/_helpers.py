# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/_helpers.py

"""Private utilities shared across the per-area rule modules.

This module is the home for constants and helpers that are used by
more than one rule module after the post-Phase-5f split (see
``docs/refactor-grammar-package.md``). Anything used by exactly one
rule module should live in that module; promote here only when a
second consumer appears.

Currently exports:

* ``_VERB_PERCOLATION`` — the canonical equation tuple every clausal
  rule emits to percolate the verb's lexical features (PRED, VOICE,
  ASPECT, MOOD, LEX-ASTRUCT) up to the matrix f-structure. ``↓1`` is
  always the verb in the V-initial S frames, so the equations are
  identical across rules.
* ``_eqs`` — equation-list builder: verb percolation followed by the
  rule-specific extras passed by the caller. Used 100+ times in the
  Phase 4 / 5 / 5f rule corpus; the only contract is that ``↓1`` is
  the verb.
* ``_i_and_you`` — the equations for *kita* "I ... you".
* ``_number_of`` — the equations that copy a number, or its two parts.
* ``_object_after_dat`` — the constraints that let a *ng* phrase after
  a *sa* phrase be the verb's object.
* ``_COMMA``, ``_AT``, ``_LINKERS``, ``_NOT_NANG`` — a comma, *at*, the two
  linkers, and the constraint that a linker isn't *nang*.
* ``_SA_MARKER``, ``_NOT_WALA`` — *sa*, but not *dito*, and the constraints that
  a negation is *hindi*, not *huwag* or *wala*.
* ``_NOT_A_PRONOUN`` — the constraint that keeps a first phrase apart from the
  clause's own topic.
* ``_NO_ACTOR``, ``_WITH_ACTOR``, ``_PERSON_LAST`` — the categories for what
  somebody wants, tries or is told to do.
* ``_joined`` — the rule for clauses that *at*, *o* or a comma joins.

**Contract — ``↓1`` must be the verb.** ``_eqs`` is for V-initial clausal
rules only. A head-sharing *non-verb* lift (``AdvP → ADV``, ``PP → PREP
NP``, the post-modifier-DEM ``NP → NP PART DET[DEM]`` family, ``S_GAP →
S_GAP PP``) already unifies the daughter onto the matrix via ``(↑) = ↓1``,
which shares every feature the daughter actually carries. Routing such a
rule through ``_eqs`` then *also* copies the five verb features from a
daughter that has none of them. That adds nothing: what the daughter
lacks isn't copied (issue #267). It used to leave **empty** features on
the lifted phrase, and Phase 14.final.post-13 stripped ``_eqs`` from
every such head-sharing lift. Use a plain equation list there, never
``_eqs``.
"""

from collections.abc import Iterable

from .grammar import Rule

# Equations every clausal rule emits to percolate verb features up to
# the matrix f-structure. ``↓1`` is always the verb in our V-initial
# rules.
_VERB_PERCOLATION: tuple[str, ...] = (
    "(↑ PRED) = ↓1 PRED",
    "(↑ VOICE) = ↓1 VOICE",
    "(↑ ASPECT) = ↓1 ASPECT",
    "(↑ MOOD) = ↓1 MOOD",
    "(↑ LEX-ASTRUCT) = ↓1 LEX-ASTRUCT",
)


def _eqs(*extras: str) -> list[str]:
    """Build an equation list: verb percolation followed by extras."""
    return [*_VERB_PERCOLATION, *extras]


# The actor in a *ng* phrase: that of *kinain*, or of *pinakain*. A clause has
# only one of them, so a path with both finds it (functional uncertainty). Only
# on the right of "=" or "=c": the engine ignores such a path in a constraint
# that something exists or doesn't. Those are in _no_ng_actor.
_NG_ACTOR = "{OBJ-AGENT | OBJ-CAUSER}"


def _no_ng_actor(clause: str) -> tuple[str, str]:
    """Constraints: `clause` has no actor in a *ng* phrase."""
    return f"¬ ({clause} OBJ-AGENT)", f"¬ ({clause} OBJ-CAUSER)"


_COMMA = "PUNCT[PUNCT_CLASS=COMMA]"
_AT = "PART[COORD=AND, LEMMA=at]"
_LINKERS = ("PART[LINK=NA]", "PART[LINK=NG]")
_SA_MARKER = "ADP[CASE=DAT, MARKER=SA, DEM=false]"
# *hindi*, and not *huwag* or *wala*
_NOT_WALA = ["¬ (↓1 MOOD)", "¬ (↓1 EXISTENTIAL)"]
# *Nang* has a LEMMA, and the linkers *na* and *-ng* don't: ``Natakot siya
# nang umalis si Ana.``
_NOT_NANG = "¬ (↓{} LEMMA)"
# For a first phrase that becomes the TOPIC. The clause may have a topic too,
# and a pronoun would become one with an adverb: ``Bukas, siya ay tatakbo.``
_NOT_A_PRONOUN = "¬ (↓1 CASE)"

# An action without the one who acts, and with that person, whose function
# follows. *Pakainin* "feed" has an OBJ-CAUSER, and its own categories, so that
# other verbs don't get every tree twice.
_NO_ACTOR = (("S_GAP_NA", "OBJ-AGENT"), ("S_GAP_NA_CAUSER", "OBJ-CAUSER"))
_WITH_ACTOR = (("S_GAP", "OBJ-AGENT"), ("S_GAP_CAUSER", "OBJ-CAUSER"))

# The person after both verbs, as in ``Natuksong bumili ng kotse si Manuel.``:
# the category of the second one with that person, whose function follows, and
# what must hold of the clause
_PERSON_LAST: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("S", "SUBJ", ("(↓{0} VOICE) =c 'AV'", "(↓{0} MOOD) ≠ 'NVOL'")),
    ("S_WANTED_BY_AGENT", "OBJ-AGENT", ()),
    ("S_WANTED_BY_CAUSER", "OBJ-CAUSER", ()),
)


def _joined(
    rhs: list[str], coord: str, clauses: Iterable[int], *equations: str
) -> Rule:
    """The clauses at these places in `rhs`, joined."""
    return Rule("S", rhs, [
        *(f"↓{i} ∈ (↑ CONJUNCTS)" for i in clauses),
        f"(↑ COORD) = '{coord}'",
        *(["(↑ Q_TYPE) = 'ALTERNATIVE'"] if coord == "OR" else []),
        *equations,
    ])


def _i_and_you(me: str, you: str) -> list[str]:
    """*Kita* is *ko* and *ka* in one word (S&O 1972 §3.3): the functions
    `me` and `you`. The word is ``↓2``."""
    return [
        f"({path} {feat}) = '{value}'"
        for path, values in ((me, ("1", "SG", "GEN")),
                             (you, ("2", "SG", "NOM")))
        for feat, value in zip(("PERS", "NUM", "CASE"), values, strict=True)
    ] + ["(↓2 KITA) =c true"]


def _number_of(daughter: str) -> list[str]:
    """Copy the number of `daughter`: a ``CARDINAL_VALUE``, or the two parts
    of a sum such as *limampu't walo* (#293). Also "more than"
    (*mahigit sampu*, #319)."""
    return [
        f"(↑ {feat}) = {daughter} {feat}"
        for feat in (
            "CARDINAL_VALUE", "COORD_OP", "OPERAND_1", "OPERAND_2",
            "NUM_COMP",
        )
    ]


def _cannot_be_owned(daughter: str) -> tuple[list[str], ...]:
    """Constraints on a noun phrase that no *ng* phrase can own: a
    pronoun, a demonstrative or a person. Make one rule for each list.
    """
    return (
        # ako, sa akin
        [
            f"¬ ({daughter} PRED)",
            f"¬ ({daughter} COORD)",
            f"¬ ({daughter} HUMAN)",
            f"¬ ({daughter} DEIXIS)",
            f"¬ ({daughter} TIME_VALUE)",  # alas otso has no PRED either
        ],
        # ito, dito
        [f"({daughter} DEIXIS)", f"¬ ({daughter} HUMAN)"],
        # si Ben, kina Ana
        [f"({daughter} HUMAN) =c true"],
    )


def _object_after_dat(daughter: str) -> tuple[list[str], ...]:
    """Constraints for a rule in which the object follows a *sa* phrase
    (#283). `daughter` is the *sa* phrase, and ``↓1`` the verb.

    A *ng* phrase after *sa Unibersidad* is its owner (*ng Pilipinas*).
    After a pronoun, a demonstrative or a person, it is the verb's
    object: *Nag-abot siya sa akin ng sulat* "he handed me a letter".
    With a verb of giving or getting, it is the object after any noun:
    *Nagbigay siya sa bata ng libro* "she gave the child a book".
    Make one rule for each list.
    """
    return (
        # nagbigay sa bata
        ["(↓1 GIVE_CLASS) =c true"],
        *_cannot_be_owned(daughter),
    )
