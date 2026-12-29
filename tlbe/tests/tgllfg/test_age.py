# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Asking and telling age: *Ilang taon na ang bata?*, *Limang taon na siya*,
*Lima na ang bata* (#293).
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


def _clitics(f: FStructure) -> list[str]:
    return sorted(
        str(m.feats.get("ASPECT_PART") or m.feats.get("Q_TYPE"))
        for m in _members(f, "ADJ")
    )


def _conjuncts(f: FStructure) -> list[FStructure]:
    return sorted(
        _members(f, "CONJUNCTS"), key=lambda c: str(c.feats.get("PRED"))
    )


def _assert_years(f: FStructure, value: str) -> None:
    """The predicate is "`value` years", and *na* says "already"."""
    assert f.feats["PRED"] == "BE-N <SUBJ>"
    assert f.feats["N_LEMMA"] == "taon"
    assert f.feats["CARDINAL_VALUE"] == value
    assert _clitics(f) == ["ALREADY"]


def _question(text: str) -> FStructure:
    """The first parse. *Ilan* "a few" is the other one."""
    first, few = _all(text)
    assert few.feats.get("Q_TYPE") != "WH"
    return first


class TestAsking:
    @pytest.mark.parametrize(("text", "lemma"), [
        ("Ilang taon na ang bata?", "bata"),
        ("Ilang taon na ang tatay mo?", "tatay"),
        ("Ilang taon na si Perla?", None),
    ])
    def test_noun_subject(self, text: str, lemma: str | None) -> None:
        f = _question(text)
        assert f.feats["PRED"] == "WH <SUBJ>"
        assert f.feats["Q_TYPE"] == "WH"
        assert f.feats["WH_LEMMA"] == "ilan"
        assert f.feats["N_LEMMA"] == "taon"
        assert _clitics(f) == ["ALREADY"]
        subject = _sub(f, "SUBJ")
        assert "ADJ" not in subject.feats
        if lemma:
            assert subject.feats["LEMMA"] == lemma

    @pytest.mark.parametrize("text", [
        "Ilang taon na siya?", "Ilang taon ka na?", "Ilang taon na kayo?",
    ])
    def test_pronoun_subject(self, text: str) -> None:
        f = _question(text)
        assert (f.feats["PRED"], f.feats["N_LEMMA"]) == ("WH <SUBJ>", "taon")
        assert _clitics(f) == ["ALREADY"]
        assert _sub(f, "SUBJ").feats["CASE"] == "NOM"

    @pytest.mark.parametrize("text", [
        "Ilang taon na ba siya?", "Ilang taon na ba si Zaldy?",
    ])
    def test_ba_keeps_the_question_word(self, text: str) -> None:
        f = _question(text)
        assert (f.feats["Q_TYPE"], f.feats["N_LEMMA"]) == ("WH", "taon")
        assert _clitics(f) == ["ALREADY", "YES_NO"]

    def test_a_few_years(self) -> None:
        """Without a question mark, "a few" stays first."""
        assert _all("Ilang taon na ang bata.")[0].feats["PRED"] == "BE-N <SUBJ>"

    @pytest.mark.parametrize("text", [
        "Ilang bata ang kumain, di ba?", "Ilang anak mo ang kumain?",
    ])
    def test_other_readings_are_kept(self, text: str) -> None:
        assert _all(text)


class TestTelling:
    @pytest.mark.parametrize(("text", "value"), [
        ("Dalawang taon na ang bata.", "2"),
        ("Apat na taon na ang bata.", "4"),
        ("Labing-isang taon na ang bata.", "11"),
    ])
    def test_noun_subject(self, text: str, value: str) -> None:
        f = _only(text)
        _assert_years(f, value)
        assert _sub(f, "SUBJ").feats["LEMMA"] == "bata"

    @pytest.mark.parametrize("text", [
        "Dalawang taon na siya.", "Dalawang taon na ako.",
        "Dalawang taon ka na.", "Dalawang taon na si Maria.",
    ])
    def test_pronoun_or_name(self, text: str) -> None:
        _assert_years(_only(text), "2")

    @pytest.mark.parametrize(("text", "without_na"), [
        ("Limang taong gulang na ang bata.", "Limang taong gulang ang bata."),
        ("Mga limang taon na ang bata.", "Mga limang taon ang bata."),
        ("Halos limang taon na ang bata.", "Halos limang taon ang bata."),
    ])
    def test_longer_number_phrase(self, text: str, without_na: str) -> None:
        f, plain = _only(text), _only(without_na)
        assert _clitics(f) == ["ALREADY"]
        for name in ("PRED", "N_LEMMA", "CARDINAL_VALUE"):
            assert f.feats[name] == plain.feats[name]

    @pytest.mark.parametrize("text", [
        # The rules don't combine these numbers: no parse, not a wrong age
        "Isang daang taon na ang bahay.",
        "Dalawang taon at limang buwan na ang bata.",
    ])
    def test_no_wrong_number(self, text: str) -> None:
        assert _all(text) == []

    def test_after_ay(self) -> None:
        f = _only("Ang bata ay limang taon na.")
        _assert_years(f, "5")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "bata"

    def test_sum(self) -> None:
        f = _only("Limampu't walong taon na ang tatay ko.")
        assert (f.feats["PRED"], f.feats["N_LEMMA"]) == ("BE-N <SUBJ>", "taon")
        assert (f.feats["OPERAND_1"], f.feats["OPERAND_2"]) == ("50", "8")
        assert _clitics(f) == ["ALREADY"]
        assert "POSS" in _sub(f, "SUBJ").feats

    def test_number_alone(self) -> None:
        f = _only("Lima na ang bata.")
        assert f.feats["PRED"] == "CARDINAL <SUBJ>"
        assert f.feats["CARDINAL_VALUE"] == "5"
        assert _clitics(f) == ["ALREADY"]
        assert _sub(f, "SUBJ").feats["LEMMA"] == "bata"

    @pytest.mark.parametrize("text", [
        "Apat na siya.", "Anim na ang bata.", "Siyam na ako.",
    ])
    def test_number_that_takes_the_linker_na(self, text: str) -> None:
        f = _only(text)
        assert f.feats["PRED"] == "CARDINAL <SUBJ>"
        assert _clitics(f) == ["ALREADY"]

    def test_sum_alone(self) -> None:
        f = _only("Limampu't lima na ang tatay ko.")
        assert f.feats["PRED"] == "CARDINAL <SUBJ>"
        assert (f.feats["OPERAND_1"], f.feats["OPERAND_2"]) == ("50", "5")

    def test_yes_no_question(self) -> None:
        f = _only("Limang taon na ba ang bata?")
        assert (f.feats["Q_TYPE"], f.feats["CARDINAL_VALUE"]) == ("YES_NO", "5")
        assert _clitics(f) == ["ALREADY", "YES_NO"]


class TestLongerSentences:
    @pytest.mark.parametrize("text", [
        "Limang taon na siya at kumain ang bata.",
        "Kumain ang bata at limang taon na siya.",
        "Limang taon ka na at kumain ang bata.",
    ])
    def test_na_stays_in_its_clause(self, text: str) -> None:
        years, eats = _conjuncts(_only(text))
        _assert_years(years, "5")
        assert eats.feats["PRED"] == "EAT <SUBJ>"
        assert _clitics(eats) == []
        assert _sub(eats, "SUBJ").feats["LEMMA"] == "bata"

    def test_subject_stays_in_its_clause(self) -> None:
        five, eats = _conjuncts(_only("Lima siya at kumain ang bata."))
        assert five.feats["CARDINAL_VALUE"] == "5"
        assert "LEMMA" not in _sub(five, "SUBJ").feats
        assert _sub(eats, "SUBJ").feats["LEMMA"] == "bata"

    @pytest.mark.parametrize("text", [
        "Kumain na siya at limang taon na ang bata.",
        "Kumain na siya pero limang taon na ang bata.",
    ])
    def test_each_clause_has_its_na(self, text: str) -> None:
        years, eats = _conjuncts(_only(text))
        _assert_years(years, "5")
        assert _clitics(eats) == ["ALREADY"]

    def test_na_of_the_main_clause(self) -> None:
        f = _only("Kumain na siya dahil limang taon na ang bata.")
        assert _clitics(f) == ["ALREADY"]
        [years] = _members(f, "ADJUNCT")
        _assert_years(years, "5")

    @pytest.mark.parametrize("text", [
        "Alam kong limang taon na ang bata.", "Alam kong limang taon ka na.",
    ])
    def test_known(self, text: str) -> None:
        f = _only(text)
        assert _clitics(f) == []
        _assert_years(_sub(f, "COMP"), "5")

    def test_said(self) -> None:
        f = _only("Sinabi niya na limang taon na ang bata.")
        assert f.feats["PRED"] == "SABI <SUBJ, OBJ-AGENT>"
        assert _clitics(f) == []
        _assert_years(_sub(f, "SUBJ"), "5")

    def test_already_known(self) -> None:
        f = _all("Alam na niya na limang taon na ang bata.")[0]
        assert _clitics(f) == ["ALREADY"]
        _assert_years(_sub(f, "COMP"), "5")

    def test_no_longer(self) -> None:
        f = _only("Hindi na limang taon ang bata.")
        assert f.feats["POLARITY"] == "NEG"
        _assert_years(f, "5")

    def test_yes_no_question_about_a_number(self) -> None:
        f = _all("Alam mo ba kung ilan ang bata?")[0]
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert _sub(f, "COMP").feats["WH_LEMMA"] == "ilan"

    def test_asked_about(self) -> None:
        asked = _sub(_all("Hindi ko alam kung ilang taon na siya.")[0], "COMP")
        assert (asked.feats["Q_TYPE"], asked.feats["N_LEMMA"]) == ("WH", "taon")
        assert _clitics(asked) == ["ALREADY"]

    def test_two_questions(self) -> None:
        f = _all("Ilan ang babae at ilan ang lalaki?")[0]
        assert [c.feats["Q_TYPE"] for c in _conjuncts(f)] == ["WH", "WH"]

    @pytest.mark.parametrize("text", [
        "Kumain siya dahil limang taon na ang bata.",
        "Kapag limang taon na ang bata, kakain siya.",
    ])
    def test_subordinate(self, text: str) -> None:
        f = _only(text)
        assert _clitics(f) == []
        [years] = [
            m for m in _members(f, "ADJUNCT")
            if m.feats.get("PRED") == "BE-N <SUBJ>"
        ]
        _assert_years(years, "5")


class TestUnchanged:
    def test_how_long_somebody_works(self) -> None:
        """"I have been working for two years", not "I am two years old\"."""
        for f in _all("Dalawang taon na akong nagtatrabaho."):
            assert f.feats["PRED"] == "TRABAHO <SUBJ>"
            assert _clitics(f) == ["ALREADY"]

    def test_counting_things(self) -> None:
        f = _only("Tatlo ang bata.")
        assert f.feats["PRED"] == "CARDINAL <SUBJ>"
        assert f.feats["CARDINAL_VALUE"] == "3"
        assert "ADJ" not in f.feats

    def test_linker_after_a_number(self) -> None:
        f = _only("Kumain ang apat na bata.")
        subject = _sub(f, "SUBJ")
        assert (subject.feats["LEMMA"], subject.feats["CARDINAL_VALUE"]) == (
            "bata", "4",
        )
        assert _clitics(f) == []

    @pytest.mark.parametrize("text", [
        # The saying verb would be lost
        "Sinabi niyang limang taon na ang bata.",
        "Sinabi ng bata na limang taon na siya.",
        # "said that", not "already"
        "Sinabi ng dalawang doktor na ang bata ay kumain.",
        "Sinabi ng dalawa na ang bata ay kumain.",
    ])
    def test_no_age(self, text: str) -> None:
        for f in _all(text):
            assert f.feats["PRED"] not in ("BE-N <SUBJ>", "CARDINAL <SUBJ>")
            assert "ALREADY" not in _clitics(f)
