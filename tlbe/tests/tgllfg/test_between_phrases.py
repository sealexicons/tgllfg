# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A time or a place between a verb and its phrases (#334), and the rules that
a sentence can use."""

import pytest

from tgllfg.cfg.compile import compile_grammar, matches, parse_pattern
from tgllfg.cfg.grammar import Grammar, Rule
from tgllfg.core.common import FStructure

from .fstructures import best, members, nodes, only, readings, sub, word_at


def _all_readings(text: str) -> list[FStructure]:
    found = readings(text)
    assert found, text
    return found


def _adjuncts(clause: FStructure) -> set[str]:
    """The times and places in `clause`: a word, or the function of its *ng*
    or *sa* phrase."""
    members = clause.feats.get("ADJUNCT", frozenset())
    assert isinstance(members, frozenset)
    words = set()
    for member in members:
        assert isinstance(member, FStructure)
        if "TIME_FRAME" in member.feats:
            words.add(str(sub(member, "OBJ").feats["LEMMA"]))
        elif "TIME_VALUE" in member.feats:
            words.add(str(member.feats["TIME_VALUE"]))
        else:
            words.add(str(member.feats.get("LEMMA", member.feats.get("CASE"))))
    return words


# === A time in each place after the verb (Schachter & Otanes §2.15) ========


@pytest.mark.parametrize(("text", "subject", "time"), [
    ("Kumain ngayon ang nanay.", "nanay", "ngayon"),
    ("Kumain kahapon ang bata.", "bata", "kahapon"),
    ("Umalis agad si Ana.", "ana", "agad"),
    ("Umalis uli si Ana.", "ana", "uli"),
    ("Umalis ulit si Ana.", "ana", "ulit"),
    ("Kumain nang alas otso ang bata.", "bata", "8"),
    ("Dumating noong Lunes si Ana.", "ana", "lunes"),
    ("Dumarating tuwing Lunes si Ana.", "ana", "lunes"),
])
def test_time_before_the_ang_phrase(
    text: str, subject: str, time: str
) -> None:
    clause = best(text)
    assert str(clause.feats["PRED"]).endswith("<SUBJ>")
    assert "ASPECT" in clause.feats
    assert word_at(clause, "SUBJ") == subject
    assert _adjuncts(clause) == {time}


@pytest.mark.parametrize("text", [
    "Kumain kahapon ang bata ng isda.",
    "Kumain kahapon ng isda ang bata.",
    "Kumain ng isda kahapon ang bata.",
    "Kumain ang bata kahapon ng isda.",
    "Kumain ang bata ng isda kahapon.",
])
def test_time_around_an_object(text: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "EAT <SUBJ, OBJ>"
    assert word_at(clause, "SUBJ") == "bata"
    assert word_at(clause, "OBJ") == "isda"
    assert _adjuncts(clause) == {"kahapon"}


@pytest.mark.parametrize(("text", "actor"), [
    ("Kinain ko kahapon ang isda.", "GEN"),
    ("Kinain ni Juan kahapon ang isda.", "juan"),
    ("Kinain kahapon ni Juan ang isda.", "juan"),
    ("Kinain kahapon ng bata ang isda.", "bata"),
    # As without the time, this could also be Juan's fish
    ("Kinain kahapon ang isda ni Juan.", "juan"),
    ("Kinain kahapon ang isda.", "PRO"),
])
def test_time_in_other_voices(text: str, actor: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "EAT <SUBJ, OBJ-AGENT>"
    assert word_at(clause, "SUBJ") == "isda"
    assert word_at(clause, "OBJ-AGENT") == actor
    assert _adjuncts(clause) == {"kahapon"}


@pytest.mark.parametrize("text", [
    # The three places that Schachter & Otanes give
    "Sumulat kahapon ng liham kay Maria si Juan.",
    "Sumulat ng liham kahapon kay Maria si Juan.",
    "Sumulat ng liham kay Maria kahapon si Juan.",
])
def test_time_among_three_phrases(text: str) -> None:
    clause = best(text)
    assert word_at(clause, "SUBJ") == "juan"
    assert word_at(clause, "OBJ") == "liham"
    assert _adjuncts(clause) == {"kahapon", "maria"}


@pytest.mark.parametrize(("text", "adjuncts"), [
    ("Pumunta kahapon sa Maynila si Ana.", {"kahapon", "maynila"}),
    ("Pumunta sa Maynila kahapon si Ana.", {"kahapon", "maynila"}),
    ("Pumunta kahapon si Ana sa Maynila.", {"kahapon", "maynila"}),
])
def test_time_and_place(text: str, adjuncts: set[str]) -> None:
    clause = best(text)
    assert word_at(clause, "SUBJ") == "ana"
    assert _adjuncts(clause) == adjuncts


@pytest.mark.parametrize("text", [
    "Binigyan ko kahapon ng libro si Ana.",
    "Binigyan ko si Ana kahapon ng libro.",
])
def test_time_and_what_is_given(text: str) -> None:
    clause = best(text)
    assert word_at(clause, "SUBJ") == "ana"
    assert word_at(clause, "OBJ-AGENT") == "GEN"
    assert word_at(clause, "OBJ-PATIENT") == "libro"
    assert _adjuncts(clause) == {"kahapon"}


@pytest.mark.parametrize(("text", "actor", "thing"), [
    ("Binigyan ako kahapon ni Ana ng pera.", "ana", "pera"),
    ("Binigyan kahapon ni Ana ng pera ang bata.", "ana", "pera"),
    ("Binigyan siya kagabi ng nanay ng pera.", "nanay", "pera"),
    ("Binigyan ang bata kahapon ni Ana ng pera.", "ana", "pera"),
])
def test_what_is_given_after_a_time_and_who_gives_it(
    text: str, actor: str, thing: str
) -> None:
    """*Ni Ana ng pera* isn't "of Ana of the money"."""
    clause = best(text)
    assert clause.feats["PRED"] == "GIVE-TO <SUBJ, OBJ-AGENT, OBJ-PATIENT>"
    assert word_at(clause, "OBJ-AGENT") == actor
    assert word_at(clause, "OBJ-PATIENT") == thing
    assert "POSS" not in sub(clause, "OBJ-AGENT").feats


