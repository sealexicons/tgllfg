# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Harvest of the hand-transcribed songs in wave 1.

The sample text is made up, in the layout of
``references/transcriptions/misc.md``.
"""

import sys
from pathlib import Path

import pytest

_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

import harvest_exemplars as he  # type: ignore[import-not-found]  # noqa: E402

SAMPLE = """# Miscellaneous Transcriptions

## Unang Awit - Some Band - Some Show 2026

Kumain ka na! Matulog ka na.

[singing]

Kumain ang bata
ng isda. Natulog
ang aso.

//

Umalis ang nanay,
umuwi ang tatay.

//

Kumain ang bata
ng isda. Natulog
ang aso.

## Ikalawang Awit - Some Band

Natulog ang aso.
Tumakbo ang pusa.
"""


def test_sentences_run_across_lines_and_stay_within_a_stanza() -> None:
    out = [(ex.locator, ex.text_raw) for ex in he._song_exemplars(SAMPLE)]
    assert out == [
        ("Unang Awit/sent-1", "Kumain ka na!"),
        ("Unang Awit/sent-2", "Matulog ka na."),
        ("Unang Awit/sent-3", "Kumain ang bata ng isda."),
        ("Unang Awit/sent-4", "Natulog ang aso."),
        ("Unang Awit/sent-5", "Umalis ang nanay, umuwi ang tatay."),
        ("Ikalawang Awit/sent-1", "Tumakbo ang pusa."),
    ]


def test_fields() -> None:
    for ex in he._song_exemplars(SAMPLE):
        assert ex.source == "vanessa/transcriptions"
        assert ex.ocr_quality == "transcription"
        assert not ex.marked_ungrammatical


@pytest.mark.references
def test_real_transcriptions() -> None:
    out = list(he.extract_vanessa_transcriptions())
    texts = [ex.text_raw for ex in out]
    assert len({ex.locator.split("/")[0] for ex in out}) == 4
    assert len(set(texts)) == len(texts)
    for t in texts:
        assert t[-1] in ".?!" and "//" not in t and "[" not in t, t
