# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Pag-*, *pagka-*, *pagkatapos* and *matapos* clauses (#332)."""

import pytest

from tgllfg.cfg import time_clauses
from tgllfg.cfg.grammar import Rule
from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, word_at


def _clause(f: FStructure) -> FStructure:
    """The one time clause of `f`."""
    members = f.feats["ADJUNCT"]
    assert isinstance(members, frozenset)
    [clause] = [
        m for m in members
        if isinstance(m, FStructure) and "SUBORD_TYPE" in m.feats
    ]
    return clause


# === pagdating niya "when he arrives", pagkaalis niya "after he left" ======


@pytest.mark.parametrize(("text", "kind", "pred", "subject"), [
    # The one who acts is a *ng* phrase (Schachter & Otanes §6.8, Zamar §5.3.3)
    ("Umalis siya pagdating niya.", "TEMP_WHEN", "DATING <SUBJ>", "GEN"),
    ("Umalis si Ben pagdating ni Ana.", "TEMP_WHEN", "DATING <SUBJ>", "ana"),
    ("Aalis kami pagdating ng bata.", "TEMP_WHEN", "DATING <SUBJ>", "bata"),
    ("Umalis si Ben pag-uwi ni Ana.", "TEMP_WHEN", "UWI <SUBJ>", "ana"),
    ("Pag-alis ni Ana, umiyak si Ben.", "TEMP_WHEN", "ALIS <SUBJ>", "ana"),
    ("Pagkagising ko, umalis siya.", "TEMP_AFTER", "GISING <SUBJ>", "GEN"),
    ("Umiyak si Ben pagkaalis ni Ana.", "TEMP_AFTER", "ALIS <SUBJ>", "ana"),
    ("Pagkagradweyt ng ate ko, pumunta siya sa Amerika.", "TEMP_AFTER",
     "GRADWEYT <SUBJ>", "ate"),
    ("Paglipas ng tatlong araw, umalis siya.", "TEMP_WHEN", "LIPAS <SUBJ>",
     "araw"),
    ("Umalis siya pagkaraan ng tatlong araw.", "TEMP_AFTER", "DAAN <SUBJ>",
     "araw"),
    ("Nakatulog ang tatay pagsisimula ng opera.", "TEMP_WHEN",
     "SIMULA <SUBJ>", "opera"),
    # A transitive verb without its object
    ("Pagkakain nila, nanood sila ng sine.", "TEMP_AFTER", "EAT <SUBJ>",
     "GEN"),
    ("Pagkaluto ni Maria, dumating ang kaibigan niya.", "TEMP_AFTER",
     "LUTO <SUBJ>", "maria"),
])
def test_gerund_clause(text: str, kind: str, pred: str, subject: str) -> None:
    clause = _clause(best(text))
    assert clause.feats["SUBORD_TYPE"] == kind
    assert clause.feats["PRED"] == pred
    assert word_at(clause, "SUBJ") == subject


@pytest.mark.parametrize(("text", "subject", "thing"), [
    ("Pagkakain natin ng tanghalian, manonood tayo ng sine.", "GEN",
     "tanghalian"),
    ("Pagkalinis ni Maria ng kuwarto niya, naligo siya.", "maria", "kuwarto"),
    ("Pagkakain ng tanghalian ng bata, umalis siya.", "bata", "tanghalian"),
])
def test_gerund_with_an_object(text: str, subject: str, thing: str) -> None:
    clause = _clause(best(text))
    assert word_at(clause, "SUBJ") == subject
    assert word_at(clause, "OBJ") == thing


def test_we_and_my_friends_eat() -> None:
    """The friends belong to *namin*, as in *kami ng mga kaibigan ko*. They
    aren't eaten."""
    for f in readings("Pagkakain namin ng mga kaibigan ko, umalis kami."):
        clause = _clause(f)
        assert "OBJ" not in clause.feats
        assert word_at(clause, "SUBJ", "POSS") == "kaibigan"


def test_place_after_a_gerund() -> None:
    clause = _clause(best("Pagdating mo sa kanto, lumiko ka sa kanan."))
    assert word_at(only(clause, "ADJUNCT")) == "kanto"


