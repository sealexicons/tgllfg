# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""YAML → Postgres seed loader for the §6.2 lexicon.

Reads the existing ``data/tgl/`` YAML files (the same source the
in-process morphology engine consumes) and upserts them into the
Postgres-backed schema. Idempotent: re-running produces zero diffs.

Seeded tables: ``language``, ``source``, ``lemma``, ``lemma_sense``,
``proper_name`` and the lookup tables these refer to, ``affix``,
``paradigm_cell``, ``sandhi_rule``, ``particle``, ``pronoun``,
``lex_entry``, ``clitic_priority``, ``multiword_expression``,
``voice_alias``, plus a ``data_version`` row in ``lex_metadata``.
``paradigm`` and ``paradigm_slot`` stay empty.

Idempotency strategy:

* ``language``, ``source`` and ``lex_metadata`` use ``ON CONFLICT DO UPDATE``
  upserts on their natural keys.
* ``lemma`` gains the words that are new. What the YAML says about a word
  is in ``lemma_sense``, whose rows are replaced on each run. Lemmas that
  left the YAML are deleted, except those that ``lex import`` added.
* The lookup tables, such as ``loan`` and ``part_of_speech``, only gain
  values. One that the YAML no longer uses stays. ``intrinsic_profile``
  does too, and its values are refreshed.
* The other tables mostly lack natural unique keys in §6.2
  (homophones are first-class for particles), so for these the seed truncates the language's rows
  and re-inserts. YAML is the source of truth for these tables; the
  ``lex import`` CLI is the path for additive data with citations.
"""

import logging
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import yaml
from sqlalchemy import ARRAY, ColumnElement, Uuid, any_, delete, literal, select, text, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import InstrumentedAttribute

from tgllfg.core.common import Frame
from tgllfg.lex import models as m
from tgllfg.morph.loader import load_morph_data, load_sources
from tgllfg.morph.paradigms import (
    MWE,
    CliticPriority,
    ParadigmCell,
    ProperName,
    Root,
    Source,
    VerbalCell,
)

DATA_VERSION = "0.6.0"
DEFAULT_LANGUAGE_ISO = "tgl"
DEFAULT_LANGUAGE_NAME = "Tagalog"

_DEFAULT_DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "tgl"

logger = logging.getLogger(__name__)


@dataclass
class SeedReport:
    """Counts of rows present in each table after seeding completes.

    The seed runs in a single transaction; counts are observed at the
    end of that transaction and are exact, not deltas.
    """

    languages: int
    lemmas: int
    names: int
    affixes: int
    paradigm_cells: int
    sandhi_rules: int
    particles: int
    pronouns: int
    frames: int
    clitic_priorities: int
    mwes: int
    voice_aliases: int
    metadata_keys: int


def _ensure_async_url(url: str) -> str:
    """Coerce a plain ``postgresql://`` URL to the asyncpg variant."""
    if url.startswith("postgresql://"):
        return "postgresql+asyncpg://" + url[len("postgresql://") :]
    return url


