# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""End-to-end tests for ``tgllfg lex seed``.

Migrates a fresh Postgres testcontainer, runs the YAML→DB seed against
the shipped ``data/tgl/`` tree, and verifies row counts plus
idempotency on a second invocation. The full seed is exercised, not a
fixture — so this is also a regression check that the YAML parses
cleanly through the seed path.
"""

import asyncio
import shutil
from collections.abc import AsyncIterator, Mapping
from pathlib import Path
from typing import Any

import pytest
import pytest_asyncio
import yaml
from alembic import command
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer  # type: ignore[import-untyped]

from tgllfg.lex import aload_morph_data_from_url, build_alembic_config
from tgllfg.lex.import_csv import import_lemmas_csv
from tgllfg.lex.seed import _DEFAULT_DATA_DIR, DATA_VERSION, seed_database
from tgllfg.morph.loader import load_morph_data
from tgllfg.morph.paradigms import MorphData, Root

pytestmark = pytest.mark.postgres


@pytest_asyncio.fixture
async def empty_migrated_engine(
    postgres_container: PostgresContainer,
) -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(postgres_container.get_connection_url(), future=True)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    async with sessionmaker() as session:
        await session.execute(text("DROP SCHEMA public CASCADE"))
        await session.execute(text("CREATE SCHEMA public"))
        await session.execute(text("DROP EXTENSION IF EXISTS pg_trgm"))
        await session.execute(text("DROP EXTENSION IF EXISTS pgcrypto"))
        await session.commit()

    cfg = build_alembic_config(postgres_container.get_connection_url())
    await asyncio.to_thread(command.upgrade, cfg, "head")

    try:
        yield engine
    finally:
        await engine.dispose()


async def test_seed_populates_every_table(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    report = await seed_database(postgres_container.get_connection_url())

    assert report.languages == 1
    assert report.lemmas > 0
    assert report.affixes > 0
    assert report.paradigm_cells > 0
    assert report.sandhi_rules > 0
    assert report.particles > 0
    assert report.pronouns > 0
    assert report.names > 0
    assert report.frames > 0
    assert report.clitic_priorities > 0
    assert report.mwes > 0
    assert report.voice_aliases > 0
    assert report.metadata_keys >= 1

    sessionmaker = async_sessionmaker(empty_migrated_engine, expire_on_commit=False)
    async with sessionmaker() as session:
        result = await session.execute(text("SELECT iso_code, name FROM language"))
        assert result.one() == ("tgl", "Tagalog")

        result = await session.execute(
            text("SELECT value FROM lex_metadata WHERE key = 'data_version'")
        )
        assert result.scalar_one() == DATA_VERSION

        result = await session.execute(
            text(
                "SELECT count(*) FROM lemma JOIN part_of_speech p ON p.id = pos_id "
                "WHERE p.name = 'VERB'"
            )
        )
        assert result.scalar_one() > 0

        # Phase 4 §7.1: voice_alias rows seeded — AF→AV, GF→OV, etc.
        result = await session.execute(
            text(
                "SELECT v.name FROM voice_alias JOIN voice v ON v.id = voice_id "
                "WHERE label = 'AF'"
            )
        )
        assert result.scalar_one() == "AV"
        result = await session.execute(
            text(
                "SELECT v.name, appl FROM voice_alias JOIN voice v ON v.id = voice_id "
                "WHERE label = 'BF'"
            )
        )
        assert result.one() == ("IV", "BEN")


async def test_seed_is_idempotent(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    first = await seed_database(postgres_container.get_connection_url())
    second = await seed_database(postgres_container.get_connection_url())

    assert first.languages == second.languages
    assert first.lemmas == second.lemmas
    assert first.affixes == second.affixes
    assert first.paradigm_cells == second.paradigm_cells
    assert first.sandhi_rules == second.sandhi_rules
    assert first.particles == second.particles
    assert first.pronouns == second.pronouns
    assert first.names == second.names
    assert first.frames == second.frames
    assert first.clitic_priorities == second.clitic_priorities
    assert first.mwes == second.mwes
    assert first.voice_aliases == second.voice_aliases
    assert first.metadata_keys == second.metadata_keys


# *Kain* is a noun too.
_KAIN = (
    "lemma_id = (SELECT id FROM lemma WHERE citation_form = 'kain' "
    "AND pos_id = (SELECT id FROM part_of_speech WHERE name = 'VERB'))"
)


async def test_seed_refreshes_the_gloss(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    """A second seed must overwrite a hand-corrupted gloss."""
    await seed_database(postgres_container.get_connection_url())

    sessionmaker = async_sessionmaker(empty_migrated_engine, expire_on_commit=False)
    async with sessionmaker() as session:
        async with session.begin():
            await session.execute(
                text(f"UPDATE lemma_sense SET gloss = 'CORRUPTED' WHERE {_KAIN}")
            )
        result = await session.execute(
            text(f"SELECT gloss FROM lemma_sense WHERE {_KAIN}")
        )
        assert result.scalar_one() == "CORRUPTED"

    await seed_database(postgres_container.get_connection_url())

    async with sessionmaker() as session:
        result = await session.execute(
            text(f"SELECT gloss FROM lemma_sense WHERE {_KAIN}")
        )
        assert result.scalar_one() == "eat"


def _yaml_with(tmp_path: Path, *verbs: str) -> Path:
    """A copy of the lexicon with extra verbs, all alike."""
    copy = tmp_path / "tgl"
    shutil.copytree(_DEFAULT_DATA_DIR, copy, ignore=shutil.ignore_patterns("references", "exemplars"))
    with (copy / "verbs.yaml").open("a", encoding="utf-8") as fh:
        for verb in verbs:
            fh.write(
                f"\n- citation: {verb}\n  pos: VERB\n  gloss: from the YAML\n"
                "  transitivity: TR\n  affix_class: [mag]\n  sandhi_flags: [d_to_r]\n"
                "  suffix_stem: salit\n  feats: {OLD: YES}\n"
            )
    return copy


async def _import_verbs(url: str, tmp_path: Path, *verbs: str) -> None:
    csv_path = tmp_path / "lemmas.csv"
    csv_path.write_text(
        "citation_form,pos,gloss,transitivity,affix_class\n"
        + "".join(f"{verb},VERB,imported,INTR,um\n" for verb in verbs)
    )
    await import_lemmas_csv(url, csv_path, source_short_name="S", source_full_citation="C")


async def _test_words(url: str) -> dict[str, Root]:
    data = await aload_morph_data_from_url(url)
    return {r.citation: r for r in data.roots if r.citation.endswith("-salita")}


def _imported(verb: str) -> Root:
    return Root(verb, "VERB", "imported", "INTR", ["um"])


async def test_seed_deletes_lemmas_removed_from_the_yaml(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    """A word that left the YAML goes, with its senses. A lemma added
    with ``tgllfg lex import`` stays."""
    url = postgres_container.get_connection_url()
    await seed_database(url, _yaml_with(tmp_path, "dating-salita", "hiram-salita"))
    await _import_verbs(url, tmp_path, "hiram-salita", "bagong-salita")

    await seed_database(url)

    assert await _test_words(url) == {
        verb: _imported(verb) for verb in ("bagong-salita", "hiram-salita")
    }
    async with empty_migrated_engine.connect() as conn:
        senses = await conn.scalar(
            text("SELECT count(*) FROM lemma_sense WHERE feats -> 'OLD' IS NOT NULL")
        )
    assert senses == 0


async def test_seed_deletes_frames_clitics_and_expressions_removed_from_the_yaml(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    url = postgres_container.get_connection_url()
    longer = _yaml_with(tmp_path)
    for file, entry in {
        "lexicon/plain_transitive.yaml": (
            "{lemma: kain, voice: AV, pred: 'OLD <SUBJ>', a_structure: [ACTOR], "
            "gf_defaults: {ACTOR: SUBJ}}"
        ),
        "clitics.yaml": "{surface: lumang-salita, priority: 500}",
        "mwe.yaml": "{surface: lumang salita, pos: NOUN}",
    }.items():
        with (longer / file).open("a", encoding="utf-8") as fh:
            fh.write(f"\n- {entry}\n")

    def counts(data: MorphData) -> list[int]:
        return [len(data.frames), len(data.clitic_priorities), len(data.mwes)]

    shipped = load_morph_data()
    await seed_database(url, longer)
    assert counts(await aload_morph_data_from_url(url)) == [n + 1 for n in counts(shipped)]

    await seed_database(url)
    data = await aload_morph_data_from_url(url)
    assert data.frames == shipped.frames
    assert data.clitic_priorities == shipped.clitic_priorities
    assert data.mwes == shipped.mwes


async def test_seed_replaces_synonyms(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    """In the order of the YAML. A synonym can leave the YAML, alone or
    together with the word that refers to it."""
    url = postgres_container.get_connection_url()
    words = {
        "una-salita": ["tatlo-salita", "dalawa-salita"],
        "dalawa-salita": ["una-salita"],
        "tatlo-salita": [],
    }

    async def seeded(words: dict[str, list[str]], name: str) -> dict[str, list[str]]:
        data_dir = _yaml_with(tmp_path / name)
        with (data_dir / "nouns.yaml").open("a", encoding="utf-8") as fh:
            for word, synonyms in words.items():
                entry = {"citation": word, "pos": "NOUN", "synonyms": synonyms}
                fh.write("\n" + yaml.safe_dump([entry]))
        await seed_database(url, data_dir)
        return {word: root.synonyms for word, root in (await _test_words(url)).items()}

    assert await seeded(words, "all") == words
    fewer = {"una-salita": ["dalawa-salita"], "dalawa-salita": []}
    assert await seeded(fewer, "fewer") == fewer
    assert await seeded({}, "none") == {}


async def test_import_is_intact_after_the_yaml_had_the_word(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    url = postgres_container.get_connection_url()
    await seed_database(url)
    await _import_verbs(url, tmp_path, "hiram-salita")

    await seed_database(url, _yaml_with(tmp_path, "hiram-salita"))
    in_yaml = (await _test_words(url))["hiram-salita"]
    assert (in_yaml.gloss, in_yaml.transitivity, in_yaml.affix_class, in_yaml.suffix_stem) == (
        "from the YAML", "TR", ["mag"], "salit"
    )

    await seed_database(url)
    assert await _test_words(url) == {"hiram-salita": _imported("hiram-salita")}


async def test_import_does_not_change_a_word_of_the_yaml(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    """Neither before nor after the next seeding, for each of its entries.
    The second has other values than the first, and no gloss."""
    url = postgres_container.get_connection_url()
    data_dir = _yaml_with(tmp_path, "hiram-salita")
    with (data_dir / "verbs.yaml").open("a", encoding="utf-8") as fh:
        fh.write("\n- {citation: hiram-salita, pos: VERB, transitivity: INTR, affix_class: [ma]}\n")

    async def entries() -> list[Root]:
        data = await aload_morph_data_from_url(url)
        return [r for r in data.roots if r.citation == "hiram-salita"]

    in_yaml = [r for r in load_morph_data(data_dir).roots if r.citation == "hiram-salita"]
    assert len(in_yaml) == 2
    await seed_database(url, data_dir)
    assert await entries() == in_yaml

    for _ in range(2):
        await _import_verbs(url, tmp_path, "hiram-salita")
        assert await entries() == in_yaml
        await seed_database(url, data_dir)
        assert await entries() == in_yaml

    await seed_database(url)
    assert await entries() == [_imported("hiram-salita")]


async def test_imports_and_removed_words_after_a_migration(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    """Revision 0010 replaces ``lemma.source_ref``, which marked imported
    words. Seeding must still keep those and delete the others that left
    the YAML."""
    url = postgres_container.get_connection_url()
    await seed_database(url, _yaml_with(tmp_path, "dating-salita", "hiram-salita"))
    await _import_verbs(url, tmp_path, "hiram-salita", "bagong-salita")
    cfg = build_alembic_config(url)
    names = "SELECT name, kind, gender, source FROM proper_name WHERE name = 'Bob'"

    await asyncio.to_thread(command.downgrade, cfg, "0009")
    async with empty_migrated_engine.begin() as conn:
        assert (await conn.execute(text(names))).one() == ("Bob", "PERSON", "MALE", "R&C-1990")
        imported = await conn.scalars(
            text("SELECT citation_form FROM lemma WHERE source_ref = 'S' ORDER BY 1")
        )
        assert imported.all() == ["bagong-salita", "hiram-salita"]
        # Nothing required a source to be in the ``source`` table.
        await conn.execute(
            text("UPDATE lemma SET source_ref = 'X' WHERE citation_form = 'bagong-salita'")
        )
    await asyncio.to_thread(command.upgrade, cfg, "head")
    async with empty_migrated_engine.connect() as conn:
        assert (await conn.execute(text(
            "SELECT p.name, k.name, g.name, s.short_name FROM proper_name p "
            "JOIN name_kind k ON k.id = kind_id JOIN gender g ON g.id = gender_id "
            "JOIN source s ON s.id = source_id WHERE p.name = 'Bob'"
        ))).one() == ("Bob", "PERSON", "MALE", "R&C-1990")
    await seed_database(url)

    assert await _test_words(url) == {
        verb: _imported(verb) for verb in ("bagong-salita", "hiram-salita")
    }


async def test_seeded_sources_equal_the_yaml(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    """With their citations, which the parser doesn't read. A source that
    an import added stays."""
    url = postgres_container.get_connection_url()
    await seed_database(url)
    await _import_verbs(url, tmp_path, "bagong-salita")
    await seed_database(url)

    sources = yaml.safe_load((_DEFAULT_DATA_DIR / "sources.yaml").read_text(encoding="utf-8"))
    async with empty_migrated_engine.connect() as conn:
        rows = await conn.execute(text("SELECT short_name, full_citation FROM source"))
        stored = {name: citation for name, citation in rows}
    assert stored.pop("S") == "C"
    assert stored == {s["short_name"]: s["full_citation"] for s in sources}


async def test_seed_rejects_an_unlisted_source(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    data_dir = _yaml_with(tmp_path)
    (data_dir / "sources.yaml").write_text(
        "- {short_name: S, full_citation: C}\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="not in sources.yaml: .*audit-corpus"):
        await seed_database(postgres_container.get_connection_url(), data_dir)


async def test_frames_refer_to_the_word_that_they_are_for(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    """*Gusto* "want" is a particle, and the verb root is "come to like".
    *Pilit* has two verb senses, and the frame is for "force"."""
    await seed_database(postgres_container.get_connection_url())

    async with empty_migrated_engine.connect() as conn:
        senses = await conn.execute(
            text(
                "SELECT DISTINCT l.citation_form, pos.name, s.gloss FROM lex_entry e "
                "JOIN lemma_sense s ON s.id = e.lemma_sense_id JOIN lemma l ON l.id = s.lemma_id "
                "JOIN part_of_speech pos ON pos.id = l.pos_id "
                "WHERE l.citation_form IN ('kain', 'basa', 'payag', 'pilit', 'gusto')"
            )
        )
        particles = await conn.execute(
            text(
                "SELECT DISTINCT p.surface, pos.name FROM lex_entry e "
                "JOIN particle p ON p.id = e.particle_id "
                "JOIN part_of_speech pos ON pos.id = p.pos_id"
            )
        )
    assert {tuple(row) for row in senses} == {
        ("kain", "VERB", "eat"),
        ("basa", "VERB", "read"),
        ("payag", "VERB", "agree"),
        ("pilit", "VERB", "force, compel"),
    }
    assert {tuple(row) for row in particles} == {
        (word, "VERB")
        for word in (
            "akala", "alam", "ayaw", "baka", "dapat", "gusto", "isip", "kailangan",
            "katatapos", "kaya", "maaari", "mukha", "naaalala", "naririnig", "parang",
            "puwede", "tila",
        )
    }


async def test_frames_keep_the_name_and_values_of_their_profile(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    await seed_database(postgres_container.get_connection_url())

    async with empty_migrated_engine.connect() as conn:
        rows = await conn.execute(
            text(
                "SELECT i.name, i.classification FROM lex_entry e "
                "JOIN particle p ON p.id = e.particle_id "
                "JOIN intrinsic_profile i ON i.id = e.intrinsic_profile_id "
                "WHERE p.surface = 'gusto' ORDER BY e.ordering"
            )
        )
        inline = await conn.scalar(
            text(
                "SELECT count(*) FROM lex_entry "
                "WHERE intrinsic_profile_id IS NULL AND intrinsic_classification IS NOT NULL"
            )
        )
        both = await conn.scalar(
            text(
                "SELECT count(*) FROM lex_entry WHERE intrinsic_profile_id IS NOT NULL "
                "AND intrinsic_classification IS NOT NULL"
            )
        )
    assert [tuple(row) for row in rows] == [
        ("PSYCH_CONTROL", {"EXPERIENCER": [False, False], "COMPLEMENT": [None, None]}),
        ("PSYCH_OBJECT", {"EXPERIENCER": [False, False], "THEME": [False, True]}),
    ]
    assert inline > 0
    assert both == 0


@pytest.mark.parametrize(
    ("lemma", "kind"),
    [
        ("wala-salita", "voice: AV"),
        ("wala-salita", "morph_constraints: {CTRL_CLASS: PSYCH}"),
        # The word is a particle, but not one with this feature.
        ("gusto", "morph_constraints: {CTRL_CLASS: WALA}"),
    ],
)
async def test_seed_rejects_a_frame_for_an_unknown_word(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
    lemma: str,
    kind: str,
) -> None:
    data_dir = _yaml_with(tmp_path)
    with (data_dir / "lexicon" / "control.yaml").open("a", encoding="utf-8") as fh:
        fh.write(
            f"\n- lemma: {lemma}\n  {kind}\n  pred: 'X <SUBJ>'\n"
            "  a_structure: [ACTOR]\n  gf_defaults: {ACTOR: SUBJ}\n"
        )

    with pytest.raises(ValueError, match=f"no verb for the argument frame of '{lemma}'"):
        await seed_database(postgres_container.get_connection_url(), data_dir)


async def test_seed_has_room_for_more_words(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    """PostgreSQL allows 32,767 parameters in a statement, so the words
    can't all go into one."""
    verbs = [f"v{i}-salita" for i in range(2000)]
    url = postgres_container.get_connection_url()
    await seed_database(url, _yaml_with(tmp_path, *verbs))
    assert (await _test_words(url)).keys() == set(verbs)


