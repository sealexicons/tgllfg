# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Async repository for lexicon read paths.

A thin wrapper around an :class:`AsyncSession` that exposes the
read methods Phase 3 actually needs: by-iso-code language lookup, full
table scans (small tables), and a couple of indexed surface lookups
that the parser falls back to when the in-memory cache misses.

The repository never returns ORM rows directly — the parser side is
SQLAlchemy-free. Methods either return a built ``LexCache`` (for
startup) or a list of frozen dataclasses (for ad-hoc queries).
"""

from dataclasses import dataclass, fields
from uuid import UUID

from sqlalchemy import Subquery, func, literal, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from tgllfg.lex import cache as c
from tgllfg.lex import models as m


@dataclass(frozen=True)
class LemmaMatch:
    """An entry of a word, or a proper name, found by a fuzzy search, plus
    its pg_trgm similarity score. ``id`` is the lemma's or the name's, so
    the entries of one word share it."""

    id: UUID
    language_id: UUID
    citation_form: str
    pos: str
    gloss: str | None
    score: float


def _matches(query: str) -> Subquery:
    """The words and proper names similar to ``query``: the columns of
    :class:`LemmaMatch`, and ``sense_index`` for the order of a word's
    entries. A word that was only imported has no senses, and gets one row
    with the lemma's own gloss. A name is a noun, as it is for the parser."""
    return union_all(
        select(
            m.Lemma.id,
            m.Lemma.language_id,
            m.Lemma.citation_form,
            m.Lemma.pos,
            func.coalesce(m.LemmaSense.gloss, m.Lemma.gloss).label("gloss"),
            func.similarity(m.Lemma.citation_form, query).label("score"),
            func.coalesce(m.LemmaSense.sense_index, 0).label("sense_index"),
        )
        .outerjoin(m.LemmaSense, m.LemmaSense.lemma_id == m.Lemma.id)
        .where(m.Lemma.citation_form.op("%")(query)),
        select(
            m.ProperName.id,
            m.ProperName.language_id,
            m.ProperName.name,
            literal("NOUN"),
            func.coalesce(m.ProperName.gloss, m.ProperName.name),
            func.similarity(m.ProperName.name, query),
            literal(0),
        ).where(m.ProperName.name.op("%")(query)),
    ).subquery()


class AsyncLexRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_language_by_iso(self, iso_code: str) -> c.LanguageEntry | None:
        row = (
            await self._session.scalars(select(m.Language).where(m.Language.iso_code == iso_code))
        ).one_or_none()
        if row is None:
            return None
        return c.LanguageEntry(id=row.id, iso_code=row.iso_code, name=row.name, notes=row.notes)

    async def find_particles_by_surface(self, surface: str) -> list[c.ParticleEntry]:
        rows = (
            await self._session.scalars(select(m.Particle).where(m.Particle.surface == surface))
        ).all()
        return [c.particle_entry(r) for r in rows]

    async def find_pronouns_by_surface(self, surface: str) -> list[c.PronounEntry]:
        rows = (
            await self._session.scalars(select(m.Pronoun).where(m.Pronoun.surface == surface))
        ).all()
        return [c.pronoun_entry(r) for r in rows]

    async def get_metadata(self, key: str) -> str | None:
        row = (
            await self._session.scalars(
                select(m.LexMetadata).where(m.LexMetadata.key == key)
            )
        ).one_or_none()
        return None if row is None else row.value

    async def search_lemmas(
        self, query: str, *, limit: int | None = None, offset: int | None = None
    ) -> list[LemmaMatch]:
        """Fuzzy-match ``query`` against lemma citation forms and proper
        names via pg_trgm similarity (their GIN trgm indexes), best score
        first, with one match for each entry of a word. ``limit`` /
        ``offset`` are optional: omit ``limit`` to return every match above
        pg_trgm's threshold, and omit ``offset`` to start from the top. Pair
        with :meth:`count_lemma_matches` for a paginated envelope."""
        found = _matches(query)
        stmt = select(*(found.c[f.name] for f in fields(LemmaMatch))).order_by(
            found.c.score.desc(), found.c.citation_form, found.c.id, found.c.sense_index
        )
        if offset is not None:
            stmt = stmt.offset(offset)
        if limit is not None:
            stmt = stmt.limit(limit)
        rows = (await self._session.execute(stmt)).mappings().all()
        return [LemmaMatch(**row) for row in rows]

    async def count_lemma_matches(self, query: str) -> int:
        """Total entries and proper names matching ``query`` above the pg_trgm
        threshold — the unpaginated count behind :meth:`search_lemmas`."""
        stmt = select(func.count()).select_from(_matches(query))
        return int((await self._session.execute(stmt)).scalar_one())

    async def build_cache(self) -> c.LexCache:
        return await c.build_cache(self._session)


__all__ = ["AsyncLexRepository", "LemmaMatch"]
