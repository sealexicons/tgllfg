# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Where someone or something is from (*galing sa*, *taga-bukid*), what a trip
goes to (*biyahe papunta sa*), *kabila*, *nasa may*, and *dahil sa* as the
predicate (#334)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.text import split_taga_prefix, tokenize

from .fstructures import best, only, readings, sub


def _prepositions(f: FStructure) -> list[tuple[object, object]]:
    """The preposition and its noun, for each such phrase in ``ADJUNCT``."""
    members = f.feats.get("ADJUNCT", frozenset())
    assert isinstance(members, frozenset)
    return [
        (m.feats["LEMMA"], sub(m, "OBJ").feats.get("LEMMA"))
        for m in members if isinstance(m, FStructure) and "PREP_TYPE" in m.feats
    ]


def _assert_from(f: FStructure, place: str, word: str = "galing") -> None:
    assert f.feats["PRED"] == "BE-PP <SUBJ>"
    phrase = sub(f, "PRED-PP")
    assert (phrase.feats["LEMMA"], phrase.feats["PREP_TYPE"]) == (word, "SOURCE")
    assert sub(phrase, "OBJ").feats["LEMMA"] == place


class TestGaling:
    """*Galing* "from" is used like *mula* and *buhat* (Schachter & Otanes 1972
    §4.20, Kroeger 1991 ch. 5 (44), (47))."""

    @pytest.mark.parametrize(("text", "place"), [
        ("Galing sa Maynila siya.", "maynila"),
        ("Galing sa Maynila si Ben.", "maynila"),
        ("Galing sa Amerika ang pakete.", "amerika"),
        ("Galing kay Ana ang sulat.", "ana"),
        ("Galing Osaka ang lolo ko.", "osaka"),
        ("Hindi siya galing sa Maynila.", "maynila"),
        ("Ang babae ay galing sa Maynila.", "maynila"),
    ])
    def test_predicate(self, text: str, place: str) -> None:
        for f in readings(text):
            _assert_from(f, place)
        best(text)

    @pytest.mark.parametrize("text", [
        "Galing siya sa Maynila.",
        "Galing ba siya sa Maynila?",
        "Galing si Ben sa Maynila.",
        "Galing dati si Ben sa Maynila.",
        "Hindi galing si Ben sa Maynila.",
    ])
    def test_subject_before_the_place(self, text: str) -> None:
        f = best(text)
        _assert_from(f, "maynila")
        assert sub(f, "SUBJ").feats["CASE"] == "NOM"

    @pytest.mark.parametrize(("text", "word"), [
        ("Buhat siya sa Maynila.", "buhat"),
        ("Mula siya sa Maynila.", "mula"),
    ])
    def test_other_words_for_from(self, text: str, word: str) -> None:
        _assert_from(best(text), "maynila", word)

    @pytest.mark.parametrize("text", [
        "Saan ka galing?", "Saan ka ba galing?", "Saan galing ang kaibigan mo?",
    ])
    def test_where_from(self, text: str) -> None:
        f = best(text)
        _assert_from(f, "saan")
        assert (f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == ("WH", "saan")

    def test_from_which_country(self) -> None:
        f = best("Sa anong bansa ka galing?")
        _assert_from(f, "bansa")
        assert (f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == ("WH", "ano")

    @pytest.mark.parametrize(("text", "place"), [
        ("Sa Pilipinas galing ang mga damit ko.", "pilipinas"),
        ("Sa Pilipinas pa galing ang mga damit ko.", "pilipinas"),
        ("Sa Maynila siya galing.", "maynila"),
    ])
    def test_place_first(self, text: str, place: str) -> None:
        f = best(text)
        _assert_from(f, place)
        assert sub(f, "FOCUS").feats["LEMMA"] == place

    @pytest.mark.parametrize("text", [
        "Dumating si Ana galing sa Maynila.",
        "Galing sa Maynila dumating si Ana.",
    ])
    def test_with_a_verb(self, text: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "DATING <SUBJ>"
        assert _prepositions(f) == [("galing", "maynila")]

    def test_describes_a_noun(self) -> None:
        woman = sub(best("Dumating ang babaeng galing sa Maynila."), "SUBJ")
        assert woman.feats["LEMMA"] == "babae"
        _assert_from(only(woman, "ADJ"), "maynila")

    def test_skill(self) -> None:
        assert best("Magaling siya.").feats["ADJ_LEMMA"] == "galing"
        f = best("Galing niya ang hinahangaan ko.")
        assert f.feats["N_LEMMA"] == "galing"


class TestTagaAndANoun:
    """Zamar 2023 §4.1.3.6."""

    @pytest.mark.parametrize(("text", "place"), [
        ("Taga-bukid siya.", "bukid"),
        ("Tagabukid siya.", "bukid"),
        ("Tagabundok siya.", "bundok"),
        ("Hindi siya tagabaryo.", "baryo"),
        ("Taga-probinsiya si Juan.", "probinsiya"),
        ("Tagalungsod si Juan.", "lungsod"),
        ("Taga-ilog sila.", "ilog"),
    ])
    def test_place(self, text: str, place: str) -> None:
        for f in readings(text):
            assert sub(f, "N_ORIGIN").feats["LEMMA"] == place
        best(text)

    def test_in_a_noun_phrase(self) -> None:
        subject = sub(best("Dumating ang mga tagabundok."), "SUBJ")
        assert sub(subject, "ORIGIN").feats["LEMMA"] == "bundok"

    @pytest.mark.parametrize("text", [
        "tagaluto", "taga-luto", "tagalabas", "tagalinis", "taga-hanga",
    ])
    def test_not_a_place(self, text: str) -> None:
        tokens = tokenize(text)
        assert split_taga_prefix(tokens) == tokens


class TestTrips:
    """The phrase right behind a noun such as *biyahe* says where the trip goes
    or starts."""

    @pytest.mark.parametrize(("text", "role", "phrase"), [
        ("Mahaba ang biyahe papunta sa Cebu.", "SUBJ", ("papunta", "cebu")),
        ("Mahaba ang biyahe patungo sa Cebu.", "SUBJ", ("patungo", "cebu")),
        ("Mahaba ang biyahe papuntang Cebu.", "SUBJ", ("papunta", "cebu")),
        ("Mahaba ang biyahe mula sa Cebu.", "SUBJ", ("mula", "cebu")),
        ("Natapos ang biyahe niya papunta sa Cebu.", "SUBJ",
         ("papunta", "cebu")),
        ("Ilang oras ang biyahe papunta sa Corregidor?", "SUBJ",
         ("papunta", "corregidor")),
        ("Bumili ako ng tiket papunta sa Cebu.", "OBJ", ("papunta", "cebu")),
        ("May biyahe papunta sa Cebu.", "SUBJ", ("papunta", "cebu")),
        ("Mahaba ang unang biyahe ni Ana papunta sa Cebu.", "SUBJ",
         ("papunta", "cebu")),
    ])
    def test_where_it_goes(
        self, text: str, role: str, phrase: tuple[str, str]
    ) -> None:
        f = best(text)
        assert _prepositions(sub(f, role)) == [phrase]
        assert _prepositions(f) == []

    @pytest.mark.parametrize("text", [
        "Sumakay ako ng bus papunta sa Cebu.",
        "Tumakbo ang bata papunta sa bahay.",
        "Naglakad siya pagkatapos ng biyahe, papunta sa bahay.",
    ])
    def test_going_somewhere(self, text: str) -> None:
        for f in readings(text):
            [(word, _)] = [p for p in _prepositions(f) if p[0] == "papunta"]
            assert word == "papunta"


class TestNamesOfPlaces:
    """A noun with the feature ``PLACE`` can still be part of a name."""

    @pytest.mark.parametrize(("text", "name"), [
        ("Mataas ang Bundok Apo.", "bundok apo"),
        ("Malaki ang Isla Boracay.", "isla boracay"),
    ])
    def test_noun_and_name(self, text: str, name: str) -> None:
        assert sub(best(text), "SUBJ").feats["LEMMA"] == name


class TestKabila:
    """*Kabila* "the other side" (Zamar 2023 ch. 3, the table of places)."""

    @pytest.mark.parametrize("text", [
        "Tumawid siya sa kabila.", "Huwag kang tumawid sa kabila.",
    ])
    def test_across(self, text: str) -> None:
        assert only(best(text), "ADJUNCT").feats["LEMMA"] == "kabila"

    def test_across_the_lake(self) -> None:
        place = sub(best("Nasa kabila ng lawa ang bayan."), "LOCATION")
        assert place.feats["LEMMA"] == "kabila"
        assert sub(place, "POSS").feats["LEMMA"] == "lawa"

    def test_the_other_house(self) -> None:
        house = sub(best("Nasa kabilang bahay si Juan."), "LOCATION")
        assert house.feats["LEMMA"] == "bahay"
        assert only(house, "ADJ-MOD").feats["LEMMA"] == "kabila"


class TestNear:
    """*May* after *nasa* or *sa*: "around, near" (Schachter & Otanes 1972
    §4.19, §6.9)."""

    @pytest.mark.parametrize(("text", "place"), [
        ("Nasa may bahay si Juan.", "bahay"),
        ("Nasa may Baguio ang gusali.", "baguio"),
        ("Nasa may gitna ng silid ang mesa.", "gitna"),
        ("Ang babae ay nasa may simbahan.", "simbahan"),
    ])
    def test_nasa_may(self, text: str, place: str) -> None:
        for f in readings(text):
            assert f.feats["PRED"] == "LOC <SUBJ>"
            location = sub(f, "LOCATION")
            assert location.feats["LEMMA"] == place
            assert location.feats["APPROX"] is True
        best(text)

    @pytest.mark.parametrize(("text", "place"), [
        ("Nakita ko sila sa may teatro.", "teatro"),
        ("Nakita ko sila sa may harap ng teatro.", "harap"),
        ("Nakatayo siya sa may bintana.", "bintana"),
    ])
    def test_sa_may(self, text: str, place: str) -> None:
        location = only(best(text), "ADJUNCT")
        assert location.feats["LEMMA"] == place
        assert location.feats["APPROX"] is True

    def test_plain_nasa(self) -> None:
        location = sub(best("Nasa bahay si Juan."), "LOCATION")
        assert "APPROX" not in location.feats

    def test_someone_who_has_something(self) -> None:
        """``Sa may sakit`` is "to the sick", not "near the illness"."""
        for f in readings("Tumulong siya sa may sakit."):
            assert "APPROX" not in only(f, "ADJUNCT").feats


class TestReasonAsPredicate:
    @pytest.mark.parametrize(("text", "reason"), [
        ("Dahil sa ulan ang baha.", "ulan"),
        ("Ang baha ay dahil sa ulan.", "ulan"),
        ("Hindi dahil sa ulan ang baha.", "ulan"),
    ])
    def test_reason(self, text: str, reason: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "BE-PP <SUBJ>"
        assert sub(f, "PRED-PP").feats["PREP_TYPE"] == "REASON"
        assert sub(f, "PRED-PP", "OBJ").feats["LEMMA"] == reason
        assert sub(f, "SUBJ").feats["LEMMA"] == "baha"

    def test_reason_for_what_happens(self) -> None:
        f = best("Dahil sa iyo ako nahuli.")
        assert f.feats["PRED"] != "BE-PP <SUBJ>"


class TestInWhichPlace:
    @pytest.mark.parametrize(("text", "word"), [
        ("Sa aling bahay ang miting?", "alin"),
        ("Sa anong bahay siya?", "ano"),
    ])
    def test_question(self, text: str, word: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "BE-LOC <SUBJ>"
        assert (f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == ("WH", word)
        assert sub(f, "LOC").feats["LEMMA"] == "bahay"
