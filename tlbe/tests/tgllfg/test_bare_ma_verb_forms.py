# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Bare *ma-* verb forms: *matulog*, *maupo* (issue #271).

Roots opt in one by one through the ``ma_inf`` class; ADR-0021 says
why there is no general rule.
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import split_linker_ng, tokenize


def _analyses(word: str) -> list[tuple[str, str]]:
    (candidates,) = analyze_tokens(split_linker_ng(tokenize(word)))
    return [(a.pos, a.lemma) for a in candidates]


def _only_parse(sentence: str) -> FStructure:
    (parse,) = parse_text(sentence, n_best=10)
    return parse[1]


class TestForms:
    @pytest.mark.parametrize("form, root", [
        # Attested in the audit corpus.
        ("matulog", "tulog"),
        ("maupo", "upo"),
        ("mahulog", "hulog"),
        ("makinig", "kinig"),
        ("maligo", "ligo"),
        ("matakot", "takot"),
        ("magising", "gising"),
        ("mabuhay", "buhay"),
        ("mawala", "wala"),
        # Attested in the reference works.
        ("mahiga", "higa"),
        ("maawa", "awa"),
        ("madapa", "dapa"),
        ("mainggit", "inggit"),
        ("mainis", "inis"),
        ("matalo", "talo"),
        ("matuyo", "tuyo"),
    ])
    def test_is_a_verb_only(self, form: str, root: str) -> None:
        assert _analyses(form) == [("VERB", root)]

    @pytest.mark.parametrize("form, root", [
        ("mainit", "init"),
        ("malamig", "lamig"),
        ("mahirap", "hirap"),
    ])
    def test_adjective_gains_no_verb_reading(
        self, form: str, root: str
    ) -> None:
        assert _analyses(form) == [("ADJ", root)]


class TestSentences:
    @pytest.mark.parametrize("sentence, pred", [
        ("Matulog ka.", "TULOG"),
        ("Maupo ka.", "UPO"),
        ("Makinig ka sa radyo.", "KINIG"),
        ("Maawa ka sa bata.", "AWA"),
    ])
    def test_command(self, sentence: str, pred: str) -> None:
        f = _only_parse(sentence)
        assert f.feats["PRED"] == f"{pred} <SUBJ>"
        assert f.feats["SUBJ"].feats["CASE"] == "NOM"

    def test_command_with_manner_phrase(self) -> None:
        f = _only_parse("Matulog ka nang maaga.")
        assert f.feats["PRED"] == "TULOG <SUBJ>"
        assert [m.feats["LEMMA"] for m in f.feats["ADJ"]] == ["aga"]

    def test_complement_of_gusto(self) -> None:
        f = _only_parse("Gusto kong matulog.")
        assert f.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        xcomp = f.feats["XCOMP"]
        assert xcomp.feats["PRED"] == "TULOG <SUBJ>"
        assert xcomp.feats["SUBJ"] is f.feats["SUBJ"]

    def test_negative_command(self) -> None:
        f = _only_parse("Huwag kang matakot.")
        assert f.feats["PRED"] == "TAKOT <SUBJ>"
        assert f.feats["POLARITY"] == "NEG"
