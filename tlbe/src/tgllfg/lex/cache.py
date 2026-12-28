# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Parser-facing in-memory cache (frozen dataclasses, no SQLAlchemy).

The parser must not depend on SQLAlchemy. ``LexCache`` is the typed,
read-only view it sees; ``build_cache(session)`` materializes one from
a live async SQLAlchemy session by issuing a small fixed set of
``SELECT *`` queries (no per-token round-trips at parse time).
"""

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute

from tgllfg.lex import models as m


@dataclass(frozen=True)
class LanguageEntry:
    id: UUID
    iso_code: str
    name: str
    notes: str | None = None


@dataclass(frozen=True)
class SourceEntry:
    id: UUID
    short_name: str
    full_citation: str
    notes: str | None = None


@dataclass(frozen=True)
class LemmaEntry:
    """A word. What follows ``pos`` is what an import gave."""

    id: UUID
    language_id: UUID
    citation_form: str
    pos: str
    gloss: str | None = None
    import_source: str | None = None
    transitivity: str = ""
    affix_class: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProperNameEntry:
    id: UUID
    language_id: UUID
    name: str
    kind: str
    ordering: int
    gender: str | None = None
    gloss: str | None = None
    source: str | None = None


@dataclass(frozen=True)
class LemmaSenseEntry:
    """One sense of a lemma, with its own ``feats`` and morphology.

    Phase 5n.C.4 Commit 9: polysemous lemmas (``kuwarto`` ROOM vs.
    FRACTION) materialize as one ``LemmaEntry`` plus N
    ``LemmaSenseEntry`` rows, each at a strictly-increasing
    ``sense_index``.
    """
    id: UUID
    lemma_id: UUID
    sense_index: int
    feats: Mapping[str, Any] = field(default_factory=dict)
    gloss: str | None = None
    source: str | None = None
    loan: str | None = None
    subclass: tuple[str, ...] = ()
    synonyms: tuple[str, ...] = ()
    transitivity: str = ""
    affix_class: tuple[str, ...] = ()
    sandhi_flags: tuple[str, ...] = ()
    suffix_stem: str = ""
    redup_syllables: tuple[str, ...] = ()
    ordering: int | None = None


@dataclass(frozen=True)
class LexEntryRow:
    id: UUID
    lemma_sense_id: UUID | None
    particle_id: UUID | None
    pred_template: str
    a_structure: Any
    morph_constraints: Mapping[str, Any]
    intrinsic_classification: Mapping[str, Any]
    default_mapping: Mapping[str, Any] | None = None
    voice: str | None = None
    transitive: bool = True
    extra_constraints: Mapping[str, Any] | None = None
    intrinsic_profile: str | None = None
    ordering: int = 0


@dataclass(frozen=True)
class AffixEntry:
    id: UUID
    language_id: UUID
    shape: str
    type: str
    features: Mapping[str, Any]
    position: int | None = None


@dataclass(frozen=True)
class ParadigmSlotEntry:
    paradigm_id: UUID
    position: int
    affix_id: UUID


@dataclass(frozen=True)
class ParadigmEntry:
    id: UUID
    language_id: UUID
    name: str
    slots: tuple[ParadigmSlotEntry, ...] = ()


@dataclass(frozen=True)
class ParadigmCellEntry:
    id: UUID
    language_id: UUID
    voice: str
    aspect: str
    mood: str
    transitivity: str
    affix_class: str
    operations: tuple[Mapping[str, Any], ...]
    ordering: int
    notes: str | None = None
    kind: str = m.VERBAL_KIND
    base_pos: str = "VERB"
    pos: str = ""
    feats: Mapping[str, Any] = field(default_factory=dict)
    lemma_redup_hyphen: bool = False


@dataclass(frozen=True)
class SandhiRuleEntry:
    id: UUID
    language_id: UUID
    pattern: str
    replacement: str
    conditions: Mapping[str, Any]
    ordering: int


@dataclass(frozen=True)
class ParticleEntry:
    id: UUID
    language_id: UUID
    surface: str
    pos: str
    features: Mapping[str, Any]
    is_clitic: bool
    clitic_class: str | None = None
    affix_class: tuple[str, ...] = ()
    ordering: int = 0


@dataclass(frozen=True)
class PronounEntry:
    id: UUID
    language_id: UUID
    surface: str
    features: Mapping[str, Any]
    is_clitic: bool
    affix_class: tuple[str, ...] = ()
    ordering: int = 0


@dataclass(frozen=True)
class CliticPriorityEntry:
    id: UUID
    language_id: UUID
    surface: str
    priority: int
    ordering: int
    notes: str | None = None


@dataclass(frozen=True)
class MultiwordExpressionEntry:
    id: UUID
    language_id: UUID
    surface: str
    pos: str
    features: Mapping[str, Any]
    ordering: int
    gloss: str | None = None
    loan: str | None = None


@dataclass(frozen=True)
class VoiceAliasEntry:
    id: UUID
    language_id: UUID
    label: str
    voice: str
    appl: str | None = None
    caus: str | None = None


@dataclass(frozen=True)
class LexCache:
    """Frozen, parser-facing snapshot of the entire lexicon."""

    languages: tuple[LanguageEntry, ...] = ()
    sources: tuple[SourceEntry, ...] = ()
    lemmas: tuple[LemmaEntry, ...] = ()
    lemma_senses: tuple[LemmaSenseEntry, ...] = ()
    names: tuple[ProperNameEntry, ...] = ()
    lex_entries: tuple[LexEntryRow, ...] = ()
    affixes: tuple[AffixEntry, ...] = ()
    paradigms: tuple[ParadigmEntry, ...] = ()
    paradigm_cells: tuple[ParadigmCellEntry, ...] = ()
    sandhi_rules: tuple[SandhiRuleEntry, ...] = ()
    particles: tuple[ParticleEntry, ...] = ()
    pronouns: tuple[PronounEntry, ...] = ()
    clitic_priorities: tuple[CliticPriorityEntry, ...] = ()
    mwes: tuple[MultiwordExpressionEntry, ...] = ()
    voice_aliases: tuple[VoiceAliasEntry, ...] = ()
    metadata: Mapping[str, str] = field(default_factory=dict)

    particles_by_surface: Mapping[str, tuple[ParticleEntry, ...]] = field(default_factory=dict)
    pronouns_by_surface: Mapping[str, tuple[PronounEntry, ...]] = field(default_factory=dict)
    lemmas_by_citation: Mapping[str, tuple[LemmaEntry, ...]] = field(default_factory=dict)
    senses_by_lemma: Mapping[UUID, tuple[LemmaSenseEntry, ...]] = field(default_factory=dict)


def _group(items: list[Any], key: str) -> Mapping[str, tuple[Any, ...]]:
    out: dict[str, list[Any]] = defaultdict(list)
    for item in items:
        out[getattr(item, key)].append(item)
    return {k: tuple(v) for k, v in out.items()}


async def particle_entries(
    session: AsyncSession, surface: str | None = None
) -> list[ParticleEntry]:
    """All particles, or those with this ``surface``."""
    query = select(m.Particle)
    if surface is not None:
        query = query.where(m.Particle.surface == surface)
    parts_of_speech = await _names_by_id(session, m.PartOfSpeech)
    clitic_classes = await _names_by_id(session, m.CliticClass)
    affix_classes = await _lists_by_owner(
        session,
        m.ParticleAffixClass.particle_id,
        m.ParticleAffixClass.affix_class_id,
        await _names_by_id(session, m.AffixClass),
    )
    return [
        ParticleEntry(
            id=r.id,
            language_id=r.language_id,
            surface=r.surface,
            pos=parts_of_speech[r.pos_id],
            features=r.features,
            is_clitic=r.is_clitic,
            clitic_class=clitic_classes.get(r.clitic_class_id),
            affix_class=affix_classes.get(r.id, ()),
            ordering=r.ordering,
        )
        for r in await session.scalars(query)
    ]


async def pronoun_entries(
    session: AsyncSession, surface: str | None = None
) -> list[PronounEntry]:
    """All pronouns, or those with this ``surface``."""
    query = select(m.Pronoun)
    if surface is not None:
        query = query.where(m.Pronoun.surface == surface)
    affix_classes = await _lists_by_owner(
        session,
        m.PronounAffixClass.pronoun_id,
        m.PronounAffixClass.affix_class_id,
        await _names_by_id(session, m.AffixClass),
    )
    return [
        PronounEntry(
            id=r.id,
            language_id=r.language_id,
            surface=r.surface,
            features=r.features,
            is_clitic=r.is_clitic,
            affix_class=affix_classes.get(r.id, ()),
            ordering=r.ordering,
        )
        for r in await session.scalars(query)
    ]


async def _names_by_id(
    session: AsyncSession, table: type[m.LookupTable]
) -> dict[UUID | None, str]:
    return {r.id: r.name for r in await session.scalars(select(table))}


async def _lists_by_owner(
    session: AsyncSession,
    owner: InstrumentedAttribute[UUID],
    item: InstrumentedAttribute[UUID],
    names: Mapping[UUID | None, str],
) -> dict[UUID, tuple[str, ...]]:
    """The lists in the table that has the columns ``owner`` and ``item``.
    ``names`` has the text of each item. An empty list isn't included."""
    lists: dict[UUID, list[str]] = defaultdict(list)
    for owner_id, item_id in await session.execute(
        select(owner, item).order_by(owner.class_.position)
    ):
        lists[owner_id].append(names[item_id])
    return {owner_id: tuple(items) for owner_id, items in lists.items()}


