# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""CSV ingestion for additive lemma data with citation tracking.

Where ``seed_database`` loads the project-owned YAML into the
lexicon, ``import_lemmas_csv`` is the path for *external* lemma
data — public-domain wordlists, OCR'd dictionaries, and so on —
where each row carries a citation back to its source. Per plan §6.3
these imports are tracked in the ``source`` table so a lemma's
origin is queryable.

CSV format (one row per lemma; header required):

    citation_form,pos,gloss,transitivity,affix_class

* ``citation_form`` and ``pos`` are required; the (language, form,
  pos) tuple is the natural key used for UPSERT. The file can list it
  only once.
* ``gloss`` is optional; empty strings become NULL.
* ``transitivity`` is optional ("TR" / "INTR" / blank).
* ``affix_class`` is a semicolon-delimited list ("um;mag" → ["um", "mag"]).

The source is supplied at import time, not per row: every row in the
file is attributed to the same ``source.short_name``.
"""

import csv
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple
from uuid import UUID

from sqlalchemy import delete, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from tgllfg.lex import models as m
from tgllfg.lex.seed import (
    _ensure_async_url,
    _insert_lists,
    _is_any_of,
    _lemma_ids,
    _lookup_ids,
)

logger = logging.getLogger(__name__)


@dataclass
class ImportReport:
    """Result of importing a CSV: total rows seen vs. rows that
    actually upserted (counted as INSERT-or-UPDATE)."""

    rows_read: int
    rows_upserted: int
    source_short_name: str


class _Imported(NamedTuple):
    """What the file says about a word."""

    gloss: str
    transitivity: str
    affix_class: list[str]


def _parse_affix_class(value: str) -> list[str]:
    return [s.strip() for s in value.split(";") if s.strip()]


async def import_lemmas_csv(
    database_url: str,
    csv_path: Path,
    *,
    source_short_name: str,
    source_full_citation: str,
    iso_code: str = "tgl",
) -> ImportReport:
    """Idempotent UPSERT of CSV lemmas into the Postgres lexicon.

    The source row is upserted on ``short_name``; lemmas are upserted
    on ``(language_id, citation_form, pos)`` and have their
    ``import_source_id`` set to that row. The parser's entries for a word
    that is also in the YAML stay the same, because they are its senses,
    and an import only writes the lemma.
    """
    rows_read = 0
    rows_upserted = 0

    engine = create_async_engine(_ensure_async_url(database_url), future=True)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with sessionmaker() as session:
            async with session.begin():
                lang_id = await _resolve_language_id(session, iso_code)
                source_id = await _upsert_source(
                    session, source_short_name, source_full_citation
                )

                with csv_path.open(encoding="utf-8", newline="") as fh:
                    reader = csv.DictReader(fh)
                    lemmas: dict[tuple[str, str], _Imported] = {}
                    for row in reader:
                        rows_read += 1
                        citation = (row.get("citation_form") or "").strip()
                        pos = (row.get("pos") or "").strip()
                        if not citation or not pos:
                            raise ValueError(
                                f"{csv_path}:{rows_read + 1}: missing citation_form or pos"
                            )
                        if (citation, pos) in lemmas:
                            raise ValueError(
                                f"{csv_path}:{rows_read + 1}: "
                                f"{citation!r} ({pos}) is listed twice"
                            )
                        lemmas[citation, pos] = _Imported(
                            gloss=(row.get("gloss") or "").strip(),
                            transitivity=(row.get("transitivity") or "").strip(),
                            affix_class=_parse_affix_class(row.get("affix_class") or ""),
                        )

                if lemmas:
                    pos_ids = await _lookup_ids(
                        session, m.PartOfSpeech, (pos for _, pos in lemmas)
                    )
                    transitivity_ids = await _lookup_ids(
                        session, m.Transitivity, (w.transitivity for w in lemmas.values())
                    )
                    lemma_rows = [
                        {
                            "language_id": lang_id,
                            "citation_form": citation,
                            "pos_id": pos_ids[pos],
                            "gloss": word.gloss or None,
                            "transitivity_id": transitivity_ids.get(word.transitivity),
                            "import_source_id": source_id,
                        }
                        for (citation, pos), word in lemmas.items()
                    ]
                    # Apart from the rows, so that they are sent in batches.
                    stmt = pg_insert(m.Lemma)
                    stmt = stmt.on_conflict_do_update(
                        constraint="uq_lemma_lang_form_pos",
                        set_={
                            "gloss": stmt.excluded.gloss,
                            "transitivity_id": stmt.excluded.transitivity_id,
                            "import_source_id": stmt.excluded.import_source_id,
                        },
                    )
                    await session.execute(stmt, lemma_rows)
                    await _replace_affix_classes(
                        session,
                        lang_id,
                        {key: word.affix_class for key, word in lemmas.items()},
                    )
                    rows_upserted = len(lemmas)
    finally:
        await engine.dispose()

    logger.info(
        "imported %d/%d lemmas from %s (source=%s)",
        rows_upserted,
        rows_read,
        csv_path,
        source_short_name,
    )
    return ImportReport(
        rows_read=rows_read,
        rows_upserted=rows_upserted,
        source_short_name=source_short_name,
    )


async def _replace_affix_classes(
    session: AsyncSession, language_id: UUID, affix_classes: dict[tuple[str, str], list[str]]
) -> None:
    """``affix_classes`` has the list of each word in the file. The lists of
    other words stay."""
    lemma_ids = await _lemma_ids(session, language_id)
    ids = await _lookup_ids(
        session, m.AffixClass, (name for names in affix_classes.values() for name in names)
    )
    await session.execute(
        delete(m.LemmaAffixClass).where(
            _is_any_of(m.LemmaAffixClass.lemma_id, [lemma_ids[word] for word in affix_classes])
        )
    )
    await _insert_lists(
        session,
        m.LemmaAffixClass.lemma_id,
        m.LemmaAffixClass.affix_class_id,
        (
            (lemma_ids[word], [ids[name] for name in names])
            for word, names in affix_classes.items()
        ),
    )


async def _resolve_language_id(session: object, iso_code: str) -> UUID:
    result = await session.execute(  # type: ignore[attr-defined]
        text("SELECT id FROM language WHERE iso_code = :i"), {"i": iso_code}
    )
    row = result.one_or_none()
    if row is None:
        raise RuntimeError(
            f"language with iso_code={iso_code!r} not found; run `tgllfg lex seed` first"
        )
    return row[0]


async def _upsert_source(session: object, short_name: str, full_citation: str) -> UUID:
    stmt = (
        pg_insert(m.Source)
        .values(short_name=short_name, full_citation=full_citation)
        .on_conflict_do_update(
            index_elements=["short_name"],
            set_={"full_citation": full_citation},
        )
        .returning(m.Source.id)
    )
    result = await session.execute(stmt)  # type: ignore[attr-defined]
    return result.scalar_one()


__all__ = ["ImportReport", "import_lemmas_csv"]
