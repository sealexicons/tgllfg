# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Everyday nouns and adjectives from audit wave 6 (#284)."""

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import merge_hyphen_compounds, split_linker_ng, tokenize

NOUNS = """
    eskwelahan apartment kapeterya restawran gym hardin pamilihan mall
    kalsada kabinet rep sopa aparador kulambo plato kurtina kobrekama kumot
    unan orasan litrato kompyuter dyus bawang ampalaya gulaman sago
    kalamansi sili sopdrink lagnat lalamunan pakiramdam trangkaso tigdas ubo
    manganganta negosyante arkitekto magkapatid magnanakaw nobya weyter
    giliw parada piso pasalubong biyahe isports bestida matematika harap
    kurso timog barko kilo bayad problema pasko sira
    may-ari kare-kare takdang-aralin
""".split()

# Surface, root
ADJECTIVES = [
    ("masakit", "sakit"),
    ("sariwa", "sariwa"),
    ("malapit", "lapit"),
    ("magalang", "galang"),
    ("sira", "sira"),
    ("mainitin", "init"),
    ("bisi", "bisi"),
    ("mamantika", "mantika"),
    ("malambot", "lambot"),
    ("makasaysayan", "makasaysayan"),
    ("palakaibigan", "palakaibigan"),
    ("matulungin", "tulong"),
    ("maulan", "ulan"),
]

QUALITIES = "init lamig asim laki bait taas sarap tamis alat".split()


def _analyze(text: str) -> list[list[MorphAnalysis]]:
    return analyze_tokens(merge_hyphen_compounds(split_linker_ng(tokenize(text))))


def _lemmas(text: str, pos: str) -> list[str]:
    [word] = _analyze(text)
    return [a.lemma for a in word if a.pos == pos]


def _parses(text: str) -> list[FStructure]:
    return [parse[1] for parse in parse_text(text, n_best=10)]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


class TestWords:
    @pytest.mark.parametrize("word", NOUNS)
    def test_noun(self, word: str) -> None:
        assert _lemmas(word, "NOUN") == [word]

    @pytest.mark.parametrize(("word", "root"), ADJECTIVES)
    def test_adjective(self, word: str, root: str) -> None:
        assert _lemmas(word, "ADJ") == [root]

    @pytest.mark.parametrize("word", NOUNS + [a for a, _ in ADJECTIVES])
    def test_has_a_gloss(self, word: str) -> None:
        [analyses] = _analyze(word)
        assert all(a.gloss for a in analyses if a.pos in ("NOUN", "ADJ"))

    @pytest.mark.parametrize(("linked", "lemma"), [
        ("sirang", "sira"),
        ("sariwang", "sariwa"),
        ("mamantikang", "mantika"),
        ("sopang", "sopa"),
        ("may-aring", "may-ari"),
    ])
    def test_linked_form(self, linked: str, lemma: str) -> None:
        word, linker = _analyze(linked)
        assert lemma in [a.lemma for a in word]
        assert linker[0].feats["LINK"] == "NG"

    @pytest.mark.parametrize(("variant", "lemma"), [
        ("eskuwelahan", "eskwelahan"),
        ("kapiterya", "kapeterya"),
        ("kubrekama", "kobrekama"),
        ("lechon", "litson"),
        ("kari-kari", "kare-kare"),
    ])
    def test_spelling_variant(self, variant: str, lemma: str) -> None:
        assert _lemmas(variant, "NOUN") == [lemma]

    @pytest.mark.parametrize(("plural", "lemma"), [
        ("anu-ano", "ano"),
        ("ano-ano", "ano"),
        ("sinu-sino", "sino"),
    ])
    def test_plural_question_word(self, plural: str, lemma: str) -> None:
        [[word]] = _analyze(plural)
        assert (word.pos, word.lemma) == ("PRON", lemma)
        assert word.feats["NUM"] == "PL"
        assert word.feats["WH"] is True

    @pytest.mark.parametrize("word", ["pag-aalaga", "pagaalaga"])
    def test_other_nouns_dont_need_theirs(self, word: str) -> None:
        assert _lemmas(word, "NOUN") == ["pag-aalaga"]

    def test_owner_needs_its_hyphen(self) -> None:
        """*Mayari* is a form of *yari*, "be finished"."""
        assert _lemmas("mayari", "NOUN") == []

    def test_every_week(self) -> None:
        [[word]] = _analyze("linggu-linggo")
        assert (word.pos, word.lemma) == ("ADV", "linggu-linggo")


