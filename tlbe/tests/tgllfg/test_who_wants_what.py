# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Who wants, who acts and what is wanted (#330): *ayaw* with the person as
the *ang* phrase, wanting someone else to act, and a pronoun that belongs to
the action.

References: Schachter & Otanes 1972 §4.21, types 4 to 7 ("S&O"); Kroeger 1991
§2.2.4 and ch. 6 ("K"), whose example numbers follow the chapter.
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, word_at


def _preds(text: str) -> set[object]:
    return {f.feats["PRED"] for f in readings(text)}


class TestSomeoneElseActs:
    """The clause after the linker has its own subject (S&O type 5; K 6:4a)."""

    @pytest.mark.parametrize(("text", "pred", "wants", "acts"), [
        ("Gusto ni Marco na uminom ng gamot si Susan.", "WANT", "marco", "susan"),
        ("Ibig ni Daniel na umuwi nang maaga si Erika.", "WISH", "daniel", "erika"),
        ("Ayaw ni Oscar na humingi ng tulong si Clarisa.",
         "DISLIKE", "oscar", "clarisa"),
        ("Kailangan ni John na umalis si Paul.", "KAILANGAN", "john", "paul"),
        ("Kailangan kong magluto ng pagkain si Maria.",
         "KAILANGAN", "GEN", "maria"),
        ("Gusto kong umalis ka.", "WANT", "GEN", "NOM"),
        ("Gusto ko nang umalis ka.", "WANT", "GEN", "NOM"),
        ("Ayaw niyang umalis ako.", "DISLIKE", "GEN", "NOM"),
        ("Nais kong mag-aral si Maria.", "WISH", "GEN", "maria"),
        ("Gusto mo bang magpunta tayo?", "WANT", "GEN", "NOM"),
        ("Gusto ng guro na mag-aral ang mga bata.", "WANT", "guro", "bata"),
        ("Gusto ng gurong mag-aral ang mga bata.", "WANT", "guro", "bata"),
    ])
    def test_actor_voice(
        self, text: str, pred: str, wants: str, acts: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, COMP>"
        assert word_at(f, "SUBJ") == wants
        assert word_at(f, "COMP", "SUBJ") == acts
        assert sub(f, "SUBJ").id != sub(f, "COMP", "SUBJ").id

    @pytest.mark.parametrize(("text", "wants", "acts", "undergoes"), [
        ("Gusto kong lutuin ni Maria ang pagkain.", "GEN", "maria", "pagkain"),
        ("Gusto kong lulutuin ni Maria ang pagkain.", "GEN", "maria", "pagkain"),
        ("Gusto ni Mariang lutuin ko ang pagkain.", "maria", "GEN", "pagkain"),
        ("Gusto kong tawagan ni Maria si Juan.", "GEN", "maria", "juan"),
        ("Gusto kong mahalin mo ako.", "GEN", "GEN", "NOM"),
        ("Gusto niyang tulungan ko siya.", "GEN", "GEN", "NOM"),
        ("Gusto ni Maria na tulungan siya ni Juan.", "maria", "juan", "NOM"),
        ("Gusto kong tulungan ako ni Maria.", "GEN", "maria", "NOM"),
        ("Gusto kong tulungan ka ng guro.", "GEN", "guro", "NOM"),
    ])
    def test_other_voices(
        self, text: str, wants: str, acts: str, undergoes: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == "WANT <SUBJ, COMP>"
        assert word_at(f, "SUBJ") == wants
        assert word_at(f, "COMP", "OBJ-AGENT") == acts
        assert word_at(f, "COMP", "SUBJ") == undergoes
        assert sub(f, "SUBJ").id != sub(f, "COMP", "OBJ-AGENT").id

    @pytest.mark.parametrize(("text", "pred"), [
        ("Gusto kong tulungan ako ni Maria.", "WANT"),
        ("Ayaw kong tulungan siya ng guro.", "DISLIKE"),
        ("Kailangan kong tulungan ka ni Maria.", "KAILANGAN"),
    ])
    def test_nobody_owns_a_pronoun(self, text: str, pred: str) -> None:
        # not "I want to help Maria's me"
        assert _preds(text) == {f"{pred} <SUBJ, COMP>"}

    @pytest.mark.parametrize(("text", "feeds"), [
        ("Gusto kong pakainin ng nanay ang bata.", "nanay"),
        ("Gusto kong pakainin ni Maria ang bata.", "maria"),
    ])
    def test_making_someone_eat(self, text: str, feeds: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "WANT <SUBJ, COMP>"
        assert word_at(f, "COMP", "OBJ-CAUSER") == feeds
        assert word_at(f, "COMP", "SUBJ") == "bata"

    def test_feeding_fish(self) -> None:
        f = best("Gusto kong pakainin ng isda ang bata.")
        assert word_at(f, "XCOMP", "OBJ-CAUSER") == "GEN"
        assert word_at(f, "XCOMP", "OBJ-PATIENT") == "isda"

    @pytest.mark.parametrize("text", [
        "Gusto kong pakainin ng dalawang isda ang bata.",
        "Gusto kong pakainin ng maraming isda ang bata.",
        "Gusto kong bigyan ng dalawang isda ang bata.",
    ])
    def test_two_fish(self, text: str) -> None:
        # not "I want the child to be a fish that two feed"
        f = best(text)
        assert word_at(f, "XCOMP", "OBJ-PATIENT") == "isda"
        assert word_at(f, "XCOMP", "SUBJ") == "bata"

    def test_many_want_it(self) -> None:
        assert "WANT <SUBJ, COMP>" in _preds("Gusto ng marami na narito siya.")

    def test_two_children(self) -> None:
        # not "the two want the book to be a child"
        assert _preds("Gusto ng dalawang bata ang libro.") == {
            "ADJ <SUBJ, OBJ-AGENT>", "BE-N <SUBJ>",
        }

    @pytest.mark.parametrize("text", [
        "Gusto kong ibalik sa kanya ang libro.",
        "Kailangan kong ipadala sa Maynila ang libro.",
    ])
    def test_an_unknown_verb(self, text: str) -> None:
        # not "I want the book to be his"
        assert readings(text) == []

    def test_maria_and_i(self) -> None:
        # *Kami ni Maria* is "Maria and I", but I don't want to talk to myself
        f = best("Gusto kong kausapin kami ni Maria.")
        assert word_at(f, "COMP", "OBJ-AGENT") == "maria"

    def test_the_one_forced_is_not_described(self) -> None:
        [f] = readings("Gusto kong mapilitang umalis.")
        assert str(sub(f, "XCOMP").feats["PRED"]).startswith("FORCE ")

    @pytest.mark.parametrize(("text", "pred", "wants", "subject"), [
        ("Kailangan kong naroon siya.", "KAILANGAN", "GEN", "NOM"),
        ("Gusto ng Nanay na narito siya.", "WANT", "nanay", "NOM"),
        ("Gusto kong lalaki ang bata.", "WANT", "GEN", "bata"),
        ("Gusto kong maging doktor si Juan.", "WANT", "GEN", "juan"),
        ("Gusto kong may pera ka.", "WANT", "GEN", "pera"),
    ])
    def test_no_verb(
        self, text: str, pred: str, wants: str, subject: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, COMP>"
        assert word_at(f, "SUBJ") == wants
        assert word_at(f, "COMP", "SUBJ") == subject

    def test_the_person_can_still_have_a_relative_clause(self) -> None:
        # "Marco, who took medicine, likes Susan"
        assert "ADJ <SUBJ, OBJ-AGENT>" in _preds(
            "Gusto ni Marco na uminom ng gamot si Susan."
        )

    @pytest.mark.parametrize("text", [
        "Gusto kong umalis ka.", "Gusto kong lutuin ni Maria ang pagkain.",
        "Gusto kong mag-aral si Maria.",
    ])
    def test_a_pronoun_has_no_relative_clause(self, text: str) -> None:
        assert _preds(text) == {"WANT <SUBJ, COMP>"}

    @pytest.mark.parametrize(("text", "undergoes", "owner"), [
        ("Kailangan mong hugasan ang kamay mo.", "kamay", "GEN"),
        ("Ayaw niyang inumin ang mga gamot niya.", "gamot", "GEN"),
    ])
    def test_not_the_owner(
        self, text: str, undergoes: str, owner: str
    ) -> None:
        f = best(text)
        assert str(f.feats["PRED"]).endswith("<SUBJ, XCOMP>")
        assert word_at(f, "XCOMP", "SUBJ") == undergoes
        assert word_at(f, "XCOMP", "SUBJ", "POSS") == owner

    def test_the_first_clause_is_what_is_wanted(self) -> None:
        # Not "you, who gargle water, need there to be salt"
        assert readings("Kailangan mong magmumog ng tubig na may asin.") == []

    def test_talking_together(self) -> None:
        f = best("Gusto kong mag-usap sila.")
        assert word_at(f, "COMP", "SUBJ") == "NOM"

    @pytest.mark.parametrize(("text", "pred"), [
        ("Gusto kong tawagin si Maria.", "WANT <SUBJ, XCOMP>"),
        ("Gusto kong kumain ng isda.", "WANT <SUBJ, XCOMP>"),
        ("Dapat kong tawagin si Maria.", "DAPAT <SUBJ, XCOMP>"),
        ("Kailangan kong kumain.", "KAILANGAN <SUBJ, XCOMP>"),
    ])
    def test_the_one_who_wants_acts(self, text: str, pred: str) -> None:
        assert best(text).feats["PRED"] == pred
        assert not {p for p in _preds(text) if "<SUBJ, COMP>" in str(p)}


class TestActorBeforeTheLinker:
    """The one who acts can move before the linker, but only as the subject of
    a basic verb form in actor voice (S&O p. 267; K 6:9, 10, 14)."""

    @pytest.mark.parametrize(("text", "pred", "wants", "acts"), [
        ("Gusto ko silang mag-aral.", "WANT", "GEN", "NOM"),
        ("Gusto sila ng Nanay na mag-aral.", "WANT", "nanay", "NOM"),
        ("Gusto ako ni Manuel na magbili ng isda.", "WANT", "manuel", "NOM"),
        ("Gusto ni Linda si Jessica na mag-aral.", "WANT", "linda", "jessica"),
        ("Gusto ko si Mariang tumawag kay Juan.", "WANT", "GEN", "maria"),
        ("Ayaw ko si Armand na magluto ng suman.", "DISLIKE", "GEN", "armand"),
        ("Kailangan ko si Mariang magluto ng pagkain.",
         "KAILANGAN", "GEN", "maria"),
        ("Gusto ko ang batang mag-aral.", "WANT", "GEN", "bata"),
    ])
    def test_who_acts(
        self, text: str, pred: str, wants: str, acts: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, COMP>"
        assert word_at(f, "SUBJ") == wants
        assert word_at(f, "COMP", "SUBJ") == acts

    @pytest.mark.parametrize("text", [
        "Gusto ko ang batang nag-aaral.", "Gusto ko ang batang nag-aral.",
        "Gusto ko ang batang nagluto.", "Gusto ko si Mariang nagluto.",
    ])
    def test_not_an_inflected_verb(self, text: str) -> None:
        assert _preds(text) == {"ADJ <SUBJ, OBJ-AGENT>"}

    def test_a_noun_is_more_likely_to_have_a_relative_clause(self) -> None:
        # "the child who ran", or "I want the child to run"
        text = "Gusto ko ang batang tumakbo."
        assert best(text).feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"
        assert _preds(text) == {"ADJ <SUBJ, OBJ-AGENT>", "WANT <SUBJ, COMP>"}

    @pytest.mark.parametrize("text", [
        "Gusto ko si Juang tawagan ni Maria.",  # K 6:27b
        "Ayaw ko si Armand na bigyan ni Imelda ng premyo.",  # K 6:14b
        "Ibig ako ni Manuel na patayin ng komunista.",  # K 6:15b
    ])
    def test_not_in_another_voice(self, text: str) -> None:
        assert readings(text) == []

    def test_with_a_pronoun_for_the_actor(self) -> None:
        # K 2:18a
        f = best("Gusto ko si Charlie na lutuin niya ang suman.")
        assert f.feats["PRED"] == "WANT <SUBJ, COMP>"
        assert word_at(f, "COMP", "TOPIC") == "charlie"
        assert word_at(f, "COMP", "OBJ-AGENT") == "GEN"
        assert word_at(f, "COMP", "SUBJ") == "suman"


class TestObjectBeforeTheLinker:
    """``Gusto ko siyang tawagin.`` The one who wants acts, and the *ang*
    phrase of the action comes before the linker (S&O p. 269; K 6:28)."""

    @pytest.mark.parametrize(("text", "pred", "wants", "undergoes"), [
        ("Gusto ko siyang tawagin.", "WANT", "GEN", "NOM"),
        ("Hindi ko siya gustong tawagin.", "WANT", "GEN", "NOM"),
        ("Gusto ko si Juang tawagin.", "WANT", "GEN", "juan"),
        ("Gusto ko ang doktor na tawagin.", "WANT", "GEN", "doktor"),
        ("Gusto namin kayong imbitahin.", "WANT", "GEN", "NOM"),
        ("Kailangan ko siyang tawagin.", "KAILANGAN", "GEN", "NOM"),
        ("Kaya ko siyang buhatin.", "ABLE", "GEN", "NOM"),
        ("Gusto ka niyang tawagin.", "WANT", "GEN", "NOM"),
        ("Dapat ka niyang tulungan.", "DAPAT", "GEN", "NOM"),
        ("Dapat mo akong gantihan.", "DAPAT", "GEN", "NOM"),
        ("Maaari mo siyang tawagin.", "MAAARI", "GEN", "NOM"),
        ("Dapat niya tayong tulungan.", "DAPAT", "GEN", "NOM"),
        ("Hindi mo siya puwedeng tawagin.", "PUWEDE", "GEN", "NOM"),
        # The person after the action (K 6:71b)
        ("Gusto akong patayin ni Manuel.", "WANT", "manuel", "NOM"),
    ])
    def test_who_acts(
        self, text: str, pred: str, wants: str, undergoes: str
    ) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, XCOMP>"
        assert word_at(f, "SUBJ") == wants
        assert sub(f, "XCOMP", "OBJ-AGENT").id == sub(f, "SUBJ").id
        assert word_at(f, "XCOMP", "SUBJ") == undergoes

    @pytest.mark.parametrize(("text", "wants"), [
        ("Gusto ko siyang pakainin.", "GEN"),
        ("Gusto ko siyang pakainin ng isda.", "GEN"),
        ("Hindi ko siya gustong pakainin.", "GEN"),
        ("Kailangan ko siyang painumin ng gamot.", "GEN"),
        ("Gusto siyang pakainin ni Maria.", "maria"),
        ("Gusto siyang pakainin ng isda ni Maria.", "maria"),
        ("Gusto ko siyang pakainin sa bahay.", "GEN"),
        ("Gusto ko siyang hindi pakainin.", "GEN"),
    ])
    def test_making_someone_eat(self, text: str, wants: str) -> None:
        f = best(text)
        assert word_at(f, "SUBJ") == wants
        assert sub(f, "XCOMP", "OBJ-CAUSER").id == sub(f, "SUBJ").id
        assert word_at(f, "XCOMP", "SUBJ") == "NOM"

    def test_joined_people(self) -> None:
        f = best("Gusto siyang tulungan ni Juan at ni Maria.")
        assert "CONJUNCTS" in sub(f, "SUBJ").feats
        assert sub(f, "XCOMP", "OBJ-AGENT").id == sub(f, "SUBJ").id

    def test_a_pronoun_comes_first(self) -> None:
        assert readings("Gusto siyang tawagin ko.") == []

    def test_nobody_said_to_want_it(self) -> None:
        assert readings("Gusto siyang pakainin ng isda.") == []

    @pytest.mark.parametrize("text", [
        "Gusto ko siyang utusang umalis.", "Dapat ko siyang utusang umalis.",
    ])
    def test_ordering(self, text: str) -> None:
        f = best(text)
        action = sub(f, "XCOMP")
        assert action.feats["PRED"] == "ORDER <SUBJ, OBJ-AGENT, XCOMP>"
        assert sub(action, "OBJ-AGENT").id == sub(f, "SUBJ").id
        assert sub(action, "SUBJ").id == sub(action, "XCOMP", "SUBJ").id

    @pytest.mark.parametrize(("text", "pred", "acts"), [
        ("Dapat siyang paluin ng guro.", "DAPAT", "guro"),
        ("Dapat kang gantihan ng amo mo.", "DAPAT", "amo"),
        ("Maaari siyang paluin ng guro.", "MAAARI", "guro"),
    ])
    def test_modal(self, text: str, pred: str, acts: str) -> None:
        # K 6:17, 20. *Dapat* says nothing about who wants it.
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, XCOMP>"
        assert word_at(f, "SUBJ") == "NOM"
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id
        assert word_at(f, "XCOMP", "OBJ-AGENT") == acts

    @pytest.mark.parametrize("text", [
        "Gusto ako ni Manuel na patayin.",  # K 6:71a
        "Dapat ang diyaryong basahin ni Miguel.",  # K 6:16b
    ])
    def test_not_after_the_person(self, text: str) -> None:
        assert readings(text) == []


class TestKita:
    """*Kita* is *ko* and *ka* in one word (S&O §3.3)."""

    @staticmethod
    def _is_person(f: FStructure, *path: str, pers: str) -> bool:
        return sub(f, *path).feats["PERS"] == pers

    @pytest.mark.parametrize("text", ["Gusto kita.", "Mahal kita."])
    def test_liking(self, text: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"
        assert self._is_person(f, "OBJ-AGENT", pers="1")
        assert self._is_person(f, "SUBJ", pers="2")

    @pytest.mark.parametrize(("text", "pred"), [
        ("Gusto kitang tawagin.", "WANT"),
        ("Hindi kita gustong saktan.", "WANT"),
        ("Puwede ba kitang tawagin?", "PUWEDE"),
    ])
    def test_wanting_to_do_something(self, text: str, pred: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, XCOMP>"
        assert self._is_person(f, "SUBJ", pers="1")
        assert self._is_person(f, "XCOMP", "OBJ-AGENT", pers="1")
        assert self._is_person(f, "XCOMP", "SUBJ", pers="2")

    def test_wanting_you_to_do_something(self) -> None:
        [f] = readings("Ayaw kitang umalis.")
        assert f.feats["PRED"] == "DISLIKE <SUBJ, COMP>"
        assert self._is_person(f, "SUBJ", pers="1")
        assert self._is_person(f, "COMP", "SUBJ", pers="2")


class TestGiving:
    """What is given is a *ng* phrase as well (``OBJ-PATIENT``)."""

    @pytest.mark.parametrize(("text", "gives", "gets"), [
        ("Gusto ko siyang bigyan ng pera.", "GEN", "NOM"),
        ("Gusto akong bigyan ng pera ni Maria.", "maria", "NOM"),
        ("Gusto akong bigyan ni Maria ng pera.", "maria", "NOM"),
        ("Gusto siyang bigyan ng pera ng guro.", "guro", "NOM"),
        ("Gusto kong bigyan si Linda ng pera.", "GEN", "linda"),
        ("Gusto kong bigyan ng pera si Linda.", "GEN", "linda"),
        ("Hindi ako dapat bigyan ni Linda ng pera.", "linda", "NOM"),
    ])
    def test_wanting_to_give(self, text: str, gives: str, gets: str) -> None:
        action = sub(best(text), "XCOMP")
        assert action.feats["PRED"] == "GIVE-TO <SUBJ, OBJ-AGENT, OBJ-PATIENT>"
        assert word_at(action, "OBJ-AGENT") == gives
        assert word_at(action, "OBJ-PATIENT") == "pera"
        assert word_at(action, "SUBJ") == gets

    def test_after_a_noun(self) -> None:
        f = best("Dumating ang batang binigyan ni Linda ng pera.")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert word_at(clause, "OBJ-AGENT") == "linda"
        assert word_at(clause, "OBJ-PATIENT") == "pera"

    @pytest.mark.parametrize(("text", "what"), [
        ("Gusto kong ibigay sa iyo ang libro.", "libro"),
        ("Gusto kong ipakilala sa iyo si Nick.", "nick"),
    ])
    def test_sa_phrase_first(self, text: str, what: str) -> None:
        [f] = readings(text)
        assert word_at(f, "XCOMP", "SUBJ") == what
        assert only(sub(f, "XCOMP"), "ADJUNCT").feats["CASE"] == "DAT"


class TestAyawAndAngPerson:
    """With *ayaw*, the one who doesn't want can be the *ang* phrase (S&O
    types 4 and 7; K ch. 6 note 82)."""

    @pytest.mark.parametrize(("text", "who", "what"), [
        ("Ayaw ng mansanas si Juan.", "juan", "mansanas"),
        ("Ayaw si Juan ng mansanas.", "juan", "mansanas"),
        ("Ayaw siya ng mansanas.", "NOM", "mansanas"),
        ("Ayaw ng isda ang bata.", "bata", "isda"),
        ("Si Juan ay ayaw ng isda.", "juan", "isda"),
        ("Hindi ayaw ng isda si Juan.", "juan", "isda"),
    ])
    def test_ng_object(self, text: str, who: str, what: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "DISLIKE <SUBJ, OBJ>"
        assert word_at(f, "SUBJ") == who
        assert word_at(f, "OBJ") == what

    @pytest.mark.parametrize(("text", "who", "goal"), [
        ("Ayaw sa tindahan si Juan.", "juan", "tindahan"),
        ("Ayaw si Juan sa tindahan.", "juan", "tindahan"),
        ("Ayaw siya sa tindahan.", "NOM", "tindahan"),
        ("Ayaw kay Pedro si Juan.", "juan", "pedro"),
    ])
    def test_sa_phrase(self, text: str, who: str, goal: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "DISLIKE <SUBJ, OBL-GOAL>"
        assert word_at(f, "SUBJ") == who
        assert word_at(f, "OBL-GOAL") == goal

    @pytest.mark.parametrize(("text", "function", "what"), [
        ("Umiyak ang batang ayaw ng isda.", "OBJ", "isda"),
        ("Umiyak ang batang ayaw sa doktor.", "OBL-GOAL", "doktor"),
    ])
    def test_after_a_noun(self, text: str, function: str, what: str) -> None:
        f = best(text)
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == f"DISLIKE <SUBJ, {function}>"
        assert word_at(clause, function) == what

    @pytest.mark.parametrize("text", [
        "Sino ang ayaw ng isda?", "Marami ang ayaw ng isda.",
    ])
    def test_question(self, text: str) -> None:
        f = best(text)
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "DISLIKE <SUBJ, OBJ>"
        assert word_at(clause, "OBJ") == "isda"

    @pytest.mark.parametrize(("text", "who", "what"), [
        ("Ayaw ng bata ang isda.", "bata", "isda"),
        ("Ayaw ng bata si Juan.", "bata", "juan"),
        ("Ayaw ni Pedro itong baro.", "pedro", "baro"),
        ("Ayaw ka niya.", "GEN", "NOM"),
        ("Ayaw ng dalawang babae si Juan.", "babae", "juan"),
        ("Ayaw ng maraming bata si Juan.", "bata", "juan"),
        ("Ayaw ng bawat bata ang gulay.", "bata", "gulay"),
        ("Ayaw ng presidente si Juan.", "presidente", "juan"),
        ("Ayaw ng mga Pilipino ang plano.", "pilipino", "plano"),
    ])
    def test_a_ng_person_is_the_one(
        self, text: str, who: str, what: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"
        assert word_at(f, "OBJ-AGENT") == who
        assert word_at(f, "SUBJ") == what
        assert "DISLIKE <SUBJ, OBJ>" not in _preds(text)

    def test_the_lexicon_does_not_say(self) -> None:
        # The government may dislike Juan, or he the government
        assert _preds("Ayaw ng gobyerno si Juan.") == {
            "DISLIKE <SUBJ, OBJ>", "ADJ <SUBJ, OBJ-AGENT>",
        }

    @pytest.mark.parametrize("text", [
        "Ano ang ayaw ng gobyerno?", "Ayaw ng gobyerno ang plano.",
        # Only *ayaw*: K 2:59c, and S&O p. 265
        "Sino ang gusto ng litson?", "Dumating ang batang gusto ng isda.",
        "Gusto ng isda si Juan.",
    ])
    def test_the_ang_phrase_is_not_the_one(self, text: str) -> None:
        for f in readings(text):
            assert "DISLIKE" not in str(f.feats) + str(f.feats.get("SUBJ"))
            assert "WANT <SUBJ, OBJ>" != f.feats["PRED"]

    @pytest.mark.parametrize("text", [
        "Ayaw mangisda sila.", "Ayaw na mangisda sila.",
        "Ayaw silang mangisda.",
    ])
    def test_action(self, text: str) -> None:
        # S&O p. 270
        f = best(text)
        assert word_at(f, "SUBJ") == "NOM"
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id
        assert str(sub(f, "XCOMP").feats["PRED"]).startswith("ISDA ")

    def test_action_with_a_place(self) -> None:
        f = best("Ayaw akong pumunta sa doktor.")
        assert f.feats["PRED"] == "DISLIKE <SUBJ, XCOMP>"
        assert word_at(f, "SUBJ") == "NOM"

    @pytest.mark.parametrize("text", [
        "Gusto siyang pumunta sa tindahan.", "Gustong pumunta siya sa tindahan.",
    ])
    def test_a_pronoun_only_with_ayaw(self, text: str) -> None:
        # S&O p. 270
        assert readings(text) == []


class TestPronounBeforeThePerson:
    """``Gusto ako ni Manuel.`` "Manuel likes me", not "Manuel's me"."""

    @pytest.mark.parametrize(("text", "who"), [
        ("Gusto ako ni Manuel.", "manuel"),
        ("Gusto siya ng mga empleyado.", "empleyado"),
        ("Gusto kami ni Maria.", "maria"),
        ("Ayaw ako ng mga bata.", "bata"),
        ("Ayaw ka ba niya?", "GEN"),
        ("Ayaw ba sila ni Mike?", "mike"),
        ("Kailangan ka ng bayan.", "bayan"),
    ])
    def test_who_likes(self, text: str, who: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"
        assert word_at(f, "OBJ-AGENT") == who
        assert word_at(f, "SUBJ") == "NOM"
