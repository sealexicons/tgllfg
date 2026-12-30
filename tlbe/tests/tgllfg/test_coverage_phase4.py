# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Phase 4 §7.10: coverage benchmark harness.

Drives the corpus under
``tests/tgllfg/data/coverage_corpus.yaml`` (edited by hand;
``scripts/generate_coverage_corpus.py`` is out of date) through
:func:`parse_text_with_fragments` and asserts each sentence's
expected outcome:

* ``parse``    — at least one complete parse.
* ``fragment`` — no complete parse, but at least one fragment.
* ``fail``     — no parse and no fragment (intentionally
  out-of-scope construction or an unrecoverable failure mode).

The aggregate stats (per-construction full-parse rate) are
captured by :func:`test_coverage_summary` and rendered into
``docs/coverage.md`` by the user when re-running the benchmark.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

import pytest
import yaml

from tgllfg.core.pipeline import (
    ParseResult,
    parse_text_with_fragments,
)

from .fstructures import empty_features

_CORPUS_PATH = (
    Path(__file__).resolve().parent / "data" / "coverage_corpus.yaml"
)


def _load_corpus() -> list[dict]:
    with _CORPUS_PATH.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh) or []


_CORPUS = _load_corpus()


def _classify(result: ParseResult) -> str:
    """Classify the outcome as ``parse`` / ``fragment`` / ``fail``."""
    if result.parses:
        return "parse"
    if result.fragments:
        return "fragment"
    return "fail"


# === Per-sentence assertion ================================================
#
# Parametrize over the corpus. Each test asserts that the actual
# outcome matches the ``expected`` tag. Sentences tagged with
# ``parse`` must produce at least one complete parse; ``fragment``
# must produce at least one fragment with no complete parse;
# ``fail`` must produce neither (intentional out-of-scope).


@pytest.mark.parametrize(
    "entry",
    _CORPUS,
    ids=[f"{i}-{e['text'][:40]}" for i, e in enumerate(_CORPUS)],
)
def test_corpus_sentence(entry: dict) -> None:
    text = entry["text"]
    expected = entry["expected"]
    result = parse_text_with_fragments(text)
    actual = _classify(result)
    if actual != expected:
        # Soft-fail: report mismatch but allow corpus to evolve.
        # Phase 4 §7.10 target is ~80% full-parse rate, not 100%
        # exact match. Use ``pytest --no-cov tests/tgllfg/test_coverage_phase4.py
        # -v`` to see all mismatches when iterating on the corpus.
        pytest.fail(
            f"{text!r}: expected={expected}, actual={actual} "
            f"(construction: {entry.get('construction', '?')})"
        )
    # An f-structure lists only features that have a value (#267).
    if result.parses:
        assert empty_features(result.parses[0][1]) == set()


# === Aggregate coverage report =============================================


def test_coverage_summary(tmp_path: Path) -> None:
    """Aggregate per-section corpus stats from ``expected`` tags
    and assert the parse-tagged rate floor. Writes a summary JSON
    that feeds the human-readable ``docs/coverage.md`` (regenerated
    by the user, not by tests).

    Phase 5n.B Commit 11.5: previously this test re-classified
    every corpus entry by re-running the parser (~77s on a single
    xdist worker — the singular bottleneck of test-fast wall time).
    The duplicate parsing was redundant: ``test_corpus_sentence``
    runs ``_classify`` on every entry and hard-fails when
    ``actual != expected``. When the suite is passing end-to-end,
    summing ``actual`` outcomes is identical to summing ``expected``
    tags. We now aggregate from tags directly (<0.1s) and rely on
    ``test_corpus_sentence`` for per-entry parser-behavior
    verification."""
    by_construction: dict[str, Counter[str]] = defaultdict(Counter)
    total = Counter[str]()
    for entry in _CORPUS:
        construction = entry.get("construction", "?")
        # Strip the prefix-before-colon to get the §7.x section.
        section = construction.split(":", 1)[0]
        by_construction[section][entry["expected"]] += 1
        total[entry["expected"]] += 1

    summary = {
        "total_sentences": len(_CORPUS),
        "outcomes": dict(total),
        "by_section": {
            section: dict(counter)
            for section, counter in sorted(by_construction.items())
        },
    }
    out = tmp_path / "coverage_summary.json"
    out.write_text(json.dumps(summary, indent=2, sort_keys=True))

    # Phase 4 §7.10 deliverable: ~80% full-parse rate. Per-entry
    # actual==expected is guaranteed by ``test_corpus_sentence``,
    # so this floor on tag counts is equivalent to a floor on
    # actual parse rate when the suite passes.
    parse_count = total.get("parse", 0)
    parse_rate = parse_count / len(_CORPUS) if _CORPUS else 0.0
    assert parse_rate >= 0.7, (
        f"Coverage parse-tagged rate {parse_rate:.1%} below 70% floor; "
        f"summary={summary}"
    )


# === Smoke check the corpus loads ==========================================


def test_corpus_nonempty() -> None:
    assert len(_CORPUS) >= 500, f"corpus has {len(_CORPUS)} sentences (< 500)"


def test_corpus_entries_well_formed() -> None:
    """Every entry has ``text``, ``construction``, ``expected``."""
    for i, entry in enumerate(_CORPUS):
        assert "text" in entry, f"entry {i} missing text"
        assert "construction" in entry, f"entry {i} missing construction"
        assert "expected" in entry, f"entry {i} missing expected"
        assert entry["expected"] in ("parse", "fragment", "fail"), (
            f"entry {i} bad expected={entry['expected']!r}"
        )
