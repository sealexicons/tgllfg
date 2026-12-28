# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Clauses side by side, and what comes before or after a clause (#332)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.lmt import members

from .fstructures import best, only, readings, sub, word_at

ALREADY, STILL = "ALREADY", "STILL"


def _clauses(f: FStructure) -> dict[str, FStructure]:
    """The clauses that `f` joins, by their verb or adjective."""
    return {
        str(c.feats.get("ADJ_LEMMA") or c.feats["PRED"]).split()[0]: c
        for c in members(f, "CONJUNCTS")
    }


def _particles(f: FStructure) -> set[object]:
    return {
        word.feats.get("ASPECT_PART") or word.feats.get("Q_TYPE")
        or word.feats.get("LEMMA")
        for word in members(f, "ADJ")
    }


def _comment(f: FStructure, lemma: str) -> FStructure:
    [word] = [
        m for m in members(f, "ADJUNCT") if m.feats.get("LEMMA") == lemma
    ]
    return word


# === Kumain ako, wala siya. "I ate; she isn't here." ======================


@pytest.mark.parametrize(("text", "coord", "clauses"), [
    ("Kumain ako, wala siya.", "JUXT", {"EAT", "BE-LOC"}),
    ("Dumating si Juan, wala si Maria.", "JUXT", {"DATING", "BE-LOC"}),
    ("Maaga pa, madilim na.", "JUXT", {"aga", "dilim"}),
    ("Magpapahinga kami, magtatrabaho kayo.", "JUXT", {"PAHINGA", "TRABAHO"}),
    ("Kumain ako, umalis ka, natulog si Ana.", "JUXT",
     {"EAT", "ALIS", "TULOG"}),
    # Schachter & Otanes 1972 §7.19: a pause for all but the last *at*
    ("Kumanta si Ana, sumayaw si Ben at natulog si Carla.", "AND",
     {"KANTA", "SAYAW", "TULOG"}),
    ("Kumanta si Ana, sumayaw si Ben, at natulog si Carla.", "AND",
     {"KANTA", "SAYAW", "TULOG"}),
    ("Kakain ka, matutulog ka o aalis ka?", "OR", {"EAT", "TULOG", "ALIS"}),
])
def test_clauses_with_a_comma(
    text: str, coord: str, clauses: set[str]
) -> None:
    [f] = readings(text)
    assert f.feats["COORD"] == coord
    assert set(_clauses(f)) == clauses


def test_a_at_b_at_c_has_one_reading() -> None:
    [f] = readings("Kumain ako at umalis ka at natulog si Ana.")
    assert len(members(f, "CONJUNCTS")) == 2


@pytest.mark.parametrize(("text", "coord"), [
    # Another word joins these
    ("Nawala si Dindo, kaya nagtanong siya.", "SO"),
    ("Huminto ang ulan, at lumiwanag ang langit.", "AND"),
    ("Kakain kami, tapos aalis kami.", "AND"),
    ("Kakain kami, pagkatapos, aalis kami.", "AND"),
    ("Tinanong ni Derek si Marvin, bago umalis.", None),
    ("Nagsuka si Derek, kasi nakaamoy siya ng bagoong.", None),
    # The first word is an answer or an interjection
    ("Oo, kumain ako.", None),
    ("Hindi, matutuwa nga sila.", None),
    ("Wala, taong-bahay siya.", None),
    ("Salamat, kumain ako.", None),
])
def test_not_joined_by_the_comma(text: str, coord: str | None) -> None:
    for f in readings(text):
        assert f.feats.get("COORD") == coord


@pytest.mark.parametrize("text", [
    # The *kung* clause goes with what follows it
    "Naniniwala siya na kung tatalon ka, may pag-asa ka.",
    # "wherever I go"
    "Saan man ako pumunta, nakikita ko siya.",
])
def test_first_part_is_no_clause(text: str) -> None:
    for f in readings(text):
        assert f.feats.get("COORD") != "JUXT"


