# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/__init__.py

"""Phase 5 §8 Lexical Mapping Theory.

A Bresnan–Kanerva ``[±r, ±o]`` engine that checks the functions the
grammar rules assign (ADR-0014). It replaces the Phase 4 voice-aware
heuristic. The package layers, in dependency order:

* :mod:`.common` — data types (:class:`Role`,
  :class:`IntrinsicFeatures`, :class:`IntrinsicClassification`,
  :class:`MappingResult`), the role-hierarchy intrinsic table, and
  bridges from :class:`tgllfg.common.LexicalEntry`
  (:func:`intrinsics_for`, :func:`stipulated_gfs_for`).
* :mod:`.principles` — the seven BK 1989 principles as named
  pure functions, plus the orchestrator :func:`compute_mapping`.
* :mod:`.oblique_classifier` — the post-solve mutation that
  reclassifies ``ADJUNCT`` members with ``CASE=DAT`` into typed
  ``OBL-θ`` slots based on the mapping the engine produces.
* :mod:`.unclaimed_object` — rejects a parse that hides a verb's
  object as the owner of a pronoun or a person.
* :mod:`.wanting` — rejects a parse that confuses who wants what with
  *gusto*, *ayaw* and *kailangan*, or who acts after an order or a plan.
* :mod:`.surroundings` — rejects a parse that reads an adjective as
  "it is ..." when it describes something else in the sentence.
* :mod:`.shared_subjects`, :mod:`.side_by_side`, :mod:`.reported_speech`
  and :mod:`.commands` — reject a parse in which a clause takes the wrong
  phrase from another one, clauses are joined that don't belong together,
  or a noun is said to be something it can't be.
* :mod:`.time_names`, :mod:`.lengths_of_time`, :mod:`.first_phrases` and
  :mod:`.place_predicates` — reject a parse that takes a time or place for
  something else, or that denies the clause instead of the phrase that
  *hindi* stands before. :mod:`.trips` ranks readings of *biyahe papunta sa*.
* :mod:`.check` — the pipeline-facing :func:`lmt_check` /
  :func:`apply_lmt_with_check` that locate the matrix lex entry,
  run the engine + classifier, and surface diagnostics.

The Phase 4 heuristic remains available via :func:`apply_lmt`
(re-exported from :mod:`.legacy`) as a defensive fallback for
:func:`apply_lmt_with_check` when :func:`find_matrix_lex_entry`
can't locate a lex entry (e.g., synthetic test fixtures with
empty ``lex_items``).
"""

from .check import (
    apply_lmt_with_check,
    find_matrix_lex_entry,
    lmt_check,
)
from .common import (
    IntrinsicClassification,
    IntrinsicFeatures,
    MappingResult,
    Role,
    default_intrinsics,
    intrinsics_for,
    obj_theta,
    obl_theta,
    stipulated_gfs_for,
)
from .legacy import apply_lmt
from .oblique_classifier import classify_oblique_slots
from .shared_subjects import SAME_ACTOR_CLAUSES, unlikely_sharing
from .surroundings import check_surroundings
from .time_names import places_split_from_times, split_times, times_outside
from .trips import people_as_skills, trips_to_nowhere
from .unclaimed_object import (
    PERSON_MARKERS,
    LexItems,
    members,
    preds_where,
    relatives_without_object,
    unlikely_owners,
)
from .wanting import unlikely_wanting
from .principles import (
    ROLE_HIERARCHY,
    apply_voice_constraints,
    check_biuniqueness,
    check_subject_condition,
    compute_mapping,
    fill_defaults,
    non_subject_mapping,
    subject_mapping,
)

__all__ = [
    # Data types
    "IntrinsicClassification",
    "IntrinsicFeatures",
    "LexItems",
    "MappingResult",
    "Role",
    "obj_theta",
    "obl_theta",
    # Misreadings that the pipeline looks for itself
    "PERSON_MARKERS",
    "SAME_ACTOR_CLAUSES",
    "check_surroundings",
    "members",
    "people_as_skills",
    "places_split_from_times",
    "preds_where",
    "relatives_without_object",
    "split_times",
    "times_outside",
    "trips_to_nowhere",
    "unlikely_owners",
    "unlikely_sharing",
    "unlikely_wanting",
    # Principles
    "ROLE_HIERARCHY",
    "apply_voice_constraints",
    "check_biuniqueness",
    "check_subject_condition",
    "compute_mapping",
    "default_intrinsics",
    "fill_defaults",
    "non_subject_mapping",
    "subject_mapping",
    # Lex-entry bridges
    "intrinsics_for",
    "stipulated_gfs_for",
    # Pipeline-facing check
    "apply_lmt_with_check",
    "find_matrix_lex_entry",
    "lmt_check",
    # Oblique classifier
    "classify_oblique_slots",
    # Legacy heuristic (defensive fallback for no-lex-entry cases)
    "apply_lmt",
]
