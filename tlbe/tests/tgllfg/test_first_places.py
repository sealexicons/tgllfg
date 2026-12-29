# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A place, a person or a reason before the clause (#334): *Dito ka kumain*,
*Sa bahay siya pupunta*, *Dahil sa iyo ako nahuli* and *Dito ay mainit*.

Without a comma or *ay*, it is the focus, like a time (Schachter & Otanes 1972
§7.2 (3); Kroeger 1991 ch. 2 §4.1.3 and ch. 5 §4.3.1).
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import (
    best, only, readings, sub, subordinate_clause, word_at,
)

_KUMAIN, _BUMILI = "EAT <SUBJ>", "BUY <SUBJ>"
_PUMUNTA, _NAKATIRA = "PUNTA <SUBJ>", "TIRA <SUBJ>"


def _name(place: FStructure) -> str:
    """The word for a place or person, which is the ``OBJ`` of *para* and its
    kind. For *dito* the deixis, and for *sa akin* "PRO"."""
    if not place.feats.keys().isdisjoint(("PREP_TYPE", "TIME_FRAME")):
        place = sub(place, "OBJ")
    return str(
        place.feats.get("LEMMA") or place.feats.get("DEIXIS") or "PRO"
    )


def _adjuncts(clause: FStructure) -> set[FStructure]:
    members = clause.feats["ADJUNCT"]
    assert isinstance(members, frozenset)
    return {m for m in members if isinstance(m, FStructure)}


def _assert_focus(clause: FStructure, place: str) -> None:
    focus = sub(clause, "FOCUS")
    assert _name(focus) == place
    assert focus in _adjuncts(clause)
    assert "TOPIC" not in clause.feats


# === Without a comma or *ay* ===============================================