# === Each clause has its own particles ====================================


@pytest.mark.parametrize(("text", "first", "second"), [
    ("Maaga pa, madilim na.", ("aga", {STILL}), ("dilim", {ALREADY})),
    ("Umalis na si Ana at umuulan.", ("ALIS", {ALREADY}), ("ULAN", set())),
    ("Umalis na siya kaya umiyak si Ana.", ("ALIS", {ALREADY}),
     ("IYAK", set())),
    ("Dumarating na ang mga bisita, maglilinis ka pa ng bahay.",
     ("DATING", {ALREADY}), ("LINIS", {STILL})),
    # Ramos & Cena 1990, p. 116: *na* ... *pa* "and on top of that"
    ("Nalumpo na si Melvin, nasagasaan pa ang mga kamay niya.",
     ("LUMPO", {ALREADY}), ("SAGASA", {STILL})),
    ("Magluluto ka ba o kakain tayo sa labas?", ("LUTO", {"YES_NO"}),
     ("EAT", set())),
    ("Kumain ka na o hindi pa?", ("EAT", {ALREADY}), ("NO", {STILL})),
    ("Maaga pa at madilim na.", ("aga", {STILL}), ("dilim", {ALREADY})),
    ("Gabi na at umalis na siya.", ("BE-TIME", {ALREADY}),
     ("ALIS", {ALREADY})),
    ("Kumain na si Ana at maganda na siya.", ("EAT", {ALREADY}),
     ("ganda", {ALREADY})),
    ("Natutuwa na ako at narito ka.", ("TUWA", {ALREADY}), ("LOC", set())),
    ("Tinulungan na kita, sinisi mo pa ako.", ("TULONG", {ALREADY}),
     ("SISI", {STILL})),
    ("May sakit na siya, pumasok pa siya.", ("EXIST", {ALREADY}),
     ("PASOK", {STILL})),
    ("Matanda na si Ben, pero mahilig pa siyang magdisko.",
     ("tanda", {ALREADY}), ("hilig", {STILL})),
])
def test_particles_stay_in_their_clause(
    text: str, first: tuple[str, set[str]], second: tuple[str, set[str]]
) -> None:
    f = best(text)
    assert not _particles(f)
    clauses = _clauses(f)
    for name, particles in (first, second):
        assert _particles(clauses[name]) == particles, name


def test_two_adjectives_share_a_particle() -> None:
    [f] = readings("Bago pa at maganda ang pagkagawa.")
    assert "CONJUNCTS" not in f.feats
    assert _particles(f) == {STILL}


def test_question_with_a_shared_subject() -> None:
    [f] = readings("Kakain ka ba o manonood ng sine?")
    clauses = _clauses(f)
    assert _particles(clauses["EAT"]) == {"YES_NO"}
    assert sub(clauses["NOOD"], "SUBJ").id == sub(clauses["EAT"], "SUBJ").id


@pytest.mark.parametrize(("text", "opener", "own", "main"), [
    ("Sige na, sumayaw na kayo.", "sige", {ALREADY}, {ALREADY}),
    ("Siyanga pala, umalis na siya.", "siyanga", {None}, {ALREADY}),
    ("Teka muna, tatawag ako sa bahay.", "teka", {"muna"}, set()),
])
def test_opener_has_its_own_particles(
    text: str, opener: str, own: set[object], main: set[object]
) -> None:
    f = best(text)
    assert _particles(f) == main
    assert _particles(_comment(f, opener)) == own


@pytest.mark.parametrize("text", [
    "Titser na si Maria.", "Biyuda na siya.",
])
def test_na_after_a_noun_is_already(text: str) -> None:
    [f] = readings(text)
    assert f.feats["PRED"] == "BE-N <SUBJ>"
    assert _particles(f) == {ALREADY}


# === Mayaman na siya, guwapo pa. "Rich, and handsome too." ================


