# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Text / JSON rendering of f-structures (issue #263).

A node reachable by two paths is printed once, with an ``id``; every
other occurrence is a ``<reentrant id=N>`` link to it.
"""

import json
from typing import Any

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.renderers import render_f


def _rendered(f: FStructure) -> Any:
    return json.loads(render_f(f))


def test_ay_fronted_subject_is_printed_once_and_linked() -> None:
    """The topic and the clause are solved separately, so their node ids
    collide; the topic must not be printed as a link to the clause."""
    out = _rendered(parse_text("Ang aso ay kumain.", n_best=1)[0][1])
    assert out["SUBJ"]["LEMMA"] == "aso"
    assert out["SUBJ"]["CASE"] == "NOM"
    link = f"<reentrant id={out['SUBJ']['id']}>"
    assert out["TOPIC"] == link
    assert out["REL-PRO"] == link


def test_distinct_nodes_with_equal_ids_are_not_linked() -> None:
    f = FStructure({
        "SUBJ": FStructure({"LEMMA": "aso"}, id=0),
        "OBJ": FStructure({"LEMMA": "isda"}, id=0),
    }, id=0)
    assert _rendered(f) == {"SUBJ": {"LEMMA": "aso"}, "OBJ": {"LEMMA": "isda"}}


def test_two_shared_nodes_have_different_link_targets() -> None:
    a, b = FStructure({"LEMMA": "aso"}, id=7), FStructure({"LEMMA": "isda"}, id=7)
    out = _rendered(FStructure({"SUBJ": a, "OBJ": b, "TOPIC": b, "FOCUS": a}, id=7))
    assert out == {
        "SUBJ": {"id": 1, "LEMMA": "aso"},
        "OBJ": {"id": 2, "LEMMA": "isda"},
        "TOPIC": "<reentrant id=2>",
        "FOCUS": "<reentrant id=1>",
    }


def test_cycle_prints_as_a_link() -> None:
    clause = FStructure({"PRED": "EAT <SUBJ>"}, id=3)
    noun = FStructure({"LEMMA": "aso", "ADJ": frozenset({clause})}, id=4)
    clause.feats["SUBJ"] = noun
    assert _rendered(noun) == {
        "id": 1,
        "LEMMA": "aso",
        "ADJ": [{"PRED": "EAT <SUBJ>", "SUBJ": "<reentrant id=1>"}],
    }


def test_set_order_does_not_depend_on_node_ids() -> None:
    """Node ids shift whenever the grammar changes; the output shouldn't."""
    def clause(first: int, second: int) -> FStructure:
        shared = FStructure({"LEMMA": "bata"}, id=9)
        return FStructure({"CONJUNCTS": frozenset({
            FStructure({"PRED": "RUN", "SUBJ": shared}, id=first),
            FStructure({"PRED": "EAT", "SUBJ": shared}, id=second),
        })}, id=0)

    out = _rendered(clause(1, 2))
    assert out == _rendered(clause(2, 1))
    assert out["CONJUNCTS"] == [
        {"PRED": "EAT", "SUBJ": {"id": 1, "LEMMA": "bata"}},
        {"PRED": "RUN", "SUBJ": "<reentrant id=1>"},
    ]