@pytest.mark.parametrize(("text", "place", "pred", "subject"), [
    # Schachter & Otanes 1972 §7.2, Kroeger 1991 ch. 5 (31)
    ("Dito magtatayo ng bahay si Juan.", "PROX", "TAYO <SUBJ, OBJ>", "juan"),
    ("Dito siya magtatayo ng bahay.", "PROX", "TAYO <SUBJ, OBJ>", "NOM"),
    ("Dito ka kumain.", "PROX", _KUMAIN, "NOM"),
    ("Dito ka na matulog.", "PROX", "TULOG <SUBJ>", "NOM"),
    ("Dito na siya nakatira.", "PROX", _NAKATIRA, "NOM"),
    ("Dito na nakatira si Ana.", "PROX", _NAKATIRA, "ana"),
    ("Dito sa Maynila siya nakatira.", "PROX", _NAKATIRA, "NOM"),
    ("Sa Maynila bumili si Juan.", "maynila", _BUMILI, "juan"),
    ("Sa bahay siya pupunta.", "bahay", _PUMUNTA, "NOM"),
    ("Sa bahay ba siya kumain?", "bahay", _KUMAIN, "NOM"),
    ("Sa bahay na siya kakain.", "bahay", _KUMAIN, "NOM"),
    ("Sa bahay ni Maria siya kumain.", "bahay", _KUMAIN, "NOM"),
    ("Sa bahay ko siya kumain.", "bahay", _KUMAIN, "NOM"),
    ("Sa mga probinsya sila pupunta.", "probinsiya", _PUMUNTA, "NOM"),
    # Schachter & Otanes 1972
    ("Sa maliit na bahay sa probinsya siya pupunta.", "bahay", _PUMUNTA,
     "NOM"),
    ("Sa gitna mismo ng siyudad siya nakatira.", "gitna", _NAKATIRA, "NOM"),
    ("Sa kantong ito umaalis ang bus.", "kanto", "ALIS <SUBJ>", "bus"),
    ("Sa kantong ito siya umaalis.", "kanto", "ALIS <SUBJ>", "NOM"),
    ("Sa ibaba siya natulog.", "baba", "TULOG <SUBJ>", "NOM"),
    ("Kina Ana siya pumunta.", "ana", _PUMUNTA, "NOM"),
    ("Kay Maria siya sumulat.", "maria", "WRITE <SUBJ>", "NOM"),
    ("Dahil sa iyo ako nahuli.", "PRO", "HULI <SUBJ>", "NOM"),
    ("Mula sa Maynila siya dumating.", "maynila", "DATING <SUBJ>", "NOM"),
])
def test_place_and_verb(text: str, place: str, pred: str, subject: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert word_at(clause, "SUBJ") == subject
    _assert_focus(clause, place)


@pytest.mark.parametrize(("text", "place"), [
    # Schachter & Otanes 1972 §7.2, Kroeger 1991 ch. 2 (44)
    ("Sa akin nila ibinigay ang premyo.", "PRO"),
    ("Para kay Pedro ko binili ang laruan.", "pedro"),
    ("Kay Maria ko ibinigay ang libro.", "maria"),
    ("Sa mesa mo ilagay ang libro.", "mesa"),
    ("Sa ibabaw ng kama mo ilagay ang mga damit.", "ibabaw"),
    ("Dito ko ito inilagay.", "PROX"),
    ("Sa mesa ko ito inilagay.", "mesa"),
])
def test_pronoun_that_acts(text: str, place: str) -> None:
    """*Ko* and *mo* behind the place are who acts, and don't own it."""
    clause = best(text)
    _assert_focus(clause, place)
    assert word_at(clause, "OBJ-AGENT") == "GEN"
    focus = sub(clause, "FOCUS")
    owned = sub(focus, "OBJ") if "PREP_TYPE" in focus.feats else focus
    assert owned.feats.get("POSS") is not sub(clause, "OBJ-AGENT")
    assert "POSS" not in owned.feats or word_at(owned, "POSS") == "kama"


@pytest.mark.parametrize("text", [
    "Sa bahay ko kumain si Ana.", "Sa bahay ko kinain ng bata ang isda.",
    "Sa tingin ko umalis si Ana.", "Sa tingin ko kinain iyon.",
    "Sa palagay ko kinain iyon.",
])
def test_pronoun_that_owns(text: str) -> None:
    clause = best(text)
    assert word_at(clause, "FOCUS", "POSS") == "GEN"


def test_who_sees() -> None:
    clause = best("Sa bahay ko siya nakita.")
    assert word_at(clause, "OBJ") == "GEN"
    assert "POSS" not in sub(clause, "FOCUS").feats


def test_place_in_a_reported_clause() -> None:
    clause = sub(best("Sinabi niya na dito siya nakatira."), "SUBJ")
    assert clause.feats["PRED"] == _NAKATIRA
    assert word_at(clause, "SUBJ") == "NOM"
    _assert_focus(clause, "PROX")


def test_who_acts_in_a_question() -> None:
    clause = best("Para kay Pedro ba binili ng Nanay ang laruan?")
    assert clause.feats["Q_TYPE"] == "YES_NO"
    assert word_at(clause, "OBJ-AGENT") == "nanay"
    _assert_focus(clause, "pedro")


def test_place_in_two_parts() -> None:
    """*Dito* and *doon* can have the pronoun behind them, and then the rest of
    the place."""
    clause = best("Doon ka na sa amin maghapunan.")
    assert clause.feats["PRED"] == "HAPUNAN <SUBJ>"
    assert word_at(clause, "SUBJ") == "NOM"
    _assert_focus(clause, "DIST")
    assert _adjuncts(sub(clause, "FOCUS"))


@pytest.mark.parametrize(("text", "pred"), [
    ("Bakit sa Pilipinas nanggaling si Ana?", "GALING <SUBJ>"),
    ("Bakit sa Maynila siya nakatira?", _NAKATIRA),
])
def test_after_bakit(text: str, pred: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert clause.feats["WH_LEMMA"] == "bakit"
    assert "CASE" in sub(clause, "FOCUS").feats


@pytest.mark.parametrize(("text", "place", "pred"), [
    ("Sa opisina siya amo.", "opisina", "BE-N <SUBJ>"),
    ("Sa opisina amo si Juan.", "opisina", "BE-N <SUBJ>"),
    ("Dito siya masaya.", "PROX", "ADJ <SUBJ>"),
    ("Dito masaya siya.", "PROX", "ADJ <SUBJ>"),
    ("Sa Maynila siya masaya.", "maynila", "ADJ <SUBJ>"),
    ("Sa bahay hindi siya masaya.", "bahay", "ADJ <SUBJ>"),
    ("Sa bahay may pagkain ako.", "bahay", "EXIST <SUBJ>"),
])
def test_place_and_clause_without_a_verb(
    text: str, place: str, pred: str
) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    _assert_focus(clause, place)


@pytest.mark.parametrize("text", [
    "Dito ako.", "Dito ang bahay ko.", "Sa bahay siya.", "Sa bahay si Ana.",
    "Sa akin ang libro.", "Mula sa Maynila siya.", "Para sa bata ang libro.",
])
def test_place_that_is_the_predicate(text: str) -> None:
    for clause in readings(text):
        assert "FOCUS" not in clause.feats
    assert readings(text)


@pytest.mark.parametrize("text", [
    "Sa bahay siya ni Maria kumain.", "Sa siya bahay kumain.",
    "Kay siya Maria sumulat.",
    # Kroeger 1991 ch. 2 (45) and (49): no *ang* or *ng* phrase
    "Si Pedro ko binigyan ng laruan.", "Ng isda siya kumain.",
    "Ni Pedro ako binigyan ng pera.",
    # Schachter & Otanes 1972 §7.2: nor "about"
    "Tungkol sa bata siya sumulat.",
])
def test_rejected(text: str) -> None:
    assert readings(text) == []


# === Questions about a place or person ======================================


@pytest.mark.parametrize(("text", "word"), [
    # Schachter & Otanes 1972 §7.4
    ("Sa ano mo ibabalot ang regalo?", "ano"),
    ("Sa kanino mo ibinigay ang libro?", "kanino"),
    ("Para kanino mo binili ang laruan?", "kanino"),
])
def test_question_about_the_place(text: str, word: str) -> None:
    clause = best(text)
    assert clause.feats["Q_TYPE"] == "WH"
    assert clause.feats["WH_LEMMA"] == word
    assert word_at(clause, "OBJ-AGENT") == "GEN"


@pytest.mark.parametrize(("text", "word"), [
    ("Sa aling bahay ka pupunta?", "alin"),
    ("Sa anong bahay ka pupunta?", "ano"),
])
def test_question_about_which_place(text: str, word: str) -> None:
    for clause in readings(text):
        assert clause.feats["Q_TYPE"] == "WH"
        assert clause.feats["WH_LEMMA"] == word
        assert _name(only(clause, "ADJUNCT")) == "bahay"
    assert readings(text)


# === *Hindi* ===============================================================


@pytest.mark.parametrize(("text", "place"), [
    # after Kroeger 1991 ch. 5 (39c)
    ("Hindi sa opisina siya nakikita ng bata.", "opisina"),
    # Ramos & Cena 1990, Schachter & Otanes 1972
    ("Hindi sa Ala Moana bumili si David ng motorsiklo.", "ala moana"),
    ("Hindi para kay Nora bumili si David ng motorsiklo.", "nora"),
    ("Hindi doon pumunta si Juan.", "DIST"),
    ("Hindi kay Maria siya sumulat.", "maria"),
])
def test_hindi_denies_the_place(text: str, place: str) -> None:
    clause = best(text)
    _assert_focus(clause, place)
    assert sub(clause, "FOCUS").feats["POLARITY"] == "NEG"
    assert all("POLARITY" not in clause.feats for clause in readings(text))


@pytest.mark.parametrize("text", [
    "Sa opisina siya hindi nakikita ng bata.",
    "Doon hindi pumunta si Juan.",
])
def test_hindi_after_the_place(text: str) -> None:
    clause = best(text)
    assert clause.feats["POLARITY"] == "NEG"
    assert "POLARITY" not in sub(clause, "FOCUS").feats


def test_hindi_place_and_weather() -> None:
    """*Dito* is what is denied here too."""
    [clause] = readings("Hindi dito mainit.")
    assert clause.feats["ADJ_LEMMA"] == "init"
    assert sub(clause, "FOCUS").feats["POLARITY"] == "NEG"
    assert "POLARITY" not in clause.feats


# === Adjectives without a subject ==========================================


@pytest.mark.parametrize(("text", "place", "function"), [
    ("Dito mainit.", "PROX", "FOCUS"),
    ("Dito ay mainit.", "PROX", "TOPIC"),
    ("Dito, mainit.", "PROX", "TOPIC"),
    ("Sa Maynila ay mainit.", "maynila", "TOPIC"),
    ("Sa Maynila ay hindi mainit.", "maynila", "TOPIC"),
    ("Sa Maynila mas mainit.", "maynila", "FOCUS"),
])
def test_weather_after_the_place(text: str, place: str, function: str) -> None:
    [clause] = readings(text)
    assert clause.feats["ADJ_LEMMA"] == "init"
    assert clause.feats["IMPERSONAL"] is True
    assert sub(clause, "SUBJ").feats == {"PRED": "PRO"}
    assert _name(sub(clause, function)) == place
    assert ("POLARITY" in clause.feats) == ("hindi" in text)


# === With a comma or *ay* ==================================================


@pytest.mark.parametrize(("text", "place", "pred"), [
    ("Sa bahay, malungkot ka.", "bahay", "ADJ <SUBJ>"),
    ("Sa bahay ay malungkot siya.", "bahay", "ADJ <SUBJ>"),
    ("Sa bahay ni Ana, malungkot ako.", "bahay", "ADJ <SUBJ>"),
    ("Dito, masaya ako.", "PROX", "ADJ <SUBJ>"),
    ("Dito sa Maynila, masaya ako.", "PROX", "ADJ <SUBJ>"),
    ("Sa dulo ng hakbang, hindi ka nag-iisa.", "dulo", "ADJ <SUBJ>"),
])
def test_pronoun_in_the_clause_after_the_place(
    text: str, place: str, pred: str
) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert word_at(clause, "SUBJ") == "NOM"
    assert _name(sub(clause, "TOPIC")) == place


@pytest.mark.parametrize(("text", "topic", "focus"), [
    ("Kahapon, sa Maynila siya kumain.", "kahapon", "maynila"),
    ("Kahapon ay sa Maynila kumain si Ana.", "kahapon", "maynila"),
    ("Noong Lunes, dito siya kumain.", "lunes", "PROX"),
    ("Sa Sabado, sa bahay ako kakain.", "sabado", "bahay"),
    ("Halika, doon ka na sa amin maghapunan.", "halika", "DIST"),
])
def test_topic_and_focus(text: str, topic: str, focus: str) -> None:
    """Schachter & Otanes 1972 §7.2: both may come before one clause."""
    clause = best(text)
    assert _name(sub(clause, "TOPIC")) == topic
    assert _name(sub(clause, "FOCUS")) == focus
    assert sub(clause, "FOCUS") in _adjuncts(clause)


# === In a clause without its subject =======================================


@pytest.mark.parametrize(("text", "topic", "focus"), [
    # Schachter & Otanes 1972 §7.2
    ("Kami'y dito kakain.", "NOM", "PROX"),
    ("Kami, dito kakain.", "NOM", "PROX"),
    ("Ang bata ay sa bahay kumain.", "bata", "bahay"),
    ("Ang bata ay kahapon kumain.", "bata", "kahapon"),
])
def test_focus_after_the_subject(text: str, topic: str, focus: str) -> None:
    clause = best(text)
    assert word_at(clause, "TOPIC") == topic
    assert sub(clause, "TOPIC") is sub(clause, "SUBJ")
    assert _name(sub(clause, "FOCUS")) == focus


def test_hindi_after_the_subject() -> None:
    [clause] = readings("Ang bata ay hindi dito kumain.")
    assert sub(clause, "FOCUS").feats["POLARITY"] == "NEG"
    assert "POLARITY" not in clause.feats


@pytest.mark.parametrize(("text", "focus"), [
    ("Sino ang dito nakatira?", "PROX"),
    ("Sino ang kahapon dumating?", "kahapon"),
    ("Kumain ang batang dito nakatira.", "PROX"),
    ("Kumain ang batang sa Maynila nakatira.", "maynila"),
])
def test_focus_in_a_relative_clause(text: str, focus: str) -> None:
    clause = only(sub(best(text), "SUBJ"), "ADJ")
    assert _name(sub(clause, "FOCUS")) == focus


@pytest.mark.parametrize("text", [
    "Doon ka na sa amin maghapunan.", "Akin ibinigay ang libro.",
])
def test_pronoun_without_sa_is_no_place(text: str) -> None:
    for clause in readings(text):
        assert "MARKER" in sub(clause, "FOCUS").feats or (
            "DEIXIS" in sub(clause, "FOCUS").feats
        )


@pytest.mark.parametrize("text", [
    "Dahil siya sa ulan umalis.", "Para ko sa iyo binili ito.",
    "Mula ako sa Maynila umuwi.",
])
def test_no_pronoun_behind_a_preposition(text: str) -> None:
    assert readings(text) == []


@pytest.mark.parametrize(("text", "kind"), [
    ("Umalis ako dahil siya sa Maynila nakatira.", "REAS"),
    ("Bago siya sa Maynila pumunta, kumain siya.", "TEMP_BEFORE"),
])
def test_pronoun_behind_a_word_that_opens_a_clause(text: str, kind: str) -> None:
    """*Dahil* and *bago* are also conjunctions."""
    clause = subordinate_clause(best(text))
    assert clause.feats["SUBORD_TYPE"] == kind
    assert word_at(clause, "FOCUS") == "maynila"


@pytest.mark.parametrize("text", [
    "Mula siya sa Maynila.", "Galing siya sa Maynila kahapon.",
    "Mula ba siya sa Maynila?",
])
def test_pronoun_behind_a_preposition_that_is_the_predicate(text: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "BE-PP <SUBJ>"
    assert word_at(clause, "SUBJ") == "NOM"


@pytest.mark.parametrize("text", [
    "Bukas ng gabi, aalis siya.", "Dito sa Maynila, kumain siya.",
])
def test_first_phrase_is_not_split(text: str) -> None:
    for clause in readings(text):
        assert "FOCUS" not in clause.feats
    assert readings(text)


@pytest.mark.parametrize(("text", "place"), [
    ("Aalis siya sa darating na Lunes.", "lunes"),
    ("Sa darating na Lunes siya aalis.", "lunes"),
    ("Aalis siya sa susunod na buwan.", "buwan"),
])
def test_na_before_the_noun(text: str, place: str) -> None:
    """*Na* is not "already" there."""
    clause = best(text)
    assert clause.feats["PRED"] == "ALIS <SUBJ>"
    assert "ADJ" not in clause.feats
    assert _name(only(clause, "ADJUNCT")) == place


@pytest.mark.parametrize("text", [
    "Sa tingin ba ninyo umalis si Ana?", "Sa tingin ba ninyo, umalis si Ana?",
    "Sa bahay ba ninyo natulog si Ana?",
])
def test_owner_behind_a_particle(text: str) -> None:
    for clause in readings(text):
        assert word_at(only(clause, "ADJUNCT"), "POSS") == "GEN"
    assert readings(text)


def test_place_is_the_predicate_before_a_time() -> None:
    clause = best("Sa bahay ka lang ba ngayong gabi?")
    assert clause.feats["PRED"] == "BE-LOC <SUBJ>"
