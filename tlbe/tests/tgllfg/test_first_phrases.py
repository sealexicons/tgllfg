# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A time before the clause (#334): *Kahapon siya kumain*, *Kahapon, kumain
siya* and *Kahapon ay kumain siya*.

Without a comma or *ay*, the time is the focus (Schachter & Otanes 1972 §7.2,
"emphatic inversion"; Kroeger 1991 §4.3.1, "Adjunct Fronting").
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, members, readings, sub, word_at


def _name(time: FStructure) -> str:
    """The word for a time, which is the ``OBJ`` of *noong* and *tuwing*."""
    if "TIME_FRAME" in time.feats:
        time = sub(time, "OBJ")
    return str(time.feats.get("LEMMA") or time.feats.get("TIME_VALUE"))


def _adjuncts(clause: FStructure, name: str = "ADJUNCT") -> set[FStructure]:
    members = clause.feats.get(name, frozenset())
    assert isinstance(members, frozenset)
    return {m for m in members if isinstance(m, FStructure)}


def _assert_focus(clause: FStructure, time: str) -> None:
    focus = sub(clause, "FOCUS")
    assert _name(focus) == time
    assert focus in _adjuncts(clause)
    assert "TOPIC" not in clause.feats


# === Without a comma or *ay* ===============================================