@pytest.mark.parametrize(("text", "adjuncts"), [
    ("Pumunta uli siya sa Maynila.", {"uli", "maynila"}),
    ("Pumunta ako uli sa Maynila.", {"uli", "maynila"}),
    ("Kumakain siya palagi sa bahay.", {"palagi", "bahay"}),
    ("Pumunta ako minsan sa Maynila.", {"minsan", "maynila"}),
    ("Pumupunta siya araw-araw sa simbahan.", {"araw-araw", "simbahan"}),
])
def test_how_often_before_a_place(text: str, adjuncts: set[str]) -> None:
    clause = best(text)
    assert "ASPECT" in clause.feats
    assert word_at(clause, "SUBJ") == "NOM"
    assert _adjuncts(clause) == adjuncts


@pytest.mark.parametrize(("text", "adjuncts"), [
    ("Ano ang binili mo kahapon?", {"kahapon"}),
    ("Ano ang binili mo kahapon sa palengke?", {"kahapon", "palengke"}),
    ("Sino ang tinulungan mo kahapon sa palengke?", {"kahapon", "palengke"}),
    ("Ano ang ibinigay mo kahapon kay Ana?", {"kahapon", "ana"}),
    # A place before the one who acts
    ("Ano ang ibinigay sa kanila ng titser?", {"DAT"}),
    ("Ano ang ibinigay kay Ana ng titser?", {"ana"}),
])
def test_time_and_place_in_a_question(text: str, adjuncts: set[str]) -> None:
    """They belong to what was bought or given, as who did it does."""
    done = only(sub(best(text), "SUBJ"), "ADJ")
    assert sub(done, "OBJ-AGENT").feats.get("CASE") == "GEN"
    assert _adjuncts(done) == adjuncts