def test_no_rule_is_there_twice() -> None:
    rules: list[Rule] = []
    time_clauses.register_rules(rules)
    keys = [(r.lhs, *r.rhs, *r.equations) for r in rules]
    assert len(keys) == len(set(keys))


def test_gerund_clause_before_ay() -> None:
    """Schachter & Otanes §7.2, Kroeger 1991 §3.3."""
    f = best("Pagdating ko sa Pilipinas ay nagpunta ako sa Baguio.")
    assert sub(f, "TOPIC") is _clause(f)


@pytest.mark.parametrize(("text", "kind"), [
    ("Aalis ako pagdating na pagdating nila.", "TEMP_WHEN"),
    ("Pagkagising na pagkagising ko, umalis siya.", "TEMP_AFTER"),
])
def test_as_soon_as(text: str, kind: str) -> None:
    clause = _clause(best(text))
    assert clause.feats["SUBORD_TYPE"] == kind
    assert clause.feats["SUBORD_VARIANT"] == "IMMEDIATE"
    assert word_at(clause, "SUBJ") == "GEN"


def test_as_soon_as_needs_the_same_word() -> None:
    assert not readings("Aalis ako pagdating na pagkagising nila.")


@pytest.mark.parametrize("text", [
    "Umalis siya pagkakain ng isda.", "Pagkakain ng isda, umalis siya.",
    "Umalis siya pagkatapos kumain ng isda.",
])
def test_things_do_not_act(text: str) -> None:
    """The fish doesn't eat. Who does isn't in the clause."""
    for f in readings(text):
        assert word_at(_clause(f), "SUBJ") != "isda"


def test_gerund_after_ang_is_a_noun() -> None:
    f = best("Nakita ko ang pagdating ni Ana.")
    assert word_at(f, "SUBJ") == "dating"
    assert word_at(f, "SUBJ", "POSS") == "ana"
    assert "ADJUNCT" not in f.feats


# === pagkatapos, matapos "after" + a verb ==================================


@pytest.mark.parametrize(("text", "pred", "subject"), [
    # After *pagkatapos* the actor of an actor-voice verb is a *ng* phrase,
    # after *matapos* an *ang* phrase (Schachter & Otanes §6.15)
    ("Pagkatapos kumain ni Ana, umalis siya.", "EAT <SUBJ>", "ana"),
    ("Umalis siya pagkatapos kumain ni Ana.", "EAT <SUBJ>", "ana"),
    ("Umalis siya pagkatapos na kumain ni Ana.", "EAT <SUBJ>", "ana"),
    ("Pagkatapos magtalumpati niya, kumanta kami.", "TALUMPATI <SUBJ>", "GEN"),
    ("Pagkatapos niyang magtalumpati, kumanta kami.", "TALUMPATI <SUBJ>",
     "GEN"),
    ("Umalis siya pagkatapos kong kumain.", "EAT <SUBJ>", "GEN"),
    ("Matapos magtalumpati si Ana, kumanta kami.", "TALUMPATI <SUBJ>", "ana"),
    ("Matapos na magtalumpati siya, kumanta kami.", "TALUMPATI <SUBJ>", "NOM"),
    ("Matapos siyang magtalumpati, kumanta kami.", "TALUMPATI <SUBJ>", "NOM"),
])
def test_after_actor_voice(text: str, pred: str, subject: str) -> None:
    clause = _clause(best(text))
    assert clause.feats["SUBORD_TYPE"] == "TEMP_AFTER"
    assert clause.feats["PRED"] == pred
    assert word_at(clause, "SUBJ") == subject


@pytest.mark.parametrize(("text", "subject"), [
    ("Aalis kami pagkatapos kumain ng hapunan ng mga bata.", "bata"),
    ("Aalis kami pagkatapos kumain ng mga bata ng hapunan.", "bata"),
    ("Aalis kami pagkatapos kumain ni Ana ng hapunan.", "ana"),
    ("Aalis kami pagkatapos niyang kumain ng hapunan.", "GEN"),
    ("Aalis kami matapos kumain ng hapunan ang mga bata.", "bata"),
])
def test_after_actor_voice_with_an_object(text: str, subject: str) -> None:
    clause = _clause(best(text))
    assert word_at(clause, "SUBJ") == subject
    assert word_at(clause, "OBJ") == "hapunan"