class TestAdjectives:
    @pytest.mark.parametrize(("text", "root", "subject"), [
        ("Masakit ang ngipin ko.", "sakit", "ngipin"),
        ("Sariwa ba ang baka?", "sariwa", "baka"),
        ("Malapit ang bahay.", "lapit", "bahay"),
        ("Sira ang orasan.", "sira", "orasan"),
        ("Matulungin ang kapitbahay.", "tulong", "kapitbahay"),
        ("Malapit sa dagat ang bahay.", "lapit", "bahay"),
    ])
    def test_predicate(self, text: str, root: str, subject: str) -> None:
        f = _parses(text)[0]
        assert f.feats["ADJ_LEMMA"] == root
        assert _sub(f, "SUBJ").feats["LEMMA"] == subject

    @pytest.mark.parametrize(("text", "root", "noun"), [
        ("Kumain siya ng sariwang isda.", "sariwa", "isda"),
        ("Bumili siya ng sirang orasan.", "sira", "orasan"),
        ("Kumain siya ng malambot na tinapay.", "lambot", "tinapay"),
    ])
    def test_modifier(self, text: str, root: str, noun: str) -> None:
        obj = _sub(_parses(text)[0], "OBJ")
        assert obj.feats["LEMMA"] == noun
        modifiers = obj.feats["ADJ-MOD"]
        assert isinstance(modifiers, frozenset)
        [modifier] = modifiers
        assert isinstance(modifier, FStructure)
        assert modifier.feats["LEMMA"] == root


    def test_near_a_place(self) -> None:
        """After a clause, *malapit sa* says where it happens."""
        f = _parses("Nadulas ako malapit sa pinto.")[0]
        adjuncts = f.feats["ADJUNCT"]
        assert isinstance(adjuncts, frozenset)
        [near] = adjuncts
        assert isinstance(near, FStructure)
        assert near.feats["PREP_TYPE"] == "NEAR"
        assert _sub(near, "OBJ").feats["LEMMA"] == "pinto"


class TestIntensive:
    @pytest.mark.parametrize(("word", "root"), [
        ("napakasakit", "sakit"),
        ("napakasariwa", "sariwa"),
        ("napakalapit", "lapit"),
        ("napakagalang", "galang"),
        ("napakabisi", "bisi"),
        ("napakamantika", "mantika"),
        ("napakalambot", "lambot"),
        ("napakaulan", "ulan"),
        ("napakamahal", "mahal"),
        # The prefix goes before an adjective that isn't ma- + root
        ("napakamatulungin", "tulong"),
        ("napakamainitin", "init"),
        ("napakamakasaysayan", "makasaysayan"),
        ("napakapalakaibigan", "palakaibigan"),
    ])
    def test_form(self, word: str, root: str) -> None:
        [[analysis]] = _analyze(word)
        assert (analysis.pos, analysis.lemma) == ("ADJ", root)
        assert analysis.feats["COMP_DEGREE"] == "INTENSIVE"

    def test_superlative_of_a_bare_adjective(self) -> None:
        [[analysis]] = _analyze("pinakasariwa")
        assert analysis.lemma == "sariwa"
        assert analysis.feats["COMP_DEGREE"] == "SUPERLATIVE"

    def test_broken_has_no_napaka_form(self) -> None:
        """S&O §4.12: *sira* pairs with the noun *sira* "damage", and such
        adjectives take no *napaka-*."""
        [[analysis]] = _analyze("napakasira")
        assert analysis.pos == "_UNK"

    @pytest.mark.parametrize(("text", "root"), [
        ("Sira-sira ang bahay.", "sira"),
        ("Bising-bisi ang tatay.", "bisi"),
        ("Bising-bisi sila.", "bisi"),
        ("Magandang-maganda siya.", "ganda"),
    ])
    def test_doubled_adjective(self, text: str, root: str) -> None:
        [f] = _parses(text)
        assert f.feats["PRED"] == "ADJ <SUBJ>"
        assert f.feats["ADJ_LEMMA"] == root

    @pytest.mark.parametrize(("text", "root", "subject"), [
        ("Napakasariwa ng isda.", "sariwa", "isda"),
        ("Napakaganda ng bahay.", "ganda", "bahay"),
        ("Hindi napakaganda ng bahay.", "ganda", "bahay"),
        ("Talagang napakaganda ng bahay.", "ganda", "bahay"),
        ("Napakamahal ng isda ngayon.", "mahal", "isda"),
    ])
    def test_subject_is_a_ng_phrase(
        self, text: str, root: str, subject: str,
    ) -> None:
        f = _parses(text)[0]
        assert f.feats["PRED"] == "ADJ <SUBJ>"
        assert f.feats["ADJ_LEMMA"] == root
        assert _sub(f, "SUBJ").feats["CASE"] == "GEN"
        assert _sub(f, "SUBJ").feats["LEMMA"] == subject

    def test_pronoun_subject_and_place(self) -> None:
        f = _parses("Napakabait mo sa akin.")[0]
        assert f.feats["ADJ_LEMMA"] == "bait"
        assert _sub(f, "SUBJ").feats["NUM"] == "SG"
        assert "ADJUNCT" in f.feats

    @pytest.mark.parametrize("text", [
        "Maganda ng bahay.",
        "Masyadong maganda ng bahay.",
        "Pinakamaganda ng bahay.",
    ])
    def test_other_adjectives_need_ang(self, text: str) -> None:
        assert _parses(text) == []


class TestExclamation:
    @pytest.mark.parametrize("quality", QUALITIES)
    def test_quality_noun(self, quality: str) -> None:
        f = _parses(f"Ang {quality} ng mga prutas!")[0]
        assert f.feats["EXCLAM"] is True
        assert f.feats["ADJ_LEMMA"] == quality
        assert _sub(f, "SUBJ").feats["LEMMA"] == "prutas"

    @pytest.mark.parametrize("text", [
        "Ang init nito!", "Ang asim ng mga prutas!", "Ang laki ng bahay!",
    ])
    def test_issue_examples(self, text: str) -> None:
        assert _parses(text)[0].feats["EXCLAM"] is True

    def test_other_nouns_dont_exclaim(self) -> None:
        assert _parses("Ang plato ng bata!") == []