@pytest.mark.parametrize(("text", "first", "second"), [
    # Ramos & Cena 1990, pp. 116-118
    ("Mayaman na siya, guwapo pa.", "yaman", "guwapo"),
    ("Mura na, matibay pa.", "mura", "tibay"),
    ("Umirap na si Jane, umingos pa.", "IRAP", "INGOS"),
])
def test_and_what_is_more(text: str, first: str, second: str) -> None:
    [f] = readings(text)
    assert f.feats["COORD"] == "JUXT"
    clauses = _clauses(f)
    assert _particles(clauses[first]) == {ALREADY}
    assert STILL in _particles(clauses[second]) | _particles(f)
    assert sub(clauses[first], "SUBJ").id == sub(clauses[second], "SUBJ").id


@pytest.mark.parametrize("text", [
    "Kumain siya, uminom.", "Mayaman siya, guwapo.", "Mura pa, matibay na.",
])
def test_nothing_joins_these(text: str) -> None:
    assert not readings(text)


# === Si Maria, kumain ng gulay. ===========================================


@pytest.mark.parametrize(("text", "pred"), [
    ("Si Maria, kumain ng gulay.", "EAT <SUBJ, OBJ>"),
    ("Ang isda, kinain niya.", "EAT <SUBJ, OBJ-AGENT>"),
    # Schachter & Otanes 1972 §7.2 (2)
    ("Kami, magpapahinga.", "PAHINGA <SUBJ>"),
    ("Ako naman, susulat sa amin.", "WRITE <SUBJ>"),
    ("Ang relos, mahal.", "ADJ <SUBJ>"),
    ("Ang relos, isang libo lang.", "BE-N <SUBJ>"),
    ("Sina Ben, kailangang magtanim ng gulay.", "KAILANGAN <SUBJ, XCOMP>"),
    ("Bawat bata, kumain ng isda.", "EAT <SUBJ, OBJ>"),
])
def test_ang_phrase_before_a_comma(text: str, pred: str) -> None:
    [f] = readings(text)
    assert f.feats["PRED"] == pred
    assert sub(f, "TOPIC").id == sub(f, "SUBJ").id


def test_topic_with_another_subject() -> None:
    """The ang phrase isn't always the subject: "as for Juan"."""
    [f] = readings("Si Juan, malaki ang ulo.")
    assert word_at(f, "TOPIC") == "juan"
    assert word_at(f, "SUBJ") == "ulo"


@pytest.mark.parametrize("text", [
    "Ikaw pala, Tony.",  # said to Tony, not "you are Tony"
    "Siya, tama na.",  # "all right, that's enough"
])
def test_no_topic(text: str) -> None:
    assert not readings(text)


# === Pupunta ka, hindi ba? "You are going, aren't you?" ===================


@pytest.mark.parametrize("text", [
    # Schachter & Otanes 1972 §7.6
    "Pupunta ka, hindi ba?",
    "Titser na si Maria, hindi ba?",
    "Hindi ba, titser na si Maria?",
    "Hindi ba't malamig sa Alaska?",
    "Hindi pa titser si Maria, ano?",
    "Artista siya, hindi ba?",  # Ramos & Cena 1990
])
def test_tag_question(text: str) -> None:
    [f] = readings(text)
    assert f.feats["Q_TYPE"] == "TAG"
    assert "COORD" not in f.feats


def test_tag_is_about_both_clauses() -> None:
    [f] = readings("Mabuti 'yon at may kalaro siya, ano?")
    assert f.feats["Q_TYPE"] == "TAG"
    assert f.feats["COORD"] == "AND"


# === Mabuti na lang at umalis si Ben. =====================================


