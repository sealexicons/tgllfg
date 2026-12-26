# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Ba* in a question that already has a question word (#302)."""

import pytest

from tgllfg.clitics import reorder_clitics
from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import tokenize


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _best(text: str) -> FStructure:
    return _all(text)[0]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _is_ba(value: object) -> bool:
    return isinstance(value, FStructure) and value.feats.get("QUESTION") is True


def _show(value: object) -> object:
    """``value`` as plain data without *ba*, for comparing two analyses."""
    if isinstance(value, FStructure):
        shown = {k: _show(v) for k, v in value.feats.items()}
        return {k: v for k, v in shown.items() if v != []}
    if isinstance(value, frozenset):
        return sorted((_show(v) for v in value if not _is_ba(v)), key=repr)
    return value


def _ba_count(f: FStructure) -> int:
    members = f.feats.get("ADJ", frozenset())
    assert isinstance(members, frozenset)
    return sum(_is_ba(m) for m in members)


class TestSameAnalysisPlusBa:
    @pytest.mark.parametrize(("with_ba", "without", "wh_lemma"), [
        ("Sino ba siya?", "Sino siya?", "sino"),
        ("Ano ba ito?", "Ano ito?", "ano"),
        ("Sino ka ba?", "Sino ka?", "sino"),
        ("Alin ba ang bus natin?", "Alin ang bus natin?", "alin"),
        ("Anong araw ba iyon?", "Anong araw iyon?", "ano"),
        ("Taga saan ba kayo?", "Taga saan kayo?", "saan"),
        ("Saan ka ba pupunta?", "Saan ka pupunta?", "saan"),
        ("Bakit ba siya umuwi?", "Bakit siya umuwi?", "bakit"),
        ("Sino ba ang kumain?", "Sino ang kumain?", "sino"),
        ("Ano po ba ang kailangan ninyo?", "Ano po ang kailangan ninyo?",
         "ano"),
        ("Saan ba ang mesa?", "Saan ang mesa?", "saan"),
        ("Nasaan ba siya?", "Nasaan siya?", "nasaan"),
        ("Kailan ba ang miting?", "Kailan ang miting?", "kailan"),
        ("Ang abogado mo ba ay sino?", "Ang abogado mo ay sino?", "sino"),
        ("Ang lapis mo ba ay alin?", "Ang lapis mo ay alin?", "alin"),
    ])
    def test_same_analysis(
        self, with_ba: str, without: str, wh_lemma: str
    ) -> None:
        found, expected = _all(with_ba), _all(without)
        assert found
        assert [_show(f) for f in found] == [_show(f) for f in expected]
        for f in found:
            assert _ba_count(f) == 1
            assert f.feats["Q_TYPE"] == "WH"
            assert f.feats["WH_LEMMA"] == wh_lemma


class TestWhoDoesWhat:
    def test_pronoun_is_the_subject(self) -> None:
        f = _best("Sino ka ba?")
        assert f.feats["PRED"] == "WH <SUBJ>"
        assert _sub(f, "SUBJ").feats["NUM"] == "SG"
        assert _sub(f, "SUBJ").feats["CASE"] == "NOM"

    def test_bakit_modifies_the_verb(self) -> None:
        f = _best("Bakit ba siya umuwi?")
        assert f.feats["PRED"] == "UWI <SUBJ>"
        assert _sub(f, "SUBJ").feats["CASE"] == "NOM"
        adjuncts = f.feats["ADJUNCT"]
        assert isinstance(adjuncts, frozenset)
        [bakit] = adjuncts
        assert isinstance(bakit, FStructure)
        assert bakit.feats["LEMMA"] == "bakit"
        assert bakit.feats["ADV_TYPE"] == "REASON"

    def test_saan_is_the_predicate(self) -> None:
        f = _best("Saan ba ang mesa?")
        assert f.feats["PRED"] == "ADV <SUBJ>"
        assert f.feats["ADV_LEMMA"] == "saan"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "mesa"


class TestStillYesNo:
    @pytest.mark.parametrize("text", [
        "Kumain ba ang bata?",
        "Nandito ba siya?",
        "Bihira ba ang bagyo?",
    ])
    def test_yes_no(self, text: str) -> None:
        found = _all(text)
        assert found
        for f in found:
            assert f.feats["Q_TYPE"] == "YES_NO"
            assert "WH_LEMMA" not in f.feats

    @pytest.mark.parametrize("text", [
        "Alam mo ba kung sino ang kumain?",
        "Alam mo ba kung nasaan ang mesa?",
    ])
    def test_question_word_after_kung(self, text: str) -> None:
        f = _best(text)
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert _ba_count(f) == 1
        assert _sub(f, "COMP").feats["Q_TYPE"] == "WH"

    @pytest.mark.parametrize("text", [
        "Bihira ang bagyo.",
        "Kahit saan ang miting.",
        "Kahit saan siya.",
    ])
    def test_adverb_predicate_without_question(self, text: str) -> None:
        [f] = _all(text)
        assert f.feats["PRED"] == "ADV <SUBJ>"
        assert "Q_TYPE" not in f.feats
        assert "WH_LEMMA" not in f.feats


class TestQuestionWordBeforeComma:
    """``Bakit,`` "Why," opens a yes/no question. It isn't the
    predicate, so the pronoun stays in the clause after the comma."""

    @pytest.mark.parametrize("start", ["Bakit,", "Bakit po,", "Bakit naman,"])
    def test_adjective_predicate(self, start: str) -> None:
        [f] = _all(f"{start} kilala mo ba si Kuya Felix?")
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert "WH_LEMMA" not in f.feats
        assert f.feats["ADJ_LEMMA"] == "kilala"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "kuya felix"
        assert _sub(f, "OBJ-AGENT").feats["CASE"] == "GEN"

    @pytest.mark.parametrize(("text", "order"), [
        ("Bakit po, kilala mo si Juan?", "bakit , kilala mo si juan ? po"),
        # The pronoun is the subject of *sino*, which is the predicate.
        ("Sino po siya, Juan?", "sino siya , juan ? po"),
    ])
    def test_host_of_the_pronoun(self, text: str, order: str) -> None:
        placed = reorder_clitics(analyze_tokens(tokenize(text)))
        assert " ".join(token[0].lemma for token in placed) == order

    def test_verb_predicate(self) -> None:
        [f] = _all("Bakit, kumain ka ba?")
        assert f.feats["Q_TYPE"] == "YES_NO"


class TestAfterKung:
    @pytest.mark.parametrize(("text", "wh_lemma"), [
        ("Alam ko kung nasaan ang mesa.", "nasaan"),
        ("Alam ko kung sino ba ang kumain.", "sino"),
        ("Alam ko kung nasaan ba ang mesa.", "nasaan"),
    ])
    def test_question_word_clause(self, text: str, wh_lemma: str) -> None:
        found = _all(text)
        assert found
        for f in found:
            comp = _sub(f, "COMP")
            assert comp.feats["Q_TYPE"] == "WH"
            assert comp.feats["WH_LEMMA"] == wh_lemma
            assert "COMP_QTYPE" not in comp.feats

    @pytest.mark.parametrize("text", [
        "Alam ko kung sino ba ang kumain.",
        "Alam ko kung nasaan ba ang mesa.",
    ])
    def test_ba_can_belong_to_the_kung_clause(self, text: str) -> None:
        assert any(_ba_count(_sub(f, "COMP")) == 1 for f in _all(text))

    def test_yes_no_clause(self) -> None:
        comp = _sub(_best("Alam ko kung kumain ba ang aso."), "COMP")
        assert comp.feats["COMP_QTYPE"] == "YES_NO"
