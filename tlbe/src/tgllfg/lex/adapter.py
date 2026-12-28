# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Convert a Postgres-backed :class:`LexCache` into the parser-facing
:class:`MorphData` shape.

The analyzer in :mod:`tgllfg.morph` consumes ``MorphData``: a flat,
list-valued container of Roots, ProperNames, ParadigmCells, Particles, Pronouns,
SandhiRules, MWEs, Frames and CliticPriorities. This module is the bridge
from the DB-backed cache to that shape, so the existing analyzer needs no changes when it runs
off the database.

Filtering by language: a single ``LexCache`` may carry rows for
multiple languages once §6.2 grows beyond Tagalog. ``cache_to_morph_data``
takes an ISO code and projects only that language's rows.
"""

from dataclasses import replace
from typing import Any
from uuid import UUID

from tgllfg.core.common import Frame, LexicalEntry
from tgllfg.lex.cache import (
    LemmaEntry,
    LemmaSenseEntry,
    LexCache,
    LexEntryRow,
    ParadigmCellEntry,
)
from tgllfg.lex.models import ADJECTIVAL_KIND, VERBAL_KIND
from tgllfg.morph.paradigms import (
    MWE,
    AdjectiveCell,
    CliticPriority,
    MorphData,
    Operation,
    Particle,
    Pronoun,
    ProperName,
    Root,
    SandhiRule,
    VerbalCell,
)


def _root(lemma: LemmaEntry, sense: LemmaSenseEntry | None) -> Root:
    """The Root for one sense of ``lemma``. Morphology that the sense
    doesn't set comes from the lemma. The gloss doesn't, because the lemma
    can have that of another sense or of an import."""
    root = Root(
        citation=lemma.citation_form,
        pos=lemma.pos,
        gloss=lemma.gloss or "",
        transitivity=lemma.transitivity,
        affix_class=list(lemma.affix_class),
        sandhi_flags=list(lemma.sandhi_flags),
        suffix_stem=lemma.suffix_stem,
        redup_syllables=list(lemma.redup_syllables),
    )
    if sense is None:
        return root
    return replace(
        root,
        gloss=sense.gloss or "",
        feats=dict(sense.feats),
        subclass=list(sense.subclass),
        synonyms=list(sense.synonyms),
        source=sense.source or "",
        loan=sense.loan or "",
        **sense.morph_overrides,
    )


def _root_order(
    lemma: LemmaEntry, sense: LemmaSenseEntry | None
) -> tuple[bool, int, str, str, int]:
    ordering = sense.ordering if sense is not None else None
    return (
        ordering is None,
        ordering or 0,
        lemma.citation_form,
        lemma.pos,
        sense.sense_index if sense is not None else 0,
    )


def _shared_cell_fields(cell: ParadigmCellEntry) -> dict[str, Any]:
    """The fields that verbal and adjective cells have in common."""
    return {
        "base_pos": cell.base_pos,
        "pos": cell.pos,
        "affix_class": cell.affix_class,
        "operations": [
            Operation(op=op["op"], value=op.get("value", "")) for op in cell.operations
        ],
        "notes": cell.notes or "",
        "feats": dict(cell.feats),
        "lemma_redup_hyphen": cell.lemma_redup_hyphen,
    }


def _frame(row: LexEntryRow, lemma: str) -> Frame:
    return Frame(
        entry=LexicalEntry(
            lemma=lemma,
            pred=row.pred_template,
            a_structure=list(row.a_structure),
            morph_constraints=dict(row.morph_constraints),
            gf_defaults=dict(row.default_mapping or {}),
            intrinsic_classification={
                role: (r, o) for role, (r, o) in row.intrinsic_classification.items()
            },
        ),
        voice=row.voice or "",
        transitive=row.transitive,
        extra_constraints=(
            None if row.extra_constraints is None else dict(row.extra_constraints)
        ),
        intrinsic=row.intrinsic_profile or "",
    )


def cache_to_morph_data(cache: LexCache, iso_code: str = "tgl") -> MorphData:
    """Project the ``iso_code`` slice of ``cache`` into a ``MorphData``.

    Returns an empty ``MorphData`` if the language is not present.
    """
    lang = next((entry for entry in cache.languages if entry.iso_code == iso_code), None)
    if lang is None:
        return MorphData()
    lang_id = lang.id

    names = [
        ProperName(
            name=n.name,
            kind=n.kind,
            gender=n.gender or "",
            gloss=n.gloss or "",
            source=n.source or "",
        )
        for n in sorted(cache.names, key=lambda n: n.ordering)
        if n.language_id == lang_id
    ]

    name_norms = {n.name.lower() for n in names}

    # Phase 5n.C.4 Commit 9: one Root per (lemma, sense). Polysemous
    # lemmas (kuwarto ROOM vs. FRACTION) produce multiple Roots,
    # each carrying its sense-specific feats. An imported lemma has no
    # sense row and produces one Root with empty feats. Roots come in
    # the order of the YAML entries, then the ones that aren't from the
    # YAML, by citation. An imported noun is left out if it is a listed
    # name, because the YAML entry of a word comes first.
    keyed_roots = [
        (_root_order(lemma, sense), _root(lemma, sense))
        for lemma in cache.lemmas
        if lemma.language_id == lang_id
        for sense in cache.senses_by_lemma.get(lemma.id) or (None,)
        if not (
            sense is None
            and lemma.pos == "NOUN"
            and lemma.citation_form.lower() in name_norms
        )
    ]
    roots = [root for _, root in sorted(keyed_roots, key=lambda pair: pair[0])]

    cells = sorted(
        (c for c in cache.paradigm_cells if c.language_id == lang_id),
        key=lambda c: c.ordering,
    )
    paradigm_cells = [
        VerbalCell(
            voice=cell.voice,
            aspect=cell.aspect,
            mood=cell.mood,
            transitivity=cell.transitivity,
            **_shared_cell_fields(cell),
        )
        for cell in cells
        if cell.kind == VERBAL_KIND
    ]
    adjective_cells = [
        AdjectiveCell(**_shared_cell_fields(cell))
        for cell in cells
        if cell.kind == ADJECTIVAL_KIND
    ]

    particles = [
        Particle(
            surface=p.surface,
            pos=p.pos,
            feats=dict(p.features),
            is_clitic=p.is_clitic,
            clitic_class=p.clitic_class or "",
            affix_class=list(p.affix_class),
        )
        for p in sorted(cache.particles, key=lambda p: p.ordering)
        if p.language_id == lang_id
    ]

    pronouns = [
        Pronoun(
            surface=p.surface,
            feats=dict(p.features),
            is_clitic=p.is_clitic,
            affix_class=list(p.affix_class),
        )
        for p in sorted(cache.pronouns, key=lambda p: p.ordering)
        if p.language_id == lang_id
    ]

    sandhi_rules = [
        SandhiRule(
            description=str(r.conditions.get("description", "")) if r.conditions else "",
            pattern=r.pattern,
            replacement=r.replacement,
            context=str(r.conditions.get("context", "")) if r.conditions else "",
        )
        for r in sorted(
            (r for r in cache.sandhi_rules if r.language_id == lang_id),
            key=lambda r: r.ordering,
        )
    ]

    # The word of each frame, which is a verb sense or a particle.
    lemma_by_word: dict[UUID | None, str] = {}
    for lemma in cache.lemmas:
        if lemma.language_id == lang_id:
            for sense in cache.senses_by_lemma.get(lemma.id, ()):
                lemma_by_word[sense.id] = lemma.citation_form
    for p in cache.particles:
        if p.language_id == lang_id:
            lemma_by_word[p.id] = p.features.get("LEMMA", p.surface)
    frames = [
        _frame(row, lemma_by_word[word_id])
        for row in sorted(cache.lex_entries, key=lambda row: row.ordering)
        if (word_id := row.lemma_sense_id or row.particle_id) in lemma_by_word
    ]

    mwes = [
        MWE(
            surface=e.surface,
            pos=e.pos,
            gloss=e.gloss or "",
            feats=dict(e.features),
            loan=e.loan or "",
        )
        for e in sorted(cache.mwes, key=lambda e: e.ordering)
        if e.language_id == lang_id
    ]

    clitic_priorities = [
        CliticPriority(surface=c.surface, priority=c.priority, notes=c.notes or "")
        for c in sorted(cache.clitic_priorities, key=lambda c: c.ordering)
        if c.language_id == lang_id
    ]

    return MorphData(
        roots=roots,
        names=names,
        paradigm_cells=paradigm_cells,
        adjective_cells=adjective_cells,
        particles=particles,
        pronouns=pronouns,
        sandhi_rules=sandhi_rules,
        mwes=mwes,
        frames=frames,
        clitic_priorities=clitic_priorities,
    )


__all__ = ["cache_to_morph_data"]