@pytest.mark.parametrize(("text", "remark", "pred"), [
    # Schachter & Otanes 1972 §7.20
    ("Mabuti at pupunta ka.", "buti", "PUNTA <SUBJ>"),
    ("Sayang at hindi ka sasama sa kanila.", "sayang", "SAMA <SUBJ>"),
    # Ramos & Cena 1990, p. 113
    ("Salamat sa Diyos at dumating si Digna.", "salamat", "DATING <SUBJ>"),
    ("Mabuti na lang at umalis si Ben.", "buti", "ALIS <SUBJ>"),
    ("Magaling naman at nakayari si Manuel.", "galing", "YARI <SUBJ>"),
    ("Malas na lang at umulan.", "malas", "ULAN <SUBJ>"),
    ("Milagro at sumama si Fernando.", "milagro", "SAMA <SUBJ>"),
    ("Salamat na lang at narito ka.", "salamat", "LOC <SUBJ>"),
    ("Buti na lang at umalis ka.", "buti", "ALIS <SUBJ>"),
    ("Nakakatuwa naman at umalis ka.", "tuwa", "ALIS <SUBJ>"),
    ("Nakakahinayang at umalis ka.", "hinayang", "ALIS <SUBJ>"),
    ("Teka muna't iinom ako ng kape.", "teka", "INOM <SUBJ, OBJ>"),
])
def test_remark_and_fact(text: str, remark: str, pred: str) -> None:
    [f] = readings(text)
    assert f.feats["PRED"] == pred
    assert _comment(f, remark)
    assert not _particles(f)


def test_remark_before_an_adjective() -> None:
    """Rather than "the return is good and early"."""
    f = best("Mabuti't maaga rin ang uwi.")
    assert f.feats["ADJ_LEMMA"] == "aga"
    assert _comment(f, "buti")


@pytest.mark.parametrize("text", [
    "Matalino at mabait si Ana.",
    "Pagod at umalis si Ana.",
])
def test_other_adjectives_are_no_remark(text: str) -> None:
    for f in readings(text):
        assert "ADJUNCT" not in f.feats


