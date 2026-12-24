# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""``scripts/check_parses_unchanged.py`` gives the same answer however
many processes it uses (issue #263)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from check_parses_unchanged import build  # type: ignore[import-not-found]  # noqa: E402

TEXTS = [
    "Ang aso ay kumain.",  # glued from two halves; shared nodes
    "Kung kumain si Maria, pumunta si Juan.",
    "Salamat po.",
    "Aklat.",  # no complete parse
    "Kumain si Maria at si Juan.",
]


def test_parallel_build_matches_serial() -> None:
    serial = build(TEXTS, workers=1)
    assert [p is not None for p in serial] == [True, True, True, False, True]
    assert build(TEXTS, workers=2) == serial
