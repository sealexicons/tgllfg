# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The place left as a *ng* phrase: *Lumabas ka ng bahay* (#288)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _place(f: FStructure) -> tuple[object, object]:
    """Case and lemma of the only adjunct of `f`."""
    adjuncts = f.feats["ADJUNCT"]
    assert isinstance(adjuncts, frozenset)
    [place] = adjuncts
    assert isinstance(place, FStructure)
    return place.feats["CASE"], place.feats["LEMMA"]


class TestPlaceLeft:
    @pytest.mark.parametrize(("text", "place"), [
        ("Lumabas ka ng bahay.", "bahay"),
        ("Umalis ako ng Maynila.", "maynila"),
        ("Umalis si Maria ng bahay.", "bahay"),
        ("Umalis ng bahay si Maria.", "bahay"),
        ("Umalis ng bahay ang bata.", "bahay"),
        ("Hindi ako umaalis ng bahay.", "bahay"),
        ("Hindi makaalis ng bahay si Maria.", "bahay"),
        ("Huwag kang lumabas ng bahay.", "bahay"),
        ("Huwag lumabas ng bahay.", "bahay"),
        ("Bawal kang lumabas ng bahay.", "bahay"),
    ])
    def test_clause(self, text: str, place: str) -> None:
        [f] = _all(text)
        assert _place(f) == ("GEN", place)
        assert "OBJ" not in f.feats
        assert "POSS" not in _sub(f, "SUBJ").feats

    @pytest.mark.parametrize("text", [
        "Dapat kang lumabas ng bahay.",
        "Gusto kong umalis ng bahay.",
    ])
    def test_complement(self, text: str) -> None:
        [f] = _all(text)
        assert _place(_sub(f, "XCOMP")) == ("GEN", "bahay")

    def test_relative_clause(self) -> None:
        f = _all("Tumakbo ang batang umalis ng bahay.")[0]
        relatives = _sub(f, "SUBJ").feats["ADJ"]
        assert isinstance(relatives, frozenset)
        [relative] = relatives
        assert isinstance(relative, FStructure)
        assert _place(relative) == ("GEN", "bahay")


    def test_time_after_the_place(self) -> None:
        f = _all("Umalis siya ng bahay sa umaga.")[0]
        adjuncts = f.feats["ADJUNCT"]
        assert isinstance(adjuncts, frozenset)
        assert {
            (a.feats["CASE"], a.feats["LEMMA"])
            for a in adjuncts if isinstance(a, FStructure)
        } == {("GEN", "bahay"), ("DAT", "umaga")}


class TestNotAPlace:
    def test_owner_of_the_one_who_leaves(self) -> None:
        [f] = _all("Umalis ang anak ng kapitbahay.")
        assert _sub(_sub(f, "SUBJ"), "POSS").feats["LEMMA"] == "kapitbahay"
        assert "ADJUNCT" not in f.feats

    def test_maria_and_i(self) -> None:
        [f] = _all("Umalis kami ni Maria.")
        assert _sub(_sub(f, "SUBJ"), "POSS").feats["LEMMA"] == "maria"

    @pytest.mark.parametrize(("text", "who"), [
        ("Umalis kami ng asawa ko.", "asawa"),
        ("Umalis kami ng mga kaibigan ko.", "kaibigan"),
        ("Umalis sila ng nanay niya.", "nanay"),
        ("Umalis kami ng aking asawa.", "asawa"),
    ])
    def test_my_spouse_and_i(self, text: str, who: str) -> None:
        found = _all(text)
        assert found
        for f in found:
            assert _sub(_sub(f, "SUBJ"), "POSS").feats["LEMMA"] == who
            assert "ADJUNCT" not in f.feats

    @pytest.mark.parametrize("text", [
        "Umalis ako ng Linggo.",
        "Umalis ako ng alas otso.",
        "Umalis siya ng tatlong araw.",
        "Umalis siya ng isang oras.",
    ])
    def test_time(self, text: str) -> None:
        assert all("ADJUNCT" not in f.feats for f in _all(text))


class TestTakeOut:
    """*Maglabas* "take out" has an object, and leaves nothing."""

    @pytest.mark.parametrize("text", [
        "Naglabas siya ng pera.", "Maglabas ka ng pera.",
    ])
    def test_actor_voice(self, text: str) -> None:
        [f] = _all(text)
        assert f.feats["PRED"] == "LABAS <SUBJ, OBJ>"
        assert _sub(f, "OBJ").feats["LEMMA"] == "pera"

    def test_conveyance_voice(self) -> None:
        [f] = _all("Ilabas mo ang pera.")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "pera"
        assert _sub(f, "OBJ-AGENT").feats["NUM"] == "SG"
