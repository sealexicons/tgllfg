# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The proofreading decisions for the audit corpus (#314).

``data/tgl/exemplars/proofreading.jsonl`` records what was decided about
harvested sentences that differ from the printed page. The harvest
script applies it after numbering the sentences, so that a new harvest
gives the same corrected sentences and no locator moves.
"""

import json
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from tgllfg.audit import default_exemplars_dir

_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(_SCRIPTS_DIR))

import harvest_exemplars as he  # type: ignore[import-not-found]  # noqa: E402


def _exemplar(locator: str, text: str, source: str = "book") -> he.Exemplar:
    return he.Exemplar(
        source=source,
        locator=locator,
        text_raw=text,
        text_normalized=text,
        has_gloss=False,
        gloss_en=None,
        marked_ungrammatical=False,
        ocr_quality="clean-ocr",
    )


def _proofread(text: str, **decision: object) -> he.Exemplar:
    entry = {"source": "book", "locator": "p1/sent-1", "was": text, **decision}
    [out] = he.proofread([_exemplar("p1/sent-1", text)], [entry])
    return out


class TestDecisions:
    def test_misread_letters_are_corrected_in_both_texts(self) -> None:
        out = _proofread("Bumlla ka ng sagtng.", raw="Bumili ka ng saging.")
        assert out.text_raw == "Bumili ka ng saging."
        assert out.text_normalized == "Bumili ka ng saging."

    def test_accents_of_the_page_stay_out_of_the_normalized_text(self) -> None:
        out = _proofread("Umabdt ka.", raw="Umabót ka.")
        assert out.text_raw == "Umabót ka."
        assert out.text_normalized == "Umabot ka."

    def test_misprint_of_the_book_stays_in_the_raw_text(self) -> None:
        out = _proofread(
            "Bumlla ka ng saging.",
            raw="Bumila ka ng saging.",
            normalized="Bumili ka ng saging.",
        )
        assert out.text_raw == "Bumila ka ng saging."
        assert out.text_normalized == "Bumili ka ng saging."

    def test_star_that_was_misread_marks_the_sentence(self) -> None:
        out = _proofread('"Nakita ni Pedro siya.', raw="*Nakita ni Pedro siya.")
        assert out.marked_ungrammatical

    def test_line_that_is_no_sentence_is_ignored_with_its_reason(self) -> None:
        out = _proofread("Use may, wala, pero.", omit="a list of words")
        assert out.ignore
        assert out.ignore_reason == "a list of words"
        assert out.text_raw == "Use may, wala, pero."

    def test_doubtful_reading_keeps_its_text_and_gets_the_mark(self) -> None:
        mark = {"doubt": "a misprint?", "reading": None, "page": "Book, p. 7"}
        out = _proofread("Ipapapaliban ito.", curate=mark)
        assert out.text_normalized == "Ipapapaliban ito."
        assert out.curate == mark
        assert not out.ignore

    def test_moved_locator(self) -> None:
        out = _proofread("Linuto ko ang isda.", new_locator="p1/fn-1")
        assert out.locator == "p1/fn-1"
        assert out.text_raw == "Linuto ko ang isda."


class TestMatching:
    def test_other_sentences_are_unchanged(self) -> None:
        before = _exemplar("p1/sent-2", "Kumain siya.")
        assert list(he.proofread([before], [])) == [before]

    def test_same_locator_is_told_apart_by_its_text(self) -> None:
        items = [_exemplar("p1", "Kumatn siya."), _exemplar("p1", "Umalis siya.")]
        entry = {
            "source": "book", "locator": "p1",
            "was": "Kumatn siya.", "raw": "Kumain siya.",
        }
        assert [x.text_raw for x in he.proofread(items, [entry])] == [
            "Kumain siya.", "Umalis siya.",
        ]

    def test_decision_for_a_changed_sentence_is_an_error(self) -> None:
        """A harvest that now reads the line differently must not drop
        the decision silently."""
        entry = {
            "source": "book", "locator": "p1", "was": "Kumatn siya.",
            "raw": "Kumain siya.",
        }
        with pytest.raises(ValueError, match="Kumatn siya"):
            he.proofread([_exemplar("p1", "Kumain siya.")], [entry])

    def test_decision_for_another_source_is_left_alone(self) -> None:
        entry = {"source": "other", "locator": "p1", "was": "X.", "raw": "Y."}
        before = _exemplar("p1", "Kumain siya.")
        assert he.proofread([before], [entry]) == [before]

    def test_two_decisions_for_one_sentence_are_an_error(self) -> None:
        entry = {"source": "book", "locator": "p1", "was": "X.", "raw": "Y."}
        with pytest.raises(ValueError, match="two decisions"):
            he.proofread([_exemplar("p1", "X.")], [entry, {**entry, "raw": "Z."}])

    def test_missing_field_is_an_error(self) -> None:
        with pytest.raises(ValueError, match="was"):
            he.proofread([], [{"source": "book", "locator": "p1", "raw": "Y."}])

    def test_incomplete_curating_mark_is_an_error(self) -> None:
        with pytest.raises(ValueError, match="curate needs"):
            _proofread("Kumain siya.", curate={"doubt": "why?"})

    def test_unknown_field_is_an_error(self) -> None:
        with pytest.raises(ValueError, match="omitt"):
            _proofread("Kumain siya.", omitt="typo")

    def test_entry_without_a_decision_is_an_error(self) -> None:
        with pytest.raises(ValueError, match="no decision"):
            _proofread("Kumain siya.")


def _rows() -> Iterator[dict]:
    for path in sorted(default_exemplars_dir().glob("wave*.jsonl")):
        if "parse-results" not in path.name:
            for line in path.read_text(encoding="utf-8").splitlines():
                yield json.loads(line)


class TestTrackedFiles:
    """The wave files carry the decisions (checked without the books,
    which aren't in git)."""

    def test_every_decision_is_in_the_corpus(self) -> None:
        rows: dict[tuple[str, str], list[dict]] = {}
        for row in _rows():
            rows.setdefault((row["source"], row["locator"]), []).append(row)
        entries = he.load_proofreading()
        assert entries
        for entry in entries:
            key = (entry["source"], entry.get("new_locator") or entry["locator"])
            raw = entry.get("raw") or entry["was"]
            normalized = entry.get("normalized")
            if normalized is None and "raw" in entry:
                normalized = he.normalize_orthography(raw)
            assert any(
                row["text_raw"] == raw
                and row.get("ignore_reason") == entry.get("omit")
                and row.get("curate") == entry.get("curate")
                and normalized in (None, row["text_normalized"])
                for row in rows.get(key, [])
            ), entry

    def test_marks_say_what_is_doubtful_and_where(self) -> None:
        marks = [row["curate"] for row in _rows() if "curate" in row]
        assert marks
        for mark in marks:
            assert set(mark) == {"doubt", "reading", "page"}
            assert mark["doubt"] and mark["page"]
