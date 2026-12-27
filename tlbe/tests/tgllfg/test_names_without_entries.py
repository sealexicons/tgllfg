# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Names don't need a lexicon entry, and a word can also be a name (#294)."""

from pathlib import Path

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens, load_morph_data
from tgllfg.morph.paradigms import ProperName
from tgllfg.text import merge_names, split_linker_ng, tokenize

# The names that keep an entry. Reasons: comments in names.yaml.
KEPT = {
    "Amerika", "Bob", "Juan", "Karla", "Mabini", "Magpayo", "Maria", "Maynila", "Mike",
    "Nettie", "Pedro", "Rudy", "Santos", "Steve",
}


def _analyses(text: str, word: str) -> list[MorphAnalysis]:
    tokens = merge_names(tokenize(text))
    index = [t.surface for t in tokens].index(word)
    return analyze_tokens(tokens)[index]


def _is_guessed_name(analyses: list[MorphAnalysis]) -> bool:
    return [a.feats.get("GUESS") for a in analyses] == ["NAME"]


def _function(text: str, name: str) -> FStructure:
    parses = parse_text(text)
    assert parses, text
    value = parses[0][1].feats[name]
    assert isinstance(value, FStructure)
    return value


def _lemmas(np: FStructure) -> set[object]:
    return {c.feats["LEMMA"] for c in np.feats["CONJUNCTS"]}  # type: ignore[union-attr]


class TestLexicon:
    def test_only_names_that_need_an_entry_have_one(self) -> None:
        assert {n.name for n in load_morph_data().names} == KEPT

    def test_names_are_not_among_the_nouns(self) -> None:
        nouns = {r.citation.lower() for r in load_morph_data().roots}
        assert not nouns & {name.lower() for name in KEPT}

    def test_listed_name_is_analyzed_as_a_noun(self) -> None:
        assert _analyses("Juan ang pangalan ko.", "Juan") == [
            MorphAnalysis(lemma="juan", pos="NOUN", feats={"LEMMA": "juan"}, gloss="Juan")
        ]

    def test_name_fields(self) -> None:
        names = {n.name: n for n in load_morph_data().names}
        assert names["Juan"] == ProperName("Juan", "PERSON", "MALE")
        assert names["Santos"] == ProperName(
            "Santos", "SURNAME", source="R&G-Conversational"
        )
        assert names["Maynila"] == ProperName(
            "Maynila", "PLACE", gloss="Manila", source="audit-corpus"
        )

    @pytest.mark.parametrize("entry,message", [
        ("{kind: PLACE}", "missing required field 'name'"),
        ("{name: Juan}", "missing required field 'kind'"),
        ("{name: Lunes, kind: DAY}", "unknown kind 'DAY'"),
        ("{name: Juan, kind: PERSON, gender: M}", "unknown gender 'M'"),
        ("{name: Juan, kind: PERSON, source: X}", "unknown source 'X'"),
        ("{name: juan, kind: PERSON}", "capital"),
        ("{name: No, kind: PERSON}", "'name' must be text"),
        ("{name: Juan, kind: ''}", "'kind' must be text"),
        ("{name: Juan, kind: PERSON, gender: null}", "'gender' must be text"),
        ("{name: Juan, kind: PERSON, feats: {A: B}}", "unknown field"),
    ])
    def test_bad_name_is_rejected(
        self, tmp_path: Path, entry: str, message: str
    ) -> None:
        (tmp_path / "names.yaml").write_text(f"- {entry}\n", encoding="utf-8")
        with pytest.raises(ValueError, match=message):
            load_morph_data(tmp_path)

    def test_name_listed_twice_is_rejected(self, tmp_path: Path) -> None:
        (tmp_path / "names.yaml").write_text(
            "- {name: Juan, kind: PERSON}\n- {name: JUAN, kind: PLACE}\n",
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="listed twice"):
            load_morph_data(tmp_path)

    @pytest.mark.parametrize("kind", ["PERSON", "SURNAME", "PLACE"])
    def test_name_among_the_nouns_is_rejected(
        self, tmp_path: Path, kind: str
    ) -> None:
        (tmp_path / "nouns.yaml").write_text(
            f"- {{citation: juan, pos: NOUN, subclass: [{kind}]}}\n",
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="names.yaml"):
            load_morph_data(tmp_path)

    @pytest.mark.parametrize("name", ["Ana", "Cebu", "Honolulu", "Rosa"])
    def test_name_without_an_entry_parses(self, name: str) -> None:
        subj = _function(f"Maganda si {name}.", "SUBJ")
        assert subj.feats["LEMMA"] == name.lower()
        assert subj.feats["GUESS"] == "NAME"

    @pytest.mark.parametrize("text", [
        "Juan ang pangalan ko.",       # starts the sentence
        "Karla, kumain ka na.",
        "TAGA-MAYNILA KA BA?",         # all in capitals
        "Gusto ni Pedrong matulog.",   # with a linker
        "kumain si juan.",             # no capitals
    ])
    def test_entry_does_what_a_capital_cannot(self, text: str) -> None:
        assert parse_text(text)

    def test_lower_case_name_without_an_entry_is_unknown(self) -> None:
        (analysis,) = _analyses("kumain si ana.", "ana")
        assert analysis.pos == "_UNK"

    @pytest.mark.parametrize("text,noun", [
        ("Pakikuha na ninyo ang bill.", "bill"),
        ("Maganda ang perla.", "perla"),
        ("Kumain ang nene.", "nene"),
    ])
    def test_noun_that_is_also_a_name_is_vocabulary(
        self, text: str, noun: str
    ) -> None:
        assert _function(text, "SUBJ").feats["LEMMA"] == noun


