# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Questions about what someone wants to do, or wants done (#330).

In ``Ano ang gusto mong kainin?`` the thing asked about belongs to the
second verb. The tests check who wants, who acts, and what is wanted.
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, word_at


def _asked(f: FStructure) -> FStructure:
    """The clause after *ano ang* or *sino ang*."""
    assert f.feats["Q_TYPE"] == "WH"
    assert f.feats["PRED"] == "WH <SUBJ>"
    return only(sub(f, "SUBJ"), "ADJ")


def _is_pronoun(f: FStructure, case: str = "GEN") -> bool:
    return "PRED" not in f.feats and f.feats.get("CASE") == case


class TestTheThingWanted:
    """The one who wants also acts, and the question is about the thing."""

    @pytest.mark.parametrize(("text", "wh", "wants", "does"), [
        ("Ano ang gusto mong kainin?", "ano", "WANT", "EAT"),
        ("Ano ang ayaw mong kainin?", "ano", "DISLIKE", "EAT"),
        ("Ano ang kaya mong gawin?", "ano", "ABLE", "MAKE"),
        ("Ano ang nais mong kainin?", "ano", "WISH", "EAT"),
        ("Ano ang ibig mong kainin?", "ano", "WISH", "EAT"),
        ("Ano ba ang gusto mong kainin?", "ano", "WANT", "EAT"),
        ("Alin ang gusto mong bilhin?", "alin", "WANT", "BUY"),
        ("Sino ang gusto mong tulungan?", "sino", "WANT", "TULONG"),
    ])
    def test_pronoun(
        self, text: str, wh: str, wants: str, does: str
    ) -> None:
        [f] = readings(text)
        assert f.feats["WH_LEMMA"] == wh
        clause = _asked(f)
        assert clause.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        action = sub(clause, "XCOMP")
        assert action.feats["PRED"] == f"{does} <SUBJ, OBJ-AGENT>"
        assert _is_pronoun(sub(clause, "SUBJ"))
        assert sub(action, "OBJ-AGENT") is sub(clause, "SUBJ")
        assert sub(action, "SUBJ") is sub(clause, "REL-PRO")

    @pytest.mark.parametrize(("text", "who", "wants", "does"), [
        # The person after the verb: S&O §4.21, type 6
        ("Ano ang gustong gawin ni Miriam?", "miriam", "WANT", "MAKE"),
        ("Ano ang kayang gawin ni Derek?", "derek", "ABLE", "MAKE"),
        ("Sino ang gustong isayaw ni Rudy?", "rudy", "WANT", "SAYAW"),
        ("Sino ang gustong tulungan ng bata?", "bata", "WANT", "TULONG"),
        # Ayaw and ibig need no linker
        ("Ano ang ayaw gawin ni Dexter?", "dexter", "DISLIKE", "MAKE"),
        ("Ano ang ibig kunin ni Sally?", "sally", "WISH", "KUHA"),
        # The person before the verb
        ("Ano ang gusto ni Rudy na kainin?", "rudy", "WANT", "EAT"),
        ("Ano ang gusto ng batang kainin?", "bata", "WANT", "EAT"),
    ])
    def test_noun(self, text: str, who: str, wants: str, does: str) -> None:
        clause = _asked(best(text))
        assert clause.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        action = sub(clause, "XCOMP")
        assert str(action.feats["PRED"]).startswith(f"{does} <SUBJ, OBJ-AGENT")
        assert sub(clause, "SUBJ").feats["LEMMA"] == who
        assert sub(action, "OBJ-AGENT") is sub(clause, "SUBJ")
        assert sub(action, "SUBJ") is sub(clause, "REL-PRO")

    def test_place(self) -> None:
        clause = _asked(
            best("Ano ang gustong gawin ni Ben sa labas ng simbahan?")
        )
        assert sub(clause, "SUBJ").feats["LEMMA"] == "ben"
        place = only(sub(clause, "XCOMP"), "ADJUNCT")
        assert place.feats["CASE"] == "DAT"

    @pytest.mark.parametrize(("text", "wants"), [
        ("Ano ang kailangan ng nanay ni Juan na bilhin?", "nanay"),
        ("Ano ang kailangan ng tatay mo na gawin?", "tatay"),
        ("Sino ang kailangan ng guro na tawagin?", "guro"),
    ])
    def test_need(self, text: str, wants: str) -> None:
        # not "the mother whom Juan bought"
        clause = _asked(best(text))
        assert clause.feats["PRED"] == "KAILANGAN <SUBJ, XCOMP>"
        assert word_at(clause, "SUBJ") == wants
        assert sub(clause, "XCOMP", "OBJ-AGENT") is sub(clause, "SUBJ")

    def test_not_wanting(self) -> None:
        clause = _asked(best("Ano ang hindi mo gustong kainin?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert clause.feats["POLARITY"] == "NEG"
        assert _is_pronoun(sub(clause, "SUBJ"))

    def test_an_action_needs_its_linker(self) -> None:
        assert readings("Ano ang gusto gawin ni Miriam?") == []
        assert readings("Ano ang kaya gawin ni Miriam?") == []


class TestSomeoneElseActs:
    """``gusto ni Maria na gawin ni Juan``: Maria wants, and Juan acts."""

    @pytest.mark.parametrize(("text", "wants", "acts"), [
        ("Ano ang gusto ni Maria na gawin ni Juan?", "maria", "juan"),
        ("Ano ang ayaw ni Maria na gawin ni Juan?", "maria", "juan"),
        ("Ano ang kailangan ni Maria na gawin ni Juan?", "maria", "juan"),
        ("Ano ang kailangan ng guro na gawin ng mga bata?", "guro", "bata"),
        ("Ano ang gusto ng guro na gawin ng mga bata?", "guro", "bata"),
    ])
    def test_nouns(self, text: str, wants: str, acts: str) -> None:
        [f] = readings(text)
        clause = _asked(f)
        assert str(clause.feats["PRED"]).endswith("<SUBJ, COMP>")
        assert sub(clause, "SUBJ").feats["LEMMA"] == wants
        action = sub(clause, "COMP")
        assert sub(action, "OBJ-AGENT").feats["LEMMA"] == acts
        assert sub(action, "SUBJ") is sub(clause, "REL-PRO")

    def test_pronouns(self) -> None:
        clause = _asked(best("Ano ang gusto ninyong gawin ko?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, COMP>"
        you, me = sub(clause, "SUBJ"), sub(clause, "COMP", "OBJ-AGENT")
        assert _is_pronoun(you) and _is_pronoun(me)
        assert you is not me

    def test_what_should_happen(self) -> None:
        # Nobody acts here
        for text in ("Ano ang gusto mong mangyari?",
                     "Ano ang ibig mangyari ng presidente?"):
            [f] = readings(text)
            clause = _asked(f)
            assert str(clause.feats["PRED"]).endswith("<SUBJ, COMP>")
            assert sub(clause, "SUBJ").feats["CASE"] == "GEN"
            assert sub(clause, "COMP", "SUBJ") is sub(clause, "REL-PRO")

    @pytest.mark.parametrize(("text", "pred"), [
        ("Sino ang gusto mong kumanta?", "WANT"),
        ("Sino ang kailangan mong kumanta?", "KAILANGAN"),
        ("Sino ang kailangan ng doktor na uminom ng gamot?", "KAILANGAN"),
    ])
    def test_who_should_act(self, text: str, pred: str) -> None:
        clause = _asked(best(text))
        assert clause.feats["PRED"] == f"{pred} <SUBJ, COMP>"
        assert sub(clause, "SUBJ").feats["CASE"] == "GEN"
        assert sub(clause, "COMP", "SUBJ") is sub(clause, "REL-PRO")

    @pytest.mark.parametrize("word", ["gusto", "kailangan"])
    def test_a_thing_does_not_cry(self, word: str) -> None:
        # "What does the child who cried want?"
        clause = _asked(best(f"Ano ang {word} ng batang umiyak?"))
        assert only(sub(clause, "OBJ-AGENT"), "ADJ").feats["PRED"] == "IYAK <SUBJ>"

    @pytest.mark.parametrize("text", [
        "Ano ang gusto mong binili?", "Ano ang gusto mong kinakain?",
    ])
    def test_a_basic_verb_form(self, text: str) -> None:
        # S&O pp. 266-269
        assert readings(text) == []

    def test_an_inflected_verb_describes_the_person(self) -> None:
        # "Which one, who cleaned, do you like?"
        for f in readings("Sino ang gusto mong naglinis?"):
            assert "COMP" not in str(f)

    def test_nobody_is_not_someone_else(self) -> None:
        # *Maintindihan* has a reading in which the one who understands isn't
        # said. It must not add "what do you want someone to understand".
        [f] = readings("Ano ang gusto mong maintindihan?")
        assert "XCOMP" in _asked(f).feats

    @pytest.mark.parametrize("word", ["kaya", "dapat"])
    def test_other_words_take_no_other_actor(self, word: str) -> None:
        assert readings(f"Ano ang {word} ni Maria na gawin ni Juan?") == []


class TestMakingSomeoneEat:
    """The one who wants is the ``OBJ-CAUSER`` of *pakainin* "feed"."""

    @pytest.mark.parametrize(("text", "who"), [
        ("Sino ang gusto mong pakainin?", "GEN"),
        ("Sino ang gustong pakainin ni Maria?", "maria"),
        ("Sino ang gusto mong pakainin ng isda?", "GEN"),
        ("Sino ang dapat mong pakainin?", "GEN"),
        ("Sino ang gustong pakainin ng nanay ng isda?", "nanay"),
        ("Sino ang gustong pakainin ng isda ni Maria?", "maria"),
    ])
    def test_who_is_fed(self, text: str, who: str) -> None:
        clause = _asked(best(text))
        assert word_at(clause, "SUBJ") == who
        assert sub(clause, "XCOMP", "OBJ-CAUSER") is sub(clause, "SUBJ")
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "REL-PRO")

    @pytest.mark.parametrize(("text", "feeds"), [
        ("Sino ang pinakain mo ng isda?", "GEN"),
        ("Sino ang pinakain ng nanay ng isda?", "nanay"),
    ])
    def test_who_was_fed(self, text: str, feeds: str) -> None:
        clause = _asked(best(text))
        assert word_at(clause, "OBJ-CAUSER") == feeds
        assert word_at(clause, "OBJ-PATIENT") == "isda"

    @pytest.mark.parametrize("text", [
        "Sino ang gustong bigyan ng pera ni Maria?",
        "Sino ang gustong bigyan ni Maria ng pera?",
        "Sino ang gusto ni Maria na bigyan ng pera?",
        "Ang bata ay gustong bigyan ng pera ni Maria.",
    ])
    def test_who_is_given_money(self, text: str) -> None:
        f = best(text)
        clause = _asked(f) if "Q_TYPE" in f.feats else f
        assert word_at(clause, "SUBJ") == "maria"
        assert word_at(clause, "XCOMP", "OBJ-PATIENT") == "pera"

    @pytest.mark.parametrize("text", [
        "Sino ang gusto mong utusang umalis?",
        "Sino ang dapat kong pilitin na umalis?",
    ])
    def test_who_is_ordered(self, text: str) -> None:
        for f in readings(text):
            action = sub(_asked(f), "XCOMP")
            assert "XCOMP" in action.feats
            assert sub(action, "SUBJ").id == sub(action, "XCOMP", "SUBJ").id
        assert readings(text)

    def test_the_book_gives_nothing(self) -> None:
        clause = _asked(best("Sino ang binigyan ng libro ng guro?"))
        assert word_at(clause, "OBJ-AGENT") == "guro"

    def test_someone_else_feeds(self) -> None:
        clause = _asked(best("Sino ang gusto mong pakainin ni Maria?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, COMP>"
        assert word_at(clause, "COMP", "OBJ-CAUSER") == "maria"

    def test_after_a_noun(self) -> None:
        f = best("Umalis ang batang gusto kong pakainin.")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert sub(clause, "XCOMP", "OBJ-CAUSER") is sub(clause, "SUBJ")


class TestTheOneWhoWants:
    @pytest.mark.parametrize(("text", "wants", "does"), [
        ("Sino ang gustong kumain?", "WANT", "EAT <SUBJ>"),
        ("Sino ang gustong kumain ng isda?", "WANT", "EAT <SUBJ, OBJ>"),
        ("Sino ang ayaw kumain?", "DISLIKE", "EAT <SUBJ>"),
    ])
    def test_question(self, text: str, wants: str, does: str) -> None:
        clause = _asked(best(text))
        assert clause.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        assert sub(clause, "XCOMP").feats["PRED"] == does
        assert sub(clause, "SUBJ") is sub(clause, "REL-PRO")
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "SUBJ")

    def test_place(self) -> None:
        clause = _asked(best("Sino ang gustong magpasyal sa karnabal?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "REL-PRO")

    def test_not_a_question(self) -> None:
        f = best("Umalis ang gustong kumain.")
        assert f.feats["PRED"] == "ALIS <SUBJ>"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"


class TestDapat:
    """*Dapat*, *puwede*, *maaari* and *kailangan* have the same questions."""

    @pytest.mark.parametrize(("text", "modal", "does"), [
        ("Ano ang dapat kong gawin?", "DAPAT", "MAKE"),
        ("Ano ang puwede mong gawin?", "PUWEDE", "MAKE"),
        ("Ano ang maaari nating kainin?", "MAAARI", "EAT"),
        ("Sino ang dapat tulungan ng bata?", "DAPAT", "TULONG"),
        ("Sino ang puwedeng tulungan ng bata?", "PUWEDE", "TULONG"),
        ("Ano ang kailangan mong gawin?", "KAILANGAN", "MAKE"),
        ("Ano ang kailangang gawin ni Ben?", "KAILANGAN", "MAKE"),
    ])
    def test_the_thing(self, text: str, modal: str, does: str) -> None:
        clause = _asked(best(text))
        assert clause.feats["PRED"] == f"{modal} <SUBJ, XCOMP>"
        action = sub(clause, "XCOMP")
        assert action.feats["PRED"] == f"{does} <SUBJ, OBJ-AGENT>"
        assert sub(clause, "SUBJ").feats["CASE"] == "GEN"
        assert sub(action, "OBJ-AGENT") is sub(clause, "SUBJ")
        assert sub(action, "SUBJ") is sub(clause, "REL-PRO")

    def test_anyone(self) -> None:
        [f] = readings("Ano ang dapat gawin?")
        clause = _asked(f)
        assert clause.feats["PRED"] == "DAPAT <SUBJ, XCOMP>"
        assert sub(clause, "SUBJ").feats["PRED"] == "PRO"
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "REL-PRO")

    @pytest.mark.parametrize(("text", "modal"), [
        ("Sino ang puwedeng kumain ng isda?", "PUWEDE"),
        # Not "the possibility that ate"
        ("Sino ang maaaring kumain ng isda?", "MAAARI"),
    ])
    def test_the_person(self, text: str, modal: str) -> None:
        [f] = readings(text)
        clause = _asked(f)
        assert clause.feats["PRED"] == f"{modal} <SUBJ, XCOMP>"
        assert sub(clause, "SUBJ") is sub(clause, "REL-PRO")
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "SUBJ")

    def test_no_other_actor(self) -> None:
        assert readings("Ano ang dapat mong gawin ni Juan?") == []

    def test_the_winning_chicken(self) -> None:
        # Not "the chicken that a winner should do"
        [f] = readings("Ano ang dapat gawin ng nanalong manok?")
        clause = _asked(f)
        assert sub(clause, "SUBJ").feats["LEMMA"] == "manok"

    @pytest.mark.parametrize("text", [
        "May kailangan akong bilhin.",
        "May dapat akong bilhin.",
        "May dapat bilhin si Juan.",
    ])
    def test_may(self, text: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert str(clause.feats["PRED"]).endswith("<SUBJ, XCOMP>")
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "REL-PRO")
        assert sub(clause, "SUBJ") is sub(f, "SUBJ", "POSSESSOR")


class TestRelativeClause:
    """The same clauses after a noun, before it, and after *ay*."""

    @pytest.mark.parametrize("text", [
        "Binasa ko ang librong gusto kong bilhin.",
        "Binasa ko ang gusto kong bilhing libro.",
    ])
    def test_book_i_want_to_buy(self, text: str) -> None:
        f = best(text)
        book = sub(f, "SUBJ")
        assert book.feats["LEMMA"] == "libro"
        clause = only(book, "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert _is_pronoun(sub(clause, "SUBJ"))
        assert sub(clause, "XCOMP", "OBJ-AGENT") is sub(clause, "SUBJ")
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "REL-PRO")

    def test_noun(self) -> None:
        f = best("Maganda ang bahay na gustong bilhin ni Ana.")
        house = sub(f, "SUBJ")
        assert house.feats["LEMMA"] == "bahay"
        clause = only(house, "ADJ")
        assert sub(clause, "SUBJ").feats["LEMMA"] == "ana"

    def test_which_dish(self) -> None:
        f = best("Anong putahe ang ibig ituro ni Sita kay Ana?")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WISH <SUBJ, XCOMP>"
        assert sub(clause, "SUBJ").feats["LEMMA"] == "sita"

    def test_after_ay(self) -> None:
        f = best("Ang libro ay gusto kong bilhin.")
        assert f.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert sub(f, "TOPIC").feats["LEMMA"] == "libro"
        assert sub(f, "XCOMP", "SUBJ") is sub(f, "TOPIC")
        f = best("Ang bata ay gustong kumain.")
        assert sub(f, "SUBJ").feats["LEMMA"] == "bata"
        assert sub(f, "XCOMP", "SUBJ") is sub(f, "SUBJ")


class TestSharedPerson:
    """Two words that share the person who wants or acts."""

    @pytest.mark.parametrize(("text", "preds"), [
        ("Ano ang binili at kinain mo?", ("BUY", "EAT")),
        ("Ano ang binili mo at kinain?", ("BUY", "EAT")),
        ("Ano ang niluto at kinain ni Taka?", ("LUTO", "EAT")),
    ])
    def test_verbs(self, text: str, preds: tuple[str, str]) -> None:
        [f] = readings(text)
        first = _asked(f)
        second = only(first, "CONJUNCTS")
        for clause, pred in zip((first, second), preds, strict=True):
            assert clause.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT>"
        assert sub(first, "OBJ-AGENT") is sub(second, "OBJ-AGENT")
        assert sub(first, "OBJ-AGENT").feats["CASE"] == "GEN"
        assert sub(first, "SUBJ") is sub(second, "SUBJ")

    @pytest.mark.parametrize("text", [
        "Ano ang gusto at ayaw ni Taka?",
        "Ano ang gusto at ayaw mo?",
        "Ano ang gusto o ayaw mo?",
    ])
    def test_liking_and_disliking(self, text: str) -> None:
        [f] = readings(text)
        first = _asked(f)
        second = only(first, "CONJUNCTS")
        assert first.feats["ADJ_LEMMA"] == "gusto"
        assert second.feats["ADJ_LEMMA"] == "ayaw"
        assert sub(first, "OBJ-AGENT") is sub(second, "OBJ-AGENT")
        assert sub(first, "SUBJ") is sub(second, "SUBJ")


class TestMayGusto:
    """*May* "there is" with *gusto* (S&O §4.23; Kroeger 1991)."""

    @pytest.mark.parametrize("text", [
        "May gusto akong kainin.",
        "May gustong kainin ako.",
    ])
    def test_something_i_want_to_eat(self, text: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert _is_pronoun(sub(clause, "SUBJ"), "NOM")
        assert sub(clause, "XCOMP", "OBJ-AGENT") is sub(clause, "SUBJ")
        assert sub(clause, "XCOMP", "SUBJ") is sub(clause, "REL-PRO")
        assert sub(f, "SUBJ", "POSSESSOR") is sub(clause, "SUBJ")

    def test_noun(self) -> None:
        f = best("May gustong gawin si Juan.")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert sub(clause, "SUBJ").feats["LEMMA"] == "juan"
        assert sub(clause, "XCOMP").feats["PRED"] == "MAKE <SUBJ, OBJ-AGENT>"

    def test_a_fish_i_like(self) -> None:
        [f] = readings("May gusto akong isda.")
        fish = sub(f, "SUBJ")
        assert fish.feats["LEMMA"] == "isda"
        clause = only(fish, "ADJ")
        assert clause.feats["ADJ_LEMMA"] == "gusto"
        me = sub(clause, "OBJ-AGENT")
        assert _is_pronoun(me, "NOM")
        assert sub(fish, "POSSESSOR") is me

    def test_a_fish_i_want_to_eat(self) -> None:
        [f] = readings("May gusto akong kaining isda.")
        fish = sub(f, "SUBJ")
        assert fish.feats["LEMMA"] == "isda"
        clause = only(fish, "ADJ")
        assert _is_pronoun(sub(clause, "SUBJ"), "NOM")

    def test_someone_who_wants_to(self) -> None:
        f = best("May gustong kumain.")
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        assert "HAVE" not in f.feats
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert sub(clause, "SUBJ") is sub(clause, "REL-PRO")
        assert sub(clause, "XCOMP").feats["PRED"] == "EAT <SUBJ>"

    def test_who_likes_it(self) -> None:
        [f] = readings("Sino ang may gusto ng litson?")
        clause = _asked(f)
        assert clause.feats["PRED"] == "WANT <SUBJ, OBJ>"
        assert sub(clause, "SUBJ") is sub(clause, "REL-PRO")
        assert sub(clause, "OBJ").feats["LEMMA"] == "litson"


class TestNais:
    def test_action(self) -> None:
        [f] = readings("Nais kong kumain ng isda.")
        assert f.feats["PRED"] == "WISH <SUBJ, XCOMP>"
        assert sub(f, "XCOMP", "SUBJ") is sub(f, "SUBJ")

    def test_ibig_is_not_a_noun(self) -> None:
        [f] = readings("Ano ang ibig mo?")
        assert _asked(f).feats["ADJ_LEMMA"] == "ibig"

    def test_ibig(self) -> None:
        f = best("Ibig kong kumain ng isda.")
        assert f.feats["PRED"] == "WISH <SUBJ, XCOMP>"
        assert sub(f, "XCOMP", "SUBJ") is sub(f, "SUBJ")


class TestUnchanged:
    def test_may_alam(self) -> None:
        [f] = readings("May alam ka bang magandang otel?")
        assert sub(f, "SUBJ").feats["LEMMA"] == "otel"

    def test_a_pronoun_is_not_what_should_be_done(self) -> None:
        [f] = readings("Marami pa tayong dapat gawin.")
        assert f.feats["PRED"] == "EXIST <SUBJ>"

    def test_relative_on_the_person(self) -> None:
        f = best("Kumain ang batang gustong umalis.")
        assert f.feats["PRED"] == "EAT <SUBJ>"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"

    def test_the_thing_itself(self) -> None:
        [f] = readings("Ano ang gusto mo?")
        assert _asked(f).feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"

    def test_meaning(self) -> None:
        [f] = readings("Ano ang ibig sabihin nito?")
        assert sub(f, "SUBJ").feats["LEMMA"] == "ibig sabihin"
