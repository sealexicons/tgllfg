# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Wala* "not at" with the subject before the place: *Wala siya sa
bahay*, and without a place: *Wala siya* (#289)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _first(text: str) -> FStructure:
    found = _all(text)
    assert found, text
    return found[0]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _members(f: FStructure, name: str) -> list[FStructure]:
    members = f.feats.get(name, frozenset())
    assert isinstance(members, frozenset)
    return [m for m in members if isinstance(m, FStructure)]


def _shape(value: object) -> object:
    """`value` without node ids, for comparing two analyses."""
    if isinstance(value, FStructure):
        return {k: _shape(v) for k, v in value.feats.items()}
    if isinstance(value, frozenset):
        return sorted((_shape(v) for v in value), key=repr)
    return value


def _assert_not_at(f: FStructure) -> None:
    assert f.feats["PRED"] == "BE-LOC <SUBJ>"
    assert f.feats["CLAUSE_TYPE"] == "LOCATIVE_CLEFT"
    assert f.feats["POLARITY"] == "NEG"


def _assert_understood_place(f: FStructure) -> None:
    _assert_not_at(f)
    assert _shape(f.feats["LOC"]) == {"PRED": "PRO"}


class TestPlaceAfterTheSubject:
    @pytest.mark.parametrize(("text", "place_first"), [
        ("Wala ang bata sa bahay.", "Wala sa bahay ang bata."),
        ("Wala si Juan sa bahay.", "Wala sa bahay si Juan."),
        ("Wala ang bata dito.", "Wala dito ang bata."),
        ("Wala na si Juan rito.", "Wala na rito si Juan."),
        ("Wala ang libro kay Juan.", "Wala kay Juan ang libro."),
    ])
    def test_same_analysis_as_place_first(
        self, text: str, place_first: str
    ) -> None:
        f = _first(text)
        _assert_not_at(f)
        assert _shape(f) == _shape(_first(place_first))

    @pytest.mark.parametrize(("text", "number", "place"), [
        ("Wala siya sa bahay.", "SG", "bahay"),
        ("Wala ako sa aklatan.", "SG", "aklatan"),
        ("Wala siya sa opisina.", "SG", "opisina"),
        ("Wala sila sa bahay.", "PL", "bahay"),
    ])
    def test_pronoun(self, text: str, number: str, place: str) -> None:
        [f] = _all(text)
        _assert_not_at(f)
        subject = _sub(f, "SUBJ")
        assert (subject.feats["CASE"], subject.feats["NUM"]) == ("NOM", number)
        location = _sub(f, "LOC")
        assert (location.feats["CASE"], location.feats["LEMMA"]) == ("DAT", place)

    def test_demonstrative_place(self) -> None:
        [f] = _all("Wala siya dito.")
        _assert_not_at(f)
        assert _sub(f, "SUBJ").feats["NUM"] == "SG"
        assert _sub(f, "LOC").feats["DEIXIS"] == "PROX"

    def test_question(self) -> None:
        [f] = _all("Wala ba siya sa bahay?")
        _assert_not_at(f)
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert _sub(f, "SUBJ").feats["NUM"] == "SG"
        assert _sub(f, "LOC").feats["LEMMA"] == "bahay"

    def test_owner_of_the_place(self) -> None:
        f = _first("Wala siya sa bahay ko.")
        _assert_not_at(f)
        assert _sub(_sub(f, "LOC"), "POSS").feats["CASE"] == "GEN"

    def test_place_with_a_person(self) -> None:
        f = _first("Wala siya sa akin.")
        _assert_not_at(f)
        assert _sub(f, "LOC").feats["CASE"] == "DAT"


class TestUnderstoodPlace:
    @pytest.mark.parametrize("text", [
        "Wala siya.", "Wala pa siya.", "Wala na siya.",
    ])
    def test_pronoun(self, text: str) -> None:
        [f] = _all(text)
        _assert_understood_place(f)
        assert _sub(f, "SUBJ").feats["CASE"] == "NOM"

    @pytest.mark.parametrize(("text", "lemma"), [
        ("Wala ang bata.", "bata"),
        ("Wala na si Juan.", "juan"),
    ])
    def test_noun(self, text: str, lemma: str) -> None:
        [f] = _all(text)
        _assert_understood_place(f)
        assert _sub(f, "SUBJ").feats["LEMMA"] == lemma

    def test_after_kung(self) -> None:
        f = _first("Ano ang gagawin ko kung wala ka?")
        [condition] = _members(f, "ADJUNCT")
        assert condition.feats["SUBORD_TYPE"] == "COND"
        _assert_understood_place(condition)
        assert _sub(condition, "SUBJ").feats["NUM"] == "SG"

    def test_not_the_subject_of_the_main_clause(self) -> None:
        """*Ka* belongs to *wala*: not "you aren't complete"."""
        for f in _all("Hindi kumpleto kung wala ka."):
            _assert_understood_place(_sub(f, "SUBJ"))


class TestTimeIsNotThePlace:
    @pytest.mark.parametrize(("text", "time"), [
        ("Wala ka sa Sabado.", "sabado"),
        ("Wala siya sa umaga.", "umaga"),
    ])
    def test_understood_place(self, text: str, time: str) -> None:
        [f] = _all(text)
        _assert_understood_place(f)
        [when] = _members(f, "ADJUNCT")
        assert when.feats["LEMMA"] == time

    def test_place_and_time(self) -> None:
        f = _first("Wala siya sa bahay sa Sabado.")
        _assert_not_at(f)
        assert _sub(f, "LOC").feats["LEMMA"] == "bahay"
        [when] = _members(f, "ADJUNCT")
        assert when.feats["LEMMA"] == "sabado"

    def test_adverb(self) -> None:
        [f] = _all("Wala siya sa bahay kahapon.")
        assert _sub(f, "LOC").feats["LEMMA"] == "bahay"
        [when] = _members(f, "ADJUNCT")
        assert when.feats["LEMMA"] == "kahapon"


class TestInsideASentence:
    def test_reason(self) -> None:
        f = _first("Umalis ako dahil wala siya sa bahay.")
        assert _sub(f, "SUBJ").feats["CASE"] == "NOM"
        [reason] = _members(f, "ADJUNCT")
        _assert_not_at(reason)
        assert _sub(reason, "SUBJ").feats["NUM"] == "SG"
        assert _sub(reason, "LOC").feats["LEMMA"] == "bahay"


class TestNotHaving:
    @pytest.mark.parametrize(("text", "thing"), [
        ("Wala akong isda sa bahay.", "isda"),
        ("Wala siyang aklat.", "aklat"),
        ("Wala ka bang bisikleta?", "bisikleta"),
        ("Wala pa siyang pera.", "pera"),
    ])
    def test_still_not_having(self, text: str, thing: str) -> None:
        found = _all(text)
        assert found
        for f in found:
            assert f.feats["PRED"] == "EXIST <SUBJ>"
            assert f.feats["HAVE"] is True
            owned = _sub(f, "SUBJ")
            assert owned.feats["LEMMA"] == thing
            assert _sub(owned, "POSSESSOR").feats["CASE"] == "NOM"


class TestWrongReadings:
    """No analysis is better than a wrong one."""

    @pytest.mark.parametrize("text", [
        # "I saw nothing", not "I, who saw, am not here"
        "Wala akong nakita.",
        "Wala siyang nakita sa bahay.",
        # not "he of money isn't here"
        "Wala siya ng pera.",
        "Wala siya nito.",
    ])
    def test_a_modified_pronoun_is_not_away(self, text: str) -> None:
        for f in _all(text):
            assert f.feats["PRED"] != "BE-LOC <SUBJ>"

    @pytest.mark.parametrize("text", [
        "Kumain ako, wala siya.",
        "Dumating si Juan, wala si Maria.",
    ])
    def test_wala_does_not_contrast_two_subjects(self, text: str) -> None:
        """Not "I, not he, ate", which is *Kumain ako, hindi siya*. These are
        two clauses (#332)."""
        for f in _all(text):
            assert f.feats["COORD"] == "JUXT"
            assert "SUBJ" not in f.feats

    def test_hindi_still_contrasts_two_subjects(self) -> None:
        f = _first("Kumain si Juan, hindi si Maria.")
        assert _sub(f, "SUBJ").feats["COORD"] == "BUT_NOT"

    def test_only_a_place_can_be_the_predicate(self) -> None:
        """Not "I am not he who arrived" or "the child isn't yesterday"."""
        for text in ("Wala siya nang dumating ako.", "Wala kahapon ang bata."):
            for f in _all(text):
                _assert_not_at(f)

    def test_place_after_a_time(self) -> None:
        """Not an understood place, with *sa bahay* describing *Sabado*."""
        for f in _all("Wala siya sa Sabado sa bahay."):
            assert _shape(f.feats["LOC"]) != {"PRED": "PRO"}

    def test_two_people(self) -> None:
        f = _first("Wala sina Juan at Maria sa bahay.")
        _assert_not_at(f)
        assert _sub(f, "LOC").feats["LEMMA"] == "bahay"
        f = _first("Wala si Juan at si Maria.")
        _assert_understood_place(f)
        assert len(_members(_sub(f, "SUBJ"), "CONJUNCTS")) == 2
