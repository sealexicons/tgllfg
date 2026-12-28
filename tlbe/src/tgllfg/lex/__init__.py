# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Postgres-backed lexicon backend (plan §6).

Phase 3 module hosting the SQLAlchemy models, async repository,
in-memory cache view, and Alembic migration helpers. This file holds
re-exports only; implementation lives in sibling modules.
"""

from tgllfg.lex.cache import (
    AffixEntry,
    CliticPriorityEntry,
    LanguageEntry,
    LemmaEntry,
    LemmaSenseEntry,
    LexCache,
    LexEntryRow,
    MultiwordExpressionEntry,
    ParadigmCellEntry,
    ParadigmEntry,
    ParadigmSlotEntry,
    ParticleEntry,
    PronounEntry,
    ProperNameEntry,
    SandhiRuleEntry,
    SourceEntry,
    VoiceAliasEntry,
    build_cache,
)
from tgllfg.lex.adapter import cache_to_morph_data
from tgllfg.lex.loader import (
    aload_morph_data_from_url,
    load_morph_data_from_url,
    resolve_morph_data,
)
from tgllfg.lex.migrations import build_alembic_config
from tgllfg.lex.repo import AsyncLexRepository, LemmaMatch

__all__ = [
    "AffixEntry",
    "AsyncLexRepository",
    "CliticPriorityEntry",
    "LanguageEntry",
    "LemmaEntry",
    "LemmaMatch",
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
    "aload_morph_data_from_url",
    "build_alembic_config",
    "build_cache",
    "cache_to_morph_data",
    "load_morph_data_from_url",
    "resolve_morph_data",
]
