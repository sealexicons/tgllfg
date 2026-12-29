# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/grammar.py

"""Default Tagalog grammar — entry point and composer.

The grammar is V-initial. Sentences are flat ``S → V (NP)*`` rules
that distinguish:

* the verb's voice (``AV`` / ``OV`` / ``DV`` / ``IV``);
* the case of each post-verbal NP (``NOM`` / ``GEN`` / ``DAT``);
* the relative order of the post-verbal NPs (Tagalog freely permits
  ``ang``-NP and ``ng``-NP in either order).

The grammar's case→GF mapping is uniform across all four voices —
``ang``-NP (``NOM``) is SUBJ; ``ng``-NP (``GEN``) is OBJ; ``sa``-NP
(``DAT``) attaches as a member of the f-structure's ``ADJUNCT`` set.
The OBJ analysis of the *ng*-non-pivot in transitive non-AV is
established in Phase 1; Phase 4 generalises it to DV and IV
(``docs/analysis-choices.md`` "ng-non-pivot in transitive non-AV →
OBJ" + "Phase 4 §7.1: voice and case extensions").

``OBL-LOC`` / ``OBL-GOAL`` / ``OBL-BEN`` classification of *sa*-NPs
is deferred to Phase 5 (LMT-driven mapping); for now they ride
through the f-structure as a non-governable ``ADJUNCT`` set, which
sidesteps coherence by design.

The argument-structure secondary features ``APPL ∈ {INSTR, BEN,
REASON, CONVEY, ∅}`` and ``CAUS ∈ {DIRECT, INDIRECT, ∅}`` are
recognised by the grammar (lex_entry templates may carry them).

Module organisation (post-Phase-5f split, see
``docs/refactor-grammar-package.md``): ``grammar.py`` defines the
``Rule`` dataclass and the ``Grammar`` composer class. The
individual rule appends live in per-area modules colocated
in ``cfg/`` — :mod:`nominal`, :mod:`clause`, :mod:`clitic`,
:mod:`negation`, :mod:`extraction`, :mod:`control`,
:mod:`coordination` (Phase 5k), :mod:`subordination` (Phase 5l),
:mod:`discourse`, :mod:`wanting` (#330), :mod:`time_clauses` (#332),
:mod:`shared_subjects`, :mod:`joined_verbs`, :mod:`side_by_side`,
:mod:`reported_speech`, :mod:`same_actor`, :mod:`other_actor` and
:mod:`set_words` (#332), :mod:`time_phrases`,
:mod:`first_phrases`, :mod:`between_phrases`, :mod:`linked_adverbs`,
:mod:`place_words`, :mod:`place_predicates`, :mod:`lengths_of_time` and
:mod:`time_predicates` (#334).
Each exports a single ``register_rules(rules)`` function;
``Grammar.load_default`` calls them in order. Per-area linguistic
context (negation overlays, the ``S_GAP`` / ``S_XCOMP`` gap-category
designs, etc.) lives in the respective module's docstring.
"""

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass
class Rule:
    lhs: str
    rhs: list[str]          # nonterminals/terminals with feature labels like NP[CASE=NOM]
    equations: list[str]    # LFG equations using ↑ and ↓i (i = child index, 1-based)
    # Phase 10.I: optional per-span CNode-emission cap for this rule.
    # When set, the forest walk (``parse/earley.py:_iter_cnodes``) yields
    # at most ``budget`` c-trees per span this rule labels — bounding the
    # local-ambiguity fan-out of known forest-density culprits without
    # affecting unbudgeted (cheap) rules. ``None`` = uncapped (the default
    # for every rule unless it explicitly opts in).
    budget: int | None = None


class Grammar:
    def __init__(self, rules: Sequence[Rule]) -> None:
        self.rules: list[Rule] = list(rules)

    @staticmethod
    def load_default() -> "Grammar":
        # Deferred import: every per-area registrar module re-imports
        # ``Rule`` from this module, so they must be loaded after
        # ``Rule`` is defined.
        from . import (
            between_phrases,
            clause,
            clitic,
            control,
            coordination,
            discourse,
            extraction,
            first_phrases,
            joined_verbs,
            lengths_of_time,
            linked_adverbs,
            negation,
            nominal,
            other_actor,
            place_predicates,
            place_words,
            set_words,
            reported_speech,
            same_actor,
            shared_subjects,
            side_by_side,
            subordination,
            time_clauses,
            time_phrases,
            time_predicates,
            wanting,
        )

        rules: list[Rule] = []

        nominal.register_rules(rules)
        clause.register_rules(rules)
        clitic.register_rules(rules)
        negation.register_rules(rules)
        extraction.register_rules(rules)
        control.register_rules(rules)
        coordination.register_rules(rules)
        subordination.register_rules(rules)
        time_phrases.register_rules(rules)
        discourse.register_rules(rules)
        wanting.register_rules(rules)
        time_clauses.register_rules(rules)
        shared_subjects.register_rules(rules)
        joined_verbs.register_rules(rules)
        side_by_side.register_rules(rules)
        reported_speech.register_rules(rules)
        same_actor.register_rules(rules)
        other_actor.register_rules(rules)
        set_words.register_rules(rules)
        between_phrases.register_rules(rules)
        linked_adverbs.register_rules(rules)
        lengths_of_time.register_rules(rules)
        time_predicates.register_rules(rules)
        place_words.register_rules(rules)
        place_predicates.register_rules(rules)
        first_phrases.register_rules(rules)

        return Grammar(rules)
