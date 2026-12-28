# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Kaya*, *ugali* and *hilig* before a verb, a verb with no linker before it,
and *mayroon*, *wala* and *marami* before *gusto* (#330).

References: Schachter & Otanes 1972 §4.21, types 6 and 7 ("S&O"); Kroeger 1991
§6.2.1 and §6.3.1 ("K").
"""

import pytest

from tgllfg.text import split_linker_ng, tokenize

from .fstructures import best, only, readings, sub, word_at


class TestPersonAfterTheAction:
    """The person belongs to the second verb, which sets the case (K 6:29-31)."""

    @pytest.mark.parametrize(("text", "word", "person"), [
        ("Ugaling tumakbo si Linda sa umaga.", "ugali", "linda"),  # K 6:30b
        ("Ugaling tumakbo ng bata sa umaga.", "ugali", "bata"),
        ("Ugaling magbasa ni Maria ng diyaryo.", "ugali", "maria"),
        ("Hilig na magbasa ni Maria ng diyaryo.", "hilig", "maria"),
    ])
    def test_habit_in_actor_voice(
        self, text: str, word: str, person: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == "BE-N <SUBJ, XCOMP>"
        assert f.feats["N_LEMMA"] == word
        assert word_at(f, "SUBJ") == person
        assert sub(f, "SUBJ").id == sub(f, "XCOMP", "SUBJ").id

    @pytest.mark.parametrize(("text", "word"), [
        ("Ugaling basahin ni Miguel ang diyaryo.", "ugali"),
        ("Hilig na basahin ni Miguel ang diyaryo.", "hilig"),
    ])
    def test_habit_in_object_voice(self, text: str, word: str) -> None:
        f = best(text)
        assert f.feats["N_LEMMA"] == word
        assert word_at(f, "SUBJ") == "miguel"
        assert word_at(f, "XCOMP", "OBJ-AGENT") == "miguel"
        assert word_at(f, "XCOMP", "SUBJ") == "diyaryo"

    @pytest.mark.parametrize("text", [
        "Kayang bumili si Manuel ng bagong kotse.",  # K 6:29b
        "Kayang bumili ng bagong kotse si Manuel.",
        "Kaya ni Manuel na bumili ng bagong kotse.",  # K 6:29a
    ])
    def test_able(self, text: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "ABLE <SUBJ, XCOMP>"
        assert word_at(f, "SUBJ") == "manuel"
        assert word_at(f, "XCOMP", "OBJ") == "kotse"

    @pytest.mark.parametrize("text", [
        "Hindi siya kayang buhatin ni Pedro.",  # like K 6:32a
        "Hindi kayang bayaran ni Maria ang kotse.",  # K 6:31
    ])
    def test_not_able(self, text: str) -> None:
        f = best(text)
        assert f.feats["POLARITY"] == "NEG"
        assert sub(f, "SUBJ").id == sub(f, "XCOMP", "OBJ-AGENT").id

    def test_object_is_not_the_person(self) -> None:
        assert readings("Ugaling kumain ng isda.") == []

    @pytest.mark.parametrize("text", [
        "Ugali ni Linda ang tumakbo sa umaga.",
        "Masama ang ugali ng bata.",
        "Masamang ugali iyan.",
    ])
    def test_the_noun(self, text: str) -> None:
        assert all("XCOMP" not in f.feats for f in readings(text))
        assert readings(text)


class TestNameWithALinker:
    @pytest.mark.parametrize(("text", "person"), [
        ("Ugali ni Lindang tumakbo sa umaga.", "linda"),  # K 6:30a
        ("Gusto ni Lindang matulog.", "linda"),
    ])
    def test_unknown_name(self, text: str, person: str) -> None:
        f = best(text)
        assert word_at(f, "SUBJ") == person
        assert word_at(f, "XCOMP", "SUBJ") == person

    @pytest.mark.parametrize("text", [
        "Kumain si Lumbang.",
        "Gusto ni Lumbang na matulog.",
        "Kumain si Lumbang kahapon.",
        "Ano ang gusto ni Feng gawin?",
    ])
    def test_name_that_ends_in_ng(self, text: str) -> None:
        surfaces = [t.surface for t in split_linker_ng(tokenize(text))]
        assert "-ng" not in surfaces


class TestNoLinker:
    """*Na* can be left out between a noun or name and the verb (S&O p. 268)."""

    @pytest.mark.parametrize(("text", "pred", "person"), [
        ("Gusto ni Bob mangisda.", "WANT", "bob"),  # S&O p. 268
        ("Ayaw ni Bob mangisda.", "DISLIKE", "bob"),
        ("Kaya ni Bob mangisda.", "ABLE", "bob"),
        ("Gusto ng doktor mangisda.", "WANT", "doktor"),
    ])
    def test_actor_voice(self, text: str, pred: str, person: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, XCOMP>"
        assert word_at(f, "SUBJ") == person
        assert word_at(f, "XCOMP", "SUBJ") == person

    def test_object_voice(self) -> None:
        f = best("Gusto ni Bob bilhin ang kotse.")
        assert word_at(f, "XCOMP", "OBJ-AGENT") == "bob"
        assert word_at(f, "XCOMP", "SUBJ") == "kotse"

    @pytest.mark.parametrize("text", [
        "Ano ang gusto ni Feng gawin?",
        "Anong gusto ni Feng gawin?",
        "Ano ang ayaw ni Feng gawin?",
    ])
    def test_question(self, text: str) -> None:
        wanted = only(sub(best(text), "SUBJ"), "ADJ")
        assert word_at(wanted, "SUBJ") == "feng"
        assert word_at(wanted, "XCOMP", "OBJ-AGENT") == "feng"
        assert (
            sub(wanted, "XCOMP", "SUBJ").id == sub(wanted, "REL-PRO").id
        )


_HAS = [
    ("Mayroon akong", "POLARITY", "POS"),
    ("Wala akong", "POLARITY", "NEG"),
    ("Marami akong", "QUANT", "MANY"),
]


class TestHavingSomethingWanted:
    """``Mayroon akong gustong bilhin.`` "There's something I want to buy." """

    @pytest.mark.parametrize(("start", "feature", "value"), _HAS)
    @pytest.mark.parametrize("word", ["gusto", "kaya"])
    def test_something(
        self, start: str, feature: str, value: str, word: str
    ) -> None:
        f = best(f"{start} {word}ng bilhin.")
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        assert f.feats["HAVE"] is True
        assert f.feats[feature] == value
        assert word_at(f, "SUBJ", "POSSESSOR") == "NOM"
        wanted = only(sub(f, "SUBJ"), "ADJ")
        assert sub(wanted, "SUBJ").id == sub(f, "SUBJ", "POSSESSOR").id
        assert (
            sub(wanted, "XCOMP", "SUBJ").id == sub(wanted, "REL-PRO").id
        )

    @pytest.mark.parametrize(("start", "feature", "value"), _HAS)
    @pytest.mark.parametrize("what", [
        "gustong bilhing libro", "librong gustong bilhin",
    ])
    def test_noun(
        self, start: str, feature: str, value: str, what: str
    ) -> None:
        f = best(f"{start} {what}.")
        assert f.feats[feature] == value
        assert word_at(f, "SUBJ") == "libro"
        assert word_at(f, "SUBJ", "POSSESSOR") == "NOM"
        wanted = only(sub(f, "SUBJ"), "ADJ")
        assert sub(wanted, "SUBJ").id == sub(f, "SUBJ", "POSSESSOR").id

    @pytest.mark.parametrize("text", [
        "Mayroong gustong bilhin si Maria.",
        "Walang gustong bilhin si Maria.",
        "Maraming gustong bilhin si Maria.",
    ])
    def test_name_after_the_action(self, text: str) -> None:
        f = best(text)
        assert word_at(f, "SUBJ", "POSSESSOR") == "maria"
        wanted = only(sub(f, "SUBJ"), "ADJ")
        assert word_at(wanted, "XCOMP", "OBJ-AGENT") == "maria"

    @pytest.mark.parametrize(("text", "feature", "value"), [
        ("Mayroong gustong kumain.", "POLARITY", "POS"),
        ("Walang gustong kumain.", "POLARITY", "NEG"),
        ("Maraming gustong kumain.", "QUANT", "MANY"),
    ])
    def test_somebody_wants(
        self, text: str, feature: str, value: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        assert f.feats[feature] == value
        assert "HAVE" not in f.feats
        wanter = only(sub(f, "SUBJ"), "ADJ")
        assert sub(wanter, "SUBJ").id == sub(wanter, "REL-PRO").id

    @pytest.mark.parametrize("text", [
        "Mayroon ka bang gustong kainin?",
        "Wala ka bang gustong kainin?",
    ])
    def test_question(self, text: str) -> None:
        f = best(text)
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert word_at(f, "SUBJ", "POSSESSOR") == "NOM"

    def test_noun_before_the_pronoun(self) -> None:
        f = best("May libro akong gustong bilhin.")
        assert word_at(f, "SUBJ") == "libro"
        assert word_at(f, "SUBJ", "POSSESSOR") == "NOM"

    def test_modal_with_nobody(self) -> None:
        f = best("Walang dapat gawin.")
        assert f.feats["POLARITY"] == "NEG"
        assert "HAVE" not in f.feats
        assert sub(only(sub(f, "SUBJ"), "ADJ"), "SUBJ").feats["PRED"] == "PRO"

    @pytest.mark.parametrize("text", [
        "Wala akong dapat gawin.",
        "Marami akong kailangang gawin.",
        "Mayroon akong puwedeng gawin.",
    ])
    def test_modal(self, text: str) -> None:
        f = best(text)
        assert f.feats["HAVE"] is True
        assert word_at(f, "SUBJ", "POSSESSOR") == "NOM"
