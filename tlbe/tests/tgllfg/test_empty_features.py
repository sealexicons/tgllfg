# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Copying a missing feature leaves nothing behind (issue #267).

``(↑ X) = ↓1 X`` copies nothing when the daughter has no ``X``. While
the defining equations run, both sides share an unset node, so a later
equation can still give it a value. Those that never get one are
dropped before the constraints are checked, except shared gaps and
daughters without features. ``test_corpus_sentence`` in
``test_coverage_phase4.py`` checks the top parse of every curated
sentence.
"""

import pytest

from tgllfg.core.common import CNode, FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.fstruct import solve

from .fstructures import empty_features


def _top(sentence: str) -> FStructure:
    parses = parse_text(sentence, n_best=1)
    assert parses, f"{sentence!r} did not parse"
    return parses[0][1]


def _tree(equations: list[str], *children: list[str]) -> CNode:
    return CNode(
        label="S",
        children=[CNode(label="X", equations=eqs) for eqs in children],
        equations=equations,
    )


class TestSolver:
    def test_missing_feature_is_not_copied(self) -> None:
        r = solve(_tree(["(↑ X) = ↓1 X"], ["(↑ Y) = 'A'"]))
        assert r.fstructure.feats == {}
        assert r.diagnostics == []

    def test_present_feature_is_copied(self) -> None:
        r = solve(_tree(["(↑ X) = ↓1 X"], ["(↑ X) = 'A'"]))
        assert r.fstructure.feats == {"X": "A"}

    def test_value_from_a_later_equation(self) -> None:
        r = solve(_tree(["(↑ X) = ↓1 X", "(↓1 X) = 'A'"], []))
        assert r.fstructure.feats == {"X": "A"}

    def test_value_reaches_the_daughter(self) -> None:
        # Equality has no direction: the mother's value is the
        # daughter's too, so the daughter's constraint holds.
        r = solve(_tree(["(↑ X) = ↓1 X", "(↑ X) = 'A'"], ["(↑ X) =c 'A'"]))
        assert r.diagnostics == []

    def test_chain_of_copies(self) -> None:
        r = solve(_tree(["(↑ X) = ↓1 X", "(↓1 X) = ↓2 X"], [], []))
        assert r.fstructure.feats == {}
        r = solve(_tree(
            ["(↑ X) = ↓1 X", "(↓1 X) = ↓2 X"], [], ["(↑ X) = 'A'"]
        ))
        assert r.fstructure.feats == {"X": "A"}

    def test_copy_under_another_name(self) -> None:
        copy = "(↑ V_LEMMA) = ↓1 LEMMA"
        r = solve(_tree([copy, "¬ (↑ V_LEMMA)"], []))
        assert r.fstructure.feats == {}
        assert r.diagnostics == []
        r = solve(_tree([copy], ["(↑ LEMMA) = 'A'"]))
        assert r.fstructure.feats == {"V_LEMMA": "A"}

    def test_nested_path(self) -> None:
        r = solve(_tree(["(↑ SUBJ NUM) = ↓1 NUM"], []))
        assert r.fstructure.feats == {}

    def test_constraints_see_no_feature(self) -> None:
        copy = "(↑ X) = ↓1 X"
        assert solve(_tree([copy, "¬ (↑ X)"], [])).diagnostics == []
        assert [
            d.kind for d in solve(_tree([copy, "(↑ X)"], [])).diagnostics
        ] == ["existential-failed"]

    def test_shared_gap_is_kept(self) -> None:
        # Two names for one unset node: SUBJ is the gap. That is
        # information, unlike one feature copied from node to node.
        f = solve(_tree(["(↑ SUBJ) = (↑ REL-PRO)"], [])).fstructure
        assert f.feats["SUBJ"] is f.feats["REL-PRO"]

    def test_daughter_without_features_is_kept(self) -> None:
        f = solve(_tree(["(↑ SUBJ) = ↓1"], [])).fstructure
        assert isinstance(f.feats["SUBJ"], FStructure)


class TestSentences:
    @pytest.mark.parametrize("sentence, absent", [
        ("Matanda siya.", {"INTENS", "DISTRIB", "KASING_N", "REDUP_SEM"}),
        ("Gusto kong kumain.", {"VOICE", "ASPECT", "MOOD"}),
        # Copies under another name: V_LEMMA, TIME_VALUE.
        ("Marami siyang kinain.", set()),
        ("Dumating siya nang alas dalawampu at lima.", set()),
    ])
    def test_no_empty_features(self, sentence: str, absent: set[str]) -> None:
        f = _top(sentence)
        assert not absent & f.feats.keys()
        assert not empty_features(f)

    def test_pronoun_takes_no_place_phrase(self) -> None:
        # "I saw him eat in the house." A *sa*-phrase can modify a noun
        # but not a pronoun, which has no PRED. The empty PRED that the
        # relative clause rule left on *siya* used to let it.
        parses = parse_text("Nakita ko siyang kumain sa bahay.", n_best=50)
        assert len(parses) == 2
        for _, f, _, _ in parses:
            pronoun = f.feats["SUBJ"]
            assert isinstance(pronoun, FStructure)
            assert "ADJUNCT" not in pronoun.feats

    def test_present_feature_still_copied(self) -> None:
        f = _top("Mabait na mabait ka.")
        assert f.feats["REDUP_SEM"] == "INTENS"
        assert not empty_features(f)
