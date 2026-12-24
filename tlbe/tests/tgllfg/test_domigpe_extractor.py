# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Harvest of the wave-6 source, Domigpe & Domingo 2012.

*Elementary Tagalog Workbook* (Tuttle) mixes usable Tagalog with
exercises whose sentences are incomplete or deliberately wrong, so most
of these tests check what the extractor leaves out.
"""

import sys
from pathlib import Path

import pytest

_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

import harvest_exemplars as he  # type: ignore[import-not-found]  # noqa: E402


def _texts(*pages: tuple[int, str]) -> list[str]:
    return [ex.text_raw for ex in he._domigpe_extract(iter(pages))]


BODY = 12
KEY = he._DOMIGPE_KEY_PAGE


class TestExercisePages:
    def test_reading_text_is_kept_without_speaker_names(self) -> None:
        page = (
            "Working on Reading\n"
            "Read the text below and answer the questions in English.\n"
            "Justin: Magandang hapon, Kim.\n"
            "Kim: Guro ako ngayon sa elementarya.\n"
        )
        assert _texts((BODY, page)) == [
            "Magandang hapon, Kim.",
            "Guro ako ngayon sa elementarya.",
        ]

    @pytest.mark.parametrize(
        "instruction",
        [
            "Some of the sentences below are ungrammatical. Find the errors.",
            "Fill in the blanks with the appropriate adverb.",
            "Complete the sentences by circling the correct word.",
            "Form sentences using the words and phrases below.",
        ],
    )
    def test_incomplete_or_wrong_sentences_are_left_out(
        self, instruction: str
    ) -> None:
        page = f"{instruction}\n1. Mananayaw ang mga Ryan at Daniel.\n"
        assert _texts((BODY, page)) == []

    def test_exclusion_lasts_until_the_next_instruction(self) -> None:
        first = "Editing\nFind the errors.\n1. Artista ang Mike.\n"
        second = (
            "2. Si lalaki ang alkalde.\n"
            "Answer the following questions.\n"
            "1. Nasaan ang titser mo?\n"
        )
        assert _texts((BODY, first), (BODY + 1, second)) == [
            "Nasaan ang titser mo?"
        ]


class TestAnswerKey:
    def test_numbered_answers_split_across_lines(self) -> None:
        page = "1. Sino si Lea? 2. Si Lea ba\nang guro? 3. Sino po sila?\n"
        assert _texts((KEY, page)) == [
            "Sino si Lea?",
            "Si Lea ba ang guro?",
            "Sino po sila?",
        ]

    def test_alternative_answers_are_separate(self) -> None:
        page = (
            "1. Umuuwi siya nang alas nuwebe./ Alas nuwebe siya umuuwi.\n"
            "2. Ang titser si Lea. or Si Lea ang titser.\n"
        )
        assert _texts((KEY, page)) == [
            "Umuuwi siya nang alas nuwebe.",
            "Alas nuwebe siya umuuwi.",
            "Ang titser si Lea.",
            "Si Lea ang titser.",
        ]

    def test_number_without_an_answer(self) -> None:
        page = "9. Hindi ako nag-aaral. 10. (major) + ang medyor ko.\n"
        assert _texts((KEY, page)) == ["Hindi ako nag-aaral."]

    def test_quoted_speech(self) -> None:
        page = "Sabi ni Nanay, “Huwag kang maglaro!” Pero naglaro siya.\n"
        assert _texts((KEY, page)) == [
            'Sabi ni Nanay, "Huwag kang maglaro!"',
            "Pero naglaro siya.",
        ]

    def test_colon_inside_a_sentence(self) -> None:
        line = "Ilan sa mga ito ay ang sumusunod: bawang at luya."
        assert _texts((KEY, line + "\n")) == [line]

    def test_stray_period_after_a_sentence(self) -> None:
        assert _texts((KEY, "1. Mag-uusap kami mamaya. .\n")) == [
            "Mag-uusap kami mamaya."
        ]

    def test_line_break_hyphens(self) -> None:
        """A syllable break loses its hyphen; a reduplication or a
        prefix before a vowel keeps it."""
        page = (
            "1. Sina Lea ang mga manga-\nnganta.\n"
            "2. Nagkakape sila araw-\naraw.\n"
            "3. Nag-\naaral siya sa UCLA.\n"
        )
        assert _texts((KEY, page)) == [
            "Sina Lea ang mga manganganta.",
            "Nagkakape sila araw-araw.",
            "Nag-aaral siya sa UCLA.",
        ]

    @pytest.mark.parametrize(
        "line",
        [
            "1. Justin is Kim's friend.",
            "1. (name of father) ang pangalan ng tatay ko.",
            "1. Gusto ko ng mga + common noun.",
            "1. Dentista ang tatay ko...",
            "1. Iimbitahan nila kami sa parti nila . .",
            "1. Kumuha ka ng itlog at batihin mo. . .",
            "1. She works at Shoe Mart.",
            "1. Taga-Hapon/Japan ang lalaki.",
            "1. dentista 2. Guro",
        ],
    )
    def test_non_sentences_are_left_out(self, line: str) -> None:
        assert _texts((KEY, line + "\n")) == []


class TestRecords:
    def test_fields(self) -> None:
        page = "1. Sino si Lea? 2. Sino po sila?\n"
        out = list(he._domigpe_extract(iter([(KEY, page)])))
        assert [ex.locator for ex in out] == [
            f"page-{KEY}/key/sent-1",
            f"page-{KEY}/key/sent-2",
        ]
        assert {ex.source for ex in out} == {"domigpe2012"}

    def test_a_repeated_sentence_is_kept_once(self) -> None:
        page = "1. Sino si Lea? 2. Sino si Lea?\n"
        assert _texts((KEY, page), (KEY + 1, page)) == ["Sino si Lea?"]

    def test_misprint_is_corrected_only_in_the_normalized_text(self) -> None:
        page = "1. Pumunta siya sa klinka nang alas dose.\n"
        (ex,) = he._domigpe_extract(iter([(KEY, page)]))
        assert ex.text_raw == "Pumunta siya sa klinka nang alas dose."
        assert ex.text_normalized == "Pumunta siya sa klinika nang alas dose."

    def test_ocr_error_is_corrected_in_both(self) -> None:
        page = "1. Hang taon na ang lolo mo?\n"
        (ex,) = he._domigpe_extract(iter([(KEY, page)]))
        assert ex.text_raw == ex.text_normalized == "Ilang taon na ang lolo mo?"


@pytest.mark.references
class TestDomigpeIntegration:
    """End-to-end harvest over the real source file."""

    @pytest.fixture(scope="class")
    @staticmethod
    def texts() -> list[str]:
        return [ex.text_raw for ex in he.extract_domigpe2012()]

    def test_count(self, texts: list[str]) -> None:
        assert len(texts) > 1400
        assert len(set(texts)) == len(texts)

    def test_no_exercise_debris(self, texts: list[str]) -> None:
        for t in texts:
            assert not set(t) & set("/()[]+_“”‘’"), t
            assert ".." not in t and " ." not in t, t
            assert not t.startswith(("Message", "Word Bank")), t

    def test_known_sentences(self, texts: list[str]) -> None:
        assert "Ayaw niya ng pansit." in texts
        assert "Masarap ang adobo nila dito." in texts
        # Deliberately wrong, from the Editing exercise on page 12.
        assert "Artista ang Mike." not in texts