@pytest.mark.parametrize(("text", "time", "pred", "subject"), [
    ("Kahapon kumain ang bata.", "kahapon", "EAT <SUBJ>", "bata"),
    ("Kahapon mabilis na kumain ang bata.", "kahapon", "EAT <SUBJ>", "bata"),
    ("Bukas ng gabi siya aalis.", "bukas", "ALIS <SUBJ>", "NOM"),
    ("Taun-taon nagbabakasyon kami sa Pilipinas.", "taun-taon",
     "BAKASYON <SUBJ>", "NOM"),
    ("Araw-araw siya kumakain.", "araw-araw", "EAT <SUBJ>", "NOM"),
    ("Sa Sabado kumakain si Myrna.", "sabado", "EAT <SUBJ>", "myrna"),
    ("Sa Sabado siya kakain.", "sabado", "EAT <SUBJ>", "NOM"),
    ("Sa Hunyo aalis si Ana.", "hunyo", "ALIS <SUBJ>", "ana"),
    ("Sa Pasko ako aalis.", "pasko", "ALIS <SUBJ>", "NOM"),
    ("Sa isang buwan siya aalis.", "buwan", "ALIS <SUBJ>", "NOM"),
    ("Sa katapusan ng buwan ako aalis.", "katapusan", "ALIS <SUBJ>", "NOM"),
    ("Sa araw na ito siya aalis.", "araw", "ALIS <SUBJ>", "NOM"),
    ("Sa panahong ito umaalis si Ana.", "panahon", "ALIS <SUBJ>", "ana"),
    ("Sa Lunes ng umaga siya aalis.", "lunes", "ALIS <SUBJ>", "NOM"),
    # Schachter & Otanes 1972 §7.2: a part of the day, without its *nang*
    ("Umaga siya kumain.", "umaga", "EAT <SUBJ>", "NOM"),
    ("Umaga aalis si Juan.", "umaga", "ALIS <SUBJ>", "juan"),
    ("Noong kaarawan ni Ana siya umalis.", "kaarawan", "ALIS <SUBJ>", "NOM"),
    ("Tuwing Lunes ako umaalis.", "lunes", "ALIS <SUBJ>", "NOM"),
])
def test_time_and_verb(text: str, time: str, pred: str, subject: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert word_at(clause, "SUBJ") == subject
    _assert_focus(clause, time)


def test_from_month_to_month() -> None:
    clause = best("Tuwing Hunyo hanggang Agosto ako umaalis.")
    months = sub(clause, "FOCUS", "OBJ")
    assert word_at(months, "RANGE_LO") == "hunyo"
    assert word_at(months, "RANGE_HI") == "agosto"
    assert word_at(clause, "SUBJ") == "NOM"


@pytest.mark.parametrize(("text", "time", "pred"), [
    ("Kahapon maganda ang bata.", "kahapon", "ADJ <SUBJ>"),
    ("Kahapon maganda siya.", "kahapon", "ADJ <SUBJ>"),
    ("Kahapon siya maganda.", "kahapon", "ADJ <SUBJ>"),
    ("Kahapon hindi siya maganda.", "kahapon", "ADJ <SUBJ>"),
    ("Kagabi wala siya sa bahay.", "kagabi", "BE-LOC <SUBJ>"),
    ("Kagabi siya wala sa bahay.", "kagabi", "BE-LOC <SUBJ>"),
    ("Kahapon ako nasa Maynila.", "kahapon", "LOC <SUBJ>"),
    ("Kahapon nasa Maynila ako.", "kahapon", "LOC <SUBJ>"),
    ("Noong Lunes ako nasa Maynila.", "lunes", "LOC <SUBJ>"),
    ("Kahapon nandito siya.", "kahapon", "LOC <SUBJ>"),
    ("Kahapon siya nandito.", "kahapon", "LOC <SUBJ>"),
    ("Ngayon estudyante ako.", "ngayon", "BE-N <SUBJ>"),
    ("Bukas may eksamen si Ana.", "bukas", "EXIST <SUBJ>"),
    # From Tatoeba
    ("Kahapon mayroon kaming eksamen.", "kahapon", "EXIST <SUBJ>"),
    ("Ngayon wala akong oras.", "ngayon", "EXIST <SUBJ>"),
    ("Sa ngayon wala akong oras.", "ngayon", "EXIST <SUBJ>"),
])
def test_time_and_clause_without_a_verb(
    text: str, time: str, pred: str
) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    _assert_focus(clause, time)


@pytest.mark.parametrize(("text", "pred"), [
    ("Alas otso ang miting.", "BE-N <SUBJ>"),
    ("Bukas ang miting.", "ADV <SUBJ>"),
    ("Tuwing Hunyo ang piyesta.", "BE-PP <SUBJ>"),
    ("Sa Sabado ang parada.", "BE-LOC <SUBJ>"),
])
def test_time_that_is_the_predicate(text: str, pred: str) -> None:
    for clause in readings(text):
        assert clause.feats["PRED"] == pred
        assert "FOCUS" not in clause.feats


def test_greeting_is_not_a_time() -> None:
    assert readings("Magandang hapon din naman kumusta ka na?") == []


# === Two times =============================================================


@pytest.mark.parametrize(("text", "first", "second"), [
    # Kroeger 1991 ch. 5 (22a)
    ("Bukas ng gabi nang alas otso siya aalis.", "bukas", "8"),
    ("Bukas ng gabi alas otso siya aalis.", "bukas", "alas"),
    ("Bukas nang alas otso aalis si Ana.", "bukas", "8"),
])
def test_two_times(text: str, first: str, second: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "ALIS <SUBJ>"
    _assert_focus(clause, first)
    assert {_name(t) for t in _adjuncts(clause)} == {first, second}


@pytest.mark.parametrize("text", [
    "Kahapon, alas otso, kumain ako.",
    "Kahapon, alas otso ng umaga, kumain ako.",
    "Kahapon ng umaga, alas otso, kumain ako.",
])
def test_two_times_with_commas(text: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "EAT <SUBJ>"
    assert {_name(t) for t in _adjuncts(clause)} == {"kahapon", "alas"}


@pytest.mark.parametrize("text", [
    # Kroeger 1991 ch. 5 (22b)
    "Bukas siya ng gabi nang alas otso aalis.",
    "Bukas siya ng gabi aalis.",
    "Kahapon siya ng umaga umalis.",
    "Bukas ako nang alas otso aalis.",
    "Noong siya Lunes umalis.",
    "Kagabi siya ng alas otso umalis.",
    "Sinabi ni Ana na kagabi siya ng alas otso umalis.",
    "Alas siya otso umalis.",
    "Alas ako otso ng umaga kakain.",
])
def test_no_pronoun_inside_a_time(text: str) -> None:
    assert readings(text) == []


def test_particle_inside_a_time() -> None:
    """Schachter & Otanes 1972 §7.2: only particles may stand there."""
    clause = best("Bukas daw ng gabi siya aalis.")
    assert word_at(clause, "FOCUS", "TIME_N") == "gabi"


# === With *ay*, a comma or *lang* ==========================================


@pytest.mark.parametrize(("text", "time", "pred"), [
    ("Kahapon ay nandito siya.", "kahapon", "LOC <SUBJ>"),
    ("Kaha-kahapon lang ay nandito siya.", "kahapon", "LOC <SUBJ>"),
    ("Kani-kanina lamang, masaya siya.", "kanina", "ADJ <SUBJ>"),
    ("Kanina, masaya siya.", "kanina", "ADJ <SUBJ>"),
    ("Kanina ay masaya siya.", "kanina", "ADJ <SUBJ>"),
    ("Kahapon, hindi ako masaya.", "kahapon", "ADJ <SUBJ>"),
    ("Noong Lunes ay masaya siya.", "lunes", "ADJ <SUBJ>"),
    ("Sa Sabado, nandito ako.", "sabado", "LOC <SUBJ>"),
    ("Dati, masaya siya.", "dati", "ADJ <SUBJ>"),
])
def test_pronoun_in_the_clause_after_the_time(
    text: str, time: str, pred: str
) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert word_at(clause, "SUBJ") == "NOM"
    assert _name(sub(clause, "TOPIC")) == time


@pytest.mark.parametrize("text", [
    "Sinabi niya na kahapon ay masaya siya.",
    "Sinabi niya na kahapon masaya siya.",
])
def test_time_in_a_reported_clause(text: str) -> None:
    clause = sub(best(text), "SUBJ")
    assert clause.feats["ADJ_LEMMA"] == "saya"
    assert word_at(clause, "SUBJ") == "NOM"


@pytest.mark.parametrize("text", [
    "Bukas, ang bata ay tatakbo.",
    "Sa dulo ng hakbang, ang bata ay tatakbo.",
    "Noong Lunes, ang bata ay tumakbo.",
    "Isang araw, ang bata ay tumakbo.",
    "Bukas ay ang bata ay tatakbo.",
])
def test_clause_with_its_own_topic(text: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "TAKBO <SUBJ>"
    assert word_at(clause, "TOPIC") == "bata"
    assert sub(clause, "TOPIC") is sub(clause, "SUBJ")
    assert _adjuncts(clause) or _adjuncts(clause, "ADJ")


@pytest.mark.parametrize("text", [
    # Schachter & Otanes 1972 §7.2
    "Bukas, kami'y magpapahinga.", "Bukas ay kami'y pupunta.",
])
def test_time_is_not_the_pronoun(text: str) -> None:
    for clause in readings(text):
        assert "DEIXIS_TIME" not in sub(clause, "SUBJ").feats
        assert sub(clause, "TOPIC") is sub(clause, "SUBJ")
    assert readings(text)


# === *Ito* =================================================================


@pytest.mark.parametrize(("text", "agent"), [
    ("Kahapon ito kinain ng bata.", "bata"),
    ("Kahapon ko ito kinain.", "GEN"),
    ("Hindi ito kinain ng bata.", "bata"),
    ("Hindi ko ito kinain.", "GEN"),
])
def test_ito_before_the_verb(text: str, agent: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "EAT <SUBJ, OBJ-AGENT>"
    assert sub(clause, "SUBJ").feats["DEIXIS"] == "PROX"
    assert word_at(clause, "OBJ-AGENT") == agent


@pytest.mark.parametrize(("text", "pred"), [
    ("Hindi ito maganda.", "ADJ <SUBJ>"),
    ("Hindi ito masyadong maganda.", "ADJ <SUBJ>"),
    ("Hindi ito aklat.", "BE-N <SUBJ>"),
    ("Hindi ito aklat ko.", "BE-N <SUBJ>"),
    ("Kahapon ito maganda.", "ADJ <SUBJ>"),
])
def test_ito_before_another_predicate(text: str, pred: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert sub(clause, "SUBJ").feats["DEIXIS"] == "PROX"


@pytest.mark.parametrize(("text", "owner"), [
    ("Hindi ito aklat ko.", "GEN"), ("Hindi ito aklat ni Ana.", "ana"),
    ("Hindi ito aklat ng mga bata.", "bata"),
])
def test_owner_after_ito(text: str, owner: str) -> None:
    for clause in readings(text):
        assert word_at(clause, "POSS") == owner
        assert "POSS" not in sub(clause, "SUBJ").feats
    assert readings(text)


# === *Hindi* ===============================================================


@pytest.mark.parametrize(("text", "time"), [
    # Ramos & Cena 1990
    ("Hindi kahapon bumili si David ng motorsiklo.", "kahapon"),
    ("Hindi kahapon bumili si David.", "kahapon"),
    ("Hindi kahapon siya bumili.", "kahapon"),
    ("Hindi sa Sabado bibili si David.", "sabado"),
    ("Hindi noong Lunes bumili si David.", "lunes"),
])
def test_hindi_denies_the_time(text: str, time: str) -> None:
    """Schachter & Otanes 1972 §7.2: *hindi* before the phrase denies the
    phrase, and *hindi* after it the clause. Kroeger 1991 ch. 5 (39c)."""
    for clause in readings(text):
        _assert_focus(clause, time)
        assert sub(clause, "FOCUS").feats["POLARITY"] == "NEG"
        assert "POLARITY" not in clause.feats
    assert readings(text)


@pytest.mark.parametrize(("text", "denied", "right"), [
    ("Hindi kahapon bumili si David kundi ngayon.", "kahapon", "ngayon"),
    ("Hindi bukas aalis si Ana kundi sa Lunes.", "bukas", "lunes"),
    ("Hindi kahapon umalis si Ana kundi noong Lunes.", "kahapon", "lunes"),
    ("Hindi sa Maynila pupunta si Ana kundi sa Cebu.", "maynila", "cebu"),
])
def test_what_is_right_instead_of_the_time(
    text: str, denied: str, right: str
) -> None:
    """Schachter & Otanes 1972 §7.19 (5): *kundi* follows what is denied."""
    clause = best(text)
    assert word_at(clause, "FOCUS") == denied
    assert "POLARITY" not in clause.feats
    [correction] = [
        m for m in members(clause, "ADJUNCT")
        if m.feats.get("ROLE") == "CORRECTION"
    ]
    if "TIME_FRAME" in correction.feats:
        correction = sub(correction, "OBJ")
    assert correction.feats["LEMMA"] == right


@pytest.mark.parametrize("text", [
    "Kahapon bumili si David kundi ngayon.",  # nothing is denied
    "Hindi kahapon umalis si Ana kundi si Pedro.",
    "Hindi maganda ang bahay kundi bukas.",
    "Hindi si Ana ang aalis kundi bukas.",
])
def test_kundi_corrects_what_is_denied(text: str) -> None:
    assert readings(text) == []


@pytest.mark.parametrize("text", [
    "Kahapon hindi bumili si David.", "Kahapon hindi siya bumili.",
    "Kahapon siya hindi bumili.",
])
def test_hindi_after_the_time(text: str) -> None:
    clause = best(text)
    assert clause.feats["POLARITY"] == "NEG"
    assert "POLARITY" not in sub(clause, "FOCUS").feats
