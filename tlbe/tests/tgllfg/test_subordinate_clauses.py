# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Clauses inside clauses, and the words that open them (#332)."""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, word_at


def _clauses(f: FStructure) -> list[FStructure]:
    members = f.feats.get("ADJUNCT", frozenset())
    assert isinstance(members, frozenset)
    return [
        m for m in members
        if isinstance(m, FStructure) and "SUBORD_TYPE" in m.feats
    ]


# === One reading at a time ===============================================


@pytest.mark.parametrize("text", [
    "Kapag kumain ang bata ng isda, umalis si Juan.",
    "Kung sakaling umalis siya, matulog ka.",
    "Kapag kumain ang bata ng isda, umalis si Juan kahapon.",
])
def test_a_clause_is_there_once(text: str) -> None:
    found = readings(text)
    assert found
    for f in found:
        assert len(_clauses(f)) == 1, text


def test_each_reading_has_its_own_clause() -> None:
    """The fish is what the child ate, or whose child it is."""
    found = readings("Kapag kumain ang bata ng isda, umalis si Juan.")
    assert word_at(only(found[0], "ADJUNCT"), "OBJ") == "isda"
    assert "OBJ" not in only(found[1], "ADJUNCT").feats
    assert word_at(only(found[1], "ADJUNCT"), "SUBJ", "POSS") == "isda"


@pytest.mark.parametrize("text", [
    "Kahit sino ay kumain.", "Sino man ay kumain.", "Kumain kahit sino.",
])
def test_anyone_asks_nothing(text: str) -> None:
    """With separate node ids in the two halves, the search for question
    words looks into the first half too."""
    assert "Q_TYPE" not in best(text).feats


# === Words that open a clause ============================================


@pytest.mark.parametrize(("text", "kind", "pred"), [
    # *noong* "when", about the past (Schachter & Otanes §6.15, Zamar §10.2)
    ("Umalis ako noong dumating siya.", "TEMP_WHEN", "DATING <SUBJ>"),
    ("Wala siya noong dumating ako.", "TEMP_WHEN", "DATING <SUBJ>"),
    ("Umalis si Ben noong bata si Ana.", "TEMP_WHEN", "BE-N <SUBJ>"),
    ("Noong nag-aaral si Ana, umalis si Ben.", "TEMP_WHEN", "ARAL <SUBJ>"),
    # *tuwing* "every time"
    ("Kumain ang bata tuwing umuulan.", "TEMP_EVERY", "ULAN <SUBJ>"),
    ("Umiiyak ang bata tuwing umaalis ang nanay.", "TEMP_EVERY",
     "ALIS <SUBJ>"),
    ("Tuwing narito si Juan, umaalis ako.", "TEMP_EVERY", "LOC <SUBJ>"),
    ("Tuwing aalis siya, umiiyak ako.", "TEMP_EVERY", "ALIS <SUBJ>"),
    # *kasi* "because"
    ("Umalis siya kasi umuulan.", "REAS", "ULAN <SUBJ>"),
    ("Umalis siya kasi mainit dito.", "REAS", "ADJ <SUBJ>"),
    ("Umalis si Ana kasi hindi siya kumain.", "REAS", "EAT <SUBJ>"),
    ("Umalis si Ana, kasi kumain si Ben.", "REAS", "EAT <SUBJ>"),
    ("Umalis siya kasi wala si Ben.", "REAS", "BE-LOC <SUBJ>"),
    # *dahil sa*, *dahilan sa* "because" (§6.16)
    ("Umalis ako dahilan sa nahuli si Ana.", "REAS", "HULI <SUBJ>"),
    ("Dahil sa umulan, binaha ang Maynila.", "REAS", "ULAN <SUBJ>"),
    # *gayong* "even though" (§6.17; Ramos & Cena 1990, "Conjoining")
    ("Maganda si Digna, gayong pito na ang anak niya.", "CONC",
     "CARDINAL <SUBJ>"),
    ("Gayong natalo siya, umalis si Marcial.", "CONC", "TALO <SUBJ>"),
    # *sakaling*, *sakali mang* "in case" (§6.15; Zamar §12.2.2)
    ("Aalis kayo sakaling umulan.", "COND", "ULAN <SUBJ>"),
    ("Sakaling mabuti ang panahon, aalis kami.", "COND", "ADJ <SUBJ>"),
    ("Magbotas kayo sakali mang umulan.", "COND", "ULAN <SUBJ>"),
    ("Kung sakaling umalis siya, matulog ka.", "COND", "ALIS <SUBJ>"),
    # *palibhasa'y*, *mangyari'y* "because"
    ("Palibhasa'y malaki ang galit mo, umalis siya.", "REAS", "ADJ <SUBJ>"),
    ("Umalis siya, palibhasa'y malaki ang galit mo.", "REAS", "ADJ <SUBJ>"),
    ("Umalis siya, mangyari'y malaki ang galit mo.", "REAS", "ADJ <SUBJ>"),
])
def test_clause_with_its_opening_word(
    text: str, kind: str, pred: str
) -> None:
    [clause] = _clauses(best(text))
    assert clause.feats["SUBORD_TYPE"] == kind
    assert clause.feats["PRED"] == pred


