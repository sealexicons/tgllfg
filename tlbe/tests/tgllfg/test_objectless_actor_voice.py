# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A transitive verb in actor voice doesn't need an object (#283).

*Nag-aaral siya.* "she is studying" and *Nag-aaral siya ng Tagalog.*
"she is studying Tagalog" are both complete.
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _parses(text: str) -> list[FStructure]:
    return [parse[1] for parse in parse_text(text, n_best=10)]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _frames(text: str) -> list[str]:
    return [str(f.feats["PRED"]) for f in _parses(text)]


class TestWithoutObject:
    @pytest.mark.parametrize(("text", "pred"), [
        ("Nag-aaral siya.", "ARAL <SUBJ>"),
        ("Mag-uusap kami.", "USAP <SUBJ>"),
        ("Umakyat siya.", "AKYAT <SUBJ>"),
        ("Naglinis siya.", "LINIS <SUBJ>"),
        ("Nagturo siya.", "TURO <SUBJ>"),
        ("Tumulong siya.", "TULONG <SUBJ>"),
        # Verbs with hand-written entries
        ("Gumawa siya.", "MAKE <SUBJ>"),
        ("Nagtapon siya.", "THROW <SUBJ>"),
        ("Nagbigay siya.", "GIVE <SUBJ>"),
        ("Tumawag siya.", "CALL <SUBJ>"),
        ("Nagpakain siya.", "CAUSE-EAT <SUBJ>"),
        ("Nagpabasa siya.", "CAUSE-READ <SUBJ>"),
        ("Nagpainom siya.", "CAUSE-DRINK <SUBJ>"),
    ])
    def test_pronoun_is_the_actor(self, text: str, pred: str) -> None:
        parses = _parses(text)
        assert [f.feats["PRED"] for f in parses] == [pred]
        assert parses[0].feats["VOICE"] == "AV"
        assert "OBJ" not in parses[0].feats
        assert _sub(parses[0], "SUBJ").feats["CASE"] == "NOM"

    def test_actor_with_an_owner(self) -> None:
        owners = [
            _sub(f, "SUBJ").feats.get("POSS")
            for f in _parses("Nagturo ang anak ng kapitbahay.")
            if f.feats["PRED"] == "TURO <SUBJ>"
        ]
        [owner] = owners
        assert isinstance(owner, FStructure)
        assert owner.feats["LEMMA"] == "kapitbahay"

    def test_noun_is_the_actor(self) -> None:
        [f] = _parses("Naglinis ang bata.")
        assert f.feats["PRED"] == "LINIS <SUBJ>"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "bata"

    def test_place_modifies_the_verb(self) -> None:
        f = _parses("Nag-aaral siya sa Maynila.")[0]
        assert f.feats["PRED"] == "ARAL <SUBJ>"
        adjuncts = f.feats["ADJUNCT"]
        assert isinstance(adjuncts, frozenset)
        [place] = adjuncts
        assert isinstance(place, FStructure)
        assert place.feats["LEMMA"] == "maynila"


class TestWithObject:
    """The object is still the object."""

    @pytest.mark.parametrize(("text", "pred", "obj"), [
        ("Nag-aaral siya ng Tagalog.", "ARAL <SUBJ, OBJ>", "tagalog"),
        ("Naglinis siya ng bahay.", "LINIS <SUBJ, OBJ>", "bahay"),
        ("Gumawa siya ng bahay.", "MAKE <SUBJ, OBJ>", "bahay"),
        ("Nagbigay siya ng libro.", "GIVE <SUBJ, OBJ>", "libro"),
        ("Naglinis si Maria ng bahay.", "LINIS <SUBJ, OBJ>", "bahay"),
    ])
    def test_only_the_analysis_with_an_object(
        self, text: str, pred: str, obj: str,
    ) -> None:
        parses = _parses(text)
        assert [f.feats["PRED"] for f in parses] == [pred]
        assert _sub(parses[0], "OBJ").feats["LEMMA"] == obj

    @pytest.mark.parametrize("text", [
        "Nag-aral ang bata ng Tagalog.",
        "Nagbigay ang bata ng libro.",
    ])
    def test_object_comes_before_owner(self, text: str) -> None:
        """*ang bata ng Tagalog* can also be one noun phrase, as in
        *ang anak ng kapitbahay* "the neighbor's child", so a second
        parse is right; it must not come first."""
        first, *rest = _parses(text)
        assert "OBJ" in first.feats
        assert all("POSS" in _sub(f, "SUBJ").feats for f in rest)