class TestNina:
    """*Nina* is a name; *nina* marks several people."""

    @pytest.mark.parametrize("text,word", [
        ("Kinain nina Maria at Ana ang isda.", "nina"),
        ("Nina Maria at Ana ang bahay.", "Nina"),
        ("Kinain Nina Maria at Ana ang isda.", "Nina"),
        ("Nakita ko ang Bahay Nina Juan.", "Nina"),
        ("Kinain nina Juan at Nina Ana ang isda.", "Nina"),
    ])
    def test_marker_is_not_a_name(self, text: str, word: str) -> None:
        assert {a.pos for a in _analyses(text, word)} == {"ADP"}

    def test_marker_has_its_names(self) -> None:
        agent = _function("Kinain nina Maria at Ana ang isda.", "OBJ-AGENT")
        assert _lemmas(agent) == {"maria", "ana"}

    @pytest.mark.parametrize("text", [
        "Kumain si Nina.",
        "Si Nina ang kumain.",
        "Kasama ni Nina si Ana.",
        "Kinain nina Nina at Ana ang isda.",
        "Kinain nina Ana at Nina ang isda.",
        "Ang pangalan niya ay Nina.",
    ])
    def test_name(self, text: str) -> None:
        assert _is_guessed_name(_analyses(text, "Nina"))
        assert parse_text(text)

    def test_name_with_a_linker(self) -> None:
        agent = _function("Gusto ni Ninang matulog.", "SUBJ")
        assert agent.feats["LEMMA"] == "nina"

    def test_subject(self) -> None:
        subj = _function("Kumain si Nina.", "SUBJ")
        assert subj.feats["LEMMA"] == "nina"
        assert subj.feats["GUESS"] == "NAME"

    @pytest.mark.parametrize("name", ["Nina Santos", "Tita Nina"])
    def test_part_of_a_longer_name(self, name: str) -> None:
        subj = _function(f"Kumain si {name}.", "SUBJ")
        assert subj.feats["LEMMA"] == name.lower()


class TestOtherWordsThatAreNames:
    @pytest.mark.parametrize("name", ["Po", "Lalo", "Bobo", "Mahal"])
    @pytest.mark.parametrize("frame", ["Kumain si {}.", "Kumain sina {} at Ana."])
    def test_capital_after_a_marker(self, frame: str, name: str) -> None:
        text = frame.format(name)
        assert _is_guessed_name(_analyses(text, name))
        assert parse_text(text)

    @pytest.mark.parametrize("text", [
        "Kumain si Mahal na Ana.",
        "Kumain si Mahal kong Ana.",
    ])
    def test_adjective_before_a_name(self, text: str) -> None:
        assert _function(text, "SUBJ").feats["LEMMA"] == "ana"

    @pytest.mark.parametrize("title", ["Mang", "Aling"])
    def test_title_with_a_split_linker_is_not_a_name(self, title: str) -> None:
        tokens = merge_names(split_linker_ng(tokenize(f"Kumain si {title} Ana.")))
        assert tokens[3].surface == "-ng"
        assert all("GUESS" not in a.feats for a in analyze_tokens(tokens)[2])

    @pytest.mark.parametrize("text,word", [
        ("Kumain Po ang bata.", "Po"),           # no marker
        # starts another clause
        ("Nagdasal sina Ana at Juan at Siya ay nakinig.", "Siya"),
        ("Kumain sina Juan at Pedro at Umalis si Maria.", "Umalis"),
        ("Kumain si po.", "po"),                 # no capital
        ("KUMAIN SI PO.", "PO"),                 # all in capitals
    ])
    def test_word_stays_a_word(self, text: str, word: str) -> None:
        assert all("GUESS" not in a.feats for a in _analyses(text, word))
