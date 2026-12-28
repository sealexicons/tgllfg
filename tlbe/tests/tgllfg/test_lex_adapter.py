# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""LexCache → MorphData equivalence and parser-via-DB end-to-end.

After migrating + seeding a Postgres testcontainer, the
``aload_morph_data_from_url`` path must produce a ``MorphData`` that
equals the YAML-loaded one, entry by entry and in the same order,
and gives the analyzer the same word indexes. Order matters: the last
of two pronoun rows with one spelling wins, parses of an ambiguous
word follow the order of its entries, and the equations of a parse
follow the order of the features. Two dicts are equal whatever the
order of their keys, so the tests compare the ``repr`` of an entry.
"""

import asyncio
import os
import subprocess
import sys
from collections.abc import AsyncIterator
from dataclasses import fields
from itertools import zip_longest
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from testcontainers.community.postgres import PostgresContainer  # type: ignore[import-untyped]

from tgllfg.core.common import CNode
from tgllfg.core.pipeline import parse_text
from tgllfg.lex import (
    aload_morph_data_from_url,
    build_alembic_config,
    build_cache,
    cache_to_morph_data,
)
from tgllfg.lex.import_csv import import_lemmas_csv
from tgllfg.lex.loader import (
    BACKEND_ENV,
    DATABASE_URL_ENV,
    IncompatibleDataVersionError,
    resolve_morph_data,
)
from tgllfg.lex.seed import seed_database
from tgllfg.morph import Analyzer, load_morph_data
from tgllfg.morph.analyzer import generate_form
from tgllfg.morph.paradigms import MorphData
from tgllfg.renderers import render_a, render_c, render_f

pytestmark = pytest.mark.postgres


@pytest_asyncio.fixture
async def seeded_engine(
    postgres_container: PostgresContainer,
) -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(postgres_container.get_connection_url(), future=True)
    async with engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE"))
        await conn.execute(text("CREATE SCHEMA public"))
        await conn.execute(text("DROP EXTENSION IF EXISTS pg_trgm"))
        await conn.execute(text("DROP EXTENSION IF EXISTS pgcrypto"))

    cfg = build_alembic_config(postgres_container.get_connection_url())
    await asyncio.to_thread(command.upgrade, cfg, "head")
    await seed_database(postgres_container.get_connection_url())

    try:
        yield engine
    finally:
        await engine.dispose()


def _assert_same_lexicon(actual: MorphData, expected: MorphData) -> None:
    for f in fields(MorphData):
        pairs = zip_longest(getattr(expected, f.name), getattr(actual, f.name))
        differing = [(e, a) for e, a in pairs if repr(e) != repr(a)]
        assert not differing, f"{f.name}: {len(differing)} differ, first {differing[0]}"


async def test_db_morph_data_equals_yaml_morph_data(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    yaml_data = load_morph_data()
    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())

    for f in fields(MorphData):
        assert getattr(yaml_data, f.name), f"no {f.name} in the YAML: nothing is compared"
    _assert_same_lexicon(db_data, yaml_data)


async def test_db_word_indexes_equal_yaml_word_indexes(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())
    yaml_tables = vars(Analyzer(load_morph_data())._index)
    db_tables = vars(Analyzer(db_data)._index)

    assert yaml_tables.keys() == db_tables.keys()
    for name, expected in yaml_tables.items():
        actual = db_tables[name]
        assert expected, f"no {name} in the YAML index: nothing is compared"
        differing = sorted(
            w
            for w in expected.keys() | actual.keys()
            if repr(expected.get(w)) != repr(actual.get(w))
        )
        assert not differing, f"{name}: {len(differing)} words differ: {differing[:10]}"


def _parses_as_text(sentence: str) -> list[tuple[str, ...]]:
    """Every parse of ``sentence``, with the equations of its c-tree."""

    def equations(node: CNode) -> str:
        return repr((node.label, node.equations, [equations(c) for c in node.children]))

    return [
        (equations(ctree), render_c(ctree), render_f(fstr), render_a(astr))
        for ctree, fstr, astr, _ in parse_text(sentence)
    ]


async def test_both_backends_give_identical_parses(
    postgres_container: PostgresContainer,
    seeded_engine: AsyncEngine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """As text, so that the order of features counts."""
    sentences = [
        "Huwag nakabasa ang bata.",
        "Kumain ang aso ng isda.",
        "Hindi niya binasa ang libro.",
        "Maganda ang bahay ni Juan.",
        "Gusto ko ng isda.",
        "Dapat kumain ang bata.",
        # A multiword expression, and several clitics.
        "Kumain ba na siya ng ice cream?",
    ]
    from_yaml = [_parses_as_text(s) for s in sentences]
    assert all(from_yaml)

    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())
    monkeypatch.setattr("tgllfg.morph.analyzer._default_analyzer", Analyzer(db_data))
    assert [_parses_as_text(s) for s in sentences] == from_yaml


_PARSE_WITHOUT_YAML = """
import sys
import yaml