class TestHiddenObject:
    """A *ng* phrase isn't the owner of something that has none."""

    @pytest.mark.parametrize("text", [
        "Nakita ko siyang naglinis ng bahay.",
        "Naglinis si Maria at si Ana ng bahay.",
        "Nakahanda siya ng pagkain.",
    ])
    def test_no_owner(self, text: str) -> None:
        parses = _parses(text)
        assert parses
        assert all("POSS" not in _sub(f, "SUBJ").feats for f in parses)

    def test_embedded_clause(self) -> None:
        """The house was cleaned (#318). It isn't "she of the house"."""
        parses = _parses("Sinabi ni Ben na naglinis siya ng bahay.")
        assert [_sub(_sub(f, "SUBJ"), "OBJ").feats["LEMMA"] for f in parses] == [
            "bahay"
        ]

    def test_plural_pronoun_with_a_person(self) -> None:
        """*kami ni Maria* "Maria and I"."""
        assert "EAT <SUBJ>" in _frames("Kumain kami ni Maria.")

    @pytest.mark.parametrize("text", [
        "Kumain ang naglinis ng bahay.",
        "Kumain ang batang naglinis ng bahay.",
    ])
    def test_nearer_verb_takes_the_object(self, text: str) -> None:
        f = _parses(text)[0]
        assert f.feats["PRED"] == "EAT <SUBJ>"
        clauses = _sub(f, "SUBJ").feats["ADJ"]
        assert isinstance(clauses, frozenset)
        [clause] = clauses
        assert isinstance(clause, FStructure)
        assert _sub(clause, "OBJ").feats["LEMMA"] == "bahay"

    def test_two_verbs_with_one_subject(self) -> None:
        f = _parses("Kumain siya ng isda at uminom ng tubig.")[0]
        conjuncts = f.feats["CONJUNCTS"]
        assert isinstance(conjuncts, frozenset)
        objects = {
            _sub(c, "OBJ").feats["LEMMA"]
            for c in conjuncts if isinstance(c, FStructure)
        }
        assert objects == {"isda", "tubig"}


class TestPronounPredicate:
    """*Siya ang naglinis ng bahay.* "she is the one who cleaned the
    house": the house is the object, with or without a particle."""

    @pytest.mark.parametrize(("text", "obj"), [
        ("Siya ang naglinis ng bahay.", "bahay"),
        ("Sila rin ang bibili ng isda.", "isda"),
        ("Ako na ang gagawa ng isda.", "isda"),
        ("Kami na lang ang mag-aayos ng bahay.", "bahay"),
    ])
    def test_object_stays_with_the_verb(self, text: str, obj: str) -> None:
        parses = _parses(text)
        assert parses
        for f in parses:
            subj = _sub(f, "SUBJ")
            assert "POSS" not in subj.feats
            clauses = subj.feats["ADJ"]
            assert isinstance(clauses, frozenset)
            [clause] = clauses
            assert isinstance(clause, FStructure)
            assert _sub(clause, "OBJ").feats["LEMMA"] == obj


class TestObjectAfterPlace:
    """The object can follow the *sa* phrase; it isn't its owner."""

    @pytest.mark.parametrize(("text", "obj"), [
        ("Nag-abot siya sa akin ng sulat.", "sulat"),
        ("Magbigay ka sa kaniya ng kape.", "kape"),
        ("Naghihintay ako dito ng bus.", "bus"),
        ("Humiram siya kay Maria ng mga libro.", "libro"),
        ("Humiram kay Maria ng libro ang bata.", "libro"),
        ("Humiram kay Maria ang bata ng libro.", "libro"),
        # Verbs of giving and getting: also after a common noun
        ("Nagbigay siya sa bata ng libro.", "libro"),
        ("Humiram siya sa kaibigan ng libro.", "libro"),
        ("Nagbigay siya kay Ben at kay Ana ng pera.", "pera"),
    ])
    def test_object(self, text: str, obj: str) -> None:
        assert _sub(_parses(text)[0], "OBJ").feats["LEMMA"] == obj

    def test_object_under_a_control_verb(self) -> None:
        f = _parses("Gusto kong magbigay sa kanya ng libro.")[0]
        assert _sub(_sub(f, "XCOMP"), "OBJ").feats["LEMMA"] == "libro"

    def test_object_in_a_relative_clause(self) -> None:
        f = _parses("Sino ang nagbigay sa kaniya ng mga bulaklak?")[0]
        assert "POSS" not in _sub(f, "SUBJ").feats

    def test_owner_of_a_place(self) -> None:
        f = _parses("Nag-aaral siya sa Unibersidad ng Pilipinas.")[0]
        assert f.feats["PRED"] == "ARAL <SUBJ>"
        adjuncts = f.feats["ADJUNCT"]
        assert isinstance(adjuncts, frozenset)
        [place] = adjuncts
        assert isinstance(place, FStructure)
        assert _sub(place, "POSS").feats["LEMMA"] == "pilipinas"


class TestStates:
    """*Naka-* on some roots names a state, not an ability."""

    @pytest.mark.parametrize(("text", "lemma"), [
        ("Nakahanda na ang pagkain.", "handa"),
        ("Nakabukas ang pinto.", "bukas"),
        ("Nakasara ang pinto.", "sara"),
        ("Nakatayo na si Maria.", "tayo"),
        ("Nakalagay ang libro sa mesa.", "lagay"),
        ("Nakatago ang pera.", "tago"),
        ("Nakaayos ang bahay.", "ayos"),
    ])
    def test_state(self, text: str, lemma: str) -> None:
        parses = _parses(text)
        assert parses
        assert {f.feats.get("ADJ_LEMMA") for f in parses} == {lemma}

    def test_ability_with_an_object(self) -> None:
        assert "HANDA <SUBJ, OBJ>" in _frames("Nakahanda siya ng pagkain.")

    def test_ability_without_an_object(self) -> None:
        assert _frames("Nakatulong siya.") == ["TULONG <SUBJ>"]


class TestOtherVoices:
    """An objectless frame is for actor voice only."""

    @pytest.mark.parametrize(("text", "pred"), [
        ("Nilinis niya ang bahay.", "LINIS <SUBJ, OBJ-AGENT>"),
        ("Tinulungan niya ang bata.", "TULONG <SUBJ, OBJ-AGENT>"),
        ("Itinuro niya ang wika.", "TURO <SUBJ, OBJ-AGENT>"),
    ])
    def test_unchanged(self, text: str, pred: str) -> None:
        assert set(_frames(text)) == {pred}
