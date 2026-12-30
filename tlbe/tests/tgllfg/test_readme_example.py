# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/tests/tgllfg/test_readme_example.py

"""The worked example in the main README is what the parser gives (#336).

The README leaves out some features, and writes the words into the tree, so the
f-structure is compared feature by feature and the tree by its labels.
"""

import json
import re
from pathlib import Path
from typing import Any

import pytest

from tgllfg.core.common import CNode
from tgllfg.core.pipeline import parse_text
from tgllfg.renderers.text import render_a, render_f

README = Path(__file__).resolve().parents[3] / "README.md"
SENTENCE = "Hindi binili ng matandang mangingisda ang bangka ni Ben kahapon."


@pytest.fixture(scope="module")
def section() -> str:
    text = README.read_text(encoding="utf-8")
    return text.split("\n## An example\n", 1)[1].split("\n## ", 1)[0]


@pytest.fixture(scope="module")
def parse() -> Any:
    parses = parse_text(SENTENCE)
    assert len(parses) == 1, "the README says that there is one parse"
    return parses[0]


def _blocks(section: str, language: str) -> list[str]:
    return re.findall(rf"```{language}\n(.*?)```", section, flags=re.DOTALL)


def _tree(node: CNode, depth: int = 0) -> list[tuple[int, str]]:
    label = node.label.replace("[N_CORE=True]", "")
    rows = [(depth, label)]
    for child in node.children:
        rows += _tree(child, depth + 1)
    return rows


def _missing(shown: Any, actual: Any, path: str = "") -> list[str]:
    """What the README shows and the parse doesn't have."""
    if isinstance(shown, dict) and isinstance(actual, dict):
        return [
            line
            for key, value in shown.items()
            for line in _missing(value, actual.get(key), f"{path} {key}")
        ]
    if isinstance(shown, list) and isinstance(actual, list) and len(shown) == len(actual):
        return [
            line
            for left, right in zip(shown, actual, strict=True)
            for line in _missing(left, right, path)
        ]
    return [] if shown == actual else [f"{path}: {shown!r}, but the parse has {actual!r}"]


def test_the_readme_shows_this_sentence(section: str) -> None:
    assert SENTENCE in section


def test_c_structure(section: str, parse: Any) -> None:
    lines = _blocks(section, "text")[0].splitlines()
    shown = [((len(line) - len(line.lstrip())) // 2, line.split()[0]) for line in lines]
    assert shown == _tree(parse[0])


def test_the_words_in_the_tree_are_those_of_the_sentence(section: str) -> None:
    rows = [line.split() for line in _blocks(section, "text")[0].splitlines()]
    words = " ".join(row[1] for row in rows if len(row) == 2).replace(" -ng", "ng")
    assert words.lower() == SENTENCE.lower().rstrip(".")


def test_f_structure(section: str, parse: Any) -> None:
    shown = json.loads(_blocks(section, "json")[0])
    assert _missing(shown, json.loads(render_f(parse[1]))) == []


def test_a_structure(section: str, parse: Any) -> None:
    shown = json.loads(_blocks(section, "json")[1])
    assert shown == json.loads(render_a(parse[2]))