@pytest.mark.parametrize("text", [
    "Para ano't pupunta ka pa?", "Para ano at pupunta ka pa?",
])
def test_what_for(text: str) -> None:
    [f] = readings(text)
    assert f.feats["PRED"] == "PUNTA <SUBJ>"
    assert (f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == ("WH", "ano")
    assert word_at(only(f, "ADJUNCT"), "OBJ") == "ano"


# === Kasama ===============================================================


@pytest.mark.parametrize(("text", "case", "who"), [
    ("Umalis ako kasama si Ana.", "NOM", "ana"),
    ("Umalis ako kasama ang mga kaibigan ko.", "NOM", "kaibigan"),
    ("Umalis ako kasama ng kaibigan ko.", "GEN", "kaibigan"),
    ("Umalis siya kasama ko.", "GEN", "GEN"),
    ("Umalis ako na kasama si Ana.", "NOM", "ana"),
    ("Kasama si Ana, umalis ako.", "NOM", "ana"),
])
def test_together_with(text: str, case: str, who: str) -> None:
    [f] = readings(text)
    others = only(f, "ADJUNCT")
    assert others.feats["PREP_TYPE"] == "COMPANION"
    assert sub(others, "OBJ").feats["CASE"] == case
    assert word_at(others, "OBJ") == who
    assert not _particles(f)


def test_leave_already_with_ana() -> None:
    """*Na* comes after *ka* but before *ako*."""
    [f] = readings("Umalis ka na kasama si Ana.")
    assert _particles(f) == {ALREADY}


def test_day_after_kasama() -> None:
    """They have coffee on Wednesday. It isn't "Mark on Wednesday"."""
    [f] = readings("Magkakape siya kasama si Mark sa Miyerkules.")
    assert _comment(f, "miyerkules")
    assert "ADJUNCT" not in sub(_comment(f, "kasama"), "OBJ").feats


@pytest.mark.parametrize("text", [
    "Kasama mo ako.", "Kaibigan mo ako.",
])
def test_noun_with_two_pronouns(text: str) -> None:
    """*Mo* belongs to the noun, and not to *ako*."""
    [f] = readings(text)
    assert sub(f, "POSS").feats["CASE"] == "GEN"
    assert "POSS" not in sub(f, "SUBJ").feats


@pytest.mark.parametrize(("text", "kind"), [
    ("Huwag kang matakot dahil kasama mo ako.", "REAS"),
    # Zamar 2023, p. 142
    ("Hindi ako matatakot bastat kasama kita.", "COND"),
])
def test_kasama_in_a_clause(text: str, kind: str) -> None:
    [f] = readings(text)
    clause = only(f, "ADJUNCT")
    assert clause.feats["SUBORD_TYPE"] == kind
    assert clause.feats["N_LEMMA"] == "kasama"
    assert sub(clause, "POSS").feats["CASE"] == "GEN"
    assert sub(clause, "SUBJ").feats["CASE"] == "NOM"


# === B: Umalis siya. ======================================================


@pytest.mark.parametrize(("text", "label", "pred"), [
    ("B: Umalis siya.", "b", "ALIS <SUBJ>"),
    ("B: Maganda siya.", "b", "ADJ <SUBJ>"),
    ("Nanay: Kumain ka na.", "nanay", "EAT <SUBJ>"),
    ("Sheila: Umalis siya.", "sheila", "ALIS <SUBJ>"),
    ("Halimbawa: Umalis siya.", "halimbawa", "ALIS <SUBJ>"),
])
def test_label(text: str, label: str, pred: str) -> None:
    [f] = readings(text)
    assert f.feats["PRED"] == pred
    assert word_at(f, "LABEL") == label


def test_colon_after_a_clause_is_no_label() -> None:
    f = best("Ang mga prutas ay masarap: mangga, bayabas at pakwan.")
    assert "LABEL" not in f.feats
    assert only(f, "APP").feats["COORD"] == "AND"


# === Oras na makita ko siya "the moment I see him" ========================


@pytest.mark.parametrize("text", [
    "Oras na makita ko siya, aalis ako.",
    "Aalis ako, oras na makita ko siya.",
    "Aalis ako oras na makita ko siya.",
    "Sa sandaling makita ko siya, aalis ako.",
    "Aalis ako sa sandaling makita ko siya.",
])
def test_the_moment_that(text: str) -> None:
    [f] = readings(text)
    assert f.feats["PRED"] == "ALIS <SUBJ>"
    clause = only(f, "ADJUNCT")
    assert clause.feats["SUBORD_TYPE"] == "TEMP_WHEN"
    assert clause.feats["SUBORD_VARIANT"] == "IMMEDIATE"
    assert sub(clause, "OBJ-AGENT").feats["CASE"] == "GEN"


def test_oras_is_still_a_noun() -> None:
    f = best("Umalis siya sa oras na sinabi niya.")
    assert word_at(only(f, "ADJUNCT")) == "oras"


# === Sinabi niya na kung aalis ka, aalis ako. =============================


@pytest.mark.parametrize("text", [
    "Sinabi niya na kung aalis ka, aalis ako.",
    "Naniniwala siya na kung aalis ka, aalis ako.",
    "Naniniwala ang mga Pilipino na kung aalis ka, aalis ako.",
])
def test_reported_clause_that_starts_with_kung(text: str) -> None:
    f = best(text)
    reported = sub(f, "COMP" if "COMP" in f.feats else "SUBJ")
    assert reported.feats["COMP_TYPE"] == "DECLARATIVE"
    assert reported.feats["PRED"] == "ALIS <SUBJ>"
    assert only(reported, "ADJUNCT").feats["SUBORD_TYPE"] == "COND"


@pytest.mark.parametrize("text", ["Titser na", "Buti na", "Alam na", "B:", ","])
def test_sentence_breaks_off(text: str) -> None:
    """There is nothing after the word that decides."""
    assert not [f for f in readings(text) if "COORD" in f.feats]
