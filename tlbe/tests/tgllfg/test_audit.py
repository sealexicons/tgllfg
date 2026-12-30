# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Phase 12.F — the ``tgllfg audit`` corpus-audit package + CLI.

Fast, parser-free coverage of the audit data layer (classify / baseline
roundtrip / diff / fingerprint disambiguation), the run plumbing (via a
stub parser, ``--workers 1`` in-process), the wave filter used by the
sharded CI gate, the CLI argument surface, and the checked-in baseline
artifact's well-formedness.
"""

import json
from pathlib import Path

import pytest

from tgllfg.audit import (
    Record,
    classify_change,
    default_baseline_path,
    diff_run,
    format_diff,
    format_summary,
    load_baseline,
    load_curating,
    load_results_dir,
    load_tasks,
    run_audit,
    text_fingerprint,
    write_baseline,
    write_results,
)
from tgllfg.audit import common as audit_common
from tgllfg.cli.main import _build_parser, main

S1 = "parse-success-1"
SN = "parse-success-N"
ZF = "zero-parse-fragment"
ZN = "zero-parse-no-fragment"


def _by_wave(*records: tuple) -> dict[str, list[Record]]:
    d: dict[str, list[Record]] = {}
    for r in records:
        d.setdefault(r[0], []).append(Record(*r))
    return d


class _StubResult:
    def __init__(self, parses: list, fragments: list) -> None:
        self.parses = parses
        self.fragments = fragments


def _stub_parse(text: str, n_best: int = 2) -> _StubResult:
    """Deterministic bucketing by text marker (no real parser)."""
    parse: tuple = (None, None, None, [])
    if "@N" in text:
        return _StubResult([parse, parse], [])
    if "@1" in text:
        return _StubResult([parse], [])
    if "@frag" in text:
        return _StubResult([], [object()])
    return _StubResult([], [])


class TestClassifyChange:
    def test_regression(self) -> None:
        assert classify_change(S1, ZF) == "REGRESSION"
        assert classify_change(SN, ZN) == "REGRESSION"

    def test_improvement(self) -> None:
        assert classify_change(ZF, S1) == "IMPROVEMENT"

    def test_shift(self) -> None:
        assert classify_change(S1, SN) == f"SHIFT-{S1}->{SN}"

    def test_zpf_shift(self) -> None:
        assert classify_change(ZN, ZF).startswith("ZPF-SHIFT-")

    def test_same(self) -> None:
        assert classify_change(S1, S1) == "SAME"
        assert classify_change(ZF, ZF) == "SAME"


class TestTextFingerprint:
    def test_stable(self) -> None:
        assert text_fingerprint("Mabait ka.") == text_fingerprint("Mabait ka.")

    def test_distinct(self) -> None:
        assert text_fingerprint("a") != text_fingerprint("b")

    def test_text_free(self) -> None:
        fp = text_fingerprint("Mabait na mabait ka.")
        assert len(fp) == 12
        assert all(c in "0123456789abcdef" for c in fp)
        assert "mabait" not in fp.lower()


class TestBaselineRoundtrip:
    def test_roundtrip(self, tmp_path) -> None:
        bw = _by_wave(
            ("w1", "src", "loc1", S1, "t1"),
            ("w1", "src", "loc2", ZF, "t2"),
        )
        p = tmp_path / "base.jsonl"
        assert write_baseline(bw, p) == 2
        base = load_baseline(p)
        assert base[("src", "loc1", text_fingerprint("t1"))] == S1
        assert base[("src", "loc2", text_fingerprint("t2"))] == ZF

    def test_colliding_locator_kept_distinct(self, tmp_path) -> None:
        # The wave4-kroeger1991 case: one locator, two distinct texts.
        bw = _by_wave(
            ("w4", "k91", "p126/25a", S1, "Mabait na mabait ka."),
            ("w4", "k91", "p126/25a", SN, "Linutu at kinain ko ang isda."),
        )
        p = tmp_path / "base.jsonl"
        assert write_baseline(bw, p) == 2
        base = load_baseline(p)
        assert len(base) == 2
        diff = diff_run(base, bw)
        assert not any(
            [diff.regressions, diff.improvements, diff.shifts, diff.new, diff.removed]
        )

    def test_text_free_artifact(self, tmp_path) -> None:
        bw = _by_wave(("w1", "src", "loc1", S1, "SECRET licensed text"))
        p = tmp_path / "base.jsonl"
        write_baseline(bw, p)
        assert "SECRET" not in p.read_text()
        row = json.loads(p.read_text().splitlines()[0])
        assert set(row) == {"wave", "source", "locator", "text_sha", "bucket"}


class TestDiffRun:
    def _baseline(self, tmp_path):
        bw = _by_wave(
            ("w1", "s", "a", S1, "ta"),
            ("w1", "s", "b", ZF, "tb"),
            ("w1", "s", "c", S1, "tc"),
        )
        p = tmp_path / "base.jsonl"
        write_baseline(bw, p)
        return load_baseline(p)

    def test_clean(self, tmp_path) -> None:
        base = self._baseline(tmp_path)
        cur = _by_wave(
            ("w1", "s", "a", S1, "ta"),
            ("w1", "s", "b", ZF, "tb"),
            ("w1", "s", "c", S1, "tc"),
        )
        d = diff_run(base, cur)
        assert not any([d.regressions, d.improvements, d.shifts, d.new, d.removed])
        assert not d.has_regressions

    def test_detects_all_change_kinds(self, tmp_path) -> None:
        base = self._baseline(tmp_path)
        cur = _by_wave(
            ("w1", "s", "a", ZN, "ta"),  # regression
            ("w1", "s", "b", S1, "tb"),  # improvement
            # c removed
            ("w1", "s", "d", S1, "td"),  # new
        )
        d = diff_run(base, cur)
        assert [e.locator for e in d.regressions] == ["a"]
        assert [e.locator for e in d.improvements] == ["b"]
        assert [e.locator for e in d.new] == ["d"]
        assert [e.locator for e in d.removed] == ["c"]
        assert d.has_regressions

    def test_edited_text_is_removed_plus_new(self, tmp_path) -> None:
        # Editing an exemplar's text (same locator) reads as removed+new,
        # not a silent shift — the fingerprint changed.
        base = self._baseline(tmp_path)
        cur = _by_wave(
            ("w1", "s", "a", S1, "ta-EDITED"),
            ("w1", "s", "b", ZF, "tb"),
            ("w1", "s", "c", S1, "tc"),
        )
        d = diff_run(base, cur)
        assert [e.locator for e in d.new] == ["a"]
        assert [e.locator for e in d.removed] == ["a"]
        assert not d.regressions

    def test_format_diff_reports_counts(self, tmp_path) -> None:
        base = self._baseline(tmp_path)
        cur = _by_wave(("w1", "s", "a", ZN, "ta"))
        out = format_diff(diff_run(base, cur))
        assert "REGRESSIONS=1" in out


class TestWaveFilter:
    def test_load_baseline_waves_filter(self, tmp_path) -> None:
        bw = _by_wave(
            ("w1", "s", "a", S1, "ta"),
            ("w2", "s", "b", S1, "tb"),
        )
        p = tmp_path / "base.jsonl"
        write_baseline(bw, p)
        only_w1 = load_baseline(p, waves={"w1"})
        assert ("s", "a", text_fingerprint("ta")) in only_w1
        assert ("s", "b", text_fingerprint("tb")) not in only_w1

    def test_shard_diff_no_spurious_removed(self, tmp_path) -> None:
        # A shard runs only w1; diffing its waves against the w1-filtered
        # baseline must not flag w2 exemplars as REMOVED.
        bw = _by_wave(
            ("w1", "s", "a", S1, "ta"),
            ("w2", "s", "b", S1, "tb"),
        )
        p = tmp_path / "base.jsonl"
        write_baseline(bw, p)
        shard_base = load_baseline(p, waves={"w1"})
        shard_cur = _by_wave(("w1", "s", "a", S1, "ta"))
        d = diff_run(shard_base, shard_cur)
        assert not any([d.regressions, d.improvements, d.shifts, d.new, d.removed])


class TestRunAudit:
    def _corpus(self, tmp_path):
        d = tmp_path / "exemplars"
        d.mkdir()
        rows = [
            {"source": "s", "locator": "1", "text": "x @1"},
            {"source": "s", "locator": "2", "text": "x @N"},
            {"source": "s", "locator": "3", "text": "x @frag"},
            {"source": "s", "locator": "4", "text": "x none"},
            {"source": "s", "locator": "5", "text": "y", "marked_ungrammatical": True},
            {"source": "s", "locator": "6", "text": ""},
        ]
        with (d / "wave1-exemplars.jsonl").open("w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        return d

    def test_load_tasks_filters(self, tmp_path) -> None:
        d = self._corpus(tmp_path)
        tasks = load_tasks(d, wave_filter={"wave1-exemplars"})
        assert {t[2] for t in tasks} == {"1", "2", "3", "4"}

    def test_run_buckets(self, tmp_path, monkeypatch) -> None:
        d = self._corpus(tmp_path)
        monkeypatch.setattr(audit_common, "_PARSE_FN", _stub_parse)
        run = run_audit(exemplars_dir=d, waves=["wave1-exemplars"], workers=1)
        buckets = {r[2]: r[3] for r in run.by_wave["wave1-exemplars"]}
        assert buckets == {"1": S1, "2": SN, "3": ZF, "4": ZN}
        assert run.n_workers == 1
        assert run.n_tasks == 4

    def test_write_then_load_results(self, tmp_path, monkeypatch) -> None:
        d = self._corpus(tmp_path)
        monkeypatch.setattr(audit_common, "_PARSE_FN", _stub_parse)
        run = run_audit(exemplars_dir=d, waves=["wave1-exemplars"], workers=1)
        write_results(run.by_wave, exemplars_dir=d)
        reloaded = load_results_dir(exemplars_dir=d)
        assert {r[2]: r[3] for r in reloaded["wave1-exemplars"]} == {
            "1": S1,
            "2": SN,
            "3": ZF,
            "4": ZN,
        }


class TestCliParser:
    def test_audit_subcommands_parse(self) -> None:
        p = _build_parser()
        ns = p.parse_args(["audit", "run", "--waves", "w1", "--workers", "2"])
        assert ns.cmd == "audit"
        assert ns.audit_cmd == "run"
        assert ns.waves == "w1"
        assert ns.workers == 2
        ns = p.parse_args(["audit", "diff", "--run", "--baseline", "/b.jsonl"])
        assert ns.audit_cmd == "diff"
        assert ns.run is True
        assert ns.baseline == "/b.jsonl"
        ns = p.parse_args(["audit", "baseline", "--output", "/o.jsonl"])
        assert ns.audit_cmd == "baseline"
        assert ns.output == "/o.jsonl"

    def test_audit_requires_subcommand(self) -> None:
        p = _build_parser()
        with pytest.raises(SystemExit):
            p.parse_args(["audit"])


class TestBaselineArtifact:
    def test_committed_baseline_well_formed(self) -> None:
        p = default_baseline_path()
        assert p.exists(), f"missing committed baseline: {p}"
        rows = [
            json.loads(line) for line in p.read_text().splitlines() if line.strip()
        ]
        assert rows, "baseline is empty"
        for row in rows[:100]:
            assert set(row) >= {"wave", "source", "locator", "text_sha", "bucket"}
            assert len(row["text_sha"]) == 12


# --- sentences marked as needing curating (#314) ------------------------


def _write_curating_corpus(tmp_path: Path) -> None:
    mark = {"doubt": "ab or ob?", "reading": "Guess.", "page": "Book, p. 7"}
    rows = [
        {"source": "s", "locator": "l1", "text_normalized": "good @1"},
        {"source": "s", "locator": "l2", "text_normalized": "odd @1", "curate": mark},
        {"source": "s", "locator": "l3", "text_normalized": "odd", "curate": mark},
        {
            "source": "s", "locator": "l4", "text_normalized": "gone",
            "curate": mark, "ignore": True,
        },
    ]
    (tmp_path / "wave3-so1972.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in rows)
    )


def test_curating_sentences_stay_in_the_audit(tmp_path: Path) -> None:
    _write_curating_corpus(tmp_path)
    assert [t[2] for t in load_tasks(tmp_path)] == ["l1", "l2", "l3"]


def test_load_curating_lists_the_marked_sentences(tmp_path: Path) -> None:
    _write_curating_corpus(tmp_path)
    [first, second] = load_curating(tmp_path)
    assert (first.wave, first.locator, first.text) == (
        "wave3-so1972", "l2", "odd @1",
    )
    assert (first.doubt, first.reading, first.page) == (
        "ab or ob?", "Guess.", "Book, p. 7",
    )
    assert second.locator == "l3"
    assert load_curating(tmp_path, {"wave2-rc1990"}) == []


def test_summary_counts_curating_sentences_per_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_curating_corpus(tmp_path)
    monkeypatch.setattr(audit_common, "_PARSE_FN", _stub_parse)
    run = run_audit(exemplars_dir=tmp_path, workers=1)
    [line] = [ln for ln in format_summary(run).splitlines() if "so1972" in ln]
    assert "2/   3" in line
    assert "needs curating=1/2" in line


def test_cli_lists_curating_sentences(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_curating_corpus(tmp_path)
    main(["audit", "curating", "--exemplars-dir", str(tmp_path)])
    out = capsys.readouterr().out
    assert "wave3-so1972" in out
    assert "odd @1" in out
    assert "ab or ob?" in out
    assert "Guess." in out
    assert "Book, p. 7" in out
    assert "2 sentences need curating" in out


# --- strict coverage, and sentences whose words are all known (#336) -----


def _write_corpus_with_unknown_words(tmp_path: Path) -> None:
    texts = [
        "Kumain ang bata.",
        "Kumain ang bata blorpe.",
        "Kumain blorpe ang bata: umalis drimpo si Ben.",
        "Ng ang blorpe ng sa.",
        "Ng ang ng sa.",
    ]
    (tmp_path / "wave3-so1972.jsonl").write_text(
        "".join(
            json.dumps({"source": "s", "locator": f"l{i}", "text": t}) + "\n"
            for i, t in enumerate(texts, 1)
        )
    )


def test_run_records_the_unknown_words_with_and_without_a_parse(tmp_path: Path) -> None:
    _write_corpus_with_unknown_words(tmp_path)
    run = run_audit(exemplars_dir=tmp_path, workers=1)
    assert [(r.locator, r.unknown) for r in run.by_wave["wave3-so1972"]] == [
        ("l1", ()),
        ("l2", ("blorpe",)),
        ("l3", ("blorpe", "drimpo")),
        ("l4", ("blorpe",)),
        ("l5", ()),
    ]
    write_results(run.by_wave, exemplars_dir=tmp_path)
    assert load_results_dir(exemplars_dir=tmp_path) == run.by_wave


def test_summary_gives_strict_coverage_next_to_the_present_figure(
    tmp_path: Path,
) -> None:
    _write_corpus_with_unknown_words(tmp_path)
    lines = format_summary(run_audit(exemplars_dir=tmp_path, workers=1)).splitlines()
    [source] = [ln for ln in lines if "so1972" in ln and "timeout" in ln]
    assert "3/   5 (60.00%)" in source
    assert "strict=1" in source
    assert "words known=2" in source
    [total] = [ln for ln in lines if "XWAVE TOTAL" in ln]
    [strict] = [ln for ln in lines if "STRICT TOTAL" in ln]
    [known] = [ln for ln in lines if "ALL WORDS KNOWN" in ln]
    assert "3/   5 (60.00%)" in total
    assert "1/   5 (20.00%)" in strict
    assert "2/   5 (40.00%)" in known
    assert "  parsed with an unknown word left out: 2" in lines
    assert "    wave3-so1972 l2: blorpe" in lines
    assert "    wave3-so1972 l3: blorpe, drimpo" in lines


def test_the_baseline_does_not_store_words(tmp_path: Path) -> None:
    out = tmp_path / "base.jsonl"
    write_baseline(_by_wave(("w1", "s", "a", S1, "ta", ("blorpe",))), out)
    assert "blorpe" not in out.read_text()
