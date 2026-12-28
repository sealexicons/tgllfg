# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""What somebody says, thinks, asks or hears (#332)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.lmt import members

from .fstructures import best, only, readings, sub, word_at


def _verb(f: FStructure) -> str:
    return str(f.feats["PRED"]).split()[0]


def _lemmas(f: FStructure, name: str) -> set[object]:
    return {m.feats.get("LEMMA") for m in members(f, name)}


# === Sabi ni Nanay, "Kumain ka!" ==========================================


@pytest.mark.parametrize(("text", "noun", "speaker", "verb"), [
    ('Sabi ni Nanay, "Kumain ka!"', "sabi", "nanay", "EAT"),
    ("Sabi ni Nanay, kumain ka.", "sabi", "nanay", "EAT"),
    ("Sabi ni Ana kumain ka.", "sabi", "ana", "EAT"),
    ("Sabi niya, umalis si Ana.", "sabi", "GEN", "ALIS"),
    ("Sabi niya ay umalis si Ana.", "sabi", "GEN", "ALIS"),
    ("Sabi niya'y umalis si Ana.", "sabi", "GEN", "ALIS"),
    ("Sabi niyang umalis si Ana.", "sabi", "GEN", "ALIS"),
    ("Sabi ni Ben na umalis si Ana.", "sabi", "ben", "ALIS"),
    ("Balita ko umalis si Ana.", "balita", "GEN", "ALIS"),
    # Schachter & Otanes 1972 §3.28: the tag comes last, with or without *ang*
    ('"Kumain ka!" sabi ni Nanay.', "sabi", "nanay", "EAT"),
    ('"Umuwi ka," sigaw niya.', "sigaw", "GEN", "UWI"),
    ('"Umuwi ka," ang sigaw niya.', "sigaw", "GEN", "UWI"),
    ('"Saan ka pupunta?" tanong niya.', "tanong", "GEN", "PUNTA"),
    ('Tanong niya, "Saan ka pupunta?"', "tanong", "GEN", "PUNTA"),
    ("Utos ni Ana, umalis ka.", "utos", "ana", "ALIS"),
    ('Sabi ni Ana: "Umalis ka."', "sabi", "ana", "ALIS"),
    ("Ang sabi niya ay umalis si Ana.", "sabi", "GEN", "ALIS"),
    ("Ang sabi niya, umalis si Ana.", "sabi", "GEN", "ALIS"),
])
def test_quotation_tag(
    text: str, noun: str, speaker: str, verb: str
) -> None:
    f = best(text)
    assert f.feats["PRED"] == "BE-CLAUSE <SUBJ, COMP>"
    assert word_at(f, "SUBJ") == noun
    assert word_at(f, "SUBJ", "POSS") == speaker
    assert _verb(sub(f, "COMP")) == verb


def test_quoted_command_is_about_you() -> None:
    [f] = readings('Sabi ni Nanay, "Kumain ka!"')
    assert sub(f, "COMP", "SUBJ").feats["NUM"] == "SG"


def test_quotation_tag_after_an_opener() -> None:
    f = best("Tapos, sabi nila, aalis ako.")
    assert f.feats["PRED"] == "BE-CLAUSE <SUBJ, COMP>"
    assert _verb(sub(f, "COMP")) == "ALIS"


def test_quotation_tag_keeps_the_particles_of_the_quote() -> None:
    f = best("Sabi ni Tessie sumama ka raw.")
    [raw] = members(sub(f, "COMP"), "ADJ")
    assert raw.feats["EVID"] == "REPORT"


@pytest.mark.parametrize("text", [
    "Sabi ni Ana.", "Sabi niya.", "Guro niya, umalis si Ana.",
    "Umalis si Ana, guro niya.", "Umalis si Ana, ang guro ko.",
    "Nagbasa siya, umalis si Ana.",
])
def test_no_quotation_tag(text: str) -> None:
    assert not any(
        f.feats.get("PRED") == "BE-CLAUSE <SUBJ, COMP>" for f in readings(text)
    )


# === Ang sinabi ni Ben ay umalis si Ana. ==================================