@pytest.mark.parametrize("text", [
    "Pagkatapos mong kainin ang isda, umalis ka.",
    "Pagkatapos kainin mo ang isda, umalis ka.",
    "Umalis ka pagkatapos mong kainin ang isda.",
    "Umalis ka pagkatapos na kainin mo ang isda.",
    "Matapos mong kainin ang isda, umalis ka.",
    "Umalis ka matapos kainin mo ang isda.",
])
def test_after_object_voice(text: str) -> None:
    clause = _clause(best(text))
    assert clause.feats["SUBORD_TYPE"] == "TEMP_AFTER"
    assert clause.feats["PRED"] == "EAT <SUBJ, OBJ-AGENT>"
    assert word_at(clause, "SUBJ") == "isda"
    assert word_at(clause, "OBJ-AGENT") == "GEN"


@pytest.mark.parametrize("text", [
    "Matapos ko siyang tinulungan, umalis siya.",
    "Matapos siyang tinulungan ko, umalis siya.",
    "Pagkatapos ko siyang tinulungan, umalis siya.",
])
def test_after_a_verb_with_two_pronouns(text: str) -> None:
    clause = _clause(best(text))
    assert clause.feats["ASPECT"] == "PFV"
    assert word_at(clause, "SUBJ") == "NOM"
    assert word_at(clause, "OBJ-AGENT") == "GEN"


@pytest.mark.parametrize("text", [
    "Umalis siya pagkatapos kumakain ni Ana.",
    "Umalis siya pagkatapos niyang kakain.",
    "Umalis siya matapos kumakain si Ana.",
    "Umalis siya matapos kumain ni Ana.",
])
def test_not_after_an_action_still_to_come(text: str) -> None:
    """Only basic and completed verbs (Schachter & Otanes §6.15)."""
    assert not readings(text)


# === pagkatapos ng klase "after class" =====================================


def test_before_a_noun() -> None:
    phrase = only(best("Umalis siya bago ang klase."), "ADJUNCT")
    assert phrase.feats["PREP_TYPE"] == "BEFORE"
    assert word_at(phrase, "OBJ") == "klase"


@pytest.mark.parametrize(("text", "word", "noun"), [
    ("Umalis siya pagkatapos ng klase.", "pagkatapos", "klase"),
    ("Pagkatapos ng klase, umalis siya.", "pagkatapos", "klase"),
    ("Pagkatapos ng klase ay umalis siya.", "pagkatapos", "klase"),
    ("Umalis siya matapos ang klase.", "matapos", "klase"),
    ("Matapos ang klase, umalis siya.", "matapos", "klase"),
])
def test_after_a_noun(text: str, word: str, noun: str) -> None:
    f = best(text)
    [phrase] = [
        m for name in ("ADJUNCT", "ADJ") if name in f.feats
        for m in [only(f, name)]
    ]
    assert phrase.feats["LEMMA"] == word
    assert phrase.feats["PREP_TYPE"] == "AFTER"
    assert word_at(phrase, "OBJ") == noun


def test_right_after() -> None:
    phrase = only(
        best("Pagkatapos na pagkatapos ng klase, umalis siya."), "ADJ"
    )
    assert phrase.feats["SUBORD_VARIANT"] == "IMMEDIATE"
    assert word_at(phrase, "OBJ") == "klase"


def test_after_that() -> None:
    phrase = only(best("Pagkatapos noon, umalis siya."), "ADJ")
    assert sub(phrase, "OBJ").feats["DEIXIS"] == "DIST"


# === pagkatapos "then" =====================================================


def _then(f: FStructure) -> str:
    [word] = [
        m for m in f.feats["ADJUNCT"]  # type: ignore[union-attr]
        if isinstance(m, FStructure) and m.feats.get("DISCOURSE") == "THEN"
    ]
    return str(word.feats["LEMMA"])