def no_yaml(*args, **kwargs):
    raise AssertionError("read a YAML file")

yaml.load = no_yaml  # ``safe_load`` calls it

from tgllfg.core.pipeline import parse_text

for sentence in sys.argv[1:]:
    assert parse_text(sentence), sentence
"""


@pytest.mark.parametrize("backend", ["db", "yaml"])
async def test_only_the_yaml_backend_reads_yaml(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine, backend: str
) -> None:
    """The db backend reads none when it is imported, when it loads the
    lexicon, or when it parses (#324). In a new process, because in this
    one the modules are imported and the caches may be full."""
    result = await asyncio.to_thread(
        subprocess.run,
        [
            sys.executable, "-c", _PARSE_WITHOUT_YAML,
            "Kumain ang aso ng isda.", "Kumain ba na siya ng ice cream?",
        ],
        env=os.environ
        | {BACKEND_ENV: backend, DATABASE_URL_ENV: postgres_container.get_connection_url()},
        capture_output=True,
        text=True,
        check=False,
    )
    if backend == "db":
        assert result.returncode == 0, result.stderr
    else:
        assert "read a YAML file" in result.stderr


async def test_db_equals_yaml_after_seeding_twice(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    await seed_database(postgres_container.get_connection_url())

    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())
    _assert_same_lexicon(db_data, load_morph_data())


async def test_listed_name_comes_before_an_imported_noun(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine, tmp_path: Path
) -> None:
    """The parser uses the YAML entry of a word that was also imported."""
    url = postgres_container.get_connection_url()
    csv_path = tmp_path / "lemmas.csv"
    csv_path.write_text(
        "citation_form,pos,gloss,transitivity,affix_class\njuan,NOUN,John,,\n",
        encoding="utf-8",
    )
    await import_lemmas_csv(url, csv_path, source_short_name="S", source_full_citation="C")

    _assert_same_lexicon(await aload_morph_data_from_url(url), load_morph_data())


async def test_upgrading_keeps_the_values_of_every_word(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine, tmp_path: Path
) -> None:
    """Revision 0012 moves values to other tables. Seeding can't restore
    those of an imported word, so none may be lost, in either direction."""
    url = postgres_container.get_connection_url()
    csv_path = tmp_path / "lemmas.csv"
    csv_path.write_text(
        "citation_form,pos,gloss,transitivity,affix_class\n"
        "bagong-salita,VERB,imported,INTR,um;mag\naray,INTJ,ouch,,\nkain,VERB,dine,INTR,ma\n",
        encoding="utf-8",
    )
    await import_lemmas_csv(url, csv_path, source_short_name="S", source_full_citation="C")
    before = await aload_morph_data_from_url(url)
    cfg = build_alembic_config(url)

    await asyncio.to_thread(command.downgrade, cfg, "0011")
    async with seeded_engine.begin() as conn:
        # An older version keeps nothing but the columns of the word.
        kuha = await conn.execute(
            text("SELECT gloss, affix_class, suffix_stem FROM lemma WHERE citation_form = 'kuha'")
        )
        expected = next(r for r in before.roots if r.citation == "kuha")
        assert kuha.one() == (expected.gloss, expected.affix_class, expected.suffix_stem)
        # Seeding wrote only what differs from the word.
        await conn.execute(
            text(
                "UPDATE lemma_sense SET morph_overrides = '{}' FROM lemma "
                "WHERE lemma.id = lemma_id AND sense_index = 0 AND import_source_id IS NULL"
            )
        )
        await conn.execute(
            text("UPDATE lemma_sense SET morph_overrides = morph_overrides - 'suffix_stem' "
                 "WHERE morph_overrides ->> 'suffix_stem' = ''")
        )
    await asyncio.to_thread(command.upgrade, cfg, "head")

    async with AsyncSession(seeded_engine) as session:
        _assert_same_lexicon(cache_to_morph_data(await build_cache(session)), before)
        # What was imported for a word that is in the YAML too.
        imported = await session.execute(
            text(
                "SELECT l.gloss, t.name, a.name FROM lemma l "
                "JOIN transitivity t ON t.id = l.transitivity_id "
                "JOIN lemma_affix_class i ON i.lemma_id = l.id "
                "JOIN affix_class a ON a.id = i.affix_class_id WHERE l.citation_form = 'kain'"
            )
        )
        assert imported.one() == ("dine", "INTR", "ma")
    with pytest.raises(IncompatibleDataVersionError, match="older than"):
        await aload_morph_data_from_url(url)


async def test_upgrading_a_seeded_database(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    """A database seeded before revision 0012 must be seeded again
    before the parser accepts it, and then equals the YAML."""
    url = postgres_container.get_connection_url()
    cfg = build_alembic_config(url)

    await asyncio.to_thread(command.downgrade, cfg, "0011")
    with pytest.raises(IncompatibleDataVersionError, match="lex migrate"):
        await aload_morph_data_from_url(url)

    await asyncio.to_thread(command.downgrade, cfg, "0010")
    with pytest.raises(IncompatibleDataVersionError, match="lex migrate"):
        await aload_morph_data_from_url(url)

    await asyncio.to_thread(command.downgrade, cfg, "0009")
    with pytest.raises(IncompatibleDataVersionError, match="lex migrate"):
        await aload_morph_data_from_url(url)

    await asyncio.to_thread(command.downgrade, cfg, "0008")
    with pytest.raises(IncompatibleDataVersionError, match="lex migrate"):
        await aload_morph_data_from_url(url)

    await asyncio.to_thread(command.downgrade, cfg, "0007")
    async with seeded_engine.connect() as conn:
        # The adjective cells have no meaning in the older schema.
        count = await conn.scalar(text("SELECT count(*) FROM paradigm_cell"))
    assert count == len(load_morph_data().paradigm_cells)
    with pytest.raises(IncompatibleDataVersionError, match="lex migrate"):
        await aload_morph_data_from_url(url)

    await asyncio.to_thread(command.upgrade, cfg, "head")
    with pytest.raises(IncompatibleDataVersionError, match="older than"):
        await aload_morph_data_from_url(url)

    await seed_database(url)
    _assert_same_lexicon(await aload_morph_data_from_url(url), load_morph_data())


async def test_analyzer_off_db_generates_same_kain_paradigm(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    """The classic kain paradigm round-trip must succeed with the
    analyzer constructed from DB-derived MorphData."""
    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())
    yaml_data = load_morph_data()

    kain_db = next(r for r in db_data.roots if r.citation == "kain")
    kain_yaml = next(r for r in yaml_data.roots if r.citation == "kain")

    expected_pairs: list[tuple[str, str, str]] = [
        ("AV", "PFV", "kumain"),
        ("AV", "IPFV", "kumakain"),
        ("AV", "CTPL", "kakain"),
    ]

    def _find(data: object, voice: str, aspect: str, affix: str) -> object:
        for c in data.paradigm_cells:  # type: ignore[attr-defined]
            if c.voice == voice and c.aspect == aspect and c.affix_class == affix:
                return c
        raise AssertionError(f"no cell for {voice}/{aspect}/{affix}")

    for voice, aspect, surface in expected_pairs:
        cell_db = _find(db_data, voice, aspect, "um")
        cell_yaml = _find(yaml_data, voice, aspect, "um")
        assert generate_form(kain_db, cell_db) == surface  # type: ignore[arg-type]
        assert generate_form(kain_yaml, cell_yaml) == surface  # type: ignore[arg-type]


async def test_resolve_morph_data_db_backend(
    postgres_container: PostgresContainer,
    seeded_engine: AsyncEngine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(BACKEND_ENV, "db")
    monkeypatch.setenv(DATABASE_URL_ENV, postgres_container.get_connection_url())

    data = await asyncio.to_thread(resolve_morph_data)
    assert any(r.citation == "kain" for r in data.roots)


async def test_resolve_morph_data_db_requires_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(BACKEND_ENV, "db")
    monkeypatch.delenv(DATABASE_URL_ENV, raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL is unset"):
        await asyncio.to_thread(resolve_morph_data)


async def test_analyzer_from_default_with_db_backend(
    postgres_container: PostgresContainer,
    seeded_engine: AsyncEngine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Analyzer.from_default() honors TGLLFG_LEX_BACKEND=db."""
    monkeypatch.setenv(BACKEND_ENV, "db")
    monkeypatch.setenv(DATABASE_URL_ENV, postgres_container.get_connection_url())

    analyzer = await asyncio.to_thread(Analyzer.from_default)
    from tgllfg.core.common import Token

    analyses = analyzer.analyze_one(Token(surface="kumain", norm="kumain", start=0, end=6))
    assert any("VOICE" in a.feats and a.feats.get("VOICE") == "AV" for a in analyses)


def test_resolve_morph_data_default_is_yaml(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(BACKEND_ENV, raising=False)
    data = resolve_morph_data()
    assert any(r.citation == "kain" for r in data.roots)


async def test_sandhi_flags_round_trip_through_db(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    """The Phase 2C per-root sandhi flags survive YAML → DB → cache →
    adapter → MorphData. Verified via dating's d_to_r flag and the
    surface form it produces."""
    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())

    dating = next(r for r in db_data.roots if r.citation == "dating")
    assert "d_to_r" in dating.sandhi_flags

    cell = next(
        c
        for c in db_data.paradigm_cells
        if c.voice == "AV" and c.aspect == "CTPL" and c.affix_class == "um"
    )
    assert generate_form(dating, cell) == "darating"


def test_cache_to_morph_data_unknown_language_returns_empty() -> None:
    from tgllfg.lex.cache import LexCache

    empty = cache_to_morph_data(LexCache(), iso_code="tgl")
    assert empty.roots == []
    assert empty.paradigm_cells == []


async def test_suffix_stem_round_trips_through_db(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    """A root's irregular ``suffix_stem`` survives YAML → DB → cache →
    adapter → MorphData, and shapes the generated form."""
    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())

    kuha = next(r for r in db_data.roots if r.citation == "kuha")
    assert kuha.suffix_stem == "kun"

    cell = next(
        c
        for c in db_data.paradigm_cells
        if c.voice == "OV" and c.mood == "SOC" and c.affix_class == "in_oblig"
    )
    assert generate_form(kuha, cell) == "kunin"


async def test_redup_syllables_round_trip_through_db(
    postgres_container: PostgresContainer, seeded_engine: AsyncEngine
) -> None:
    db_data = await aload_morph_data_from_url(postgres_container.get_connection_url())

    jogging = next(r for r in db_data.roots if r.citation == "jogging")
    assert jogging.redup_syllables == ["dya", "jo"]

    cell = next(
        c
        for c in db_data.paradigm_cells
        if c.voice == "AV" and c.aspect == "IPFV" and c.affix_class == "mag"
    )
    assert generate_form(jogging, cell) == "nagdyajogging"