def _read_yaml_list(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        loaded = yaml.safe_load(fh)
    if loaded is None:
        return []
    if not isinstance(loaded, list):
        raise ValueError(f"{path}: expected top-level list, got {type(loaded).__name__}")
    return loaded


async def _upsert_language(session: AsyncSession, iso_code: str, name: str) -> UUID:
    stmt = (
        pg_insert(m.Language)
        .values(iso_code=iso_code, name=name)
        .on_conflict_do_update(
            index_elements=["iso_code"],
            set_={"name": name},
        )
        .returning(m.Language.id)
    )
    result = await session.execute(stmt)
    return result.scalar_one()


async def _upsert_sources(
    session: AsyncSession, sources: list[Source]
) -> dict[str, UUID]:
    """Upsert ``sources`` and return the ID of each. Other sources stay,
    because imports add their own, but have no place in the file."""
    await session.execute(update(m.Source).values(ordering=None))
    if not sources:
        return {}
    stmt = pg_insert(m.Source).values(
        [
            {"short_name": s.short_name, "full_citation": s.full_citation, "ordering": i}
            for i, s in enumerate(sources)
        ]
    )
    result = await session.execute(
        stmt.on_conflict_do_update(
            index_elements=["short_name"],
            set_={
                "full_citation": stmt.excluded.full_citation,
                "ordering": stmt.excluded.ordering,
            },
        ).returning(m.Source.short_name, m.Source.id)
    )
    return {short_name: id_ for short_name, id_ in result}


async def _lookup_ids(
    session: AsyncSession, table: type[m.LookupTable], names: Iterable[str]
) -> dict[str, UUID]:
    """The ID of each of ``names``, which are added to ``table`` if they
    are new. An empty name means that there is no value."""
    if rows := [{"name": name} for name in sorted(set(names)) if name]:
        await session.execute(
            pg_insert(table).values(rows).on_conflict_do_nothing(index_elements=["name"])
        )
    return {row.name: row.id for row in await session.scalars(select(table))}


async def _insert_lists(
    session: AsyncSession,
    owner: InstrumentedAttribute[UUID],
    item: InstrumentedAttribute[UUID],
    lists: Iterable[tuple[UUID, Iterable[UUID]]],
) -> None:
    """Insert ``lists``, each with the ID of the row that has it, into the
    table with the columns ``owner`` and ``item``."""
    if rows := [
        {owner.key: owner_id, "position": position, item.key: item_id}
        for owner_id, items in lists
        for position, item_id in enumerate(items)
    ]:
        # Apart from the statement, as in ``_upsert_lemmas``.
        await session.execute(pg_insert(owner.class_.__table__), rows)


async def _lemma_ids(
    session: AsyncSession, language_id: UUID
) -> dict[tuple[str, str], UUID]:
    """The ID of each lemma, by citation and part of speech."""
    result = await session.execute(
        select(m.Lemma.citation_form, m.PartOfSpeech.name, m.Lemma.id)
        .join(m.PartOfSpeech, m.PartOfSpeech.id == m.Lemma.pos_id)
        .where(m.Lemma.language_id == language_id)
    )
    return {(citation, pos): id_ for citation, pos, id_ in result}


def _is_any_of(
    column: InstrumentedAttribute[UUID], ids: list[UUID]
) -> ColumnElement[bool]:
    """Like ``column.in_(ids)``, but the IDs are one value in the statement,
    so there can be more of them than PostgreSQL allows values."""
    return column == any_(literal(ids, ARRAY(Uuid())))


async def _upsert_lemmas(
    session: AsyncSession,
    language_id: UUID,
    roots: list[Root],
    source_ids: Mapping[str, UUID],
) -> int:
    """Add the missing ``lemma`` rows, one per ``(citation, pos)``, and
    insert one ``lemma_sense`` row per ``Root``: *kuwarto* has two, "room"
    and "quarter".

    Idempotent: re-running the seed deletes existing sense rows for
    each touched lemma and re-inserts them, so any reshuffling in
    the YAML inventory (added/removed sense, changed feats) is
    reflected exactly. Lemmas that left the YAML are deleted, except
    imported ones.

    The ``lemma`` row of an imported lemma keeps what the import wrote.
    Its senses hold the values from the YAML, which the parser uses, so
    that the import is intact when the YAML drops the word.

    Returns the count of distinct ``(citation, pos)`` lemmas seeded.
    """
    # Group Roots by (citation, pos), each with its place in the YAML.
    # Order within a group becomes the deterministic sense_index 0..N-1.
    by_key: dict[tuple[str, str], list[tuple[int, Root]]] = {}
    for ordering, r in enumerate(roots):
        by_key.setdefault((r.citation, r.pos), []).append((ordering, r))

    pos_ids = await _lookup_ids(session, m.PartOfSpeech, (pos for _, pos in by_key))
    lemma_rows = [
        {"language_id": language_id, "citation_form": citation, "pos_id": pos_ids[pos]}
        for citation, pos in by_key
    ]
    # The rows go apart from the statement, here and for the senses, so that
    # they are sent in batches. PostgreSQL limits the values in a statement.
    await session.execute(
        pg_insert(m.Lemma).on_conflict_do_nothing(constraint="uq_lemma_lang_form_pos"),
        lemma_rows,
    )
    lemma_ids = await _lemma_ids(session, language_id)

    # Replace senses for every touched lemma. The simplest idempotent
    # strategy: delete all senses for these lemmas, then insert the
    # group ordered as Roots appeared in the YAML.
    await session.execute(
        delete(m.LemmaSense).where(
            _is_any_of(m.LemmaSense.lemma_id, [lemma_ids[k] for k in by_key])
        )
    )
    # Only now, because those senses may refer to a removed lemma as a synonym.
    await _delete_removed_lemmas(
        session, [id_ for key, id_ in lemma_ids.items() if key not in by_key]
    )
    loan_ids = await _lookup_ids(session, m.Loan, (r.loan for r in roots))
    subclass_ids = await _lookup_ids(
        session, m.Subclass, (s for r in roots for s in r.subclass)
    )
    transitivity_ids = await _lookup_ids(
        session, m.Transitivity, (r.transitivity for r in roots)
    )
    affix_class_ids = await _lookup_ids(
        session, m.AffixClass, (a for r in roots for a in r.affix_class)
    )
    sandhi_flag_ids = await _lookup_ids(
        session, m.SandhiFlag, (f for r in roots for f in r.sandhi_flags)
    )
    sense_rows = []
    senses: list[tuple[UUID, Root]] = []
    for key, group in by_key.items():
        for sense_index, (ordering, r) in enumerate(group):
            sense_id = uuid4()
            senses.append((sense_id, r))
            sense_rows.append({
                "id": sense_id,
                "lemma_id": lemma_ids[key],
                "sense_index": sense_index,
                "feats": dict(r.feats),
                "gloss": r.gloss or None,
                "transitivity_id": transitivity_ids.get(r.transitivity),
                "suffix_stem": r.suffix_stem,
                "redup_syllables": r.redup_syllables,
                "ordering": ordering,
                "source_id": source_ids[r.source] if r.source else None,
                "loan_id": loan_ids[r.loan] if r.loan else None,
            })
    await session.execute(pg_insert(m.LemmaSense), sense_rows)
    await _insert_lists(
        session,
        m.LemmaSenseAffixClass.lemma_sense_id,
        m.LemmaSenseAffixClass.affix_class_id,
        ((id_, [affix_class_ids[a] for a in r.affix_class]) for id_, r in senses),
    )
    await _insert_lists(
        session,
        m.LemmaSenseSandhiFlag.lemma_sense_id,
        m.LemmaSenseSandhiFlag.sandhi_flag_id,
        ((id_, [sandhi_flag_ids[f] for f in r.sandhi_flags]) for id_, r in senses),
    )
    await _insert_lists(
        session,
        m.LemmaSenseSubclass.lemma_sense_id,
        m.LemmaSenseSubclass.subclass_id,
        ((id_, [subclass_ids[s] for s in r.subclass]) for id_, r in senses),
    )
    await _insert_lists(
        session,
        m.LemmaSenseSynonym.lemma_sense_id,
        m.LemmaSenseSynonym.synonym_id,
        ((id_, [lemma_ids[s, r.pos] for s in r.synonyms]) for id_, r in senses),
    )
    return len(lemma_rows)


async def _delete_removed_lemmas(session: AsyncSession, lemma_ids: list[UUID]) -> None:
    """Delete what seeding once wrote for ``lemma_ids``, the lemmas that
    aren't in the YAML. An imported lemma stays and only loses its senses,
    which are what came from the YAML."""
    await session.execute(
        delete(m.LemmaSense).where(_is_any_of(m.LemmaSense.lemma_id, lemma_ids))
    )
    deleted = await session.scalars(
        delete(m.Lemma)
        .where(_is_any_of(m.Lemma.id, lemma_ids), m.Lemma.import_source_id.is_(None))
        .returning(m.Lemma.citation_form)
        .execution_options(synchronize_session=False)
    )
    if words := sorted(deleted):
        logger.info("deleted %d lemmas not in the YAML: %s", len(words), ", ".join(words))


async def _replace_names(
    session: AsyncSession,
    language_id: UUID,
    names: list[ProperName],
    source_ids: Mapping[str, UUID],
) -> None:
    await session.execute(
        delete(m.ProperName).where(m.ProperName.language_id == language_id)
    )
    if not names:
        return
    kind_ids = await _lookup_ids(session, m.NameKind, (n.kind for n in names))
    gender_ids = await _lookup_ids(session, m.Gender, (n.gender for n in names))
    rows = [
        {
            "language_id": language_id,
            "name": n.name,
            "kind_id": kind_ids[n.kind],
            "gender_id": gender_ids[n.gender] if n.gender else None,
            "gloss": n.gloss or None,
            "source_id": source_ids[n.source] if n.source else None,
            "ordering": i,
        }
        for i, n in enumerate(names)
    ]
    await session.execute(pg_insert(m.ProperName).values(rows))


async def _replace_particles(
    session: AsyncSession, language_id: UUID, particles: list[Any]
) -> int:
    await session.execute(
        text("DELETE FROM particle WHERE language_id = :l"), {"l": language_id}
    )
    if not particles:
        return 0
    pos_ids = await _lookup_ids(session, m.PartOfSpeech, (p.pos for p in particles))
    clitic_class_ids = await _lookup_ids(
        session, m.CliticClass, (p.clitic_class for p in particles)
    )
    affix_class_ids = await _lookup_ids(
        session, m.AffixClass, (a for p in particles for a in p.affix_class)
    )
    rows = [
        {
            "id": uuid4(),
            "language_id": language_id,
            "surface": p.surface,
            "pos_id": pos_ids[p.pos],
            "features": dict(p.feats),
            "is_clitic": bool(p.is_clitic),
            "clitic_class_id": clitic_class_ids.get(p.clitic_class),
            "ordering": i,
        }
        for i, p in enumerate(particles)
    ]
    await session.execute(pg_insert(m.Particle).values(rows))
    await _insert_lists(
        session,
        m.ParticleAffixClass.particle_id,
        m.ParticleAffixClass.affix_class_id,
        (
            (row["id"], [affix_class_ids[a] for a in p.affix_class])
            for row, p in zip(rows, particles, strict=True)
        ),
    )
    return len(rows)


async def _replace_pronouns(
    session: AsyncSession, language_id: UUID, pronouns: list[Any]
) -> int:
    await session.execute(
        text("DELETE FROM pronoun WHERE language_id = :l"), {"l": language_id}
    )
    if not pronouns:
        return 0
    affix_class_ids = await _lookup_ids(
        session, m.AffixClass, (a for p in pronouns for a in p.affix_class)
    )
    rows = [
        {
            "id": uuid4(),
            "language_id": language_id,
            "surface": p.surface,
            "features": dict(p.feats),
            "is_clitic": bool(p.is_clitic),
            "ordering": i,
        }
        for i, p in enumerate(pronouns)
    ]
    await session.execute(pg_insert(m.Pronoun).values(rows))
    await _insert_lists(
        session,
        m.PronounAffixClass.pronoun_id,
        m.PronounAffixClass.affix_class_id,
        (
            (row["id"], [affix_class_ids[a] for a in p.affix_class])
            for row, p in zip(rows, pronouns, strict=True)
        ),
    )
    return len(rows)


# The fields that only a ``VerbalCell`` has, with their lookup tables.
_VERBAL_CELL_TABLES: dict[str, type[m.LookupTable]] = {
    "voice": m.Voice,
    "aspect": m.Aspect,
    "mood": m.Mood,
    "transitivity": m.Transitivity,
}


async def _replace_paradigm_cells(
    session: AsyncSession, language_id: UUID, cells: list[ParadigmCell]
) -> int:
    await session.execute(
        text("DELETE FROM paradigm_cell WHERE language_id = :l"), {"l": language_id}
    )
    if not cells:
        return 0
    pos_ids = await _lookup_ids(
        session, m.PartOfSpeech, (pos for c in cells for pos in (c.base_pos, c.pos))
    )
    affix_class_ids = await _lookup_ids(
        session, m.AffixClass, (c.affix_class for c in cells)
    )
    # An adjective cell has none of these.
    verbal_ids = {
        field: await _lookup_ids(session, table, (getattr(c, field, "") for c in cells))
        for field, table in _VERBAL_CELL_TABLES.items()
    }
    rows = []
    for i, c in enumerate(cells):
        rows.append(
            {
                "language_id": language_id,
                "kind": m.VERBAL_KIND if isinstance(c, VerbalCell) else m.ADJECTIVAL_KIND,
                "base_pos_id": pos_ids[c.base_pos],
                "pos_id": pos_ids.get(c.pos),
                **{
                    f"{field}_id": ids.get(getattr(c, field, ""))
                    for field, ids in verbal_ids.items()
                },
                "affix_class_id": affix_class_ids.get(c.affix_class),
                "feats": dict(c.feats),
                "lemma_redup_hyphen": c.lemma_redup_hyphen,
                "operations": [{"op": op.op, "value": op.value} for op in c.operations],
                "ordering": i,
                "notes": (c.notes or None),
            }
        )
    await session.execute(pg_insert(m.ParadigmCellRow).values(rows))
    return len(rows)


async def _replace_sandhi_rules(
    session: AsyncSession, language_id: UUID, rules: list[Any]
) -> int:
    await session.execute(
        text("DELETE FROM sandhi_rule WHERE language_id = :l"), {"l": language_id}
    )
    if not rules:
        return 0
    rows = []
    for i, r in enumerate(rules):
        rows.append(
            {
                "language_id": language_id,
                "pattern": r.pattern or "",
                "replacement": r.replacement or "",
                "conditions": {
                    "context": r.context or "",
                    "description": r.description or "",
                },
                "ordering": i,
            }
        )
    await session.execute(pg_insert(m.SandhiRule).values(rows))
    return len(rows)


async def _replace_affixes(
    session: AsyncSession, language_id: UUID, affix_records: list[dict[str, Any]]
) -> int:
    await session.execute(
        text("DELETE FROM affix WHERE language_id = :l"), {"l": language_id}
    )
    if not affix_records:
        return 0
    rows = []
    for i, rec in enumerate(affix_records):
        if "shape" not in rec or "position" not in rec:
            raise ValueError(f"affix record {i}: missing 'shape' or 'position'")
        rows.append(
            {
                "language_id": language_id,
                "shape": rec["shape"],
                # The §6.2 schema's `type` column corresponds to the
                # YAML's `position` field (PREFIX/INFIX/SUFFIX/...);
                # the schema's `position` integer is just an ordering
                # offset within the YAML inventory.
                "type": rec["position"],
                "features": dict(rec.get("features", {})),
                "position": i,
                "notes": rec.get("notes"),
            }
        )
    await session.execute(pg_insert(m.Affix).values(rows))
    return len(rows)


async def _frame_words(
    session: AsyncSession, language_id: UUID, frames: list[Frame]
) -> list[dict[str, UUID | None]]:
    """The word that each frame is for. One with a voice is for a verb root,
    which inflects. One without is for a verb in ``particles.yaml`` that has
    the features it asks for: *gusto* "want", and not the root *gusto*
    "come to like".
    """
    senses = (
        await session.execute(
            select(m.Lemma.citation_form, m.LemmaSense.id, m.LemmaSense.feats)
            .join(m.LemmaSense, m.LemmaSense.lemma_id == m.Lemma.id)
            .join(m.PartOfSpeech, m.PartOfSpeech.id == m.Lemma.pos_id)
            .where(m.Lemma.language_id == language_id, m.PartOfSpeech.name == "VERB")
            .order_by(m.LemmaSense.sense_index)
        )
    ).all()
    particles = (
        await session.scalars(
            select(m.Particle)
            .join(m.PartOfSpeech, m.PartOfSpeech.id == m.Particle.pos_id)
            .where(m.Particle.language_id == language_id, m.PartOfSpeech.name == "VERB")
            .order_by(m.Particle.ordering)
        )
    ).all()

    def word(frame: Frame) -> dict[str, UUID | None]:
        lemma, constraints = frame.entry.lemma, frame.entry.morph_constraints
        if "VOICE" in constraints:
            found = [
                (feats, sense_id)
                for citation, sense_id, feats in senses
                if citation == lemma == feats.get("LEMMA", citation)
            ]
            # Of several, the one in the frame's control class (*pilit*
            # "force", not "insist"). The first if there is none, because
            # that class can come from a prefix (*magpa-*).
            wanted = constraints.get("CTRL_CLASS")
            found.sort(key=lambda sense: sense[0].get("CTRL_CLASS") != wanted)
            if found:
                return {"lemma_sense_id": found[0][1], "particle_id": None}
        else:
            for particle in particles:
                feats = particle.features
                if lemma == feats.get("LEMMA", particle.surface) and all(
                    feats.get(k) == v for k, v in constraints.items()
                ):
                    return {"lemma_sense_id": None, "particle_id": particle.id}
        raise ValueError(f"no verb for the argument frame of {lemma!r}: {frame.entry.pred!r}")

    return [word(frame) for frame in frames]


async def _insert_frames(
    session: AsyncSession, language_id: UUID, frames: list[Frame]
) -> None:
    """Insert ``frames``. The old ones went with their senses and particles,
    which seeding has replaced."""
    if not frames:
        return
    profiles = {f.intrinsic: f.entry.intrinsic_classification for f in frames if f.intrinsic}
    profile_ids: dict[str, UUID] = {}
    if profiles:
        stmt = pg_insert(m.IntrinsicProfile).values(
            [{"name": name, "classification": profiles[name]} for name in sorted(profiles)]
        )
        result = await session.execute(
            stmt.on_conflict_do_update(
                index_elements=["name"], set_={"classification": stmt.excluded.classification}
            ).returning(m.IntrinsicProfile.name, m.IntrinsicProfile.id)
        )
        profile_ids = {name: id_ for name, id_ in result}
    words = await _frame_words(session, language_id, frames)
    voice_ids = await _lookup_ids(session, m.Voice, (f.voice for f in frames))
    rows = [
        {
            **word,
            "voice_id": voice_ids.get(f.voice),
            "transitive": f.transitive,
            "pred_template": f.entry.pred,
            "a_structure": f.entry.a_structure,
            "morph_constraints": f.entry.morph_constraints,
            "extra_constraints": f.extra_constraints,
            "intrinsic_profile_id": profile_ids.get(f.intrinsic),
            "intrinsic_classification": (
                None if f.intrinsic else f.entry.intrinsic_classification
            ),
            "default_mapping": f.entry.gf_defaults,
            "ordering": i,
        }
        for i, (f, word) in enumerate(zip(frames, words, strict=True))
    ]
    await session.execute(pg_insert(m.LexEntry), rows)


async def _replace_clitic_priorities(
    session: AsyncSession, language_id: UUID, priorities: list[CliticPriority]
) -> None:
    await session.execute(
        delete(m.CliticPriority).where(m.CliticPriority.language_id == language_id)
    )
    if not priorities:
        return
    rows = [
        {
            "language_id": language_id,
            "surface": c.surface,
            "priority": c.priority,
            "notes": c.notes or None,
            "ordering": i,
        }
        for i, c in enumerate(priorities)
    ]
    await session.execute(pg_insert(m.CliticPriority).values(rows))


async def _replace_mwes(
    session: AsyncSession, language_id: UUID, mwes: list[MWE]
) -> None:
    await session.execute(
        delete(m.MultiwordExpression).where(
            m.MultiwordExpression.language_id == language_id
        )
    )
    if not mwes:
        return
    loan_ids = await _lookup_ids(session, m.Loan, (e.loan for e in mwes))
    pos_ids = await _lookup_ids(session, m.PartOfSpeech, (e.pos for e in mwes))
    rows = [
        {
            "language_id": language_id,
            "surface": e.surface,
            "pos_id": pos_ids[e.pos],
            "gloss": e.gloss or None,
            "features": e.feats,
            "loan_id": loan_ids[e.loan] if e.loan else None,
            "ordering": i,
        }
        for i, e in enumerate(mwes)
    ]
    await session.execute(pg_insert(m.MultiwordExpression).values(rows))


async def _replace_voice_aliases(
    session: AsyncSession, language_id: UUID, alias_records: list[dict[str, Any]]
) -> int:
    """Phase 4 §7.1: seed the Schachter-Otanes ↔ Kroeger voice mapping
    table. Each record has ``label``, ``voice``, optional ``appl`` /
    ``caus`` / ``notes``."""
    await session.execute(
        text("DELETE FROM voice_alias WHERE language_id = :l"), {"l": language_id}
    )
    if not alias_records:
        return 0
    rows = []
    for i, rec in enumerate(alias_records):
        if "label" not in rec or "voice" not in rec:
            raise ValueError(f"voice_alias record {i}: missing 'label' or 'voice'")
    voice_ids = await _lookup_ids(session, m.Voice, (rec["voice"] for rec in alias_records))
    for i, rec in enumerate(alias_records):
        rows.append(
            {
                "language_id": language_id,
                "label": rec["label"],
                "voice_id": voice_ids[rec["voice"]],
                "appl": rec.get("appl"),
                "caus": rec.get("caus"),
                "ordering": i,
                "notes": rec.get("notes"),
            }
        )
    await session.execute(pg_insert(m.VoiceAlias).values(rows))
    return len(rows)


async def _upsert_metadata(session: AsyncSession, key: str, value: str) -> None:
    stmt = (
        pg_insert(m.LexMetadata)
        .values(key=key, value=value)
        .on_conflict_do_update(index_elements=["key"], set_={"value": value})
    )
    await session.execute(stmt)


async def _count(session: AsyncSession, table: str) -> int:
    result = await session.execute(text(f"SELECT count(*) FROM {table}"))
    return int(result.scalar_one())


async def seed_database(
    database_url: str,
    data_dir: Path | None = None,
    *,
    iso_code: str = DEFAULT_LANGUAGE_ISO,
    language_name: str = DEFAULT_LANGUAGE_NAME,
    data_version: str = DATA_VERSION,
) -> SeedReport:
    """Seed the Postgres lexicon from the YAML files under ``data_dir``.

    The whole operation runs in a single transaction. ``database_url``
    may be the plain ``postgresql://`` form; it is rewritten to
    ``postgresql+asyncpg://`` automatically.

    Raises :class:`ValueError` if ``data_dir`` has no roots, because seeding
    from it would empty the lexicon, if its ``sources.yaml`` lacks a source,
    or if an argument frame is for an unknown word.
    """
    base = Path(data_dir) if data_dir is not None else _DEFAULT_DATA_DIR
    morph = load_morph_data(base)
    if not morph.roots:
        raise ValueError(f"{base}: no roots found; is this the lexicon directory?")
    sources = load_sources(base)
    used = {r.source for r in morph.roots} | {n.source for n in morph.names}
    if unlisted := used - {s.short_name for s in sources} - {""}:
        raise ValueError(f"{base}: not in sources.yaml: {', '.join(sorted(unlisted))}")
    affix_records = _read_yaml_list(base / "affixes.yaml")
    voice_alias_records = _read_yaml_list(base / "voice_aliases.yaml")

    engine = create_async_engine(_ensure_async_url(database_url), future=True)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with sessionmaker() as session:
            async with session.begin():
                language_id = await _upsert_language(session, iso_code, language_name)
                source_ids = await _upsert_sources(session, sources)
                await _upsert_lemmas(session, language_id, morph.roots, source_ids)
                await _replace_names(session, language_id, morph.names, source_ids)
                await _replace_affixes(session, language_id, affix_records)
                await _replace_paradigm_cells(
                    session, language_id, [*morph.paradigm_cells, *morph.adjective_cells]
                )
                await _replace_sandhi_rules(session, language_id, morph.sandhi_rules)
                await _replace_particles(session, language_id, morph.particles)
                await _replace_pronouns(session, language_id, morph.pronouns)
                await _insert_frames(session, language_id, morph.frames)
                await _replace_clitic_priorities(
                    session, language_id, morph.clitic_priorities
                )
                await _replace_mwes(session, language_id, morph.mwes)
                await _replace_voice_aliases(session, language_id, voice_alias_records)
                await _upsert_metadata(session, "data_version", data_version)

            async with session.begin():
                report = SeedReport(
                    languages=await _count(session, "language"),
                    lemmas=await _count(session, "lemma"),
                    names=await _count(session, "proper_name"),
                    affixes=await _count(session, "affix"),
                    paradigm_cells=await _count(session, "paradigm_cell"),
                    sandhi_rules=await _count(session, "sandhi_rule"),
                    particles=await _count(session, "particle"),
                    pronouns=await _count(session, "pronoun"),
                    frames=await _count(session, "lex_entry"),
                    clitic_priorities=await _count(session, "clitic_priority"),
                    mwes=await _count(session, "multiword_expression"),
                    voice_aliases=await _count(session, "voice_alias"),
                    metadata_keys=await _count(session, "lex_metadata"),
                )
    finally:
        await engine.dispose()

    logger.info("seed complete: %s", report)
    return report


__all__ = ["DATA_VERSION", "SeedReport", "seed_database"]
