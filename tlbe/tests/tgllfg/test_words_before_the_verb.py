# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Kaya*, *ugali* and *hilig* before a verb, a verb with no linker before it,
and *mayroon*, *wala* and *marami* before *gusto* (#330).

References: Schachter & Otanes 1972 §4.21, types 6 and 7 ("S&O"); Kroeger 1991
§6.2.1 and §6.3.1 ("K").
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.text import split_linker_ng, tokenize


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _best(text: str) -> FStructure:
    found = _all(text)
    assert found, text
    return found[0]


def _sub(f: FStructure, *names: str) -> FStructure:
    for name in names:
        value = f.feats[name]
        assert isinstance(value, FStructure), name
        f = value
    return f


def _only(f: FStructure, name: str) -> FStructure:
    members = f.feats[name]
    assert isinstance(members, frozenset)
    [member] = members
    assert isinstance(member, FStructure)
    return member


def _who(f: FStructure, *path: str) -> str:
    """The lemma of a noun or name, or the case of a pronoun."""
    f = _sub(f, *path)
    return str(f.feats["LEMMA"] if "LEMMA" in f.feats else f.feats["CASE"])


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
        f = _best(text)
        assert f.feats["PRED"] == "BE-N <SUBJ, XCOMP>"
        assert f.feats["N_LEMMA"] == word
        assert _who(f, "SUBJ") == person
        assert _sub(f, "SUBJ").id == _sub(f, "XCOMP", "SUBJ").id

    @pytest.mark.parametrize(("text", "word"), [
        ("Ugaling basahin ni Miguel ang diyaryo.", "ugali"),
        ("Hilig na basahin ni Miguel ang diyaryo.", "hilig"),
    ])
    def test_habit_in_object_voice(self, text: str, word: str) -> None:
        f = _best(text)
        assert f.feats["N_LEMMA"] == word
        assert _who(f, "SUBJ") == "miguel"
        assert _who(f, "XCOMP", "OBJ-AGENT") == "miguel"
        assert _who(f, "XCOMP", "SUBJ") == "diyaryo"

    @pytest.mark.parametrize("text", [
        "Kayang bumili si Manuel ng bagong kotse.",  # K 6:29b
        "Kayang bumili ng bagong kotse si Manuel.",
        "Kaya ni Manuel na bumili ng bagong kotse.",  # K 6:29a
    ])
    def test_able(self, text: str) -> None:
        f = _best(text)
        assert f.feats["PRED"] == "ABLE <SUBJ, XCOMP>"
        assert _who(f, "SUBJ") == "manuel"
        assert _who(f, "XCOMP", "OBJ") == "kotse"

    @pytest.mark.parametrize("text", [
        "Hindi siya kayang buhatin ni Pedro.",  # like K 6:32a
        "Hindi kayang bayaran ni Maria ang kotse.",  # K 6:31
    ])
    def test_not_able(self, text: str) -> None:
        f = _best(text)
        assert f.feats["POLARITY"] == "NEG"
        assert _sub(f, "SUBJ").id == _sub(f, "XCOMP", "OBJ-AGENT").id

    def test_object_is_not_the_person(self) -> None:
        assert all(
            "XCOMP" not in f.feats for f in _all("Ugaling kumain ng isda.")
        )

    @pytest.mark.parametrize("text", [
        "Ugali ni Linda ang tumakbo sa umaga.",
        "Masama ang ugali ng bata.",
        "Masamang ugali iyan.",
    ])
    def test_the_noun(self, text: str) -> None:
        assert all("XCOMP" not in f.feats for f in _all(text))
        assert _all(text)


class TestNameWithALinker:
    @pytest.mark.parametrize(("text", "person"), [
        ("Ugali ni Lindang tumakbo sa umaga.", "linda"),  # K 6:30a
        ("Gusto ni Lindang matulog.", "linda"),
    ])
    def test_unknown_name(self, text: str, person: str) -> None:
        f = _best(text)
        assert _who(f, "SUBJ") == person
        assert _who(f, "XCOMP", "SUBJ") == person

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
        f = _best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, XCOMP>"
        assert _who(f, "SUBJ") == person
        assert _who(f, "XCOMP", "SUBJ") == person

    def test_object_voice(self) -> None:
        f = _best("Gusto ni Bob bilhin ang kotse.")
        assert _who(f, "XCOMP", "OBJ-AGENT") == "bob"
        assert _who(f, "XCOMP", "SUBJ") == "kotse"

    @pytest.mark.parametrize("text", [
        "Ano ang gusto ni Feng gawin?",
        "Anong gusto ni Feng gawin?",
        "Ano ang ayaw ni Feng gawin?",
    ])
    def test_question(self, text: str) -> None:
        wanted = _only(_sub(_best(text), "SUBJ"), "ADJ")
        assert _who(wanted, "SUBJ") == "feng"
        assert _who(wanted, "XCOMP", "OBJ-AGENT") == "feng"
        assert (
            _sub(wanted, "XCOMP", "SUBJ").id == _sub(wanted, "REL-PRO").id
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
        f = _best(f"{start} {word}ng bilhin.")
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        assert f.feats["HAVE"] is True
        assert f.feats[feature] == value
        assert _who(f, "SUBJ", "POSSESSOR") == "NOM"
        wanted = _only(_sub(f, "SUBJ"), "ADJ")
        assert _sub(wanted, "SUBJ").id == _sub(f, "SUBJ", "POSSESSOR").id
        assert (
            _sub(wanted, "XCOMP", "SUBJ").id == _sub(wanted, "REL-PRO").id
        )

    @pytest.mark.parametrize(("start", "feature", "value"), _HAS)
    @pytest.mark.parametrize("what", [
        "gustong bilhing libro", "librong gustong bilhin",
    ])
    def test_noun(
        self, start: str, feature: str, value: str, what: str
    ) -> None:
        f = _best(f"{start} {what}.")
        assert f.feats[feature] == value
        assert _who(f, "SUBJ") == "libro"
        assert _who(f, "SUBJ", "POSSESSOR") == "NOM"
        wanted = _only(_sub(f, "SUBJ"), "ADJ")
        assert _sub(wanted, "SUBJ").id == _sub(f, "SUBJ", "POSSESSOR").id

    @pytest.mark.parametrize("text", [
        "Mayroong gustong bilhin si Maria.",
        "Walang gustong bilhin si Maria.",
        "Maraming gustong bilhin si Maria.",
    ])
    def test_name_after_the_action(self, text: str) -> None:
        f = _best(text)
        assert _who(f, "SUBJ", "POSSESSOR") == "maria"
        wanted = _only(_sub(f, "SUBJ"), "ADJ")
        assert _who(wanted, "XCOMP", "OBJ-AGENT") == "maria"

    @pytest.mark.parametrize(("text", "feature", "value"), [
        ("Mayroong gustong kumain.", "POLARITY", "POS"),
        ("Walang gustong kumain.", "POLARITY", "NEG"),
        ("Maraming gustong kumain.", "QUANT", "MANY"),
    ])
    def test_somebody_wants(
        self, text: str, feature: str, value: str
    ) -> None:
        f = _best(text)
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        assert f.feats[feature] == value
        assert "HAVE" not in f.feats
        wanter = _only(_sub(f, "SUBJ"), "ADJ")
        assert _sub(wanter, "SUBJ").id == _sub(wanter, "REL-PRO").id

    @pytest.mark.parametrize("text", [
        "Mayroon ka bang gustong kainin?",
        "Wala ka bang gustong kainin?",
    ])
    def test_question(self, text: str) -> None:
        f = _best(text)
        assert f.feats["Q_TYPE"] == "YES_NO"
        assert _who(f, "SUBJ", "POSSESSOR") == "NOM"

    def test_noun_before_the_pronoun(self) -> None:
        f = _best("May libro akong gustong bilhin.")
        assert _who(f, "SUBJ") == "libro"
        assert _who(f, "SUBJ", "POSSESSOR") == "NOM"

    def test_modal_with_nobody(self) -> None:
        f = _best("Walang dapat gawin.")
        assert f.feats["POLARITY"] == "NEG"
        assert "HAVE" not in f.feats
        assert _sub(_only(_sub(f, "SUBJ"), "ADJ"), "SUBJ").feats["PRED"] == "PRO"

    @pytest.mark.parametrize("text", [
        "Wala akong dapat gawin.",
        "Marami akong kailangang gawin.",
        "Mayroon akong puwedeng gawin.",
    ])
    def test_modal(self, text: str) -> None:
        f = _best(text)
        assert f.feats["HAVE"] is True
        assert _who(f, "SUBJ", "POSSESSOR") == "NOM"
