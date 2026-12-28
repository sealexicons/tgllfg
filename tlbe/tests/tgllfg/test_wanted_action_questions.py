# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Questions about what someone wants to do, or wants done (#330).

In ``Ano ang gusto mong kainin?`` the thing asked about belongs to the
second verb. The tests check who wants, who acts, and what is wanted.
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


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


def _asked(f: FStructure) -> FStructure:
    """The clause after *ano ang* or *sino ang*."""
    assert f.feats["Q_TYPE"] == "WH"
    assert f.feats["PRED"] == "WH <SUBJ>"
    return _only(_sub(f, "SUBJ"), "ADJ")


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
        [f] = _all(text)
        assert f.feats["WH_LEMMA"] == wh
        clause = _asked(f)
        assert clause.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        action = _sub(clause, "XCOMP")
        assert action.feats["PRED"] == f"{does} <SUBJ, OBJ-AGENT>"
        assert _is_pronoun(_sub(clause, "SUBJ"))
        assert _sub(action, "OBJ-AGENT") is _sub(clause, "SUBJ")
        assert _sub(action, "SUBJ") is _sub(clause, "REL-PRO")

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
        clause = _asked(_best(text))
        assert clause.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        action = _sub(clause, "XCOMP")
        assert str(action.feats["PRED"]).startswith(f"{does} <SUBJ, OBJ-AGENT")
        assert _sub(clause, "SUBJ").feats["LEMMA"] == who
        assert _sub(action, "OBJ-AGENT") is _sub(clause, "SUBJ")
        assert _sub(action, "SUBJ") is _sub(clause, "REL-PRO")

    def test_place(self) -> None:
        clause = _asked(
            _best("Ano ang gustong gawin ni Ben sa labas ng simbahan?")
        )
        assert _sub(clause, "SUBJ").feats["LEMMA"] == "ben"
        place = _only(_sub(clause, "XCOMP"), "ADJUNCT")
        assert place.feats["CASE"] == "DAT"

    def test_not_wanting(self) -> None:
        clause = _asked(_best("Ano ang hindi mo gustong kainin?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert clause.feats["POLARITY"] == "NEG"
        assert _is_pronoun(_sub(clause, "SUBJ"))

    def test_an_action_needs_its_linker(self) -> None:
        assert _all("Ano ang gusto gawin ni Miriam?") == []
        assert _all("Ano ang kaya gawin ni Miriam?") == []


class TestSomeoneElseActs:
    """``gusto ni Maria na gawin ni Juan``: Maria wants, and Juan acts."""

    @pytest.mark.parametrize(("text", "wants", "acts"), [
        ("Ano ang gusto ni Maria na gawin ni Juan?", "maria", "juan"),
        ("Ano ang ayaw ni Maria na gawin ni Juan?", "maria", "juan"),
    ])
    def test_nouns(self, text: str, wants: str, acts: str) -> None:
        [f] = _all(text)
        clause = _asked(f)
        assert str(clause.feats["PRED"]).endswith("<SUBJ, COMP>")
        assert _sub(clause, "SUBJ").feats["LEMMA"] == wants
        action = _sub(clause, "COMP")
        assert _sub(action, "OBJ-AGENT").feats["LEMMA"] == acts
        assert _sub(action, "SUBJ") is _sub(clause, "REL-PRO")

    def test_pronouns(self) -> None:
        clause = _asked(_best("Ano ang gusto ninyong gawin ko?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, COMP>"
        you, me = _sub(clause, "SUBJ"), _sub(clause, "COMP", "OBJ-AGENT")
        assert _is_pronoun(you) and _is_pronoun(me)
        assert you is not me

    def test_what_should_happen(self) -> None:
        # Nobody acts here
        for text in ("Ano ang gusto mong mangyari?",
                     "Ano ang ibig mangyari ng presidente?"):
            [f] = _all(text)
            clause = _asked(f)
            assert str(clause.feats["PRED"]).endswith("<SUBJ, COMP>")
            assert _sub(clause, "SUBJ").feats["CASE"] == "GEN"
            assert _sub(clause, "COMP", "SUBJ") is _sub(clause, "REL-PRO")

    def test_who_should_act(self) -> None:
        clause = _asked(_best("Sino ang gusto mong kumanta?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, COMP>"
        assert _is_pronoun(_sub(clause, "SUBJ"))
        assert _sub(clause, "COMP", "SUBJ") is _sub(clause, "REL-PRO")

    def test_nobody_is_not_someone_else(self) -> None:
        # *Maintindihan* has a reading in which the one who understands isn't
        # said. It must not add "what do you want someone to understand".
        [f] = _all("Ano ang gusto mong maintindihan?")
        assert "XCOMP" in _asked(f).feats

    def test_able_takes_no_other_actor(self) -> None:
        assert _all("Ano ang kaya ni Maria na gawin ni Juan?") == []


class TestTheOneWhoWants:
    @pytest.mark.parametrize(("text", "wants", "does"), [
        ("Sino ang gustong kumain?", "WANT", "EAT <SUBJ>"),
        ("Sino ang gustong kumain ng isda?", "WANT", "EAT <SUBJ, OBJ>"),
        ("Sino ang ayaw kumain?", "DISLIKE", "EAT <SUBJ>"),
    ])
    def test_question(self, text: str, wants: str, does: str) -> None:
        clause = _asked(_best(text))
        assert clause.feats["PRED"] == f"{wants} <SUBJ, XCOMP>"
        assert _sub(clause, "XCOMP").feats["PRED"] == does
        assert _sub(clause, "SUBJ") is _sub(clause, "REL-PRO")
        assert _sub(clause, "XCOMP", "SUBJ") is _sub(clause, "SUBJ")

    def test_place(self) -> None:
        clause = _asked(_best("Sino ang gustong magpasyal sa karnabal?"))
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert _sub(clause, "XCOMP", "SUBJ") is _sub(clause, "REL-PRO")

    def test_not_a_question(self) -> None:
        f = _best("Umalis ang gustong kumain.")
        assert f.feats["PRED"] == "ALIS <SUBJ>"
        clause = _only(_sub(f, "SUBJ"), "ADJ")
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
        clause = _asked(_best(text))
        assert clause.feats["PRED"] == f"{modal} <SUBJ, XCOMP>"
        action = _sub(clause, "XCOMP")
        assert action.feats["PRED"] == f"{does} <SUBJ, OBJ-AGENT>"
        assert _sub(clause, "SUBJ").feats["CASE"] == "GEN"
        assert _sub(action, "OBJ-AGENT") is _sub(clause, "SUBJ")
        assert _sub(action, "SUBJ") is _sub(clause, "REL-PRO")

    def test_anyone(self) -> None:
        [f] = _all("Ano ang dapat gawin?")
        clause = _asked(f)
        assert clause.feats["PRED"] == "DAPAT <SUBJ, XCOMP>"
        assert _sub(clause, "SUBJ").feats["PRED"] == "PRO"
        assert _sub(clause, "XCOMP", "SUBJ") is _sub(clause, "REL-PRO")

    @pytest.mark.parametrize(("text", "modal"), [
        ("Sino ang puwedeng kumain ng isda?", "PUWEDE"),
        # Not "the possibility that ate"
        ("Sino ang maaaring kumain ng isda?", "MAAARI"),
    ])
    def test_the_person(self, text: str, modal: str) -> None:
        [f] = _all(text)
        clause = _asked(f)
        assert clause.feats["PRED"] == f"{modal} <SUBJ, XCOMP>"
        assert _sub(clause, "SUBJ") is _sub(clause, "REL-PRO")
        assert _sub(clause, "XCOMP", "SUBJ") is _sub(clause, "SUBJ")

    def test_no_other_actor(self) -> None:
        assert _all("Ano ang dapat mong gawin ni Juan?") == []

    def test_the_winning_chicken(self) -> None:
        # Not "the chicken that a winner should do"
        [f] = _all("Ano ang dapat gawin ng nanalong manok?")
        clause = _asked(f)
        assert _sub(clause, "SUBJ").feats["LEMMA"] == "manok"

    @pytest.mark.parametrize("text", [
        "May kailangan akong bilhin.",
        "May dapat akong bilhin.",
        "May dapat bilhin si Juan.",
    ])
    def test_may(self, text: str) -> None:
        f = _best(text)
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert str(clause.feats["PRED"]).endswith("<SUBJ, XCOMP>")
        assert _sub(clause, "XCOMP", "SUBJ") is _sub(clause, "REL-PRO")
        assert _sub(clause, "SUBJ") is _sub(f, "SUBJ", "POSSESSOR")


class TestRelativeClause:
    """The same clauses after a noun, before it, and after *ay*."""

    @pytest.mark.parametrize("text", [
        "Binasa ko ang librong gusto kong bilhin.",
        "Binasa ko ang gusto kong bilhing libro.",
    ])
    def test_book_i_want_to_buy(self, text: str) -> None:
        f = _best(text)
        book = _sub(f, "SUBJ")
        assert book.feats["LEMMA"] == "libro"
        clause = _only(book, "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert _is_pronoun(_sub(clause, "SUBJ"))
        assert _sub(clause, "XCOMP", "OBJ-AGENT") is _sub(clause, "SUBJ")
        assert _sub(clause, "XCOMP", "SUBJ") is _sub(clause, "REL-PRO")

    def test_noun(self) -> None:
        f = _best("Maganda ang bahay na gustong bilhin ni Ana.")
        house = _sub(f, "SUBJ")
        assert house.feats["LEMMA"] == "bahay"
        clause = _only(house, "ADJ")
        assert _sub(clause, "SUBJ").feats["LEMMA"] == "ana"

    def test_which_dish(self) -> None:
        f = _best("Anong putahe ang ibig ituro ni Sita kay Ana?")
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WISH <SUBJ, XCOMP>"
        assert _sub(clause, "SUBJ").feats["LEMMA"] == "sita"

    def test_after_ay(self) -> None:
        f = _best("Ang libro ay gusto kong bilhin.")
        assert f.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert _sub(f, "TOPIC").feats["LEMMA"] == "libro"
        assert _sub(f, "XCOMP", "SUBJ") is _sub(f, "TOPIC")
        f = _best("Ang bata ay gustong kumain.")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "bata"
        assert _sub(f, "XCOMP", "SUBJ") is _sub(f, "SUBJ")


class TestSharedPerson:
    """Two words that share the person who wants or acts."""

    @pytest.mark.parametrize(("text", "preds"), [
        ("Ano ang binili at kinain mo?", ("BUY", "EAT")),
        ("Ano ang binili mo at kinain?", ("BUY", "EAT")),
        ("Ano ang niluto at kinain ni Taka?", ("LUTO", "EAT")),
    ])
    def test_verbs(self, text: str, preds: tuple[str, str]) -> None:
        [f] = _all(text)
        first = _asked(f)
        second = _only(first, "CONJUNCTS")
        for clause, pred in zip((first, second), preds, strict=True):
            assert clause.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT>"
        assert _sub(first, "OBJ-AGENT") is _sub(second, "OBJ-AGENT")
        assert _sub(first, "OBJ-AGENT").feats["CASE"] == "GEN"
        assert _sub(first, "SUBJ") is _sub(second, "SUBJ")

    @pytest.mark.parametrize("text", [
        "Ano ang gusto at ayaw ni Taka?",
        "Ano ang gusto at ayaw mo?",
        "Ano ang gusto o ayaw mo?",
    ])
    def test_liking_and_disliking(self, text: str) -> None:
        [f] = _all(text)
        first = _asked(f)
        second = _only(first, "CONJUNCTS")
        assert first.feats["ADJ_LEMMA"] == "gusto"
        assert second.feats["ADJ_LEMMA"] == "ayaw"
        assert _sub(first, "OBJ-AGENT") is _sub(second, "OBJ-AGENT")
        assert _sub(first, "SUBJ") is _sub(second, "SUBJ")


class TestMayGusto:
    """*May* "there is" with *gusto* (S&O §4.22; Kroeger 1991)."""

    @pytest.mark.parametrize("text", [
        "May gusto akong kainin.",
        "May gustong kainin ako.",
    ])
    def test_something_i_want_to_eat(self, text: str) -> None:
        f = _best(text)
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert _is_pronoun(_sub(clause, "SUBJ"), "NOM")
        assert _sub(clause, "XCOMP", "OBJ-AGENT") is _sub(clause, "SUBJ")
        assert _sub(clause, "XCOMP", "SUBJ") is _sub(clause, "REL-PRO")
        assert _sub(f, "SUBJ", "POSSESSOR") is _sub(clause, "SUBJ")

    def test_noun(self) -> None:
        f = _best("May gustong gawin si Juan.")
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert _sub(clause, "SUBJ").feats["LEMMA"] == "juan"
        assert _sub(clause, "XCOMP").feats["PRED"] == "MAKE <SUBJ, OBJ-AGENT>"

    def test_a_fish_i_like(self) -> None:
        [f] = _all("May gusto akong isda.")
        fish = _sub(f, "SUBJ")
        assert fish.feats["LEMMA"] == "isda"
        clause = _only(fish, "ADJ")
        assert clause.feats["ADJ_LEMMA"] == "gusto"
        me = _sub(clause, "OBJ-AGENT")
        assert _is_pronoun(me, "NOM")
        assert _sub(fish, "POSSESSOR") is me

    def test_a_fish_i_want_to_eat(self) -> None:
        [f] = _all("May gusto akong kaining isda.")
        fish = _sub(f, "SUBJ")
        assert fish.feats["LEMMA"] == "isda"
        clause = _only(fish, "ADJ")
        assert _is_pronoun(_sub(clause, "SUBJ"), "NOM")

    def test_someone_who_wants_to(self) -> None:
        f = _best("May gustong kumain.")
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        assert "HAVE" not in f.feats
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert _sub(clause, "SUBJ") is _sub(clause, "REL-PRO")
        assert _sub(clause, "XCOMP").feats["PRED"] == "EAT <SUBJ>"

    def test_who_likes_it(self) -> None:
        [f] = _all("Sino ang may gusto ng litson?")
        clause = _asked(f)
        assert clause.feats["PRED"] == "WANT <SUBJ, OBJ>"
        assert _sub(clause, "SUBJ") is _sub(clause, "REL-PRO")
        assert _sub(clause, "OBJ").feats["LEMMA"] == "litson"


class TestNais:
    def test_action(self) -> None:
        [f] = _all("Nais kong kumain ng isda.")
        assert f.feats["PRED"] == "WISH <SUBJ, XCOMP>"
        assert _sub(f, "XCOMP", "SUBJ") is _sub(f, "SUBJ")

    def test_ibig_is_not_a_noun(self) -> None:
        [f] = _all("Ano ang ibig mo?")
        assert _asked(f).feats["ADJ_LEMMA"] == "ibig"

    def test_ibig(self) -> None:
        f = _best("Ibig kong kumain ng isda.")
        assert f.feats["PRED"] == "WISH <SUBJ, XCOMP>"
        assert _sub(f, "XCOMP", "SUBJ") is _sub(f, "SUBJ")


class TestUnchanged:
    def test_may_alam(self) -> None:
        [f] = _all("May alam ka bang magandang otel?")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "otel"

    def test_a_pronoun_is_not_what_should_be_done(self) -> None:
        [f] = _all("Marami pa tayong dapat gawin.")
        assert f.feats["PRED"] == "EXIST <SUBJ>"

    def test_relative_on_the_person(self) -> None:
        f = _best("Kumain ang batang gustong umalis.")
        assert f.feats["PRED"] == "EAT <SUBJ>"
        clause = _only(_sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "WANT <SUBJ, XCOMP>"

    def test_the_thing_itself(self) -> None:
        [f] = _all("Ano ang gusto mo?")
        assert _asked(f).feats["PRED"] == "ADJ <SUBJ, OBJ-AGENT>"

    def test_meaning(self) -> None:
        [f] = _all("Ano ang ibig sabihin nito?")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "ibig sabihin"