@pytest.mark.parametrize("text", [
    "Kumain ang bata tuwing umulan.",  # §6.15: never a completed action
    "Umalis siya mangyari kumain ako.",  # only *mangyari'y*, or a comma
])
def test_no_clause(text: str) -> None:
    assert not readings(text)


@pytest.mark.parametrize(("text", "noun"), [
    ("Umiiyak ang bata kapag tag-ulan.", "ulan"),
    ("Umiiyak ang bata kung Lunes.", "lunes"),
    ("Kung tag-init, umaalis ako.", "init"),
])
def test_when_it_is_a_day_or_a_season(text: str, noun: str) -> None:
    """*Kung Pasko* is "at Christmas" (Schachter & Otanes §6.9)."""
    [clause] = _clauses(best(text))
    assert clause.feats["PRED"] == "BE-TIME"
    assert clause.feats["LEMMA"] == noun


@pytest.mark.parametrize("text", [
    "Kumain ako noong umaga.",
    "Umiiyak siya tuwing gabi.",
    "Umalis ako noong Sabado.",
    "Umiiyak siya tuwing tag-ulan.",
])
def test_a_time_is_not_a_clause(text: str) -> None:
    [f] = readings(text)
    assert not _clauses(f)
    assert "TIME_FRAME" in only(f, "ADJUNCT").feats


def test_only_bread() -> None:
    [clause] = _clauses(best("Pag tinapay lang, hindi ako busog."))
    assert clause.feats["N_LEMMA"] == "tinapay"
    assert word_at(clause, "SUBJ") == "PRO"
    assert only(clause, "ADJ").feats["ADV"] == "ONLY"


# === Kasi: "because", or a particle ======================================


@pytest.mark.parametrize("text", [
    "Umalis kasi siya.",
    "Umalis kasi si Ana.",
    "Umalis siya kasi.",
    "Hindi kasi siya umalis.",
    "Hindi kasi umalis si Ana.",
    "Wala pa kasi si Ana.",
    "Sawa na kasi ako sa ginaw.",
    "Kinain kasi ni Ana ang isda.",
    "Gusto kasing kumain ni Ana.",
])
def test_kasi_as_a_particle(text: str) -> None:
    f = best(text)
    assert not _clauses(f)
    adjuncts = f.feats["ADJ"]
    assert isinstance(adjuncts, frozenset)
    assert "BECAUSE" in [
        a.feats.get("DISCOURSE") for a in adjuncts
        if isinstance(a, FStructure)
    ]


def test_kasi_before_an_ang_phrase() -> None:
    """The first clause has its own person, so *si Ana* starts the next."""
    [clause] = _clauses(best("Umalis siya kasi si Ana ang dumating."))
    assert word_at(clause, "PRED-NP") == "ana"