@pytest.mark.parametrize("text", [
    "Masarap ang niluto ng nanay kahapon sa bahay.",
    "Maganda ang binili ko kahapon sa tindahan.",
    "Nasaan ang librong binili mo kahapon sa Maynila?",
])
def test_time_and_place_stay_together(text: str) -> None:
    """Both say when and where it was bought, or both belong to the clause."""
    clause = best(text)
    done = only(sub(clause, "SUBJ"), "ADJ")
    assert sorted(
        len(_adjuncts(f)) for f in (clause, done)
    ) == [0, 2], clause.feats


@pytest.mark.parametrize("text", [
    "Sino ang binigyan mo kahapon ng pera?",
    "Ang batang binigyan ko kahapon ng pera ay umalis.",
])
def test_what_was_given_in_a_relative_clause(text: str) -> None:
    given = only(sub(best(text), "SUBJ"), "ADJ")
    assert given.feats["PRED"] == "GIVE-TO <SUBJ, OBJ-AGENT, OBJ-PATIENT>"
    assert word_at(given, "OBJ-PATIENT") == "pera"
    assert _adjuncts(given) == {"kahapon"}


@pytest.mark.parametrize(("text", "place"), [
    ("Masarap ang isdang niluto sa bahay ni Ana.", "bahay"),
    ("Ano ang ibinigay sa anak ni Ana?", "anak"),
    ("Ano ang ibinigay sa anak ng guro?", "anak"),
])
def test_owner_of_the_place_in_a_relative_clause(text: str, place: str) -> None:
    """It was cooked at Ana's house, and not by Ana."""
    for clause in readings(text):
        for f in nodes(clause):
            assert "OBJ-AGENT" not in f.feats or word_at(f, "OBJ-AGENT") == "PRO"
    [owner] = {
        word_at(f, "POSS") for f in nodes(best(text))
        if f.feats.get("LEMMA") == place
    }
    assert owner in ("ana", "guro")


@pytest.mark.parametrize("text", [
    "Ito ang librong binasa ko sa bahay ni Ana.",
    "Ito ang librong binasa ko kahapon sa bahay ni Ana.",
    "Gusto ko ang isdang kinain ko kahapon sa bahay ni Ana.",
])
def test_owner_of_the_nearer_noun(text: str) -> None:
    clause = best(text)
    assert "POSS" not in sub(clause, "SUBJ").feats
    [place] = [
        m for m in members(only(sub(clause, "SUBJ"), "ADJ"), "ADJUNCT")
        if m.feats.get("LEMMA") == "bahay"
    ]
    assert word_at(place, "POSS") == "ana"


@pytest.mark.parametrize("text", [
    "Ano ang sinabi ng babaeng umalis?",
    "Ano ang sinabi sa iyo ng babaeng umalis?",
])
def test_the_nearer_noun_left(text: str) -> None:
    said = only(sub(best(text), "SUBJ"), "ADJ")
    assert only(sub(said, "OBJ-AGENT"), "ADJ").feats["PRED"] == "ALIS <SUBJ>"


def test_what_was_given_after_ay() -> None:
    clause = best("Si Pedro ay binigyan kahapon ni Ana ng pera.")
    assert word_at(clause, "OBJ-AGENT") == "ana"
    assert word_at(clause, "OBJ-PATIENT") == "pera"


def test_time_before_what_else_the_child_did() -> None:
    """The child ate, and drank water."""
    clause = best("Kumain ang batang umalis kahapon at uminom ng tubig.")
    assert "OBJ" not in clause.feats or word_at(clause, "OBJ") != "tubig"