@pytest.mark.parametrize("text", [
    # Schachter & Otanes 1972 §3.28 (b) and (4): no linker here
    "Ang sinabi ni Ben ay umalis si Ana.",
    "Ang sinabi ni Ben, umalis si Ana.",
    "Ang narinig ko'y umalis si Ana.",
    "Ang totoo ay umalis si Ana.",
    "Ang problema ay umalis si Ana.",
    "Ang itinanong ni Ben ay kung umalis si Ana.",
])
def test_clause_as_the_predicate(text: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "BE-CLAUSE <SUBJ, COMP>"
    assert f.feats["TOPIC"] is f.feats["SUBJ"]
    assert _verb(sub(f, "COMP")) == "ALIS"


@pytest.mark.parametrize("text", [
    "Ang bata ay umalis si Ana.", "Ito ay umalis si Ana.",
    "Ang bata ay kung umalis si Ana.",
])
def test_clause_is_no_predicate_of_a_person(text: str) -> None:
    assert readings(text) == []


# === Akala ko umalis ka. "I thought you'd left." ===========================


@pytest.mark.parametrize(("text", "pred"), [
    ("Akala ko umalis ka.", "BELIEVE"),
    ("Akala ko, umalis ka.", "BELIEVE"),
    ("Akala ko ay umalis ka.", "BELIEVE"),
    ("Akala ko'y umalis ka.", "BELIEVE"),
    ("Alam ko, umalis ka.", "KNOW"),
    ("Umalis ka, akala ko.", "BELIEVE"),
])
def test_thinking_without_a_linker(text: str, pred: str) -> None:
    f = best(text)
    assert _verb(f) == pred
    assert word_at(f, "SUBJ") == "GEN"
    assert _verb(sub(f, "COMP")) == "ALIS"
    assert sub(f, "COMP", "SUBJ").feats["NUM"] == "SG"


# === Sinabi na umalis si Ana. "It was said that Ana left." =================


@pytest.mark.parametrize("text", [
    "Sinabi na umalis si Ana.",
    "Sinasabing umalis si Ana.",
    "Ipinapaalala na umalis si Ana.",
    "Itinanong kung umalis si Ana.",
])
def test_nobody_is_said_to_say_it(text: str) -> None:
    f = best(text)
    assert sub(f, "OBJ-AGENT").feats["PRED"] == "PRO"
    assert _verb(sub(f, "SUBJ")) == "ALIS"


def test_i_asked_you() -> None:
    f = best("Tinanong kita kung umalis si Ana.")
    assert sub(f, "SUBJ").feats["PERS"] == "2"
    assert sub(f, "OBJ-AGENT").feats["PERS"] == "1"
    assert _verb(sub(f, "COMP")) == "ALIS"


def test_nobody_is_said_to_say_it_to_you() -> None:
    f = best("Sinabi sa akin na umalis si Ana.")
    assert sub(f, "OBJ-AGENT").feats["PRED"] == "PRO"
    assert only(f, "ADJUNCT").feats["CASE"] == "DAT"
    assert _verb(sub(f, "SUBJ")) == "ALIS"


@pytest.mark.parametrize("text", [
    "Sinabi niya na huwag kang umalis.",
    "Sinabi niyang huwag kang umalis.",
    "Sinabi ni Ana na huwag kang umalis.",
])
def test_command_not_to(text: str) -> None:
    [f] = readings(text)
    clause = sub(f, "SUBJ")
    assert clause.feats["POLARITY"] == "NEG"
    assert clause.feats["CLAUSE-MOOD"] == "IMP"


@pytest.mark.parametrize("text", [
    'Sinabi ni Nanay, "Kumain ka!"',
    'Sinabi ni Nanay: "Kumain ka!"',
])
def test_verb_of_saying_with_a_quote(text: str) -> None:
    f = best(text)
    assert word_at(f, "OBJ-AGENT") == "nanay"
    assert _verb(sub(f, "SUBJ")) == "EAT"


def test_quote_after_a_linker_and_a_colon() -> None:
    f = best('Sinabi niyang: "Kumain ka!"')
    assert _verb(sub(f, "SUBJ")) == "EAT"


@pytest.mark.parametrize("text", [
    'Nagsabi siya sa akin, "Umalis si Ana."',
    'Nagsabi siya, "Umalis si Ana."',
])
def test_quote_as_the_object(text: str) -> None:
    f = best(text)
    assert word_at(f, "SUBJ") == "NOM"
    assert _verb(sub(f, "OBJ")) == "ALIS"


def test_quote_of_a_phrase() -> None:
    f = best('"Sa palengke," sagot ko.')
    assert word_at(f, "SUBJ") == "sagot"
    assert word_at(f, "COMP") == "palengke"


# === Tinanong si Dexter kung ayos na siya. =================================


@pytest.mark.parametrize(("text", "told", "teller"), [
    ("Sinabihan ko si Pedro na umalis si Ana.", "pedro", "GEN"),
    ("Sinabihan si Pedro na umalis si Ana.", "pedro", "PRO"),
    ("Sinabihan niya ako na umalis si Ana.", "NOM", "GEN"),
    ("Tinanong ko si Ben kung umalis si Ana.", "ben", "GEN"),
    ("Tinanong si Ben kung umalis si Ana.", "ben", "PRO"),
    ("Tinanong ako ni Ben kung umalis si Ana.", "NOM", "ben"),
])
def test_person_who_is_told_or_asked(
    text: str, told: str, teller: str
) -> None:
    f = best(text)
    assert word_at(f, "SUBJ") == told
    assert word_at(f, "OBJ-AGENT") == teller
    assert _verb(sub(f, "COMP")) == "ALIS"


# === Siya ang nagsabi na umalis si Ana. ====================================


@pytest.mark.parametrize("text", [
    "Siya ang nagsabi na umalis si Ana.",
    "Siya ang nakakita na umalis si Ana.",
])
def test_the_one_who_said_it(text: str) -> None:
    f = best(text)
    [clause] = members(sub(f, "SUBJ"), "ADJ") or [sub(f, "SUBJ")]
    assert _verb(sub(clause, "OBJ")) == "ALIS"


# === Narinig ko ang balita na umalis si Juan. ==============================


@pytest.mark.parametrize(("text", "path", "noun"), [
    ("Narinig ko ang balita na umalis si Juan.", ("SUBJ",), "balita"),
    ("Narinig ko ang balitang umalis si Juan.", ("SUBJ",), "balita"),
    # Ramos & Cena 1990 pp. 153-155, 165-166
    ("Narinig ni Ana ang sabi-sabi na umalis si Juan.",
     ("SUBJ",), "sabi-sabi"),
    ("Itinatwa ni Oscar ang balita na umalis si Juan.", ("SUBJ",), "balita"),
    ("Ginising si Ben ng balitang umalis si Juan.", ("OBJ-AGENT",), "balita"),
    ("May balita na umalis si Juan.", ("SUBJ",), "balita"),
    ("Malaki ang pag-asa ko na umalis si Juan.", ("SUBJ",), "pag-asa"),
])
def test_what_a_noun_is_about(
    text: str, path: tuple[str, ...], noun: str
) -> None:
    f = best(text)
    assert word_at(f, *path) == noun
    clause = sub(f, *path, "COMP")
    assert _verb(clause) == "ALIS"
    assert word_at(clause, "SUBJ") == "juan"


def test_news_that_somebody_hears_is_a_relative_clause() -> None:
    f = best("Malungkot ang balita na narinig ko.")
    assert "COMP" not in sub(f, "SUBJ").feats
    assert _verb(only(sub(f, "SUBJ"), "ADJ")) == "DINIG"


def test_other_nouns_are_about_nothing() -> None:
    assert not any(
        "COMP" in sub(f, "SUBJ").feats
        for f in readings("Nakita ko ang bata na umalis si Juan.")
    )


# === Ituro mo kung paano lutuin iyan. ======================================


@pytest.mark.parametrize(("text", "verb"), [
    ("Ituro mo kung paano lutuin iyan.", "LUTO"),
    ("Itinuro niya kung paano lutuin ang isda.", "LUTO"),
    ("Itinuro niya kung paano lumangoy.", "LANGOY"),
    ("Alam ko kung paano lumangoy.", "LANGOY"),
    ("Alam ko kung paanong lumangoy.", "LANGOY"),
    ("Nag-aral ako kung paano magluto ng isda.", "LUTO"),
    ("Matututunan nila kung paano lutuin iyan.", "LUTO"),
])
def test_how_to(text: str, verb: str) -> None:
    f = best(text)
    clause = sub(f, next(
        name for name in ("COMP", "OBJ", "SUBJ")
        if name in f.feats and "COMP_TYPE" in sub(f, name).feats
    ))
    assert _verb(clause) == verb
    assert clause.feats["WH_LEMMA"] == "paano"


# === Mabuti kung aalis kayo. ===============================================


@pytest.mark.parametrize(("text", "word", "verb"), [
    ("Mabuti kung aalis kayo.", ("ADJ_LEMMA", "buti"), "ALIS"),
    ("Mahirap kung aalis kayo.", ("ADJ_LEMMA", "hirap"), "ALIS"),
    ("Hindi mabuti kung aalis kayo.", ("ADJ_LEMMA", "buti"), "ALIS"),
    ("Mas mabuti kung aalis kayo.", ("ADJ_LEMMA", "buti"), "ALIS"),
    ("Mahirap na kung aalis kayo.", ("ADJ_LEMMA", "hirap"), "ALIS"),
    ("Sayang kung aalis kayo.", ("N_LEMMA", "sayang"), "ALIS"),
    ("Hindi kayabangan kung totoo iyan.", ("N_LEMMA", "kayabangan"), "ADJ"),
    # Zamar 2023 p. 167
    ("Malaking pagkakamali kung ibibenta mo ang lupa.",
     ("N_LEMMA", "mali"), "BENTA"),
])
def test_what_would_be_good(
    text: str, word: tuple[str, str], verb: str
) -> None:
    f = best(text)
    assert f.feats[word[0]] == word[1]
    assert _verb(sub(f, "SUBJ")) == verb
    assert sub(f, "SUBJ").feats["COMP_TYPE"] == "COND"
    assert (f.feats.get("POLARITY") == "NEG") == text.startswith("Hindi")


@pytest.mark.parametrize(("text", "word"), [
    ("Alam ko kung paano lumangoy.", "paano"),
    ("Alam ko kung saan pupunta.", "saan"),
])
def test_nobody_is_said_to_do_it(text: str, word: str) -> None:
    clause = sub(best(text), "COMP")
    assert clause.feats["WH_LEMMA"] == word
    assert sub(clause, "SUBJ").feats["PRED"] == "PRO"


@pytest.mark.parametrize("text", [
    "Isang oras at labinlimang minuto kung sasakay tayo.",
    "Mukhang donya kung umasta si Ana.", "Titser kung aalis si Ana.",
])
def test_no_judgement(text: str) -> None:
    assert readings(text) == []


def test_kung_after_a_whole_clause_is_a_condition() -> None:
    f = best("Masaya ako kung aalis kayo.")
    assert word_at(f, "SUBJ") == "NOM"
    assert only(f, "ADJUNCT").feats["SUBORD_TYPE"] == "COND"


# === Ayon kanino darating siya? ============================================


@pytest.mark.parametrize("text", [
    "Ayon kanino darating siya?",
    "Ayon daw kanino darating siya bukas?",
])
def test_according_to_whom(text: str) -> None:
    f = best(text)
    assert f.feats["Q_TYPE"] == "WH"
    assert _verb(f) == "DATING"
    assert "ayon" in _lemmas(f, "ADJUNCT")


def test_what_does_it_depend_on() -> None:
    f = best("Depende saan ang uri ng libangan?")
    assert f.feats["Q_TYPE"] == "WH"
    assert f.feats["ADJ_LEMMA"] == "depende"
    assert word_at(f, "SUBJ") == "uri"
    assert _lemmas(f, "ADJUNCT") == {"saan"}


def test_it_depends() -> None:
    f = best("Depende sa panahon.")
    assert f.feats["ADJ_LEMMA"] == "depende"
    assert sub(f, "SUBJ").feats["PRED"] == "PRO"
    assert _lemmas(f, "ADJUNCT") == {"panahon"}


# === More verbs, and one reading for each ==================================


@pytest.mark.parametrize(("text", "pred"), [
    # Ramos & Cena 1990 pp. 158-159
    ("Pinabulaanan ni Ana na umalis siya.", "PABULAAN"),
    ("Pinatotohanan ni Ana na umalis siya.", "PATOTOO"),
    ("Ibinunyag ni Ana na umalis siya.", "BUNYAG"),
    ("Idinaldal ni Ana na umalis siya.", "DALDAL"),
    ("Pinatutuhanan ni Ana na umalis siya.", "PATOTOO"),
    ("Namatyagan ni Ana na umalis siya.", "MATYAG"),
    ("Naino ni Ana na umalis siya.", "INO"),
    ("Nakalimutan ni Ana na umalis siya.", "LIMOT"),
    ("Naintindihan ni Ana na umalis siya.", "INTINDI"),
])
def test_more_verbs(text: str, pred: str) -> None:
    f = best(text)
    assert _verb(f) == pred
    assert _verb(sub(f, "SUBJ")) == "ALIS"


@pytest.mark.parametrize(("text", "pred"), [
    ("Naririnig ko na umalis si Ana.", "DINIG"),
    ("Naaalala ko na umalis si Ana.", "ALAALA"),
    ("Naririnig ko kung umalis si Ana.", "DINIG"),
    ("Naaalala ko kung umalis si Ana.", "ALAALA"),
    ("Naaalala ko kung bakit umalis si Ana.", "ALAALA"),
])
def test_hearing_and_remembering_once(text: str, pred: str) -> None:
    found = readings(text)
    assert _verb(found[0]) == pred
    assert _verb(sub(found[0], "SUBJ")) == "ALIS"
    assert not {_verb(f) for f in found} & {"HEAR", "REMEMBER"}
