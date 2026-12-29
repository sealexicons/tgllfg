# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Catalogue of f-structure feats by value-shape.

``BINARY_FEATS`` is the set of feat names that carry strictly
boolean values — i.e., the only meaningful values are
"true" and "false" (currently encoded as the string sentinels
``"YES"`` / ``"NO"``; Phase 5n.C.4 migrates to Python ``bool``).

The set is consumed by:

* the grammar compiler (``tgllfg.cfg.compile``) to license the
  ``[X]`` shorthand for ``[X=true]`` only on binary feats,
* the YAML loader (``tgllfg.morph.loader``) and tests, to validate
  that ``YES`` / ``NO`` (or ``true`` / ``false``) only appear under
  feats in this set.

Enum-valued feats (e.g., ``PRED``, ``INDEF``, ``Q_TYPE``, ``CASE``,
``NUM``) are *not* in this set even when they happen to take ``YES``
as one of their enum values. See ``docs/feats-binary-audit.md`` for
the full audit and the migration plan.
"""

BINARY_FEATS: frozenset[str] = frozenset(
    {
        "ACTOR_GAP",
        "APPROX",
        "ASK_CLASS",
        "AV_ABSOL",
        "CARDINAL",
        "CF",
        "CLOCK_MARKER",
        "COLLABORATIVE",
        "CMD_ROOT",
        "COMPARATIVE",
        "CONTENT",
        "COPULA",
        "CORREL",
        "COUNTERFACTUAL",
        "DECIMAL",
        "DECIMAL_SEP",
        "DEM",
        "DEPICTIVE",
        "DIGIT_FORM",
        "DISCOURSE_EMPH",
        "DISPOSITION",
        "DISTRIB",
        "DISTRIB_POSS",
        "DUAL",
        "ELLIPSIS",
        "EMPHATIC",
        "EQUATIVE",
        "EVENT",
        "EXCLAM",
        "EXISTENTIAL",
        "EXTRACTED",
        "FOCUS_NEG",
        "FEELING",
        "FRAGMENT_HOST",
        "FREE_REL",
        "GAPPING",
        "GEN_SUBJ",
        "GIVE_CLASS",
        "HAVE",
        "HUMAN",
        "IDIOM_NEG_INDEF",
        "IMPERSONAL",
        "INCIPIENT",
        "INTENSIFIER",
        "INTERACTION",
        "INTERJ",
        "KA_PRED",
        "KASING_N",
        "KITA",
        "LEAVE_CLASS",
        "LEXICALIZED",
        "LOC_EXISTENTIAL",
        "MAGISA",
        "MEASURE",
        "MENTION",
        "MGA_INTERNAL",
        "MIRATIVE",
        "MODAL",
        "MODAL_STANDALONE",
        "NAMAN",
        "EXIST_NEG_PREMOD",
        "N_CORE",
        "N_RC",
        "NEG_TAG",
        "ORDINAL",
        "ORTHOGRAPHIC_TERMINATOR",
        "OTHER_ACTOR",
        "POLITE_MARKER",
        "PANG_DERIVED",
        "PERSON_OBJ",
        "PLACE",
        "PLURAL_MARKER",
        "PREDICATIVE",
        "QUESTION",
        "QUOTED",
        "RAISES",
        "RECP",
        "REMARK",
        "RESULTATIVE",
        "SAY_CLASS",
        "SEQUENCE",
        "SPANISH",
        "STATIVE_PRED",
        "SUBJ_GAP",
        "SYMBOLIC",
        "THING_OBJ",
        "TRIP",
        "UNCERTAIN",
        "UNIV",
        "VAGUE",
        "WH",
        "WHOLE",
    }
)


# A *ng* phrase with one of these isn't the place that *umalis* leaves
# (#288): a time or a person, an amount, or a phrase that doesn't say
# which nouns it contains.
NOT_A_PLACE: tuple[str, ...] = (
    "SEM_CLASS", "CARDINAL_VALUE", "COORD", "QUANT",
)


# ``SEM_CLASS`` of the nouns that say when: *Sabado*, *umaga*, *Hunyo*,
# *tag-init*, and *oras* or *taon* (``PERIOD``).
TIME_CLASSES: tuple[str, ...] = ("DAY", "TIME", "MONTH", "SEASON", "PERIOD")

# Nouns that say when by themselves, before a clause: ``Umaga siya kumain.``
# (Schachter & Otanes 1972 §7.2)
PARTS_OF_DAY: tuple[str, ...] = (
    "umaga", "tanghali", "hapon", "gabi", "hatinggabi", "kinabukasan",
)


__all__ = ["BINARY_FEATS", "NOT_A_PLACE", "PARTS_OF_DAY", "TIME_CLASSES"]
