# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Shared YAML lexicon, and Postgres testcontainer fixtures for the
lexicon backend.

The session-scoped ``postgres_container`` fixture lazily spins a single
Postgres 17 container (one per xdist worker); tests that don't request it (or anything derived
from it) pay no startup cost. ``pg_engine`` and ``pg_session`` are
function-scoped — sharing the engine across pytest-asyncio's per-test
event loops triggers asyncpg ``cannot perform operation: another
operation is in progress`` errors, and the per-test cost of building an
asyncpg pool against an already-running container is negligible
compared to container startup itself.

Tests that need any of these fixtures should also be marked
``@pytest.mark.postgres`` so they can be excluded by tag in environments
without Docker (``pytest -m "not postgres"``).
"""

import asyncio
import functools
import os
from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer  # type: ignore[import-untyped]

from fastapi import FastAPI

from tgllfg.api import create_app
from tgllfg.api.settings import Settings
from tgllfg.lex import build_alembic_config
from tgllfg.lex.loader import BACKEND_ENV
from tgllfg.lex.seed import seed_database
from tgllfg.morph import Analyzer, MorphData, load_morph_data

# --- one YAML lexicon per test process --------------------------------
# Loading the lexicon takes about half a second, and hundreds of tests
# ask for it. The default YAML lexicon and its analyzer are therefore
# loaded once and shared. Loading another directory, or using the
# database backend, works as usual, and so does a direct call of
# ``resolve_morph_data``. Pytest imports this file before the test
# modules, so their ``from tgllfg.morph import load_morph_data`` gets the
# shared version. A test that changes the lexicon needs its own
# ``copy.deepcopy``; ``_shared_lexicon_unchanged`` checks that.
_load_uncached = load_morph_data
_analyzer_uncached = Analyzer.from_default


@functools.cache
def _shared_data() -> MorphData:
    return _load_uncached()


@functools.cache
def _shared_analyzer() -> Analyzer:
    return Analyzer(_shared_data())


def _load_shared(data_dir: Path | None = None) -> MorphData:
    return _shared_data() if data_dir is None else _load_uncached(data_dir)


def _analyzer_shared() -> Analyzer:
    if os.environ.get(BACKEND_ENV, "yaml").lower() == "yaml":
        return _shared_analyzer()
    return _analyzer_uncached()


_patch = pytest.MonkeyPatch()
_patch.setattr("tgllfg.morph.load_morph_data", _load_shared)
_patch.setattr("tgllfg.morph.loader.load_morph_data", _load_shared)
_patch.setattr(Analyzer, "from_default", staticmethod(_analyzer_shared))


@pytest.fixture(scope="session", autouse=True)
def _shared_lexicon_unchanged() -> Iterator[None]:
    """Fail at the end of the run if a test changed the shared lexicon.
    Pytest reports this for the last test that the process ran, which is
    not necessarily the one that changed it."""
    yield
    if _shared_data.cache_info().currsize:
        fresh = _load_uncached()
        advice = (
            "a test in this process (not necessarily this one) changed the "
            "shared lexicon; it must use its own copy.deepcopy"
        )
        assert _shared_data() == fresh, advice
        if _shared_analyzer.cache_info().currsize:
            assert _shared_analyzer()._index == Analyzer(fresh)._index, advice


@pytest.fixture(scope="session")
def postgres_container() -> Iterator[PostgresContainer]:
    container = PostgresContainer("postgres:17-alpine", driver="asyncpg")
    container.start()
    try:
        yield container
    finally:
        container.stop()


@pytest_asyncio.fixture
async def pg_engine(postgres_container: PostgresContainer) -> AsyncIterator[AsyncEngine]:
    url = postgres_container.get_connection_url()
    engine = create_async_engine(url, future=True)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def pg_session(pg_engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    sessionmaker = async_sessionmaker(pg_engine, expire_on_commit=False)
    async with sessionmaker() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def empty_migrated_engine(
    postgres_container: PostgresContainer,
) -> AsyncIterator[AsyncEngine]:
    """A new database with all the tables and no lexicon."""
    url = postgres_container.get_connection_url()
    engine = create_async_engine(url, future=True)
    async with engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE"))
        await conn.execute(text("CREATE SCHEMA public"))
        await conn.execute(text("DROP EXTENSION IF EXISTS pg_trgm"))
        await conn.execute(text("DROP EXTENSION IF EXISTS pgcrypto"))

    await asyncio.to_thread(command.upgrade, build_alembic_config(url), "head")

    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def seeded_engine(
    postgres_container: PostgresContainer, empty_migrated_engine: AsyncEngine
) -> AsyncEngine:
    """A new database with the whole YAML lexicon."""
    await seed_database(postgres_container.get_connection_url())
    return empty_migrated_engine


@pytest.fixture
def api_app() -> FastAPI:
    """A fresh FastAPI app for endpoint tests — anonymous auth + a dummy
    (never-connected) DB URL. Each test adds its own dependency overrides
    before wrapping it in a ``TestClient``; the lifespan still runs
    (warms the grammar, inits the audit-job registry, and cancels
    in-flight audit runs on shutdown). The parse / serializer paths are
    DB-free, so most endpoint tests need no real Postgres.
    """
    return create_app(
        settings=Settings(
            database_url="postgresql+asyncpg://test:test@localhost:5432/test",
            auth_mode="anonymous",
        )
    )


# --- references-corpus skip -------------------------------------------
# The gitignored data/tgl/references/ tree (hand-transcriptions + licensed
# source texts) is absent on a fresh clone / CI. Tests that read it are
# marked ``@pytest.mark.references``; auto-skip them when the tree is
# absent so the suite stays green on CI without losing local coverage.
_REFERENCES_DIR = Path(__file__).resolve().parents[2] / "data" / "tgl" / "references"


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    if _REFERENCES_DIR.is_dir():
        return
    skip_refs = pytest.mark.skip(
        reason="data/tgl/references/ absent (gitignored licensed material; CI / fresh clone)"
    )
    for item in items:
        if "references" in item.keywords:
            item.add_marker(skip_refs)
