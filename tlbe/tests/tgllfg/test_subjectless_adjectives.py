# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Adjectives that describe a place or a moment without a subject:
*Mainit dito*, *Mainit na*, *Mas mainit sa bahay kaysa sa labas* (#292).
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _only(text: str) -> FStructure:
    [f] = _all(text)
    return f


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _members(f: FStructure, name: str) -> list[FStructure]:
    members = f.feats.get(name, frozenset())
    assert isinstance(members, frozenset)
    return [m for m in members if isinstance(m, FStructure)]


def _modifiers(f: FStructure) -> list[str]:
    """What modifies the clause: the lemma, or the deixis of *dito*."""
    return sorted(
        str(m.feats.get("LEMMA") or m.feats.get("DEIXIS"))
        for m in _members(f, "ADJUNCT")
    )


def _clitics(f: FStructure) -> list[str]:
    return sorted(
        str(m.feats.get("ASPECT_PART") or m.feats.get("LEMMA"))
        for m in _members(f, "ADJ")
    )


def _assert_no_subject(f: FStructure, lemma: str) -> None:
    """The adjective is the predicate, and nothing in the sentence is
    what it describes."""
    assert f.feats["PRED"] == "ADJ <SUBJ>"
    assert f.feats["ADJ_LEMMA"] == lemma
    assert f.feats["IMPERSONAL"] is True
    assert _sub(f, "SUBJ").feats == {"PRED": "PRO"}


class TestPlace:
    @pytest.mark.parametrize(("text", "lemma", "modifiers"), [
        ("Mainit dito.", "init", ["PROX"]),
        ("Mainit sa Maynila.", "init", ["maynila"]),
        ("Tahimik sa bahay.", "tahimik", ["bahay"]),
        ("Madilim sa kuwarto ko.", "dilim", ["kuwarto"]),
        ("Mainit na mainit dito.", "init", ["PROX"]),
        ("Mainit na mainit dito sa tag-init.", "init", ["PROX", "init"]),
        ("Pinakamalamig dito.", "lamig", ["PROX"]),
        ("Pinakamalamig dito tuwing Disyembre.", "lamig", ["None", "PROX"]),
        ("Napakainit dito.", "init", ["PROX"]),
        ("Masyadong mainit dito.", "init", ["PROX"]),
        ("Medyo mainit dito.", "init", ["PROX"]),
        ("Laging mainit dito.", "init", ["PROX"]),
        ("Mahanging-mahangin sa Maynila.", "hangin", ["maynila"]),
        ("Mainit kahapon sa Maynila.", "init", ["kahapon", "maynila"]),
        ("Mainit sa Maynila kahapon.", "init", ["kahapon", "maynila"]),
        ("Maulan dito sa taglagas.", "ulan", ["PROX", "taglagas"]),
    ])
    def test_place(
        self, text: str, lemma: str, modifiers: list[str]
    ) -> None:
        f = _all(text)[0]
        _assert_no_subject(f, lemma)
        assert _modifiers(f) == modifiers

    @pytest.mark.parametrize(("adjective", "verb"), [
        ("Mainit dito.", "Lumindol dito."),
        ("Mainit sa Maynila kahapon.", "Lumindol sa Maynila kahapon."),
        ("Mainit kahapon.", "Lumindol kahapon."),
    ])
    def test_same_analysis_as_weather_verbs(
        self, adjective: str, verb: str
    ) -> None:
        a, v = _only(adjective), _only(verb)
        assert _sub(a, "SUBJ").feats == _sub(v, "SUBJ").feats
        assert _modifiers(a) == _modifiers(v)

    def test_question(self) -> None:
        f = _only("Mainit ba sa bahay?")
        _assert_no_subject(f, "init")
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert _modifiers(f) == ["bahay"]

    @pytest.mark.parametrize("text", [
        "Hindi mainit dito.",
        "Hindi dito mainit.",
    ])
    def test_negated(self, text: str) -> None:
        f = _only(text)
        _assert_no_subject(f, "init")
        assert f.feats["POLARITY"] == "NEG"
        assert _modifiers(f) == ["PROX"]

    def test_place_between_hindi_and_weather_verb(self) -> None:
        f = _only("Hindi dito umuulan tuwing Marso.")
        assert f.feats["PRED"] == "ULAN <SUBJ>"
        assert f.feats["POLARITY"] == "NEG"
        assert _modifiers(f) == ["None", "PROX"]

    def test_subject_is_kept(self) -> None:
        for text in ("Mainit sa Maynila ang bahay.", "Mainit ang bahay."):
            for f in _all(text):
                assert _sub(f, "SUBJ").feats["LEMMA"] == "bahay"
                assert "IMPERSONAL" not in f.feats


class TestComparison:
    @pytest.mark.parametrize(("text", "place", "standard"), [
        ("Mas mainit sa bahay kaysa sa labas.", "bahay", "labas"),
        ("Mas mainit sa Pilipinas kaysa sa Hapon.", "pilipinas", "hapon"),
    ])
    def test_two_places(self, text: str, place: str, standard: str) -> None:
        f = _only(text)
        _assert_no_subject(f, "init")
        assert f.feats["COMP_DEGREE"] == "COMPARATIVE"
        roles = {
            m.feats["LEMMA"]: m.feats.get("ROLE")
            for m in _members(f, "ADJUNCT")
        }
        assert roles == {place: None, standard: "STANDARD"}


class TestNaAndPa:
    @pytest.mark.parametrize(("text", "lemma", "clitics"), [
        ("Mainit na.", "init", ["ALREADY"]),
        ("Mainit pa.", "init", ["STILL"]),
        ("Madilim na.", "dilim", ["ALREADY"]),
        ("Maaga pa.", "aga", ["STILL"]),
        ("Maulan pa rin.", "ulan", ["STILL", "rin"]),
        ("Mainit na mainit na.", "init", ["ALREADY"]),
        ("Hindi pa madilim.", "dilim", ["STILL"]),
    ])
    def test_moment(
        self, text: str, lemma: str, clitics: list[str]
    ) -> None:
        f = _all(text)[0]
        _assert_no_subject(f, lemma)
        assert _clitics(f) == clitics

    @pytest.mark.parametrize(("text", "modifier"), [
        ("Mainit na ngayon.", "ngayon"),
        ("Mainit na dito.", "PROX"),
        ("Mainit na sa bahay.", "bahay"),
    ])
    def test_before_a_time_or_place(self, text: str, modifier: str) -> None:
        f = _only(text)
        _assert_no_subject(f, "init")
        assert _clitics(f) == ["ALREADY"]
        assert _modifiers(f) == [modifier]

    def test_place_and_time_are_two_phrases(self) -> None:
        assert _modifiers(_only("Mainit dito ngayon.")) == ["PROX", "ngayon"]


class TestNapakaWithNg:
    @pytest.mark.parametrize(("text", "described"), [
        ("Napakaganda ng bahay.", "bahay"),
        ("Napakaganda ng tanawin.", "tanawin"),
        ("Napakaganda ng tanawin sa bayan ko.", "tanawin"),
        ("Hindi napakaganda ng bahay.", "bahay"),
    ])
    def test_the_ng_phrase_is_described(
        self, text: str, described: str
    ) -> None:
        found = _all(text)
        assert found
        for f in found:
            assert f.feats["ADJ_LEMMA"] == "ganda"
            assert _sub(f, "SUBJ").feats["LEMMA"] == described
            assert "IMPERSONAL" not in f.feats


class TestStates:
    @pytest.mark.parametrize(("text", "lemma", "already"), [
        ("Gutom ako.", "gutom", False),
        ("Gutom na ako.", "gutom", True),
        ("Gutom na ang bata.", "gutom", True),
        ("Handa na ang bata.", "handa", True),
        ("Handa na ba kayo?", "handa", True),
        ("Busog na siya.", "busog", True),
        ("Uhaw na uhaw siya.", "uhaw", False),
    ])
    def test_state_of_a_person(
        self, text: str, lemma: str, already: bool
    ) -> None:
        f = _all(text)[0]
        assert f.feats["PRED"] == "ADJ <SUBJ>"
        assert f.feats["ADJ_LEMMA"] == lemma
        assert _sub(f, "SUBJ").feats["CASE"] == "NOM"
        assert ("ALREADY" in _clitics(f)) == already

    def test_party_food_is_still_a_noun(self) -> None:
        f = _only("Nasaan ang handa mo?")
        assert f.feats["PRED"] == "ADV <SUBJ>"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "handa"

    def test_states_make_no_exclamation(self) -> None:
        assert _all("Ang gutom niya!") == []
        assert _only("Ang tahimik ng bahay!").feats["EXCLAM"] is True
        assert _only("Ang pagod ko!").feats["EXCLAM"] is True


class TestStillNoSentence:
    """A missing subject is only understood as "it" with an adjective for
    the surroundings, and with a place, a time, *na* or *pa*. Nothing else
    may be mentioned that the adjective could be about."""

    @pytest.mark.parametrize("text", [
        "Mainit.",
        "Mainit ba?",
        "Hindi mainit.",
        "Mabait.",
        "Mabait dito.",
        "Mabait na.",
        "Mabait sa bahay.",
        "Gutom na.",
        "Mabait ngayon.",
        "Gutom na ngayon.",
        "Mainitin dito.",
        "Mahilig sa isda.",
    ])
    def test_no_parse(self, text: str) -> None:
        assert _all(text) == []

    @pytest.mark.parametrize("text", [
        # The subject of the first clause
        "Mabait siya at tahimik sa bahay.",
        "Mabait siya at tahimik dito.",
        "Mabait ang bata, pero tahimik sa bahay.",
        "Masarap ang kape at mainit pa.",
        "Masarap ang kape at mainit ngayon.",
        "May kape pero malamig na.",
        "Wala siyang kaibigan at tahimik sa klase.",
        "Sinabi niya na dumating ang kape pero malamig na.",
        "Nahihiya siya kaya tahimik sa klase.",
        # Something in the main clause
        "Kinain niya ang isda dahil mainit pa.",
        "Kakainin ko ang isda kapag malamig na.",
        "Kapag malamig na, inumin mo ang kape.",
        "Nang dumating ang kape, mainit pa.",
        "Pagkatapos dumating ang kape, mainit pa.",
        "Mabait siya kahit maingay sa klase.",
        "Kumain na siya habang mainit pa.",
        # How something is done
        "Kumain siya nang tahimik sa bahay.",
        "Kumain siya nang tahimik dito.",
        "Nang dumating siya, kumain siya nang tahimik sa bahay.",
        # A person
        "Mainit kay Maria.",
        "Tahimik sa kanya.",
        "Huwag maingay dito.",
        "Mainit na kape sa bahay.",
    ])
    def test_surroundings_are_not_guessed(self, text: str) -> None:
        assert _all(text) == []

    def test_surroundings_in_a_joined_clause(self) -> None:
        for text, joined in (
            ("Mainit dito at umalis siya.", "AND"),
            ("Mainit dito at mainit ang kape.", "AND"),
            ("Mainit dito at umalis ang mainit na bata.", "AND"),
            ("Umalis siya kaya tahimik dito.", "SO"),
            ("Umuulan at malamig dito.", "AND"),
        ):
            f = _all(text)[0]
            assert f.feats["COORD"] == joined
            [clause] = [
                m for m in _members(f, "CONJUNCTS") if "IMPERSONAL" in m.feats
            ]
            assert _sub(clause, "SUBJ").feats == {"PRED": "PRO"}, text

    def test_surroundings_in_a_subordinate_clause(self) -> None:
        for text in (
            "Umalis siya dahil mainit dito.",
            "Kapag mainit dito, umaalis ako.",
        ):
            [clause] = _members(_all(text)[0], "ADJUNCT")
            _assert_no_subject(clause, "init")

    def test_when_it_was_hot(self) -> None:
        f = _only("Nang mainit dito, umalis siya.")
        [when] = _members(f, "ADJUNCT")
        assert when.feats["SUBORD_TYPE"] == "TEMP_WHEN"
        assert _sub(when, "SUBJ").feats == {"PRED": "PRO"}
