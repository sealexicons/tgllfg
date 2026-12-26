# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Gusto*, *ayaw* and *kailangan* with a *ng* object, and questions
about what is wanted (#287)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _best(text: str) -> FStructure:
    found = _all(text)
    assert found, text
    return found[0]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _only(f: FStructure, name: str) -> FStructure:
    members = f.feats[name]
    assert isinstance(members, frozenset)
    [member] = members
    assert isinstance(member, FStructure)
    return member


def _is_pronoun(f: FStructure) -> bool:
    return "PRED" not in f.feats and f.feats.get("CASE") == "GEN"


class TestNgObject:
    @pytest.mark.parametrize(("text", "pred", "wanted"), [
        ("Gusto ko ng isda.", "WANT <SUBJ, OBJ>", "isda"),
        ("Ayaw niya ng pansit.", "DISLIKE <SUBJ, OBJ>", "pansit"),
        ("Kailangan ko ng isda.", "KAILANGAN <SUBJ, OBJ>", "isda"),
        ("Gusto mo ba ng isda?", "WANT <SUBJ, OBJ>", "isda"),
        ("Hindi ko gusto ng isda.", "WANT <SUBJ, OBJ>", "isda"),
        ("Kailangan ko rin po ng manok.", "KAILANGAN <SUBJ, OBJ>", "manok"),
    ])
    def test_pronoun_wants(self, text: str, pred: str, wanted: str) -> None:
        [f] = _all(text)
        assert f.feats["PRED"] == pred
        assert _is_pronoun(_sub(f, "SUBJ"))
        assert "POSS" not in _sub(f, "SUBJ").feats
        assert _sub(f, "OBJ").feats["LEMMA"] == wanted

    @pytest.mark.parametrize(("text", "who", "wanted"), [
        ("Gusto ni Maria ng isda.", "maria", "isda"),
        ("Gusto ng bata ng isda.", "bata", "isda"),
        ("Ayaw ni Juan ng isda.", "juan", "isda"),
        ("Kailangan ng bata ng libro.", "bata", "libro"),
    ])
    def test_noun_wants(self, text: str, who: str, wanted: str) -> None:
        [f] = _all(text)
        assert _sub(f, "SUBJ").feats["LEMMA"] == who
        assert _sub(f, "OBJ").feats["LEMMA"] == wanted

    def test_quantified_object(self) -> None:
        [f] = _all("Gusto ko ng maraming isda.")
        assert _is_pronoun(_sub(f, "SUBJ"))
        assert _sub(f, "OBJ").feats["LEMMA"] == "isda"
        assert _sub(f, "OBJ").feats["QUANT"] == "MANY"

    def test_demonstrative_object(self) -> None:
        f = _best("Gusto niya nito.")
        assert _is_pronoun(_sub(f, "SUBJ"))
        assert _sub(f, "OBJ").feats["DEIXIS"] == "PROX"

    def test_joined_objects(self) -> None:
        f = _best("Gusto ko ng isda at kanin.")
        assert _is_pronoun(_sub(f, "SUBJ"))
        assert _sub(f, "OBJ").feats["COORD"] == "AND"


class TestWhoOwnsWhat:
    @pytest.mark.parametrize("text", [
        "Gusto ko ng isda ng bata.",
        "Gusto ni Maria ng isda ng bata.",
    ])
    def test_the_fish_never_owns_the_person(self, text: str) -> None:
        [f] = _all(text)
        assert "POSS" not in _sub(f, "SUBJ").feats
        assert _sub(f, "OBJ").feats["LEMMA"] == "isda"
        assert _sub(_sub(f, "OBJ"), "POSS").feats["LEMMA"] == "bata"

    def test_a_noun_can_have_an_owner(self) -> None:
        [f] = _all("Gusto ng kapatid ni Maria ng isda.")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "kapatid"
        assert _sub(_sub(f, "SUBJ"), "POSS").feats["LEMMA"] == "maria"
        assert _sub(f, "OBJ").feats["LEMMA"] == "isda"

    def test_maria_and_i(self) -> None:
        f = _best("Gusto namin ni Maria ng isda.")
        assert _sub(_sub(f, "SUBJ"), "POSS").feats["LEMMA"] == "maria"
        assert _sub(f, "OBJ").feats["LEMMA"] == "isda"


class TestNotAccepted:
    @pytest.mark.parametrize("text", [
        # A person is definite, so not a ng object (S&O §4.21)
        "Gusto ko ni Maria.",
        "Gusto ni Maria ko.",
        # No ng object with these
        "Kaya ko ng isda.",
        "Kilala ko ng bata.",
        "Dapat ko ng isda.",
        # Nothing says what is wanted
        "Gusto ko.",
    ])
    def test_no_parse(self, text: str) -> None:
        assert _all(text) == []


class TestWhatIsWanted:
    @pytest.mark.parametrize(("text", "wh", "adj"), [
        ("Ano ang gusto mo?", "ano", "gusto"),
        ("Sino ang gusto mo?", "sino", "gusto"),
        ("Alin ang gusto mo?", "alin", "gusto"),
        ("Ano ba ang gusto mo?", "ano", "gusto"),
        ("Ano ang ayaw mo?", "ano", "ayaw"),
        ("Sino ang kilala mo?", "sino", "kilala"),
    ])
    def test_pronoun_wants(self, text: str, wh: str, adj: str) -> None:
        [f] = _all(text)
        assert f.feats["Q_TYPE"] == "WH"
        assert f.feats["WH_LEMMA"] == wh
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"
        assert clause.feats["ADJ_LEMMA"] == adj
        assert _sub(clause, "SUBJ") == _sub(clause, "REL-PRO")
        assert _is_pronoun(_sub(clause, "OBJ-AGENT"))

    def test_noun_wants(self) -> None:
        [f] = _all("Ano ang gusto ni Maria?")
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert _sub(clause, "OBJ-AGENT").feats["LEMMA"] == "maria"

    def test_kailangan(self) -> None:
        f = _best("Ano ang kailangan mo?")
        assert f.feats["WH_LEMMA"] == "ano"
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert clause.feats["ADJ_LEMMA"] == "kailangan"
        assert _is_pronoun(_sub(clause, "OBJ-AGENT"))

    @pytest.mark.parametrize("adj", ["gusto", "ayaw", "kilala", "mahal"])
    def test_relative_clause(self, adj: str) -> None:
        f = _best(f"Kumain ang batang {adj} ko.")
        assert f.feats["PRED"] == "EAT <SUBJ>"
        bata = _sub(f, "SUBJ")
        assert bata.feats["LEMMA"] == "bata"
        clause = _only(bata, "ADJ")
        assert clause.feats["ADJ_LEMMA"] == adj
        assert _is_pronoun(_sub(clause, "OBJ-AGENT"))

    def test_which_game(self) -> None:
        f = _best("Ano ang gusto mong laro?")
        game = _sub(f, "SUBJ")
        assert game.feats["LEMMA"] == "laro"
        clause = _only(game, "ADJ")
        assert clause.feats["ADJ_LEMMA"] == "gusto"
        assert _is_pronoun(_sub(clause, "OBJ-AGENT"))


class TestUnchanged:
    def test_wanting_to_do_something(self) -> None:
        [f] = _all("Gusto kong kumain ng isda.")
        assert f.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert "OBJ" not in f.feats
        eat = _sub(f, "XCOMP")
        assert _sub(eat, "OBJ").feats["LEMMA"] == "isda"
        assert _sub(eat, "SUBJ") == _sub(f, "SUBJ")

    def test_ang_object(self) -> None:
        [f] = _all("Gusto ng bata ang isda.")
        assert f.feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "isda"
        assert _sub(f, "OBJ-AGENT").feats["LEMMA"] == "bata"


class TestWantedClauseIsNotARelative:
    @pytest.mark.parametrize("text", [
        "Gusto kong kumain ng isda.",
        "Gusto ni Maria na kumain ng isda.",
        "Ayaw ng batang magdala ng libro.",
    ])
    def test_one_analysis(self, text: str) -> None:
        [f] = _all(text)
        assert "XCOMP" in f.feats
        assert "OBJ" not in f.feats

    @pytest.mark.parametrize("text", [
        # The question is about the object of the second verb, which the
        # grammar can't express yet.
        "Ano ang gusto ni Maria na gawin ni Juan?",
        # "You Filipinos", not "Filipinos you love"
        "Mahal ninyong mga Pilipino ang bayan ninyo.",
        "Mahal kong mga Pilipino ang bata.",
    ])
    def test_no_wrong_parse(self, text: str) -> None:
        assert _all(text) == []


class TestWantedThingFirst:
    def test_ay(self) -> None:
        f = _best("Ang isda ay gusto ko.")
        assert f.feats["ADJ_LEMMA"] == "gusto"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "isda"
        assert _is_pronoun(_sub(f, "OBJ-AGENT"))
