# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Sinong* and *anong* for *sino ang* and *ano ang*: *Sinong kumain?*
(#290)."""

import pytest

from tgllfg.core.common import CNode, FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.text.quotes import normalize_quoted_spans


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _shape(value: object) -> object:
    """`value` without node ids, for comparing two analyses."""
    if isinstance(value, FStructure):
        return {k: _shape(v) for k, v in value.feats.items()}
    if isinstance(value, frozenset):
        return sorted((_shape(v) for v in value), key=repr)
    return value


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _only_member(f: FStructure, name: str) -> FStructure:
    members = f.feats[name]
    assert isinstance(members, frozenset)
    [member] = members
    assert isinstance(member, FStructure)
    return member


def _question_words(node: CNode) -> list[list[str]]:
    """The categories inside each noun with a question word, such as
    *sinong bata* "which child"."""
    found = [_question_words(child) for child in node.children]
    here = [[child.label.split("[")[0] for child in node.children]]
    is_which = node.label.startswith("N[") and here[0][:2] == ["PRON", "PART"]
    return [*(here if is_which else []), *(x for f in found for x in f)]


class TestSameAnalysisAsTheFullForm:
    @pytest.mark.parametrize(("text", "full"), [
        ("Sinong kumain?", "Sino ang kumain?"),
        ("Sino'ng kumain?", "Sino ang kumain?"),
        ("Sino’ng kumain?", "Sino ang kumain?"),
        ("Anong nangyayari?", "Ano ang nangyayari?"),
        ("Anong kinain mo?", "Ano ang kinain mo?"),
        ("Ano'ng kinain mo?", "Ano ang kinain mo?"),
        ("Sinong magdadala ng pagkain?", "Sino ang magdadala ng pagkain?"),
        ("Ano'ng gusto nila?", "Ano ang gusto nila?"),
        ("Sinong gusto mo?", "Sino ang gusto mo?"),
        ("Anong gusto mong kainin?", "Ano ang gusto mong kainin?"),
        ("Ano'ng gustong gawin ni Miriam?", "Ano ang gustong gawin ni Miriam?"),
        ("Anong dapat kong gawin?", "Ano ang dapat kong gawin?"),
        ("Sinong gustong kumain?", "Sino ang gustong kumain?"),
        ("Sinong may gusto ng litson?", "Sino ang may gusto ng litson?"),
        ("Anong pangalan mo?", "Ano ang pangalan mo?"),
        ("Sinong hindi kumain?", "Sino ang hindi kumain?"),
        ("Sino bang kumain?", "Sino ba ang kumain?"),
        ("Ano ba'ng kinain mo?", "Ano ba ang kinain mo?"),
        ("Sinu-sinong kumain?", "Sinu-sino ang kumain?"),
        ("Anu-ano'ng binili mo?", "Anu-ano ang binili mo?"),
        ("Sinong kumain at sinong umalis?", "Sino ang kumain at sino ang umalis?"),
        ("Anong kinain mo at anong binili niya?",
         "Ano ang kinain mo at ano ang binili niya?"),
        ("Sinong kumain ng isda at sinong uminom ng tubig?",
         "Sino ang kumain ng isda at sino ang uminom ng tubig?"),
        ("Sinong guro at sinong bata?", "Sino ang guro at sino ang bata?"),
        ("Anong taas ng bahay?", "Ano ang taas ng bahay?"),
        ("Alam ko kung anong pangalan mo.", "Alam ko kung ano ang pangalan mo."),
        ("Alam ko kung sinong kumain.", "Alam ko kung sino ang kumain."),
        ("Kahit anong mangyari, aalis ako.", "Kahit ano ang mangyari, aalis ako."),
    ])
    def test_contracted(self, text: str, full: str) -> None:
        expected = [_shape(f) for f in _all(full)]
        assert expected, full
        assert [_shape(f) for f in _all(text)] == expected

    def test_two_contractions_are_not_a_quotation(self) -> None:
        text = "Ano'ng nangyari? Ano'ng kinain mo?"
        assert normalize_quoted_spans(text) == text

    def test_quoted_word_with_a_linker_is_a_quotation(self) -> None:
        text = "Ano ang 'bata'ng salita?"
        assert normalize_quoted_spans(text) == "Ano ang ‘bata’ng salita?"


class TestWhoDoesWhat:
    def test_the_one_asked_about_is_the_actor(self) -> None:
        [f] = _all("Sinong kumain?")
        assert f.feats["PRED"] == "WH <SUBJ>"
        assert f.feats["Q_TYPE"] == "WH"
        assert f.feats["WH_LEMMA"] == "sino"
        subject = _sub(f, "SUBJ")
        assert (subject.feats["PRED"], subject.feats["CASE"]) == ("PRO", "NOM")
        eating = _only_member(subject, "ADJ")
        assert eating.feats["PRED"] == "EAT <SUBJ>"
        assert eating.feats["VOICE"] == "AV"

    def test_the_thing_asked_about_is_the_patient(self) -> None:
        [f] = _all("Ano'ng kinain mo?")
        assert f.feats["WH_LEMMA"] == "ano"
        eating = _only_member(_sub(f, "SUBJ"), "ADJ")
        assert eating.feats["PRED"] == "EAT <SUBJ, OBJ-AGENT>"
        assert eating.feats["VOICE"] == "OV"
        assert _sub(eating, "OBJ-AGENT").feats["CASE"] == "GEN"


class TestWhich:
    """With another *ang* phrase, the linker reading "which" stays."""

    @pytest.mark.parametrize("text", [
        "Sinong bata ang kumain?",
        "Sino'ng bata ang kumain?",
        "Anong isda ang kinain mo?",
        "Ano'ng isda ang kinain mo?",
        "Anong sasakyan ito?",
    ])
    def test_question_word_modifies_the_noun(self, text: str) -> None:
        parses = parse_text(text, n_best=10)
        assert parses, text
        for tree, f, *_ in parses:
            assert _question_words(tree) == [["PRON", "PART", "N"]]
            assert f.feats["PRED"] == "WH <SUBJ>"


    @pytest.mark.parametrize("text", [
        "Sinong bata at guro ang kumain?",
        "Anong aklat at anong isda ang binili mo?",
    ])
    def test_joined_nouns(self, text: str) -> None:
        parses = parse_text(text, n_best=10)
        assert parses, text
        for tree, *_ in parses:
            assert _question_words(tree)


class TestNotAQuestionWordWithAng:
    @pytest.mark.parametrize("text", [
        # "How beautiful the house is!", not "What is its beauty?"
        "Anong ganda ng bahay!",
        "Anong ganda ng bahay.",
        "Anong bait niya!",
        "Anong gandang bahay!",
        "Anong bahay!",          # "What a house!"
        "Anong mga bata!",
        "Anong magandang bahay!",
        "Anong dalawang bata!",
        "Anong lakas ng ulan.",
        "Naku, anong lakas ng ulan!",
        # "any fish", not "though what is the fish"
        "Kumain siya kahit anong isda.",
        "Aalis ako kahit anong oras.",
        "Sa anong paraan?",      # not "At what is the way?"
        "Kumain batang.",        # -ng elsewhere is never *ang*
        "Bakitng kumain?",
    ])
    def test_no_parse(self, text: str) -> None:
        assert _all(text) == []

    def test_exclaimed_question_is_still_a_question(self) -> None:
        [f] = _all("Anong nangyari!")
        assert f.feats["Q_TYPE"] == "WH"
