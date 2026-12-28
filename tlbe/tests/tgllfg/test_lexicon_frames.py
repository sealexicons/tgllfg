# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The argument frames that the parser uses are those of its lexicon,
whichever backend that came from (#324)."""

from dataclasses import replace

import pytest

from tgllfg.core.common import Token
from tgllfg.core.lexicon import lookup_lexicon
from tgllfg.morph import Analyzer, load_morph_data
from tgllfg.morph.analyzer import analyze_tokens


def _preds(word: str) -> list[str]:
    [pairs] = lookup_lexicon(analyze_tokens([Token(word, word, 0, len(word))]))
    return [entry.pred for ma, entry in pairs if entry and ma.lemma == word]


def test_lookup_uses_the_frames_of_the_analyzer(monkeypatch: pytest.MonkeyPatch) -> None:
    assert _preds("gusto") == [
        "WANT <SUBJ, XCOMP>", "WANT <SUBJ, OBJ>", "WANT <SUBJ, OBL-GOAL>",
        "WANT <SUBJ, COMP>",
    ]

    data = load_morph_data()
    others = [f for f in data.frames if f.entry.pred != "WANT <SUBJ, OBJ>"]
    monkeypatch.setattr(
        "tgllfg.morph.analyzer._default_analyzer", Analyzer(replace(data, frames=others))
    )
    assert _preds("gusto") == [
        "WANT <SUBJ, XCOMP>", "WANT <SUBJ, OBL-GOAL>", "WANT <SUBJ, COMP>",
    ]


def test_frames_keep_what_the_yaml_says() -> None:
    frames = load_morph_data().frames

    gusto = next(f for f in frames if f.entry.lemma == "gusto")
    assert (gusto.voice, gusto.intrinsic) == ("", "PSYCH_CONTROL")
    assert gusto.extra_constraints is None, "the constraints are written out"

    together = next(f for f in frames if f.entry.pred == "EAT-TOGETHER <SUBJ>")
    assert (together.voice, together.transitive) == ("AV", False)
    assert together.extra_constraints == {"MOOD": "SOC"}
    assert together.entry.morph_constraints == {
        "VOICE": "AV", "CAUS": "NONE", "APPL": "NONE", "MOOD": "SOC",
    }
