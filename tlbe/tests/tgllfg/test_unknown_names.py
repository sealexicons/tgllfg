# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Unknown capitalized words are guessed to be names (ADR-0029)."""

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import merge_names, tokenize


def _analyses(text: str, word: str) -> list[MorphAnalysis]:
    tokens = tokenize(text)
    index = [t.surface for t in tokens].index(word)
    return analyze_tokens(tokens)[index]


def _only_fstructure(text: str) -> FStructure:
    parses = parse_text(text)
    assert len(parses) == 1, text
    return parses[0][1]


def _function(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


class TestGuess:
    def test_unknown_capitalized_word_is_a_guessed_name(self) -> None:
        (analysis,) = _analyses("Kumain si Patrick.", "Patrick")
        assert analysis.pos == "NOUN"
        assert analysis.feats == {"LEMMA": "patrick", "GUESS": "NAME"}

    def test_unknown_lower_case_word_stays_unknown(self) -> None:
        (analysis,) = _analyses("Kumain si patrick.", "patrick")
        assert analysis.pos == "_UNK"

    @pytest.mark.parametrize("word", ["Maria", "maria", "Bata", "bata", "Ang", "Kumain"])
    def test_known_word_gains_nothing(self, word: str) -> None:
        in_sentence = _analyses(f"Nakita ko {word}.", word)
        alone = analyze_tokens(tokenize(word))[0]
        assert in_sentence == alone
        assert all("GUESS" not in a.feats for a in in_sentence)

    @pytest.mark.parametrize("text", [
        "Zorblat ang bata.",
        '"Zorblat ang bata."',
        "1. Zorblat ang bata.",
        "Kumain ang bata. Zorblat ang aso.",
        "Kumain ka na ba? Zorblat ang aso.",
        'Sabi ni Maria, "Zorblat ang aso."',
        'Sabi niya "Zorblat ang aso."',
        "A. Zorblat ang bata.",
        "Kumain si Kim. Zorblat ang aso.",
        "Maria: Zorblat ang aso.",
    ])
    def test_first_word_of_a_sentence_stays_unknown(self, text: str) -> None:
        (analysis,) = _analyses(text, "Zorblat")
        assert analysis.pos == "_UNK"

    def test_quoted_name_does_not_start_a_sentence(self) -> None:
        (analysis,) = _analyses('Kumain ako sa "Zorblat".', "Zorblat")
        assert analysis.feats.get("GUESS") == "NAME"

    def test_capitals_say_nothing_when_everything_is_capitalized(self) -> None:
        (analysis,) = _analyses("KUMAIN ANG ZORBLAT.", "ZORBLAT")
        assert analysis.pos == "_UNK"


class TestParses:
    def test_guessed_name_as_subject(self) -> None:
        f = _only_fstructure("Kumain si Patrick.")
        assert f.feats["PRED"] == "EAT <SUBJ>"
        subj = _function(f, "SUBJ")
        assert subj.feats["LEMMA"] == "patrick"
        assert subj.feats["CASE"] == "NOM"
        assert subj.feats["GUESS"] == "NAME"

    def test_guessed_name_as_place(self) -> None:
        parses = parse_text("Nakatira ako sa Bulacan.")
        assert parses
        for _, f, _, _ in parses:
            (place,) = f.feats["ADJUNCT"]  # type: ignore[misc,union-attr]
            assert place.feats["LEMMA"] == "bulacan"
            assert place.feats["CASE"] == "DAT"
            assert "LEMMA" not in _function(f, "SUBJ").feats

    def test_guessed_name_in_a_question(self) -> None:
        f = _only_fstructure("Nasaan sina Patrick?")
        assert f.feats["ADV_LEMMA"] == "nasaan"
        subj = _function(f, "SUBJ")
        assert subj.feats["LEMMA"] == "patrick"
        assert subj.feats["NUM"] == "PL"

    def test_actor_and_patient_are_told_apart(self) -> None:
        f = _only_fstructure("Nakita ni Patrick si Zorblat.")
        assert _function(f, "OBJ").feats["LEMMA"] == "patrick"
        assert _function(f, "SUBJ").feats["LEMMA"] == "zorblat"

    def test_lexicon_name_is_not_marked(self) -> None:
        subj = _function(_only_fstructure("Kumain si Maria."), "SUBJ")
        assert "GUESS" not in subj.feats


class TestSeveralWords:
    @pytest.mark.parametrize("name", [
        "Jose Rizal",            # both words in the lexicon
        "Juan Zorblat",          # one word in the lexicon
        "Taft Avenue",           # neither
        "Mary Jane Zorblat",
        "Anna-Liza",             # hyphenated, neither in the lexicon
        "Juan-Miguel",           # hyphenated, both in the lexicon
        "Anna-Liza Santos",
        "Juan Anna-Liza",
        "May-Ann",               # the lexicon has "may" as a particle
        "Ka-Yen",                # starts like a prefix
        "I-Ling",
        "Anna\u2011Liza",         # non-breaking hyphen
        "Dr. Zorblat",
        "G. Santos",
        "Mr. Patrick",           # "mr" is in the lexicon
        "Dr. Juan Zorblat",
        "Dr. Magpayo",  # also a verb, "give advice"
        "Jose P. Rizal",
        "Juan dela Cruz",
        "Juan de la Cruz",
        "Tatay Pedro",
    ])
    def test_name_is_one_noun(self, name: str) -> None:
        subj = _function(_only_fstructure(f"Kumain si {name}."), "SUBJ")
        assert subj.feats["LEMMA"] == name.lower().replace("\u2011", "-")
        assert subj.feats["GUESS"] == "NAME"
        assert "N-MOD" not in subj.feats

    def test_initials_are_one_name(self) -> None:
        for _, f, _, _ in parse_text("Nakatira ako sa U.S."):
            (place,) = f.feats["ADJUNCT"]  # type: ignore[misc,union-attr]
            assert place.feats["LEMMA"] == "u.s."

    def test_link_without_a_name_after_it_is_left_alone(self) -> None:
        tokens = tokenize("Nakita ko si Juan dela kahapon.")
        assert merge_names(tokens) == tokens

    def test_marker_separates_names(self) -> None:
        f = _only_fstructure("Nakita ni Mary Jane si Anna-Liza.")
        assert _function(f, "OBJ").feats["LEMMA"] == "mary jane"
        assert _function(f, "SUBJ").feats["LEMMA"] == "anna-liza"

    def test_coordinated_names_stay_apart(self) -> None:
        subj = _function(
            _only_fstructure("Kumain sina Anna-Liza at Jose Rizal."), "SUBJ"
        )
        conjuncts = subj.feats["CONJUNCTS"]
        assert {c.feats["LEMMA"] for c in conjuncts} == {  # type: ignore[union-attr]
            "anna-liza", "jose rizal",
        }

    @pytest.mark.parametrize("name", ["Anna-Liza", "Mary Jane", "Jose Rizal", "Dr. Santos"])
    def test_name_of_several_words_can_start_a_sentence(self, name: str) -> None:
        f = _only_fstructure(f"{name} ang pangalan niya.")
        assert f.feats["N_LEMMA"] == name.lower()
        assert f.feats["N_GUESS"] == "NAME"

    def test_predicate_name_after_ay_is_marked(self) -> None:
        f = _only_fstructure("Ang pangalan ko ay Patrick.")
        assert f.feats["N_LEMMA"] == "patrick"
        assert f.feats["N_GUESS"] == "NAME"

    def test_name_after_a_numeral_is_marked(self) -> None:
        subj = _function(_only_fstructure("Kumain ang dalawang Patrick."), "SUBJ")
        assert subj.feats["LEMMA"] == "patrick"
        assert subj.feats["GUESS"] == "NAME"

    def test_name_after_a_first_word_that_is_no_name(self) -> None:
        tokens = tokenize("Kumain Patrick ang bata.")
        assert merge_names(tokens) == tokens

    @pytest.mark.parametrize("text", [
        "Hindi siya taga-Bulacan.",
        "Taga-Bulacan siya.",
        "Nagpa-Zorblat siya.",
    ])
    def test_part_of_a_hyphenated_word_is_not_a_name(self, text: str) -> None:
        analyses = analyze_tokens(merge_names(tokenize(text)))
        assert all("GUESS" not in a.feats for word in analyses for a in word)

    @pytest.mark.parametrize("days", ["Lunes Enero", "Lunes-Biyernes"])
    def test_days_and_months_are_not_joined(self, days: str) -> None:
        tokens = tokenize(f"Kumain siya noong {days}.")
        assert merge_names(tokens) == tokens

    def test_joined_name_keeps_its_place_in_the_text(self) -> None:
        text = "Kumain si Anna-Liza Santos."
        name = merge_names(tokenize(text))[2]
        assert text[name.start:name.end] == name.surface == "Anna-Liza Santos"