async def test_seed_rejects_a_directory_without_a_lexicon(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    tmp_path: Path,
) -> None:
    url = postgres_container.get_connection_url()
    before = await seed_database(url)
    with pytest.raises(ValueError, match="no roots found"):
        await seed_database(url, tmp_path)
    assert await seed_database(url) == before


async def test_seeded_affixes_and_voice_aliases_equal_the_yaml(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    """The parser doesn't read these two tables, so the comparison in
    ``test_lex_adapter.py`` doesn't cover them."""
    await seed_database(postgres_container.get_connection_url())

    affixes = yaml.safe_load((_DEFAULT_DATA_DIR / "affixes.yaml").read_text(encoding="utf-8"))
    aliases = yaml.safe_load(
        (_DEFAULT_DATA_DIR / "voice_aliases.yaml").read_text(encoding="utf-8")
    )
    async with empty_migrated_engine.connect() as conn:
        affix_rows = (await conn.execute(
            text("SELECT shape, type AS position, features, notes FROM affix ORDER BY affix.position")
        )).mappings().all()
        alias_rows = (await conn.execute(
            text(
                "SELECT label, v.name AS voice, appl, caus, notes "
                "FROM voice_alias JOIN voice v ON v.id = voice_id"
            )
        )).mappings().all()

    def without_blanks(row: Mapping[Any, Any]) -> dict[Any, Any]:
        return {k: v for k, v in row.items() if v not in (None, {})}

    assert affixes and aliases
    assert [without_blanks(r) for r in affix_rows] == [without_blanks(r) for r in affixes]
    # Two dicts are equal whatever the order of their keys.
    assert [list(r["features"]) for r in affix_rows] == [
        list(r.get("features", {})) for r in affixes
    ]
    by_label = {r["label"]: without_blanks(r) for r in alias_rows}
    assert by_label == {r["label"]: without_blanks(r) for r in aliases}


async def test_repeated_values_are_in_tables_of_their_own(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    """Each value once, and everything else refers to it."""
    await seed_database(postgres_container.get_connection_url())

    data = load_morph_data()
    cells = [*data.paradigm_cells, *data.adjective_cells]
    expected = {
        "part_of_speech": {
            *(r.pos for r in data.roots),
            *(p.pos for p in data.particles),
            *(e.pos for e in data.mwes),
            *(c.base_pos for c in cells),
            *(c.pos for c in cells),
        },
        "transitivity": {
            *(c.transitivity for c in data.paradigm_cells),
            *(r.transitivity for r in data.roots),
        },
        "voice": {c.voice for c in data.paradigm_cells} | {f.voice for f in data.frames},
        "aspect": {c.aspect for c in data.paradigm_cells},
        "mood": {c.mood for c in data.paradigm_cells},
        "clitic_class": {p.clitic_class for p in data.particles},
        "affix_class": {
            *(c.affix_class for c in cells),
            *(name for r in data.roots for name in r.affix_class),
            *(name for p in data.particles for name in p.affix_class),
            *(name for p in data.pronouns for name in p.affix_class),
        },
        "sandhi_flag": {flag for r in data.roots for flag in r.sandhi_flags},
    }
    async with empty_migrated_engine.connect() as conn:
        stored = {
            table: sorted(await conn.scalars(text(f"SELECT name FROM {table}")))
            for table in expected
        }
        columns = await conn.execute(
            text(
                "SELECT table_name, column_name FROM information_schema.columns "
                "WHERE table_schema = 'public' AND column_name IN "
                "('pos', 'base_pos', 'transitivity', 'voice', 'aspect', 'mood', "
                "'clitic_class', 'affix_class', 'sandhi_flags', 'morph_overrides')"
            )
        )
    assert stored == {table: sorted(values - {""}) for table, values in expected.items()}
    assert columns.all() == []


async def test_each_entry_of_a_word_has_its_own_morphology(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    """In full, with the lists in order. The word has only what an import
    gives, which is nothing for one that is just in the YAML."""
    await seed_database(postgres_container.get_connection_url())

    async with empty_migrated_engine.connect() as conn:
        senses = await conn.execute(
            text(
                "SELECT t.name, s.suffix_stem, s.redup_syllables, "
                "ARRAY(SELECT a.name FROM lemma_sense_affix_class i "
                "JOIN affix_class a ON a.id = i.affix_class_id "
                "WHERE i.lemma_sense_id = s.id ORDER BY i.position), "
                "ARRAY(SELECT f.name FROM lemma_sense_sandhi_flag i "
                "JOIN sandhi_flag f ON f.id = i.sandhi_flag_id "
                "WHERE i.lemma_sense_id = s.id ORDER BY i.position) "
                "FROM lemma_sense s JOIN lemma l ON l.id = s.lemma_id "
                "JOIN part_of_speech p ON p.id = l.pos_id "
                "LEFT JOIN transitivity t ON t.id = s.transitivity_id "
                "WHERE l.citation_form = 'dilig' AND p.name = 'VERB' ORDER BY s.sense_index"
            )
        )
        rows = [tuple(row) for row in senses]
        of_words = await conn.scalar(
            text(
                "SELECT (SELECT count(*) FROM lemma_affix_class) + (SELECT count(*) "
                "FROM lemma WHERE gloss IS NOT NULL OR transitivity_id IS NOT NULL)"
            )
        )
    entries = [r for r in load_morph_data().roots if (r.citation, r.pos) == ("dilig", "VERB")]
    assert {r.transitivity for r in entries} == {"TR", "INTR"}
    assert rows == [
        (r.transitivity, r.suffix_stem, r.redup_syllables, r.affix_class, r.sandhi_flags)
        for r in entries
    ]
    assert of_words == 0


async def test_seed_populates_paradigm_cell_operations(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> None:
    """Paradigm cells round-trip with their full operation list."""
    await seed_database(postgres_container.get_connection_url())

    sessionmaker = async_sessionmaker(empty_migrated_engine, expire_on_commit=False)
    async with sessionmaker() as session:
        result = await session.execute(
            text(
                "SELECT operations FROM paradigm_cell "
                "JOIN voice v ON v.id = voice_id JOIN aspect a ON a.id = aspect_id "
                "JOIN affix_class c ON c.id = affix_class_id "
                "WHERE v.name = 'AV' AND a.name = 'PFV' AND c.name = 'um'"
            )
        )
        ops = result.scalar_one()
        assert any(op["op"] == "infix" and op["value"] == "um" for op in ops)


async def test_cli_seed_subcommand(
    postgres_container: PostgresContainer,
    empty_migrated_engine: AsyncEngine,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Smoke test the argparse wiring: ``tgllfg lex seed`` end-to-end."""
    from tgllfg.cli import main

    await asyncio.to_thread(
        main, ["lex", "--database-url", postgres_container.get_connection_url(), "seed"]
    )

    out = capsys.readouterr().out
    assert "seeded:" in out
    assert "language=1" in out
    assert "lemma=" in out
    assert "paradigm_cell=" in out
