# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Words missing from the lexicon, and irregular suffixed forms (issue #272)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import split_linker_ng, tokenize


def _analyses(word: str) -> list[tuple[object, ...]]:
    candidates = analyze_tokens(split_linker_ng(tokenize(word)))[0]
    return [
        (a.pos, a.lemma, a.feats.get("VOICE"), a.feats.get("ASPECT"))
        for a in candidates
    ]


def _only_parse(sentence: str) -> FStructure:
    (parse,) = parse_text(sentence, n_best=10)
    return parse[1]


class TestNounsAndAdjectives:
    @pytest.mark.parametrize("word", [
        "aklatan", "banyo", "istasyon", "kasalan",
        "lindol", "trapik", "baha", "buhos",
    ])
    def test_noun(self, word: str) -> None:
        assert ("NOUN", word, None, None) in _analyses(word)

    @pytest.mark.parametrize("word, root", [
        ("madilim", "dilim"),
        ("matindi", "tindi"),
        ("madamdamin", "damdamin"),
        ("madamdaming", "damdamin"),
    ])
    def test_adjective(self, word: str, root: str) -> None:
        assert _analyses(word) == [("ADJ", root, None, None)]

    @pytest.mark.parametrize("verb, root", [
        ("bumaha", "baha"),
        ("nagbuhos", "buhos"),
    ])
    def test_verb_reading_kept(self, verb: str, root: str) -> None:
        assert _analyses(verb) == [("VERB", root, "AV", "PFV")]


class TestIrregularStems:
    """The suffix attaches to another stem: *kuha*, but *kun-in*."""

    @pytest.mark.parametrize("form, root, voice, aspect", [
        ("kunin", "kuha", "OV", "CTPL"),
        ("kukunin", "kuha", "OV", "CTPL"),
        ("kinuha", "kuha", "OV", "PFV"),
        ("kinukuha", "kuha", "OV", "IPFV"),
        ("kinunan", "kuha", "DV", "PFV"),
        ("kinukunan", "kuha", "DV", "IPFV"),
        ("kukunan", "kuha", "DV", "CTPL"),
        ("hingin", "hingi", "OV", "CTPL"),
        ("hihingin", "hingi", "OV", "CTPL"),
        ("hiningi", "hingi", "OV", "PFV"),
        ("hiningan", "hingi", "DV", "PFV"),
        ("hihingan", "hingi", "DV", "CTPL"),
        ("hiwain", "hiwa", "OV", "CTPL"),
        ("hihiwain", "hiwa", "OV", "CTPL"),
        ("hiniwa", "hiwa", "OV", "PFV"),
    ])
    def test_form(
        self, form: str, root: str, voice: str, aspect: str
    ) -> None:
        assert ("VERB", root, voice, aspect) in _analyses(form)

    @pytest.mark.parametrize("form", ["kuhahin", "hingihin", "hiwahin"])
    def test_regular_form_not_generated(self, form: str) -> None:
        assert _analyses(form)[0][0] == "_UNK"

    @pytest.mark.parametrize("sentence, pred", [
        ("Hiwain mo ang gulay.", "HIWA"),
        ("Kunin mo ang pangalan niya.", "KUHA"),
        ("Hingin mo ang pera.", "HINGI"),
    ])
    def test_object_voice_command(self, sentence: str, pred: str) -> None:
        f = _only_parse(sentence)
        assert f.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT>"
        assert f.feats["VOICE"] == "OV"
        assert f.feats["SUBJ"].feats["CASE"] == "NOM"


class TestOtherVerbs:
    @pytest.mark.parametrize("form, root, voice, aspect", [
        ("nagdrayb", "drayb", "AV", "PFV"),
        ("nagdadrayb", "drayb", "AV", "IPFV"),
        ("maiwasan", "iwas", "DV", "CTPL"),
        ("mabugbog", "bugbog", "AV", "CTPL"),
        # Experiencer *-in-*: the subject is the one affected.
        ("minalat", "malat", "AV", "PFV"),
        ("minamalat", "malat", "AV", "IPFV"),
        ("mamalatin", "malat", "AV", "CTPL"),
        ("malatin", "malat", "AV", "CTPL"),
    ])
    def test_form(
        self, form: str, root: str, voice: str, aspect: str
    ) -> None:
        assert _analyses(form) == [("VERB", root, voice, aspect)]

    def test_experiencer_is_the_only_argument(self) -> None:
        f = _only_parse("Minalat siya.")
        assert f.feats["PRED"] == "MALAT <SUBJ>"
        assert f.feats["SUBJ"].feats["CASE"] == "NOM"

    def test_nouns_inside_a_sentence(self) -> None:
        f = _only_parse("Umalis siya dahil sa lindol.")
        assert f.feats["PRED"] == "ALIS <SUBJ>"
        f = _only_parse("Naglilinis ako ng banyo.")
        assert f.feats["OBJ"].feats["LEMMA"] == "banyo"
