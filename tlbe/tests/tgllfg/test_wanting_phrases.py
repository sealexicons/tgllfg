# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Simple phrases with *gusto*, *ayaw*, *nais* and *ibig* (#330): a *ng*
object, a *sa* phrase, and the person after the action."""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, word_at


def _is_pronoun(f: FStructure, case: str = "GEN") -> bool:
    return "PRED" not in f.feats and f.feats.get("CASE") == case


class TestWishForSomething:
    """*Nais* and *ibig* with a *ng* object: S&O §4.21, type 2."""

    @pytest.mark.parametrize(("text", "wanted"), [
        ("Nais ko ng isda.", "isda"),
        ("Ibig ko ng isda.", "isda"),
        ("Nais mo ba ng isda?", "isda"),
        ("Hindi ko nais ng isda.", "isda"),
        ("Ibig niya ng mayamang lalaki.", "lalaki"),
    ])
    def test_pronoun(self, text: str, wanted: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "WISH <SUBJ, OBJ>"
        assert _is_pronoun(sub(f, "SUBJ"))
        assert sub(f, "OBJ").feats["LEMMA"] == wanted

    @pytest.mark.parametrize("word", ["Nais", "Ibig"])
    def test_noun(self, word: str) -> None:
        [f] = readings(f"{word} ng bata ng lapis.")
        assert sub(f, "SUBJ").feats["LEMMA"] == "bata"
        assert sub(f, "OBJ").feats["LEMMA"] == "lapis"

    def test_not_a_person(self) -> None:
        assert readings("Nais ko ni Maria.") == []


class TestSaPhrase:
    """A place, or a person who is liked or not: S&O §4.21, types 1 and 3."""

    @pytest.mark.parametrize(("text", "pred", "goal"), [
        ("Gusto ko sa bahay.", "WANT", "bahay"),
        ("Ayaw ko sa bahay.", "DISLIKE", "bahay"),
        ("Nais ko sa bahay.", "WISH", "bahay"),
        ("Ibig ko sa Maynila.", "WISH", "maynila"),
        ("Ayaw ko kay Pedro.", "DISLIKE", "pedro"),
        ("Gusto mo ba sa Maynila?", "WANT", "maynila"),
        ("Hindi ko gusto sa bahay.", "WANT", "bahay"),
        ("Gustong-gusto niya sa Pilipinas.", "WANT", "pilipinas"),
    ])
    def test_pronoun(self, text: str, pred: str, goal: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, OBL-GOAL>"
        assert _is_pronoun(sub(f, "SUBJ"))
        assert sub(f, "OBL-GOAL").feats["LEMMA"] == goal

    @pytest.mark.parametrize(("text", "who", "goal"), [
        ("Ayaw ni Juan kay Pedro.", "juan", "pedro"),
        ("Gusto ng nanay sa tindahan.", "nanay", "tindahan"),
        ("Bakit gusto ng mga nars sa Amerika?", "nars", "amerika"),
    ])
    def test_noun(self, text: str, who: str, goal: str) -> None:
        f = best(text)
        assert sub(f, "SUBJ").feats["LEMMA"] == who
        assert sub(f, "OBL-GOAL").feats["LEMMA"] == goal

    @pytest.mark.parametrize("text", [
        "Ayoko sa iyo.", "Ayoko na sa iyo.", "Bakit ayaw mo sa akin?",
    ])
    def test_two_pronouns(self, text: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "DISLIKE <SUBJ, OBL-GOAL>"
        assert _is_pronoun(sub(f, "SUBJ"))
        assert _is_pronoun(sub(f, "OBL-GOAL"), "DAT")

    def test_here(self) -> None:
        f = best("Gusto ko rito.")
        assert sub(f, "OBL-GOAL").feats["DEIXIS"] == "PROX"

    def test_embedded(self) -> None:
        f = best("Alam kong ayaw mo sa akin.")
        assert sub(f, "COMP").feats["PRED"] == "DISLIKE <SUBJ, OBL-GOAL>"

    @pytest.mark.parametrize("text", ["Kaya ko sa bahay.", "Dapat ko sa bahay."])
    def test_not_with_other_words(self, text: str) -> None:
        assert readings(text) == []

    def test_the_place_of_an_action(self) -> None:
        [f] = readings("Gusto kong kumain sa bahay.")
        assert f.feats["PRED"] == "WANT <SUBJ, XCOMP>"


class TestAlready:
    """*Na* after the pronoun is "already" before a noun phrase, and the
    linker before a clause."""

    @pytest.mark.parametrize("text", [
        "Gusto ko na ng isda.",
        "Kailangan ko na ng isda.",
        "Gusto ko na siya.",
        "Ayaw ko na sa bahay.",
        "Ayaw ko na kay Pedro.",
        "Gusto ko na ang isda.",
    ])
    def test_before_a_noun_phrase(self, text: str) -> None:
        f = best(text)
        assert only(f, "ADJ").feats["ASPECT_PART"] == "ALREADY"

    @pytest.mark.parametrize("text", [
        "Gusto namin na kumain.",
        "Alam namin na umalis si Maria.",
        "Alam namin na si Maria ang umalis.",
        "Alam namin na ang bata ay umalis.",
    ])
    def test_before_a_clause(self, text: str) -> None:
        f = best(text)
        assert "ADJ" not in f.feats
        assert "XCOMP" in f.feats or "COMP" in f.feats


class TestMayGusto:
    """*May gusto* "has a liking": the one who likes is the *ang* phrase."""

    @pytest.mark.parametrize(("text", "goal"), [
        ("May gusto si Juan kay Maria.", "maria"),
        ("May gusto rin si Juan kay Maria.", "maria"),
    ])
    def test_person(self, text: str, goal: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "WANT <SUBJ, OBL-GOAL>"
        assert sub(f, "SUBJ").feats["LEMMA"] == "juan"
        assert sub(f, "OBL-GOAL").feats["LEMMA"] == goal

    def test_pronouns(self) -> None:
        [f] = readings("May gusto ako sa iyo.")
        assert _is_pronoun(sub(f, "SUBJ"), "NOM")
        assert _is_pronoun(sub(f, "OBL-GOAL"), "DAT")

    def test_question(self) -> None:
        f = best("Sino ang may gusto kay Maria?")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, OBL-GOAL>"
        assert sub(clause, "SUBJ") is sub(clause, "REL-PRO")
        assert sub(clause, "OBL-GOAL").feats["LEMMA"] == "maria"


class TestPersonAfterTheAction:
    """``Gustong mangisda ni Bob``: S&O §4.21, type 6."""

    @pytest.mark.parametrize(("text", "wants", "does", "who"), [
        ("Ayaw pumunta ng bata sa doktor.", "DISLIKE", "PUNTA", "bata"),
        ("Ayaw magpahinga ng bata.", "DISLIKE", "PAHINGA", "bata"),
        ("Ayaw umakyat ng mga turista sa bundok.", "DISLIKE", "AKYAT",
         "turista"),
        ("Ayaw kumain ni Juan.", "DISLIKE", "EAT", "juan"),
        ("Ayaw kumain ng bata.", "DISLIKE", "EAT", "bata"),
        ("Ayaw kumain ng dalawang bata.", "DISLIKE", "EAT", "bata"),
        ("Gustong kumain ng presidente.", "WANT", "EAT", "presidente"),
        ("Nais kumain ni Juan.", "WISH", "EAT", "juan"),
        ("Gustong kumain ni Maria.", "WANT", "EAT", "maria"),
        ("Gustong pumunta ni Daniel sa albularyo.", "WANT", "PUNTA", "daniel"),
        ("Gusto bang pumunta ni Daniel sa albularyo?", "WANT", "PUNTA",
         "daniel"),
    ])
    def test_actor_voice(
        self, text: str, wants: str, does: str, who: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        assert sub(f, "SUBJ").feats["LEMMA"] == who
        action = sub(f, "XCOMP")
        assert action.feats["PRED"] == f"{does} <SUBJ>"
        assert sub(action, "SUBJ") is sub(f, "SUBJ")

    @pytest.mark.parametrize(("text", "who", "what"), [
        ("Ayaw kumain ni Juan ng isda.", "juan", "isda"),
        ("Ayaw kumain ng isda ni Juan.", "juan", "isda"),
        ("Ayaw kumain ng bata ng isda.", "bata", "isda"),
        ("Gustong gumamit ng gamot ng pasyente.", "pasyente", "gamot"),
        ("Gustong kumuha ng mga turista ng mga litrato.", "turista",
         "litrato"),
    ])
    def test_with_an_object(self, text: str, who: str, what: str) -> None:
        f = best(text)
        assert sub(f, "SUBJ").feats["LEMMA"] == who
        assert sub(f, "XCOMP", "OBJ").feats["LEMMA"] == what
        assert sub(f, "XCOMP", "SUBJ") is sub(f, "SUBJ")

    @pytest.mark.parametrize(("text", "wants"), [
        ("Ayaw bilhin ni Maria ang kotse.", "DISLIKE"),
        ("Gustong bilhin ni Maria ang kotse.", "WANT"),
        ("Gustong bilhin ang kotse ni Maria.", "WANT"),
        ("Gustong ipaayos ni Maria ang kotse.", "WANT"),
    ])
    def test_other_voices(self, text: str, wants: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        assert sub(f, "SUBJ").feats["LEMMA"] == "maria"
        action = sub(f, "XCOMP")
        assert sub(action, "OBJ-AGENT") is sub(f, "SUBJ")
        assert sub(action, "SUBJ").feats["LEMMA"] == "kotse"

    @pytest.mark.parametrize("text", [
        "Gustong bigyan ni Maria ng pera ang bata.",
        "Gustong bigyan ni Maria ang bata ng pera.",
        "Gustong bigyan ang bata ni Maria ng pera.",
        "Gustong bigyan ng pera ni Maria ang bata.",
        "Ayaw bigyan ni Maria ng pera ang bata.",
        "Kayang bigyan ni Maria ng pera ang bata.",
    ])
    def test_giving(self, text: str) -> None:
        f = best(text)
        action = sub(f, "XCOMP")
        assert word_at(f, "SUBJ") == "maria"
        assert sub(action, "OBJ-AGENT") is sub(f, "SUBJ")
        assert word_at(action, "OBJ-PATIENT") == "pera"
        assert word_at(action, "SUBJ") == "bata"
        # not "Maria of the money"
        for other in readings(text):
            giver = sub(other, "SUBJ")
            assert word_at(giver) != "maria" or "POSS" not in giver.feats

    @pytest.mark.parametrize("text", [
        "Gustong bigyan ng libro ng guro ang bata.",
        "Gustong bigyan ng guro ng libro ang bata.",
    ])
    def test_the_teacher_gives(self, text: str) -> None:
        action = sub(best(text), "XCOMP")
        assert word_at(action, "OBJ-AGENT") == "guro"
        assert word_at(action, "OBJ-PATIENT") == "libro"

    @pytest.mark.parametrize(("text", "actor"), [
        ("Gustong bilhin ni Juan at ni Maria ang kotse.", "OBJ-AGENT"),
        ("Gustong tulungan ng nanay o ng tatay ang bata.", "OBJ-AGENT"),
        ("Gustong pumunta ni Juan at ni Maria sa bahay.", "SUBJ"),
        ("Gustong pumunta si Juan at si Maria sa bahay.", "SUBJ"),
        ("Gustong bigyan ng nanay at ng tatay ng pera ang bata.", "OBJ-AGENT"),
        ("Ugaling tumakbo si Juan at si Maria.", "SUBJ"),
    ])
    def test_joined_people(self, text: str, actor: str) -> None:
        f = best(text)
        assert "CONJUNCTS" in sub(f, "SUBJ").feats
        assert sub(f, "XCOMP", actor) is sub(f, "SUBJ")

    @pytest.mark.parametrize("text", [
        "Gustong bigyan ng pera ang bata.", "Gustong pakainin ng isda ang bata.",
    ])
    def test_money_gives_nothing(self, text: str) -> None:
        # Nobody is said to want it
        assert readings(text) == []

    def test_giving_to_someone(self) -> None:
        action = sub(best("Gustong ibigay ni Maria sa bata ang pera."), "XCOMP")
        assert word_at(action, "OBJ-AGENT") == "maria"
        assert word_at(action, "SUBJ") == "pera"
        assert only(action, "ADJUNCT").feats["LEMMA"] == "bata"

    @pytest.mark.parametrize("text", [
        "Gustong pakainin ni Maria ang bata.",
        "Gustong pakainin ang bata ni Maria.",
        "Gustong pakainin ni Maria ng isda ang bata.",
        "Hilig na pakainin ni Maria ang bata.",
    ])
    def test_making_someone_eat(self, text: str) -> None:
        f = best(text)
        assert word_at(f, "SUBJ") == "maria"
        assert sub(f, "XCOMP", "OBJ-CAUSER") is sub(f, "SUBJ")
        assert word_at(f, "XCOMP", "SUBJ") == "bata"

    @pytest.mark.parametrize("text", [
        "Ayaw kumain ni Juan.", "Ayaw kumain ni Juan ng isda.",
    ])
    def test_nobody_eats_juan(self, text: str) -> None:
        for f in readings(text):
            assert f.feats["PRED"] == "DISLIKE <SUBJ, XCOMP>"

    @pytest.mark.parametrize(("text", "who", "does"), [
        ("Gustong pumunta sa tindahan ang nanay.", "nanay", "PUNTA <SUBJ>"),
        ("Gustong kumain si Juan.", "juan", "EAT <SUBJ>"),
        ("Gustong kumain ng isda si Juan.", "juan", "EAT <SUBJ, OBJ>"),
    ])
    def test_ang_phrase(self, text: str, who: str, does: str) -> None:
        """S&O §4.21, type 7."""
        f = best(text)
        assert f.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert sub(f, "SUBJ").feats["LEMMA"] == who
        assert sub(f, "XCOMP").feats["PRED"] == does
        assert sub(f, "XCOMP", "SUBJ") is sub(f, "SUBJ")

    def test_not_a_pronoun(self) -> None:
        assert readings("Gustong pumunta siya.") == []

    def test_the_one_who_sees(self) -> None:
        [f] = readings("Gustong makita ni Juan si Maria.")
        assert word_at(f, "SUBJ") == "juan"
        assert sub(f, "XCOMP", "OBJ-AGENT") is sub(f, "SUBJ")
        assert word_at(f, "XCOMP", "SUBJ") == "maria"

    def test_an_unknown_eater(self) -> None:
        """Nothing says that a dog can want something, so it is not guessed."""
        for f in readings("Ayaw kumain ng aso."):
            assert f.feats["PRED"] == "ADJ <SUBJ>"

    def test_a_rest_needs_no_person(self) -> None:
        [f] = readings("Ayaw magpahinga ng aso.")
        assert sub(f, "SUBJ").feats["LEMMA"] == "aso"

    def test_not_out_of_the_house(self) -> None:
        assert readings("Ayaw lumabas ng bahay.") == []

    def test_people_who_watch(self) -> None:
        f = best("Gustong magnakaw ng mga nanonood ng balat.")
        assert sub(f, "SUBJ").feats["PRED"] == "PRO"
        assert sub(f, "XCOMP", "OBJ").feats["LEMMA"] == "balat"

    def test_two_people(self) -> None:
        f = best("Ayaw tumanggap ng nanay ng bisita.")
        assert sub(f, "SUBJ").feats["LEMMA"] == "nanay"
        assert sub(f, "XCOMP", "OBJ").feats["LEMMA"] == "bisita"

    def test_need_is_no_adverb(self) -> None:
        f = best("Kailangang uminom ka ng gamot.")
        assert f.feats["PRED"] == "KAILANGAN <SUBJ, XCOMP>"
        assert sub(f, "XCOMP").feats["PRED"] == "INOM <SUBJ, OBJ>"

    def test_the_mother_does_not_want_to_ride(self) -> None:
        for f in readings("Ayaw ng nanay kong sumakay sa eroplano."):
            assert "ADJ" not in sub(f, "SUBJ", "POSS").feats

    def test_fish_is_eaten(self) -> None:
        [f] = readings("Ayaw kumain ng isda.")
        assert sub(f, "SUBJ", "OBJ").feats["LEMMA"] == "isda"
