# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Where someone is (*nandito*), comes from (*taga-*) and is going
(*papunta sa*) (#286)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text
from tgllfg.text import split_taga_prefix, tokenize


def _parse(text: str) -> FStructure:
    """The only analysis of ``text``."""
    [parse] = parse_text(text, n_best=10)
    return parse[1]


def _best(text: str) -> FStructure:
    return parse_text(text, n_best=10)[0][1]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _members(f: FStructure, name: str) -> list[FStructure]:
    value = f.feats.get(name, frozenset())
    assert isinstance(value, frozenset)
    return [m for m in value if isinstance(m, FStructure)]


def _show(value: object) -> object:
    """``value`` as plain data, for comparing two analyses."""
    if isinstance(value, FStructure):
        return {k: _show(v) for k, v in value.feats.items()}
    if isinstance(value, frozenset):
        return sorted((_show(v) for v in value), key=repr)
    return value


class TestDeicticLocation:
    @pytest.mark.parametrize(("word", "deixis", "lemma"), [
        ("Nandito", "PROX", "nandito"),
        ("Narito", "PROX", "nandito"),
        ("Nandiyan", "MED", "nandiyan"),
        ("Nariyan", "MED", "nandiyan"),
        ("Nandoon", "DIST", "nandoon"),
        ("Naroon", "DIST", "nandoon"),
    ])
    @pytest.mark.parametrize("rest", ["ang bata.", "siya.", "ba siya?"])
    def test_same_analysis(
        self, word: str, deixis: str, lemma: str, rest: str
    ) -> None:
        f = _parse(f"{word} {rest}")
        location = _sub(f, "LOCATION")
        assert location.feats["DEIXIS"] == deixis
        assert location.feats["LEMMA"] == lemma
        shown = _show(f)
        expected = _show(_parse(f"Nandito {rest}"))
        assert isinstance(shown, dict) and isinstance(expected, dict)
        del shown["LOCATION"], expected["LOCATION"]
        assert shown == expected

    @pytest.mark.parametrize("text", [
        "Hindi nandito ang bata.",
        "Ang bata ay nandito.",
    ])
    def test_negated_and_fronted(self, text: str) -> None:
        f = _parse(text)
        assert f.feats["PRED"] == "LOC <SUBJ>"
        assert _sub(f, "SUBJ").feats["LEMMA"] == "bata"

    def test_relative_clause(self) -> None:
        subj = _sub(_parse("Kumain ang batang nandito."), "SUBJ")
        [rc] = _members(subj, "ADJ")
        assert _sub(rc, "LOCATION").feats["DEIXIS"] == "PROX"

    @pytest.mark.parametrize("text", [
        "Nandito sa Maynila si Juan.",
        "Nandito si Juan sa Maynila.",
        "Narito sa Maynila si Juan.",
    ])
    def test_place_that_says_more(self, text: str) -> None:
        f = _best(text)
        assert _sub(f, "SUBJ").feats["LEMMA"] == "juan"
        assert _sub(f, "LOCATION").feats["DEIXIS"] == "PROX"
        [place] = _members(f, "ADJUNCT")
        assert place.feats["LEMMA"] == "maynila"


class TestTaga:
    @pytest.mark.parametrize("text", [
        "Taga-Maynila siya.",
        "Taga-Maynila ba siya?",
        "Hindi siya taga-Maynila.",
        "Hindi taga-Maynila si Juan.",
        "Si Juan ay taga-Maynila.",
        "TAGA-MAYNILA KA BA?",
        "Taga Maynila siya.",
    ])
    def test_predicate(self, text: str) -> None:
        f = _parse(text)
        assert f.feats["PRED"] == "BE-N <SUBJ>"
        assert f.feats["N_LEMMA"] == "taga"
        assert _sub(f, "N_ORIGIN").feats["LEMMA"] == "maynila"
        assert f.feats.get("POLARITY") == (
            "NEG" if text.startswith("Hindi") else None
        )

    @pytest.mark.parametrize(("place", "lemma"), [
        ("US", "us"),
        ("Olongapo", "olongapo"),
        ("Dakota Harrison", "dakota harrison"),
        ("San Pablo", "san pablo"),
    ])
    def test_takes_any_name(self, place: str, lemma: str) -> None:
        for text in (f"Taga-{place} siya.", f"Hindi siya taga-{place}."):
            assert _sub(_parse(text), "N_ORIGIN").feats["LEMMA"] == lemma

    @pytest.mark.parametrize("text", [
        "Taga-Lungsod ng Quezon siya.",
        "Hindi siya taga-Lungsod ng Quezon.",
        "Taga-Lungsod ng Quezon si Juan.",
    ])
    def test_name_with_ng(self, text: str) -> None:
        f = _best(text)
        origin = _sub(f, "N_ORIGIN")
        assert origin.feats["LEMMA"] == "lungsod ng quezon"
        assert "POSS" not in f.feats
        assert "POSS" not in _sub(f, "SUBJ").feats

    def test_object_after_it(self) -> None:
        f = _best("Kumain ang taga-Maynila ng isda.")
        assert _sub(f, "OBJ").feats["LEMMA"] == "isda"
        assert "POSS" not in _sub(_sub(f, "SUBJ"), "ORIGIN").feats

    def test_deictic_place(self) -> None:
        origin = _sub(_parse("Taga-rito siya."), "N_ORIGIN")
        assert origin.feats["DEIXIS"] == "PROX"

    @pytest.mark.parametrize("text", [
        "Taga saan siya?",
        "Taga-saan siya?",
        "Tagasaan siya?",
        "Taga saan po siya?",
        "Taga saan si Juan?",
    ])
    def test_question(self, text: str) -> None:
        f = _parse(text)
        assert f.feats["Q_TYPE"] == "WH"
        assert f.feats["WH_LEMMA"] == "saan"
        assert _sub(f, "N_ORIGIN").feats["LEMMA"] == "saan"
        assert "SUBJ" in f.feats

    def test_question_narrowed_by_a_place(self) -> None:
        f = _parse("Taga saan ka sa Amerika?")
        assert _sub(f, "N_ORIGIN").feats["LEMMA"] == "saan"
        [place] = _members(f, "ADJUNCT")
        assert place.feats["LEMMA"] == "amerika"

    @pytest.mark.parametrize("np", [
        "ang taga-Maynila",
        "ang mga taga-Maynila",
        "ang isang taga-Maynila",
        "ang tatlong taga-Maynila",
        "itong taga-Maynila",
    ])
    def test_noun_phrase(self, np: str) -> None:
        subj = _sub(_best(f"Kumain {np}."), "SUBJ")
        assert subj.feats["LEMMA"] == "taga"
        assert _sub(subj, "ORIGIN").feats["LEMMA"] == "maynila"

    def test_modifies_a_noun(self) -> None:
        subj = _sub(_best("Kumain ang bisitang taga-Maynila."), "SUBJ")
        assert subj.feats["LEMMA"] == "bisita"
        [taga] = _members(subj, "N-MOD")
        assert _sub(taga, "ORIGIN").feats["LEMMA"] == "maynila"

    def test_other_nouns_have_no_origin(self) -> None:
        assert "N_ORIGIN" not in _parse("Guro siya.").feats
        assert "ORIGIN" not in _sub(
            _parse("Kumain ang isang guro."), "SUBJ"
        ).feats

    @pytest.mark.parametrize("text", [
        "Taga-luto siya.", "Tagaluto siya.", "Taga luto siya.",
        "TAGA-LUTO SIYA.",
    ])
    def test_occupations_are_not_places(self, text: str) -> None:
        for parse in parse_text(text, n_best=10):
            assert "N_ORIGIN" not in parse[1].feats


class TestSplitTagaPrefix:
    @pytest.mark.parametrize(("text", "expected"), [
        ("Taga-Cebu ako", ["Taga-", "Cebu", "ako"]),
        ("Taga Cebu ako", ["Taga", "Cebu", "ako"]),
        ("taga-saan ka", ["taga-", "saan", "ka"]),
        ("Tagasaan ka", ["Taga", "saan", "ka"]),
        ("TAGA-MAYNILA KA", ["TAGA-", "MAYNILA", "KA"]),
        ("taga-Lungsod ng Quezon ako",
         ["taga-", "Lungsod ng Quezon", "ako"]),
        ("taga-roon siya", ["taga-", "roon", "siya"]),
    ])
    def test_split(self, text: str, expected: list[str]) -> None:
        tokens = split_taga_prefix(tokenize(text))
        assert [t.surface for t in tokens] == expected
        assert tokens[0].norm == "taga-"
        for t in tokens:
            assert text[t.start:t.end] == t.surface

    @pytest.mark.parametrize("text", [
        "taga-luto", "tagaluto", "taga luto", "taga - Cebu", "taga",
        "Tagalog ako", "taga-", "TAGA-LUTO SIYA", "TAGA-ULAT SIYA",
    ])
    def test_leaves_other_words_alone(self, text: str) -> None:
        tokens = tokenize(text)
        assert split_taga_prefix(tokens) == tokens


class TestDirection:
    @pytest.mark.parametrize(("text", "place"), [
        ("Sumakay siya ng bus papunta sa Maynila.", "maynila"),
        ("Sumakay siya ng bus patungo sa Maynila.", "maynila"),
        ("Sumakay siya ng bus papuntang Maynila.", "maynila"),
        ("Sumakay siya ng bus patungong Maynila.", "maynila"),
        ("Sumakay siya ng bus papunta sa Dakota Harrison.",
         "dakota harrison"),
        ("Tumakbo siya papunta sa bahay.", "bahay"),
        ("Tumakbo siya patungo sa bahay.", "bahay"),
        ("Papunta sa Maynila, sumakay siya ng bus.", "maynila"),
    ])
    def test_direction_of_the_trip(self, text: str, place: str) -> None:
        f = _parse(text)
        [direction] = _members(f, "ADJUNCT") or _members(f, "ADJ")
        assert direction.feats["PREP_TYPE"] == "GOAL"
        assert _sub(direction, "OBJ").feats["LEMMA"] == place

    def test_vehicle_stays_the_object(self) -> None:
        f = _parse("Sumakay siya ng bus papuntang Maynila.")
        obj = _sub(f, "OBJ")
        assert obj.feats["LEMMA"] == "bus"
        assert not _members(obj, "ADJUNCT")

    def test_owner_of_the_place(self) -> None:
        f = _parse("Tumakbo siya papuntang bahay ng guro.")
        [direction] = _members(f, "ADJUNCT")
        place = _sub(direction, "OBJ")
        assert place.feats["LEMMA"] == "bahay"
        assert _sub(place, "POSS").feats["LEMMA"] == "guro"

    def test_where_the_place_is(self) -> None:
        f = _best("Tumakbo siya papuntang ospital sa Maynila.")
        [direction] = _members(f, "ADJUNCT")
        place = _sub(direction, "OBJ")
        assert place.feats["LEMMA"] == "ospital"
        [where] = _members(place, "ADJUNCT")
        assert where.feats["LEMMA"] == "maynila"
