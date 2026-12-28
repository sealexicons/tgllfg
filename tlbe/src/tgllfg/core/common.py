# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/core/common.py

"""Foundational data types shared across the tgllfg pipeline.

These are the value-bearing records passed between stages
(tokenizer, morphology, lexicon, parser, unifier, LMT, renderers).
The :mod:`tgllfg.core` package's ``__init__.py`` re-exports them
as the public surface of the core layer; new code should import
from here directly when working inside the package, and from
``tgllfg.core`` when consuming it.
"""

from dataclasses import dataclass, field
from typing import Any

# Feature values are deliberately broad: atoms (str/int/bool), nested
# f-structures, sets, and reentrancy markers all live here. Tightening
# this type is a §4.2 follow-up once the graph projection settles.
type FeatureValue = Any


@dataclass(frozen=True)
class Token:
    surface: str
    norm: str
    start: int
    end: int


@dataclass
class MorphAnalysis:
    lemma: str
    pos: str
    # e.g., {"VOICE": "OV", "ASPECT": "PFV", "TR": "TR", "CASE": "NOM"}
    feats: dict[str, FeatureValue]
    # The licensing root's English gloss (``Root.gloss``), copied through
    # so a terminal can surface it without a lexicon round-trip. Empty for
    # function words (particles / pronouns carry no gloss) and the fallback
    # ``_UNK`` / digit / placeholder analyses. Phase 14.final.post-11 — the
    # web inspector reads it off the terminal c-node instead of re-querying
    # ``/lex/search`` (which only worked for the LEMMA-bearing word classes,
    # never verbs).
    gloss: str = ""
    # The affix class of the paradigm cell that made a verb form. It tells
    # *kumain*, which is both perfective and the basic form, from *naglinis*,
    # which is only perfective (#330). Empty for other words.
    affix_class: str = ""


@dataclass
class LexicalEntry:
    lemma: str
    pred: str                                       # 'EAT <SUBJ, OBJ>' (LFG-style)
    a_structure: list[str]                          # ["AGENT", "PATIENT"]
    morph_constraints: dict[str, FeatureValue]      # VOICE=OV, TR=TR, ...
    gf_defaults: dict[str, str]                     # bare-form fallbacks
    # Phase 5 §8: per-voice [±r, ±o] intrinsic profile keyed by role
    # name. Empty dict means "no intrinsics declared" — the LMT
    # bridge :func:`tgllfg.lmt.intrinsics_for` falls back to
    # :data:`tgllfg.lmt._DEFAULT_INTRINSICS` per role. Tuples are
    # ``(r, o)`` with each component ``True`` (``+``), ``False``
    # (``-``), or ``None`` (unspecified — fill-by-defaults at LMT
    # step 3).
    intrinsic_classification: dict[
        str, tuple[bool | None, bool | None]
    ] = field(default_factory=dict)

    @property
    def subject_only(self) -> bool:
        """True if the predicate takes a subject and nothing else."""
        return self.pred.endswith(" <SUBJ>")


@dataclass
class Frame:
    """An argument frame of ``data/tgl/lexicon/``: the entry that the
    parser uses, and what the YAML says to get it."""
    entry: LexicalEntry
    voice: str = ""
    transitive: bool = True
    # What the YAML adds to the constraints that follow from ``voice`` and
    # ``transitive``. ``None`` if it gives all the constraints itself.
    extra_constraints: dict[str, FeatureValue] | None = field(default_factory=dict)
    # The name of the intrinsic profile, if it has one.
    intrinsic: str = ""


@dataclass
class CNode:
    label: str
    children: list["CNode"] = field(default_factory=list)
    # LFG functional annotations as equation strings; parsed lazily by
    # the unifier via tgllfg.equations.parse_equation.
    equations: list[str] = field(default_factory=list)
    # The licensing lexical gloss on a terminal (preterminal) node — copied
    # from the scanned ``LeafCompletion`` (ultimately ``Root.gloss``). ``None``
    # on every non-terminal and on terminals whose word class carries no gloss.
    # Display-only: the unifier never reads it; the ``/parse`` serializer emits
    # it so the inspector can gloss every terminal (Phase 14.final.post-11).
    gloss: str | None = None


@dataclass(eq=False)
class FStructure:
    # AVM with reentrancy via ids; keys are LFG feature names.
    # Identity-based equality (`eq=False`) so two distinct projections
    # compare unequal even when their `feats` happen to coincide; the
    # canonical-node id is what carries reentrancy semantics. The
    # `__hash__` returns the id so projected f-structures can live in
    # frozensets (set-valued attributes).
    feats: dict[str, FeatureValue] = field(default_factory=dict)
    id: int = 0

    def __hash__(self) -> int:
        return self.id


@dataclass
class AStructure:
    pred: str                       # normalised PRED, e.g., 'EAT'
    roles: list[str]                # theta roles in order
    mapping: dict[str, str]         # role → GF after LMT