@pytest.mark.parametrize(("text", "word"), [
    ("Pagkatapos, aalis kami.", "pagkatapos"),
    ("Pagkatapos ay umalis siya.", "pagkatapos"),
    ("Aalis kami pagkatapos.", "pagkatapos"),
    ("Tapos, aalis kami.", "tapos"),
])
def test_then(text: str, word: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "ALIS <SUBJ>"
    assert _then(f) == word


@pytest.mark.parametrize(("text", "word"), [
    ("Kakain kami, pagkatapos, aalis kami.", "pagkatapos"),
    ("Kakain kami, pagkatapos aalis kami.", "pagkatapos"),
    ("Kakain kami pagkatapos, aalis kami.", "pagkatapos"),
    ("Kakain kami at pagkatapos, aalis kami.", "pagkatapos"),
    ("Kakain kami, at pagkatapos ay aalis kami.", "pagkatapos"),
    ("Kakain kami, tapos aalis kami.", "tapos"),
    ("Kakain kami, tapos, aalis kami.", "tapos"),
])
def test_one_thing_and_then_another(text: str, word: str) -> None:
    f = best(text)
    assert f.feats["COORD"] == "AND"
    clauses = f.feats["CONJUNCTS"]
    assert isinstance(clauses, frozenset)
    first, second = sorted(
        (c for c in clauses if isinstance(c, FStructure)),
        key=lambda c: "ADJUNCT" in c.feats,
    )
    assert first.feats["PRED"] == "EAT <SUBJ>"
    assert second.feats["PRED"] == "ALIS <SUBJ>"
    assert _then(second) == word


@pytest.mark.parametrize("text", [
    "Kumain na ako, tapos umalis siya.",
    "Kumain na ako, pagkatapos, umalis siya.",
    "Kumain na ako at pagkatapos, umalis siya.",
])
def test_particles_stay_in_the_first_clause(text: str) -> None:
    f = best(text)
    assert "ADJ" not in f.feats
    clauses = f.feats["CONJUNCTS"]
    assert isinstance(clauses, frozenset)
    assert {
        c.feats["PRED"]: "ADJ" in c.feats
        for c in clauses if isinstance(c, FStructure)
    } == {"EAT <SUBJ>": True, "ALIS <SUBJ>": False}


def test_particle_in_the_second_clause() -> None:
    f = best("Kumain ako, tapos umalis na siya.")
    assert "ADJ" not in f.feats
    [second] = [
        c for c in f.feats["CONJUNCTS"]  # type: ignore[union-attr]
        if isinstance(c, FStructure) and "ADJ" in c.feats
    ]
    assert second.feats["PRED"] == "ALIS <SUBJ>"


def test_then_do_this() -> None:
    """The second clause is a command, and not "after you fry them"."""
    f = best("Tuyuin mo ang karne, pagkatapos iprito mo na ang mga ito.")
    assert "SUBORD_TYPE" not in str(f)
    assert f.feats["COORD"] == "AND"
    assert "ADJ" not in f.feats


def test_then_after_and() -> None:
    """The onions belong to the first clause."""
    f = best("Igisa mo ang bawang at sibuyas, tapos ihalo mo na ang baboy.")
    clauses = f.feats["CONJUNCTS"]
    assert isinstance(clauses, frozenset)
    [first] = [
        c for c in clauses
        if isinstance(c, FStructure) and "ADJUNCT" not in c.feats
    ]
    assert sub(first, "SUBJ").feats["COORD"] == "AND"


@pytest.mark.parametrize(("text", "function"), [
    ("Pagkatapos, ilagay mo ang gata at iba pang sili.", "SUBJ"),
    ("Kumakain sila ng balut at iba pang kakanin.", "OBJ"),
    ("Ihalo mo ang baboy at kaunting sili.", "SUBJ"),
])
def test_and_other_things(text: str, function: str) -> None:
    """Not a second clause, "and there are other peppers"."""
    f = best(text)
    assert "CONJUNCTS" not in f.feats
    assert sub(f, function).feats["COORD"] == "AND"


# === malamang na "probably" ================================================


@pytest.mark.parametrize("text", [
    "Malamang na umalis siya.",
    "Malamang na umalis siya pagdating mo.",
    "Malamang na nakaalis na ako pagdating mo.",
])
def test_probably(text: str) -> None:
    f = best(text)
    assert str(f.feats["PRED"]).startswith("ALIS")
    [word] = [
        m for m in f.feats["ADJUNCT"]  # type: ignore[union-attr]
        if isinstance(m, FStructure) and "EPISTEMIC" in m.feats
    ]
    assert word.feats["LEMMA"] == "malamang"
