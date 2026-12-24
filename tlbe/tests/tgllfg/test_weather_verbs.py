# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Subjectless weather verbs and their modifiers (issue #270).

``Lumindol sa Maynila kahapon.`` "There was an earthquake in Manila
yesterday." The clause has no overt subject (S&O 1972 §7.21); the
grammar gives it a ``PRO`` one.
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import tokenize


def _parses(sentence: str) -> list[FStructure]:
    return [p[1] for p in parse_text(sentence, n_best=50)]


def _only_parse(sentence: str) -> FStructure:
    (f,) = _parses(sentence)
    return f


def _lemmas(f: FStructure, slot: str) -> list[str]:
    return sorted(m.feats.get("LEMMA") for m in f.feats.get(slot, ()))


def _assert_weather_clause(f: FStructure, root: str) -> None:
    assert f.feats["PRED"] == f"{root.upper()} <SUBJ>"
    assert f.feats["SUBJ"].feats == {"PRED": "PRO"}


class TestBareClause:
    @pytest.mark.parametrize("root, forms", [
        ("ulan", ("Umulan", "Umuulan", "Uulan")),
        ("lindol", ("Lumindol", "Lumilindol", "Lilindol")),
        ("hangin", ("Humangin", "Humahangin", "Hahangin")),
        ("kidlat", ("Kumidlat", "Kumikidlat", "Kikidlat")),
        ("kulog", ("Kumulog", "Kumukulog", "Kukulog")),
        ("bagyo", ("Bumagyo", "Bumabagyo", "Babagyo")),
        ("araw", ("Umaraw", "Umaaraw", "Aaraw")),
        ("baha", ("Bumaha", "Bumabaha", "Babaha")),
    ])
    def test_every_aspect(self, root: str, forms: tuple[str, ...]) -> None:
        for form, aspect in zip(forms, ("PFV", "IPFV", "CTPL"), strict=True):
            f = _only_parse(f"{form}.")
            _assert_weather_clause(f, root)
            assert f.feats["ASPECT"] == aspect


class TestModifiers:
    @pytest.mark.parametrize("sentence, root, manner, adjuncts", [
        ("Umulan nang malakas.", "ulan", ["lakas"], []),
        ("Lumindol nang malakas.", "lindol", ["lakas"], []),
        ("Umulan sa Maynila.", "ulan", [], ["maynila"]),
        ("Bumagyo sa Cebu.", "bagyo", [], ["cebu"]),
        ("Lumindol sa Maynila kahapon.", "lindol", [],
         ["kahapon", "maynila"]),
        ("Umulan kahapon sa Maynila.", "ulan", [], ["kahapon", "maynila"]),
        ("Umulan nang malakas sa Maynila.", "ulan", ["lakas"], ["maynila"]),
        ("Umulan sa Maynila nang malakas.", "ulan", ["lakas"], ["maynila"]),
        ("Umulan nang malakas kahapon sa Maynila.", "ulan", ["lakas"],
         ["kahapon", "maynila"]),
    ])
    def test_modifies_the_clause(
        self,
        sentence: str,
        root: str,
        manner: list[str],
        adjuncts: list[str],
    ) -> None:
        # "nang malakas kahapon" is also "when it was strong yesterday".
        (f,) = [
            f for f in _parses(sentence) if _lemmas(f, "ADJ") == manner
        ]
        _assert_weather_clause(f, root)
        assert _lemmas(f, "ADJUNCT") == adjuncts

    @pytest.mark.parametrize("sentence", [
        "Umulan noong Lunes sa Maynila.",
        "Umulan sa Maynila noong Lunes.",
        "Umuulan tuwing Lunes sa Maynila.",
    ])
    def test_time_phrase_on_either_side_of_the_place(
        self, sentence: str
    ) -> None:
        f = _only_parse(sentence)
        _assert_weather_clause(f, "ulan")
        place, time = sorted(
            f.feats["ADJUNCT"], key=lambda m: "TIME_FRAME" in m.feats
        )
        assert place.feats["LEMMA"] == "maynila"
        assert "TIME_FRAME" in time.feats

    def test_inside_a_subordinate_clause(self) -> None:
        f = _only_parse("Kung uulan sa Maynila, aalis ako.")
        (condition,) = f.feats["ADJUNCT"]
        _assert_weather_clause(condition, "ulan")
        assert _lemmas(condition, "ADJUNCT") == ["maynila"]

    def test_negated(self) -> None:
        f = _only_parse("Hindi umulan sa Maynila.")
        assert f.feats["POLARITY"] == "NEG"
        assert _lemmas(f, "ADJUNCT") == ["maynila"]


class TestSubjects:
    def test_weather_verb_can_take_a_subject(self) -> None:
        for f in _parses("Bumaha ang alak sa kasalan."):
            assert f.feats["PRED"] == "BAHA <SUBJ>"
            assert f.feats["SUBJ"].feats["LEMMA"] == "alak"
        assert _only_parse("Bumaha ang alak.").feats["SUBJ"].feats[
            "LEMMA"
        ] == "alak"

    @pytest.mark.parametrize("sentence", [
        "Kumain.",
        "Kumain nang mabilis.",
        "Kumain sa bahay.",
        "Pumunta sa bahay.",
    ])
    def test_other_verbs_still_need_one(self, sentence: str) -> None:
        assert _parses(sentence) == []


    @pytest.mark.parametrize("sentence", [
        "Nabaha.",      # got flooded
        "Nagpabaha.",   # caused a flood
        "Nalindol.",
    ])
    def test_other_forms_of_weather_verbs_need_one(
        self, sentence: str
    ) -> None:
        assert _parses(sentence) == []
        assert len(_parses(sentence.replace(".", " ang bahay."))) == 1


class TestNounsUnchanged:
    @pytest.mark.parametrize("noun", [
        "hangin", "kidlat", "kulog", "bagyo", "araw",
    ])
    def test_noun(self, noun: str) -> None:
        (candidates,) = analyze_tokens(tokenize(noun))
        assert [(a.pos, a.lemma) for a in candidates] == [("NOUN", noun)]
        f = _only_parse(f"Malakas ang {noun}.")
        assert f.feats["SUBJ"].feats["LEMMA"] == noun
