# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Common time expressions and where they go: *Anong oras siya kumain?*,
*Alas otso ng gabi siya kumain*, *mamayang gabi*, *noong isang linggo*
(#291)."""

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


def _time(f: FStructure) -> FStructure:
    """The only modifier of the clause."""
    [time] = _members(f, "ADJUNCT")
    return time


def _assert_ate(f: FStructure, eater: str | None = None) -> None:
    """Somebody ate, and what was eaten isn't mentioned."""
    assert f.feats["PRED"] == "EAT <SUBJ>"
    subject = _sub(f, "SUBJ")
    assert subject.feats["CASE"] == "NOM"
    assert subject.feats.get("LEMMA") == eater
    assert "POSS" not in subject.feats
    assert "N-MOD" not in subject.feats


class TestAskingTheTime:
    @pytest.mark.parametrize(("text", "eater"), [
        ("Anong oras siya kumain?", None),
        ("Anong oras kumain ang bata?", "bata"),
        ("Anong oras kumain si Juan?", "juan"),
    ])
    def test_what_time(self, text: str, eater: str | None) -> None:
        [f] = _all(text)
        _assert_ate(f, eater)
        assert (f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == ("WH", "ano")
        time = _time(f)
        assert time.feats["LEMMA"] == "oras"
        assert time.feats["WH"] is True

    @pytest.mark.parametrize("rest", [
        "siya kumain?",
        "kumain ang bata?",
        "ka pupunta sa bahay?",
        "mo kinain ang isda?",
        "kinain ni Juan ang isda?",
        "ba siya kumain?",
    ])
    def test_same_clause_as_after_kailan(self, rest: str) -> None:
        def clause(f: FStructure) -> dict[str, object]:
            return {
                k: _shape(v) for k, v in f.feats.items()
                if k not in ("ADJUNCT", "WH_LEMMA")
            }

        assert clause(_first(f"Anong oras {rest}")) == clause(
            _first(f"Kailan {rest}")
        )

    def test_what_day(self) -> None:
        [f] = _all("Anong araw siya kumain?")
        _assert_ate(f)
        assert _time(f).feats["LEMMA"] == "araw"

    def test_inside_another_clause(self) -> None:
        f = _first("Alam ko kung anong oras siya kumain.")
        asked = _sub(f, "COMP")
        _assert_ate(asked)
        assert _time(asked).feats["LEMMA"] == "oras"

    @pytest.mark.parametrize("text", [
        "Ano ang oras?", "Anong oras?", "Anong oras na?",
    ])
    def test_the_time_itself(self, text: str) -> None:
        [f] = _all(text)
        assert f.feats["PRED"] == "WH <SUBJ>"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "oras"

    @pytest.mark.parametrize("text", [
        "Anong isda siya kumain?", "Anong bata siya kumain?",
    ])
    def test_only_a_time(self, text: str) -> None:
        assert _all(text) == []


class TestClockTime:
    @pytest.mark.parametrize(("text", "eater"), [
        ("Kumain siya nang alas otso ng gabi.", None),
        ("Kumain ang bata nang alas otso ng gabi.", "bata"),
        ("Alas otso ng gabi siya kumain.", None),
        ("Alas otso ng gabi kumain ang bata.", "bata"),
        ("Kumain siya sa alas otso ng gabi.", None),
    ])
    def test_part_of_the_day(self, text: str, eater: str | None) -> None:
        f = _first(text)
        _assert_ate(f, eater)
        time = _time(f)
        assert time.feats["TIME_VALUE"] == "8"
        assert _sub(time, "TIME_N").feats["LEMMA"] == "gabi"

    @pytest.mark.parametrize("text", [
        "Kumain siya nang alas otso ng gabi.",
        "Alas otso ng gabi siya kumain.",
        "Kumain siya sa alas otso ng gabi.",
    ])
    def test_one_analysis(self, text: str) -> None:
        assert len(_all(text)) == 1

    @pytest.mark.parametrize(("text", "eater"), [
        ("Alas otso siya kumain.", None),
        ("Alasotso siya kumain.", None),
        ("Alas otso kumain ang bata.", "bata"),
        ("Mga alas otso siya kumain.", None),
    ])
    def test_first(self, text: str, eater: str | None) -> None:
        [f] = _all(text)
        _assert_ate(f, eater)
        assert _time(f).feats["TIME_VALUE"] == "8"

    def test_half_past(self) -> None:
        [f] = _all("Alas otso y medya siya kumain.")
        _assert_ate(f)
        assert _time(f).feats["MINUTE_FRACTION"] == "medya"

    def test_object_before_the_time(self) -> None:
        f = _first("Kumain siya ng isda nang alas otso ng gabi.")
        assert _shape(_sub(f, "OBJ")) == _shape(
            _sub(_first("Kumain siya ng isda."), "OBJ")
        )
        assert _sub(_time(f), "TIME_N").feats["LEMMA"] == "gabi"

    def test_alone(self) -> None:
        [f] = _all("Alas otso ng gabi.")
        assert f.feats["PRED"] == "BE-TIME"
        assert f.feats["TIME_VALUE"] == "8"
        assert _sub(f, "TIME_N").feats["LEMMA"] == "gabi"


    @pytest.mark.parametrize("text", [
        "Pumapasok ako nang alas siyete ng umaga at umuuwi si Juan.",
        "Pumapasok ako nang alas siyete ng umaga, at umuuwi si Juan.",
        "Pumapasok ako nang alas siyete ng umaga kaya umuuwi si Juan.",
    ])
    def test_joined_clauses(self, text: str) -> None:
        """*Nang* takes only the time: not "when it was seven and Juan went
        home"."""
        clauses = {
            c.feats["PRED"]: c for c in _members(_first(text), "CONJUNCTS")
        }
        assert set(clauses) == {"PASOK <SUBJ>", "UWI <SUBJ>"}
        assert _time(clauses["PASOK <SUBJ>"]).feats["TIME_VALUE"] == "7"
        assert "ADJUNCT" not in clauses["UWI <SUBJ>"].feats

    @pytest.mark.parametrize(("text", "eater"), [
        ("Kumain siya nang alas otso at alas nuwebe.", None),
        ("Kumain siya nang alasotso o alasnuwebe.", None),
        ("Kumain ang bata nang alas otso at alas nuwebe.", "bata"),
        ("Kumain ang bata nang alas otso ng umaga o alas nuwebe ng gabi.",
         "bata"),
    ])
    def test_joined_times(self, text: str, eater: str | None) -> None:
        [f] = _all(text)
        _assert_ate(f, eater)
        assert {
            t.feats["TIME_VALUE"] for t in _members(_time(f), "CONJUNCTS")
        } == {"8", "9"}

    def test_after_ay(self) -> None:
        [f] = _all("Ang bata ay kumain nang alas otso ng gabi.")
        _assert_ate(f, "bata")
        assert _sub(_time(f), "TIME_N").feats["LEMMA"] == "gabi"

    def test_part_of_the_day_after_something_else(self) -> None:
        """*Ng gabi* isn't part of the clock time here. Since #334 the
        sentence is about a fish of the night."""
        for f in _all("Kumain siya nang alas otso ng isda ng gabi."):
            assert "TIME_N" not in _time(f).feats


class TestPartOfADay:
    @pytest.mark.parametrize(("text", "day", "part"), [
        ("Kumain ako mamayang gabi.", "mamaya", "gabi"),
        ("Kumain ako kaninang umaga.", "kanina", "umaga"),
        ("Kumain siya ngayong gabi.", "ngayon", "gabi"),
        ("Kumain siya ngayong Sabado.", "ngayon", "sabado"),
        ("Kumain siya ngayong buwan.", "ngayon", "buwan"),
    ])
    def test_linked_to_the_day_word(
        self, text: str, day: str, part: str
    ) -> None:
        [f] = _all(text)
        _assert_ate(f)
        time = _time(f)
        assert time.feats["LEMMA"] == day
        assert time.feats["ADV_TYPE"] == "TIME"
        assert _sub(time, "TIME_N").feats["LEMMA"] == part

    def test_clock_time(self) -> None:
        [f] = _all("Kumain siya kaninang alas otso ng umaga.")
        clock = _sub(_time(f), "TIME_N")
        assert clock.feats["TIME_VALUE"] == "8"
        assert _sub(clock, "TIME_N").feats["LEMMA"] == "umaga"

    def test_not_with_other_nouns(self) -> None:
        assert _all("Kumain siya mamayang isda.") == []


class TestTimeFrames:
    @pytest.mark.parametrize(("text", "unit"), [
        ("Kumain siya noong isang linggo.", "linggo"),
        ("Kumain siya noong isang buwan.", "buwan"),
        ("Kumain siya noong isang taon.", "taon"),
        ("Kumain siya noong isang gabi.", "gabi"),
    ])
    def test_noong_isang(self, text: str, unit: str) -> None:
        [f] = _all(text)
        _assert_ate(f)
        time = _time(f)
        assert time.feats["TIME_FRAME"] == "PAST"
        assert _sub(time, "OBJ").feats["LEMMA"] == unit
        assert _sub(time, "OBJ").feats["CARDINAL_VALUE"] == "1"

    @pytest.mark.parametrize("text", [
        "Kumain siya noong isang bata.", "Kumain siya tuwing isang linggo.",
    ])
    def test_not_a_time(self, text: str) -> None:
        assert _all(text) == []

    @pytest.mark.parametrize(("text", "coord"), [
        ("Kumain siya tuwing Sabado at Linggo.", "AND"),
        ("Kumain siya tuwing Sabado o Linggo.", "OR"),
    ])
    def test_two_days(self, text: str, coord: str) -> None:
        [f] = _all(text)
        _assert_ate(f)
        time = _time(f)
        assert time.feats["TIME_FRAME"] == "PERIODIC"
        days = _sub(time, "OBJ")
        assert days.feats["COORD"] == coord
        assert {d.feats["LEMMA"] for d in _members(days, "CONJUNCTS")} == {
            "sabado", "linggo",
        }


FRONTED = [
    "Kahapon", "Kagabi", "Kahapon ng gabi", "Kaninang umaga",
    "Noong Lunes", "Noong isang linggo", "Tuwing Sabado at Linggo",
]


class TestTimeFirst:
    @pytest.mark.parametrize("time", FRONTED)
    def test_same_analysis_as_time_last(self, time: str) -> None:
        last = time[0].lower() + time[1:]
        """But for the ``FOCUS``, which is the time at the start (#334)."""
        def without_focus(text: str) -> object:
            [f] = _all(text)
            return _shape(FStructure(
                {k: v for k, v in f.feats.items() if k != "FOCUS"}, id=f.id,
            ))

        _assert_ate(_first(f"{time} siya kumain."))
        assert without_focus(f"{time} siya kumain.") == (
            _shape(_first(f"Kumain siya {last}."))
        )
        assert without_focus(f"{time} kumain ang bata.") == (
            _shape(_first(f"Kumain ang bata {last}."))
        )

    @pytest.mark.parametrize("time", FRONTED)
    def test_agent_pronoun(self, time: str) -> None:
        [f] = _all(f"{time} niya kinain ang isda.")
        assert f.feats["PRED"] == "EAT <SUBJ, OBJ-AGENT>"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "isda"
        assert _sub(f, "OBJ-AGENT").feats["CASE"] == "GEN"

    def test_negative(self) -> None:
        f = _first("Kahapon hindi siya kumain.")
        _assert_ate(f)
        assert f.feats["POLARITY"] == "NEG"
        assert _time(f).feats["LEMMA"] == "kahapon"

    def test_clitic_before_the_pronoun(self) -> None:
        f = _first("Kahapon ng gabi ba siya kumain?")
        _assert_ate(f)
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert _sub(_time(f), "TIME_N").feats["LEMMA"] == "gabi"

    def test_owner_stays_with_its_noun(self) -> None:
        [f] = _all("Umalis ang bata ko kahapon.")
        assert _sub(_sub(f, "SUBJ"), "POSS").feats["CASE"] == "GEN"

    def test_already(self) -> None:
        """No linker stands before *siya*, so this *na* is "already"."""
        for text, time in (
            ("Anong oras na siya kumain?", "oras"),
            ("Alas otso na siya kumain.", "alas"),
        ):
            [f] = _all(text)
            _assert_ate(f)
            assert _time(f).feats["LEMMA"] == time
            [already] = _members(f, "ADJ")
            assert already.feats["ASPECT_PART"] == "ALREADY"

    @pytest.mark.parametrize("text", [
        "Umalis si Ana at {} ko kinain ang isda.",
        "Umalis si Ana pero {} ko kinain ang isda.",
        "Umalis si Ana, at {} ko kinain ang isda.",
    ])
    @pytest.mark.parametrize("time", [
        "kahapon", "kagabi", "noong Lunes", "alas otso ng gabi",
    ])
    def test_second_clause(self, text: str, time: str) -> None:
        """The pronoun belongs to the verb behind it."""
        clauses = {
            c.feats["PRED"]: c
            for c in _members(_first(text.format(time)), "CONJUNCTS")
        }
        assert set(clauses) == {"ALIS <SUBJ>", "EAT <SUBJ, OBJ-AGENT>"}
        assert _sub(clauses["ALIS <SUBJ>"], "SUBJ").feats["LEMMA"] == "ana"
        ate = clauses["EAT <SUBJ, OBJ-AGENT>"]
        assert _sub(ate, "OBJ-AGENT").feats["NUM"] == "SG"
        assert len(_members(ate, "ADJUNCT")) == 1

    @pytest.mark.parametrize(("text", "inner"), [
        ("Sinabi niya na kahapon siya kumain.", "SUBJ"),
        ("Alam ko na kahapon siya kumain.", "COMP"),
        ("Alam kong alas otso siya kumain.", "COMP"),
    ])
    def test_reported_clause(self, text: str, inner: str) -> None:
        clause = _sub(_first(text), inner)
        _assert_ate(clause)
        assert _time(clause).feats["LEMMA"] in ("kahapon", "alas")

    def test_before_a_modal_word(self) -> None:
        [f] = _all("Bukas ka dapat umalis.")
        assert f.feats["PRED"] == "DAPAT <SUBJ, XCOMP>"
        assert _time(f).feats["LEMMA"] == "bukas"

    def test_comma_after_the_whole_time(self) -> None:
        """Not *Bukas* and then *ng gabi, kumain siya*."""
        [f] = _all("Bukas ng gabi, kumain siya.")
        assert _sub(_sub(f, "TOPIC"), "TIME_N").feats["LEMMA"] == "gabi"

    def test_and_does_not_start_the_clause(self) -> None:
        assert _all("Kahapon at kumain siya.") == []

    def test_the_time_as_predicate(self) -> None:
        [f] = _all("Alas otso ng gabi ang miting.")
        assert f.feats["PRED"] == "BE-N <SUBJ>"
        assert "POSS" not in f.feats


class TestTimeBeforeAPlace:
    @pytest.mark.parametrize("time", [
        "kahapon", "kagabi", "mamayang gabi", "noong Lunes",
        "noong isang linggo", "nang alas otso", "nang alas otso ng gabi",
    ])
    @pytest.mark.parametrize("who", ["ako", "ang bata"])
    def test_same_analysis_as_place_first(self, who: str, time: str) -> None:
        found = [_shape(f) for f in _all(f"Kumain {who} {time} sa bahay.")]
        assert len(found) == 1
        assert found[0] in [
            _shape(f) for f in _all(f"Kumain {who} sa bahay {time}.")
        ]

    def test_goal(self) -> None:
        [f] = _all("Pumunta siya kahapon sa bahay.")
        assert _shape(f) == _shape(_first("Pumunta siya sa bahay kahapon."))