@pytest.mark.parametrize("text", [
    "Kasi umuulan.",
    "Mangyari'y umuulan.",
    "Mangyari, umuulan.",
    "Palibhasa'y umuulan.",
])
def test_sentence_that_gives_the_reason(text: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "ULAN <SUBJ>"
    assert only(f, "ADJUNCT").feats["DISCOURSE"] == "BECAUSE"


# === Dahil ... kaya, nang sa gayon ay ====================================


@pytest.mark.parametrize("text", [
    "Dahil sa umulan nang malakas kaya binaha ang Maynila.",
    "Dahil umulan nang malakas kaya binaha ang Maynila.",
])
def test_reason_with_kaya(text: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "BAHA <SUBJ>"
    [clause] = _clauses(f)
    assert clause.feats["PRED"] == "ULAN <SUBJ>"
    assert only(clause, "ADJ").feats["LEMMA"] == "lakas"


def test_reason_phrase_with_kaya() -> None:
    f = best("Dahil sa lindol kaya umalis siya.")
    assert f.feats["PRED"] == "ALIS <SUBJ>"
    assert word_at(only(f, "ADJUNCT"), "OBJ") == "lindol"


def test_perhaps() -> None:
    """*Sakaling* after *baka* opens no clause of its own."""
    f = best("Baka sakaling umalis siya.")
    assert f.feats["PRED"] == "MIGHT <XCOMP> SUBJ"
    assert not _clauses(f)
    assert word_at(f, "XCOMP", "SUBJ") == "NOM"


def test_other_clauses_do_not_take_kaya() -> None:
    assert not readings("Kapag umuulan kaya umaalis siya.")


def test_so_that() -> None:
    [clause] = _clauses(best("Magtiyaga tayo, nang sa gayon ay bumuti siya."))
    assert clause.feats["SUBORD_TYPE"] == "PURP"
    joined = best("Magtiyaga tayo, at nang sa gayo'y bumuti ang buhay natin.")
    assert joined.feats["COORD"] == "AND"


# === The weather has no person in it =====================================


def test_pedro_does_not_rain() -> None:
    f = best("Papalabas na si Pedro nang umulan.")
    [clause] = _clauses(f)
    assert clause.feats["SUBORD_TYPE"] == "TEMP_WHEN"
    assert word_at(clause, "SUBJ") == "PRO"
    assert "ADJ" not in sub(f, "SUBJ").feats


def test_she_leaves_and_it_rains() -> None:
    f = best("Umalis siya at umuulan na.")
    subjects = {
        m.feats["PRED"]: word_at(m, "SUBJ")
        for m in f.feats["CONJUNCTS"]  # type: ignore[union-attr]
    }
    assert subjects == {"ALIS <SUBJ>": "NOM", "ULAN <SUBJ>": "PRO"}


# === Particles and pronouns stay in their own clause ====================


@pytest.mark.parametrize(("text", "main", "other"), [
    ("Umalis ka na ba noong dumating siya?", 2, 0),
    ("Umalis na siya dahil umuulan.", 1, 0),
    ("Umalis siya dahil umuulan na.", 0, 1),
    ("Makakaalis na kayo kapag umalis na ang nanay.", 1, 1),
    ("Uminom muna kayo, habang hindi pa umaalis si Ana.", 1, 1),
    ("Patapos na ang klase nang umalis si Ana.", 1, 0),
    ("Papatulog na ako nang tumawag ka.", 1, 0),
    ("Maganda pa siya, gayong pito na ang anak niya.", 1, 1),
    ("Masaya na siya dahil umalis ka.", 1, 0),
    ("Masaya siya dahil umalis ka na.", 0, 1),
])
def test_particles_stay_in_their_clause(
    text: str, main: int, other: int
) -> None:
    f = best(text)
    [clause] = _clauses(f)
    counts = [
        sum(
            isinstance(a, FStructure) and a.feats.get("CLITIC_CLASS") == "2P"
            for a in g.feats.get("ADJ", frozenset())  # type: ignore[union-attr]
        )
        for g in (f, clause)
    ]
    assert counts == [main, other]


@pytest.mark.parametrize("text", [
    "Umalis na siya nang alas otso.",
    "Umalis na siya noong Lunes.",
    "Umalis na siya dahil sa lindol.",
    "Umalis na siya nang mabilis.",
])
def test_particle_before_a_phrase(text: str) -> None:
    """These have no second clause with a place for *na*."""
    [f] = readings(text)
    adjuncts = f.feats["ADJ"]
    assert isinstance(adjuncts, frozenset)
    assert "ALREADY" in [
        a.feats.get("ASPECT_PART") for a in adjuncts
        if isinstance(a, FStructure)
    ]


@pytest.mark.parametrize("text", [
    "Alam mo ba kung umalis siya?",
    "Tinanong ba ni Ana kung magkano ang bahay ni Ben?",
])
def test_question_about_what_is_known_or_asked(text: str) -> None:
    f = best(text)
    assert not _clauses(f)
    assert f.feats["Q_TYPE"] == "YES_NO"


def test_na_with_a_linker_opens_no_clause() -> None:
    assert not _clauses(best("Magaling ka nang mag-Tagalog."))


def test_new_shoes_are_not_before() -> None:
    f = best("Bibili ba siya ng bagong sapatos?")
    assert word_at(f, "OBJ") == "sapatos"


@pytest.mark.parametrize("text", [
    "Umalis siya kahit na may sakit siya.",
    "Kahit na may sakit siya, umalis siya.",
])
def test_kahit_na(text: str) -> None:
    """The *na* of *kahit na* isn't "already" (Zamar 2023 §10.2.3)."""
    f = best(text)
    [clause] = _clauses(f)
    assert clause.feats["SUBORD_TYPE"] == "CONC"
    assert "ADJ" not in clause.feats
    assert "ADJ" not in f.feats
