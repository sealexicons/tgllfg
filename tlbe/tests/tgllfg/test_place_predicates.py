# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A place, a time or a *para sa* phrase as the predicate: after *wala* and
*hindi*, after *ay*, and in a clause without its subject (#334)."""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub


def _lemmas(f: FStructure, name: str) -> set[object]:
    """The words that the members of a set such as ``ADJUNCT`` are about."""
    members = f.feats.get(name, frozenset())
    assert isinstance(members, frozenset)
    return {
        (sub(m, "OBJ") if "OBJ" in m.feats else m).feats.get("LEMMA")
        for m in members if isinstance(m, FStructure)
    }


def _assert_not_at(f: FStructure, place: str | None) -> None:
    """`place` is the word for the place, or None if it is understood."""
    assert f.feats["PRED"] == "BE-LOC <SUBJ>"
    assert f.feats["POLARITY"] == "NEG"
    location = sub(f, "LOC")
    if place is None:
        assert location.feats == {"PRED": "PRO"}
    else:
        assert location.feats["LEMMA"] == place


class TestWalaWithoutItsSubject:
    """*Wala* is used where *nasa* is (Schachter & Otanes 1972 §7.14)."""

    @pytest.mark.parametrize(("text", "subject", "place"), [
        ("Ang bata ay wala sa bahay.", "bata", "bahay"),
        ("Si Juan ay wala sa opisina.", "juan", "opisina"),
        ("Ang bata ay wala rito.", "bata", "dito"),
        ("Ang bata ay wala.", "bata", None),
        ("Si Juan ay wala pa.", "juan", None),
    ])
    def test_after_ay(self, text: str, subject: str, place: str | None) -> None:
        for f in readings(text):
            _assert_not_at(f, place)
            assert sub(f, "TOPIC").feats["LEMMA"] == subject
        assert sub(best(text), "SUBJ").feats["LEMMA"] == subject

    def test_pronoun_and_ay(self) -> None:
        f = best("Siya ay wala sa bahay.")
        _assert_not_at(f, "bahay")
        assert sub(f, "SUBJ").feats["NUM"] == "SG"

    def test_who(self) -> None:
        f = best("Sino ang wala sa bahay?")
        assert (f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == ("WH", "sino")
        _assert_not_at(only(sub(f, "SUBJ"), "ADJ"), "bahay")

    def test_what_season(self) -> None:
        f = best("Anong panahon ang wala sa Pilipinas?")
        assert f.feats["Q_TYPE"] == "WH"
        _assert_not_at(only(sub(f, "SUBJ"), "ADJ"), "pilipinas")

    def test_relative_clause(self) -> None:
        f = best("Nakita ko ang batang wala sa bahay.")
        assert sub(f, "SUBJ").feats["LEMMA"] == "bata"
        _assert_not_at(only(sub(f, "SUBJ"), "ADJ"), "bahay")

    def test_without_a_noun(self) -> None:
        f = best("Umalis ang mga wala sa bahay.")
        _assert_not_at(only(sub(f, "SUBJ"), "ADJ"), "bahay")

    def test_not_having(self) -> None:
        """A noun behind the linker isn't a place."""
        for f in readings("Ang bata ay walang aklat."):
            assert f.feats["PRED"] != "BE-LOC <SUBJ>"


class TestTimeAndPlaceAfterWala:
    @pytest.mark.parametrize(("text", "time"), [
        ("Wala siya kahapon sa bahay.", "kahapon"),
        ("Wala siya sa Sabado sa bahay.", "sabado"),
        ("Wala siya noong Lunes sa bahay.", "lunes"),
        ("Wala siya tuwing Lunes sa bahay.", "lunes"),
        ("Wala si Ana kahapon sa bahay.", "kahapon"),
        ("Wala si Ana sa Sabado sa bahay.", "sabado"),
        ("Wala ang bata sa Sabado sa bahay.", "sabado"),
        ("Wala kahapon si Ana sa bahay.", "kahapon"),
        ("Wala kahapon sa bahay si Ana.", "kahapon"),
        ("Wala sa bahay kahapon si Ana.", "kahapon"),
        ("Ang bata ay wala kahapon sa bahay.", "kahapon"),
        ("Ang bata ay wala sa Sabado sa bahay.", "sabado"),
        ("Ang bata ay wala sa bahay kahapon.", "kahapon"),
        ("Wala siya sa bahay kahapon.", "kahapon"),
        ("Wala siya sa bahay sa Pasko.", "pasko"),
        ("Wala siya sa bahay sa isang Sabado.", "sabado"),
    ])
    def test_any_order(self, text: str, time: str) -> None:
        found = readings(text)
        assert found
        for f in found:
            _assert_not_at(f, "bahay")
            assert _lemmas(f, "ADJUNCT") == {time}
            assert "ADJUNCT" not in sub(f, "SUBJ").feats
            assert "ADJUNCT" not in sub(f, "LOC").feats

    @pytest.mark.parametrize("text", [
        "Wala siya kahapon dito.", "Wala siya ngayon sa akin.",
    ])
    def test_pronoun_as_the_place(self, text: str) -> None:
        for f in readings(text):
            assert sub(f, "LOC").feats["CASE"] == "DAT"
        assert readings(text)

    @pytest.mark.parametrize(("text", "time"), [
        ("Wala siya sa Pasko.", "pasko"),
        ("Wala siya sa isang Sabado.", "sabado"),
        ("Wala siya sa darating na Sabado.", "sabado"),
        ("Wala kahapon ang bata.", "kahapon"),
        ("Ang bata ay wala sa Sabado.", "sabado"),
        ("Ang bata ay wala sa Pasko.", "pasko"),
    ])
    def test_a_time_is_not_the_place(self, text: str, time: str) -> None:
        found = readings(text)
        assert found
        for f in found:
            _assert_not_at(f, None)
            assert _lemmas(f, "ADJUNCT") == {time}

    @pytest.mark.parametrize("text", [
        "Wala siya sa 2020.", "Ang bata ay wala sa 2020.",
    ])
    def test_year(self, text: str) -> None:
        [f] = readings(text)
        _assert_not_at(f, None)
        assert only(f, "ADJUNCT").feats["CARDINAL_VALUE"] == "2020"

    @pytest.mark.parametrize(("text", "place"), [
        ("Wala siya sa miting.", "miting"),
        ("Wala siya sa dalawang bahay.", "bahay"),
        ("Wala siya sa bahay at sa opisina.", None),
    ])
    def test_still_a_place(self, text: str, place: str | None) -> None:
        f = best(text)
        assert f.feats["PRED"] == "BE-LOC <SUBJ>"
        assert "ADJUNCT" not in f.feats
        assert sub(f, "LOC").feats.get("LEMMA") == place

    def test_time_of_an_event(self) -> None:
        """An event is *sa Sabado* the way that a thing is *sa bahay*."""
        assert sub(best("Hindi sa Sabado ang parada."), "LOC").feats[
            "LEMMA"
        ] == "sabado"
        assert sub(best("Hindi sa isang Sabado ang parada."), "LOC").feats[
            "LEMMA"
        ] == "sabado"

    @pytest.mark.parametrize("text", [
        "Wala siya sa Lunes at Martes.", "Wala siya sa Lunes o sa Martes.",
        "Wala siya sa loob ng dalawang araw.",
    ])
    def test_longer_times(self, text: str) -> None:
        [f] = readings(text)
        _assert_not_at(f, None)
        assert len(f.feats["ADJUNCT"]) == 1  # type: ignore[arg-type]

    def test_inside_the_house(self) -> None:
        f = best("Wala siya sa loob ng bahay.")
        _assert_not_at(f, "loob")

    def test_another_clause(self) -> None:
        """*Wala* says nothing about the day in the second clause."""
        f = best("Wala si Ana, kaya sa Sabado ang miting.")
        assert f


class TestPronounBehindHindi:
    """The pronoun stands in second place, and the phrase is the predicate."""

    @pytest.mark.parametrize(("text", "other_order"), [
        ("Hindi ito sa akin.", "Hindi sa akin ito."),
        ("Hindi ba ito sa iyo?", "Hindi ba sa iyo ito?"),
        ("Hindi ito kay Juan.", "Hindi kay Juan ito."),
        ("Hindi ito para sa iyo.", "Hindi para sa iyo ito."),
        ("Hindi po ito para sa iyo.", "Hindi po para sa iyo ito."),
        ("Hindi ito tungkol sa negosyo.", "Hindi tungkol sa negosyo ito."),
        ("Hindi ito bukas.", "Hindi bukas ito."),
    ])
    def test_demonstrative(self, text: str, other_order: str) -> None:
        f, other = best(text), best(other_order)
        assert f.feats["POLARITY"] == "NEG"
        assert sub(f, "SUBJ").feats["DEIXIS"] == "PROX"
        assert f.feats["PRED"] == other.feats["PRED"]
        assert f.feats.keys() == other.feats.keys()

    @pytest.mark.parametrize(("text", "pred"), [
        ("Hindi siya sa bahay.", "BE-LOC <SUBJ>"),
        ("Hindi siya sa akin.", "BE-DAT <SUBJ>"),
        ("Hindi siya para sa akin.", "BE-PP <SUBJ>"),
        ("Hindi ka para sa akin.", "BE-PP <SUBJ>"),
        ("Hindi siya buhat sa Maynila.", "BE-PP <SUBJ>"),
        ("Hindi siya dito.", "BE-LOC <SUBJ>"),
    ])
    def test_personal_pronoun(self, text: str, pred: str) -> None:
        f = best(text)
        assert (f.feats["PRED"], f.feats["POLARITY"]) == (pred, "NEG")
        assert sub(f, "SUBJ").feats["CASE"] == "NOM"

    def test_time_after_the_place(self) -> None:
        f = best("Hindi siya sa bahay kahapon.")
        assert sub(f, "LOC").feats["LEMMA"] == "bahay"
        assert _lemmas(f, "ADJUNCT") == {"kahapon"}

    @pytest.mark.parametrize("text", [
        "Sinabi niya na hindi ito sa kanya.",
        "Sinabi niya na hindi sa kanya ito.",
    ])
    def test_reported_clause(self, text: str) -> None:
        """*Na* isn't "already", which comes after *hindi*."""
        said = sub(best(text), "SUBJ")
        assert said.feats["PRED"] == "BE-DAT <SUBJ>"
        assert said.feats["POLARITY"] == "NEG"

    def test_phrase_before_a_verb(self) -> None:
        """Then the phrase is the focus, and the verb the predicate."""
        f = best("Hindi siya sa bahay kumain.")
        assert f.feats["PRED"] == "EAT <SUBJ>"
        assert sub(f, "FOCUS").feats["POLARITY"] == "NEG"

    def test_place_after_a_verb(self) -> None:
        f = best("Hindi siya kumain sa bahay.")
        assert (f.feats["PRED"], f.feats["POLARITY"]) == ("EAT <SUBJ>", "NEG")
        assert "FOCUS" not in f.feats


class TestPhraseAfterAy:
    @pytest.mark.parametrize(("text", "same_as"), [
        ("Ang kaarawan ko ay sa Biyernes.", "Sa Biyernes ang kaarawan ko."),
        ("Ang miting ay sa bahay.", "Sa bahay ang miting."),
        ("Ang libro ay sa akin.", "Sa akin ang libro."),
        ("Ang libro ay akin.", "Akin ang libro."),
        ("Ang libro ay kay Juan.", "Kay Juan ang libro."),
        ("Ang isda ay para sa bata.", "Para sa bata ang isda."),
        ("Siya ay buhat sa Maynila.", "Buhat sa Maynila siya."),
        ("Ang usapan ay tungkol sa negosyo.", "Tungkol sa negosyo ang usapan."),
        ("Ang miting ay bukas.", "Bukas ang miting."),
        (
            "Ang kaarawan ko ay hindi sa Biyernes.",
            "Hindi sa Biyernes ang kaarawan ko.",
        ),
        ("Ang libro ay hindi sa akin.", "Hindi sa akin ang libro."),
        ("Ang isda ay hindi para sa bata.", "Hindi para sa bata ang isda."),
        ("Ang miting ay hindi bukas.", "Hindi bukas ang miting."),
        ("Ang piyesta ay hindi tuwing Hunyo.", "Hindi tuwing Hunyo ang piyesta."),
        ("Ang piyesta ay hindi noong Hunyo.", "Hindi noong Hunyo ang piyesta."),
    ])
    def test_same_as_without_ay(self, text: str, same_as: str) -> None:
        """Zamar 2023 has the first pair (§11.1.2), and the same with *hindi*
        (§11.4.3)."""
        found = readings(text)
        assert found
        plain = best(same_as)
        for f in found:
            assert f.feats["PRED"] == plain.feats["PRED"]
            assert f.feats.get("POLARITY") == plain.feats.get("POLARITY")
            assert f.feats.keys() - {"TOPIC", "REL-PRO"} == plain.feats.keys()
            assert "TOPIC" in f.feats

    @pytest.mark.parametrize("text", [
        "Sa 2020 ang miting.", "Ang miting ay sa 2020.",
    ])
    def test_year(self, text: str) -> None:
        """Not the owner of the meeting."""
        [f] = readings(text)
        assert f.feats["PRED"] == "BE-LOC <SUBJ>"
        assert sub(f, "LOC").feats["CARDINAL_VALUE"] == "2020"

    @pytest.mark.parametrize("text", [
        "Sa alas otso ang miting.", "Ang miting ay sa alas otso.",
        "Sa alas otso ng umaga ang miting.",
        "Ang miting ay sa alas otso ng umaga.",
    ])
    def test_clock_time(self, text: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "BE-LOC <SUBJ>"
        assert sub(f, "LOC").feats["TIME_VALUE"] == "8"

    def test_which(self) -> None:
        f = best("Alin ang para sa bata?")
        assert f.feats["Q_TYPE"] == "WH"
        assert only(sub(f, "SUBJ"), "ADJ").feats["PRED"] == "BE-PP <SUBJ>"

    def test_whose(self) -> None:
        f = best("Alin ang sa iyo?")
        assert only(sub(f, "SUBJ"), "ADJ").feats["PRED"] == "BE-DAT <SUBJ>"

    @pytest.mark.parametrize(("text", "thing"), [
        ("Binili ko ang librong para sa bata.", "libro"),
        ("Binili ko ang librong tungkol sa negosyo.", "libro"),
        ("Dumating ang babaeng buhat sa Maynila.", "babae"),
    ])
    def test_describes_a_noun(self, text: str, thing: str) -> None:
        """With a linker (Schachter & Otanes 1972 §3.14)."""
        f = best(text)
        assert sub(f, "SUBJ").feats["LEMMA"] == thing
        assert only(sub(f, "SUBJ"), "ADJ").feats["PRED"] == "BE-PP <SUBJ>"

    @pytest.mark.parametrize("text", [
        "Iyon ang zzz sa bahay.", "Iyon ang mga zzz para sa bata.",
        "Ang bata ay zzz sa akin.", "Ang bata ay hindi zzz lang sa bahay.",
        "Ang miting ay zzz bukas.",
    ])
    def test_not_with_an_unknown_word(self, text: str) -> None:
        """Not "the one at home" or "the child is mine", which skip a word."""
        assert readings(text) == []

    @pytest.mark.parametrize("text", [
        "Malaki ang kanyang bahay.", "Para sa aking ina ang libro.",
        "Walang bisikleta ang bata.",
    ])
    def test_no_more_readings_of_other_phrases(self, text: str) -> None:
        for f in readings(text):
            found = [
                m for name in ("SUBJ", "PRED-PP") if name in f.feats
                for m in sub(f, name).feats.get("ADJ", ())
            ]
            assert not found

    def test_phrase_before_a_verb(self) -> None:
        f = best("Ang bata ay sa bahay kumain.")
        assert f.feats["PRED"] == "EAT <SUBJ>"
        assert sub(f, "FOCUS").feats["LEMMA"] == "bahay"