def test_time_behind_the_actor_in_a_relative_clause() -> None:
    clause = best("Ang librong binili ko kahapon ay maganda.")
    assert clause.feats["ADJ_LEMMA"] == "ganda"
    bought = only(sub(clause, "SUBJ"), "ADJ")
    assert word_at(bought, "OBJ-AGENT") == "GEN"
    assert _adjuncts(bought) == {"kahapon"}


def test_time_in_a_relative_clause() -> None:
    """The child ate yesterday, and it isn't said when he left."""
    clause = best("Umalis ang batang kumain kahapon ng isda.")
    assert "ADJUNCT" not in clause.feats
    eating = only(sub(clause, "SUBJ"), "ADJ")
    assert word_at(eating, "OBJ") == "isda"
    assert _adjuncts(eating) == {"kahapon"}


@pytest.mark.parametrize("text", [
    "Gusto kong kainin bukas ang isda.",
    "Gusto kong kumain bukas ng isda.",
])
def test_time_of_what_is_wanted(text: str) -> None:
    clause = best(text)
    assert "ADJUNCT" not in clause.feats
    assert _adjuncts(sub(clause, "XCOMP")) == {"bukas"}


@pytest.mark.parametrize("text", [
    "Malaki ngayon ang bata.",
    "Malaki na ngayon ang bata.",
    "Malaki na ang bata ngayon.",
])
def test_time_after_an_adjective(text: str) -> None:
    clause = best(text)
    assert clause.feats["ADJ_LEMMA"] == "laki"
    assert word_at(clause, "SUBJ") == "bata"
    assert _adjuncts(clause) == {"ngayon"}


def test_time_after_a_noun() -> None:
    clause = best("Guro ngayon si Ana.")
    assert clause.feats["N_LEMMA"] == "guro"
    assert word_at(clause, "SUBJ") == "ana"
    assert _adjuncts(clause) == {"ngayon"}


@pytest.mark.parametrize(("text", "adjuncts"), [
    ("Guro ako ngayon sa elementarya.", {"ngayon", "elementarya"}),
    ("Bisi kami ngayon sa trabaho.", {"ngayon", "trabaho"}),
    ("Masaya ako ngayon sa Maynila.", {"ngayon", "maynila"}),
])
def test_time_and_place_without_a_verb(text: str, adjuncts: set[str]) -> None:
    clause = best(text)
    assert word_at(clause, "SUBJ") == "NOM"
    assert _adjuncts(clause) == adjuncts


def test_time_after_an_adjective_with_a_target() -> None:
    clause = best("Galit kahapon si Nenette kay Lito.")
    assert clause.feats["ADJ_LEMMA"] == "galit"
    assert word_at(clause, "SUBJ") == "nenette"
    assert _adjuncts(clause) == {"kahapon", "lito"}


@pytest.mark.parametrize("text", [
    "Kumain bukas ng gabi ang bata.",
    "Kumain nang alas otso ng gabi ang bata.",
])
def test_part_of_the_day_is_no_object(text: str) -> None:
    for clause in _all_readings(text):
        assert "OBJ" not in clause.feats


# === A sa phrase before the ang phrase =====================================


@pytest.mark.parametrize(("text", "actor", "thing", "place"), [
    ("Ibinigay niya sa bata ang pera.", "GEN", "pera", "bata"),
    ("Ibigay mo kay Maria ang isda.", "GEN", "isda", "maria"),
    ("Ibinigay ni Maria sa bata ang pera.", "maria", "pera", "bata"),
    ("Kinain ng bata sa bahay ang isda.", "bata", "isda", "bahay"),
    # Kroeger 1991, ch. 5, (7b): Juan visits the king
    ("Binisita sa palasyo ni Juan ang hari.", "juan", "hari", "palasyo"),
    ("Ibinigay sa akin ng bata ang pera.", "bata", "pera", "DAT"),
    ("Binili doon ng bata ang isda.", "bata", "isda", "DAT"),
])
def test_place_before_the_ang_phrase(
    text: str, actor: str, thing: str, place: str
) -> None:
    clause = best(text)
    assert word_at(clause, "OBJ-AGENT") == actor
    assert word_at(clause, "SUBJ") == thing
    assert _adjuncts(clause) == {place}


