# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A parse says which unknown words it leaves out (#336).

*Blorpe* and *drimpo* are no words, so the lexicon will never have them.
"""

import pytest

from tgllfg.cli.main import main
from tgllfg.core.pipeline import parse_text, unknown_words


def _left_out(text: str) -> list[object]:
    parses = parse_text(text, n_best=1)
    assert parses, text
    return [d.detail["word"] for d in parses[0][3] if d.kind == "word-left-out"]


def test_an_unknown_word_is_named() -> None:
    assert _left_out("Kumain ang bata blorpe.") == ["blorpe"]


@pytest.mark.parametrize(
    "text",
    [
        "Kumain ang bata.",
        "Kumain ang bata!",
        # A name is guessed from its capital, and is in the f-structure.
        "Kumain si Blorpe.",
        # Read as *kadalasan ay* in the end, although the first attempt at
        # the sentence doesn't know *kadalasa*.
        "Kadalasa'y kumakain ang bata.",
    ],
)
def test_nothing_is_left_out(text: str) -> None:
    assert _left_out(text) == []


def test_both_halves_of_a_split_sentence_count() -> None:
    assert _left_out("Kumain blorpe ang bata: umalis drimpo si Ben.") == ["blorpe", "drimpo"]


@pytest.mark.parametrize(
    ("text", "unknown"),
    [
        ("Kumain ang bata.", []),
        ("Kumain ang bata blorpe.", ["blorpe"]),
        ("Kumain si Blorpe.", []),
        # The capital of a first word doesn't show that it is a name.
        ("Blorpe ang pangalan niya.", ["blorpe"]),
        # Neither of these has a parse.
        ("Ng ang ng sa.", []),
        ("Ng drimpo ang blorpe ng sa.", ["drimpo", "blorpe"]),
    ],
)
def test_unknown_words_are_found_without_a_parse(text: str, unknown: list[str]) -> None:
    assert unknown_words(text) == unknown


def test_the_command_line_shows_it(capsys: pytest.CaptureFixture[str]) -> None:
    main(["parse", "Kumain ang bata blorpe."])
    assert "[word-left-out] unknown word left out: blorpe" in capsys.readouterr().out