async def build_cache(session: AsyncSession) -> LexCache:
    """Build a :class:`LexCache` from a live async session.

    Issues a fixed number of ``SELECT *`` queries (one per table plus
    a slot fetch). Suitable for parser startup, not per-token paths.
    """
    languages = [
        LanguageEntry(id=r.id, iso_code=r.iso_code, name=r.name, notes=r.notes)
        for r in (await session.scalars(select(m.Language))).all()
    ]
    sources = [
        SourceEntry(
            id=r.id, short_name=r.short_name, full_citation=r.full_citation, notes=r.notes
        )
        for r in (await session.scalars(select(m.Source))).all()
    ]
    # Rows without a value have the ID ``None``, which isn't a key.
    source_names: dict[UUID | None, str] = {s.id: s.short_name for s in sources}
    loans = await _names_by_id(session, m.Loan)
    subclasses = await _names_by_id(session, m.Subclass)
    name_kinds = await _names_by_id(session, m.NameKind)
    genders = await _names_by_id(session, m.Gender)
    parts_of_speech = await _names_by_id(session, m.PartOfSpeech)
    transitivities = await _names_by_id(session, m.Transitivity)
    voices = await _names_by_id(session, m.Voice)
    aspects = await _names_by_id(session, m.Aspect)
    moods = await _names_by_id(session, m.Mood)
    affix_classes = await _names_by_id(session, m.AffixClass)
    sandhi_flags = await _names_by_id(session, m.SandhiFlag)
    affix_classes_by_lemma = await _lists_by_owner(
        session, m.LemmaAffixClass.lemma_id, m.LemmaAffixClass.affix_class_id, affix_classes
    )
    lemmas = [
        LemmaEntry(
            id=r.id,
            language_id=r.language_id,
            citation_form=r.citation_form,
            pos=parts_of_speech[r.pos_id],
            gloss=r.gloss,
            import_source=source_names.get(r.import_source_id),
            transitivity=transitivities.get(r.transitivity_id, ""),
            affix_class=affix_classes_by_lemma.get(r.id, ()),
        )
        for r in (await session.scalars(select(m.Lemma))).all()
    ]
    subclasses_by_sense = await _lists_by_owner(
        session,
        m.LemmaSenseSubclass.lemma_sense_id,
        m.LemmaSenseSubclass.subclass_id,
        subclasses,
    )
    synonyms_by_sense = await _lists_by_owner(
        session,
        m.LemmaSenseSynonym.lemma_sense_id,
        m.LemmaSenseSynonym.synonym_id,
        {lemma.id: lemma.citation_form for lemma in lemmas},
    )
    affix_classes_by_sense = await _lists_by_owner(
        session,
        m.LemmaSenseAffixClass.lemma_sense_id,
        m.LemmaSenseAffixClass.affix_class_id,
        affix_classes,
    )
    sandhi_flags_by_sense = await _lists_by_owner(
        session,
        m.LemmaSenseSandhiFlag.lemma_sense_id,
        m.LemmaSenseSandhiFlag.sandhi_flag_id,
        sandhi_flags,
    )
    lemma_senses = [
        LemmaSenseEntry(
            id=r.id,
            lemma_id=r.lemma_id,
            sense_index=r.sense_index,
            feats=r.feats or {},
            gloss=r.gloss,
            source=source_names.get(r.source_id),
            loan=loans.get(r.loan_id),
            subclass=subclasses_by_sense.get(r.id, ()),
            synonyms=synonyms_by_sense.get(r.id, ()),
            transitivity=transitivities.get(r.transitivity_id, ""),
            affix_class=affix_classes_by_sense.get(r.id, ()),
            sandhi_flags=sandhi_flags_by_sense.get(r.id, ()),
            suffix_stem=r.suffix_stem,
            redup_syllables=tuple(r.redup_syllables),
            ordering=r.ordering,
        )
        for r in (await session.scalars(select(m.LemmaSense))).all()
    ]
    names = [
        ProperNameEntry(
            id=r.id,
            language_id=r.language_id,
            name=r.name,
            kind=name_kinds[r.kind_id],
            ordering=r.ordering,
            gender=genders.get(r.gender_id),
            gloss=r.gloss,
            source=source_names.get(r.source_id),
        )
        for r in (await session.scalars(select(m.ProperName))).all()
    ]
    profiles = {r.id: r for r in await session.scalars(select(m.IntrinsicProfile))}
    lex_entries = [
        LexEntryRow(
            id=r.id,
            lemma_sense_id=r.lemma_sense_id,
            particle_id=r.particle_id,
            pred_template=r.pred_template,
            a_structure=r.a_structure,
            morph_constraints=r.morph_constraints,
            intrinsic_classification=(
                profiles[r.intrinsic_profile_id].classification
                if r.intrinsic_profile_id
                else r.intrinsic_classification or {}
            ),
            default_mapping=r.default_mapping,
            voice=voices.get(r.voice_id),
            transitive=r.transitive,
            extra_constraints=r.extra_constraints,
            intrinsic_profile=(
                profiles[r.intrinsic_profile_id].name if r.intrinsic_profile_id else None
            ),
            ordering=r.ordering,
        )
        for r in (await session.scalars(select(m.LexEntry))).all()
    ]
    affixes = [
        AffixEntry(
            id=r.id,
            language_id=r.language_id,
            shape=r.shape,
            type=r.type,
            features=r.features,
            position=r.position,
        )
        for r in (await session.scalars(select(m.Affix))).all()
    ]
    slot_rows = (await session.scalars(select(m.ParadigmSlot))).all()
    slots_by_paradigm: dict[UUID, list[ParadigmSlotEntry]] = defaultdict(list)
    for s in slot_rows:
        slots_by_paradigm[s.paradigm_id].append(
            ParadigmSlotEntry(paradigm_id=s.paradigm_id, position=s.position, affix_id=s.affix_id)
        )
    paradigms = [
        ParadigmEntry(
            id=r.id,
            language_id=r.language_id,
            name=r.name,
            slots=tuple(sorted(slots_by_paradigm.get(r.id, []), key=lambda s: s.position)),
        )
        for r in (await session.scalars(select(m.Paradigm))).all()
    ]
    paradigm_cells = [
        ParadigmCellEntry(
            id=r.id,
            language_id=r.language_id,
            voice=voices.get(r.voice_id, ""),
            aspect=aspects.get(r.aspect_id, ""),
            mood=moods.get(r.mood_id, ""),
            transitivity=transitivities.get(r.transitivity_id, ""),
            affix_class=affix_classes.get(r.affix_class_id, ""),
            operations=tuple(r.operations),
            ordering=r.ordering,
            notes=r.notes,
            kind=r.kind,
            base_pos=parts_of_speech[r.base_pos_id],
            pos=parts_of_speech.get(r.pos_id, ""),
            feats=r.feats,
            lemma_redup_hyphen=r.lemma_redup_hyphen,
        )
        for r in (await session.scalars(select(m.ParadigmCellRow))).all()
    ]
    sandhi_rules = [
        SandhiRuleEntry(
            id=r.id,
            language_id=r.language_id,
            pattern=r.pattern,
            replacement=r.replacement,
            conditions=r.conditions,
            ordering=r.ordering,
        )
        for r in (await session.scalars(select(m.SandhiRule))).all()
    ]
    particles = await particle_entries(session)
    pronouns = await pronoun_entries(session)
    clitic_priorities = [
        CliticPriorityEntry(
            id=r.id,
            language_id=r.language_id,
            surface=r.surface,
            priority=r.priority,
            ordering=r.ordering,
            notes=r.notes,
        )
        for r in (await session.scalars(select(m.CliticPriority))).all()
    ]
    mwes = [
        MultiwordExpressionEntry(
            id=r.id,
            language_id=r.language_id,
            surface=r.surface,
            pos=parts_of_speech[r.pos_id],
            features=r.features,
            ordering=r.ordering,
            gloss=r.gloss,
            loan=loans.get(r.loan_id),
        )
        for r in (await session.scalars(select(m.MultiwordExpression))).all()
    ]
    voice_aliases = [
        VoiceAliasEntry(
            id=r.id,
            language_id=r.language_id,
            label=r.label,
            voice=voices[r.voice_id],
            appl=r.appl,
            caus=r.caus,
        )
        for r in (await session.scalars(select(m.VoiceAlias))).all()
    ]
    meta_rows = (await session.scalars(select(m.LexMetadata))).all()
    metadata = {r.key: r.value for r in meta_rows}

    senses_by_lemma_raw: dict[UUID, list[LemmaSenseEntry]] = defaultdict(list)
    for sense in lemma_senses:
        senses_by_lemma_raw[sense.lemma_id].append(sense)
    senses_by_lemma = {
        k: tuple(sorted(v, key=lambda x: x.sense_index))
        for k, v in senses_by_lemma_raw.items()
    }

    return LexCache(
        languages=tuple(languages),
        sources=tuple(sources),
        lemmas=tuple(lemmas),
        lemma_senses=tuple(lemma_senses),
        names=tuple(names),
        lex_entries=tuple(lex_entries),
        affixes=tuple(affixes),
        paradigms=tuple(paradigms),
        paradigm_cells=tuple(paradigm_cells),
        sandhi_rules=tuple(sandhi_rules),
        particles=tuple(particles),
        pronouns=tuple(pronouns),
        clitic_priorities=tuple(clitic_priorities),
        mwes=tuple(mwes),
        voice_aliases=tuple(voice_aliases),
        metadata=metadata,
        particles_by_surface=_group(particles, "surface"),
        pronouns_by_surface=_group(pronouns, "surface"),
        lemmas_by_citation=_group(lemmas, "citation_form"),
        senses_by_lemma=senses_by_lemma,
    )


__all__ = [
    "AffixEntry",
    "CliticPriorityEntry",
    "LanguageEntry",
    "LemmaEntry",
    "LemmaSenseEntry",
    "LexCache",
    "LexEntryRow",
    "MultiwordExpressionEntry",
    "ParadigmCellEntry",
    "ParadigmEntry",
    "ParadigmSlotEntry",
    "ParticleEntry",
    "PronounEntry",
    "ProperNameEntry",
    "SandhiRuleEntry",
    "SourceEntry",
    "VoiceAliasEntry",
    "build_cache",
    "particle_entries",
    "pronoun_entries",
]