@pytest.mark.parametrize("text", [
    "Ipagpabili mo ng prutas sa kasambahay ang lola.",
    "Ipagpabili mo kay Ana ng prutas ang lola.",
])
def test_place_and_what_is_given(text: str) -> None:
    clause = best(text)
    assert word_at(clause, "SUBJ") == "lola"
    assert word_at(clause, "OBJ-PATIENT") == "prutas"
    assert _adjuncts(clause) in ({"kasambahay"}, {"ana"})


def test_yard_does_not_own_me() -> None:
    """Zamar 2023: "He has me clean the yard with that broom". The verb has no
    place for the yard yet."""
    assert not readings(
        "Ipinapapanlinis niya sa akin ng bakuran ang walis na iyan."
    )


def test_someone_is_told_to_have_it_cooked() -> None:
    clause = best("Ipaluto mo kay Maria ang isda.")
    assert word_at(clause, "SUBJ") == "isda"
    assert _adjuncts(clause) == {"maria"}


@pytest.mark.parametrize("text", [
    "Gustong ibigay sa bata ni Maria ang pera.",
    "Gustong ibigay ni Maria sa bata ang pera.",
])
def test_place_in_what_is_wanted(text: str) -> None:
    clause = best(text)
    giving = sub(clause, "XCOMP")
    assert word_at(clause, "SUBJ") == word_at(giving, "OBJ-AGENT") == "maria"
    assert word_at(giving, "SUBJ") == "pera"
    assert _adjuncts(giving) == {"bata"}


def test_owner_of_a_place_does_not_act() -> None:
    """Nobody says who put it there: a table doesn't."""
    for clause in _all_readings("Inilagay sa ilalim ng mesa ang libro."):
        assert word_at(clause, "OBJ-AGENT") == "PRO"


# === Who ate, after "pagkatapos" ===========================================


@pytest.mark.parametrize("text", [
    "Umalis siya pagkatapos kumain ni Ana at ni Ben.",
    "Umalis siya pagkatapos kumain nina Ana at Ben.",
])
def test_two_people_ate(text: str) -> None:
    for clause in _all_readings(text):
        eating = only(clause, "ADJUNCT")
        assert eating.feats["PRED"] == "EAT <SUBJ>"
        assert sub(eating, "SUBJ").feats["COORD"] == "AND"


def test_two_things_are_no_eaters() -> None:
    for clause in _all_readings("Umalis siya pagkatapos kumain ng isda at ng kanin."):
        eating = only(clause, "ADJUNCT")
        assert word_at(eating, "SUBJ") == "NOM"


# === Rules that a sentence can't use =======================================


def test_only_rules_that_the_words_can_fill_are_usable() -> None:
    """``S → X Y`` needs a word for each of *X* and *Y*, also through other
    rules. ``Y → Y Z`` alone makes no *Y*."""
    grammar = compile_grammar(Grammar([
        Rule("S", ["X", "Y"], []),
        Rule("S", ["X"], []),
        Rule("Y", ["Y", "Z"], []),
        Rule("Y", ["W[CASE=NOM]"], []),
    ]))

    def usable(*words: str) -> list[int]:
        patterns = [parse_pattern(word) for word in words]
        fits = grammar.usable_rules(
            lambda daughter: any(matches(daughter, w) for w in patterns)
        )
        return [i for i, rule in enumerate(grammar.rules) if fits(rule)]

    assert usable() == []
    assert usable("X") == [1]
    assert usable("X", "Z") == [1]
    assert usable("X", "W[CASE=GEN]") == [1]
    assert usable("X", "W[CASE=NOM]") == [0, 1, 3]
    assert usable("X", "Z", "W[CASE=NOM]") == [0, 1, 2, 3]
