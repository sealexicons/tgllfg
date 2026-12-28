# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""One person or thing in two clauses that is said only once (#332)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.lmt import members

from .fstructures import best, readings, sub, word_at

Path = tuple[str, ...]


def _clause(f: FStructure) -> FStructure:
    """The one subordinate clause of `f`."""
    members = f.feats["ADJUNCT"]
    assert isinstance(members, frozenset)
    [clause] = [
        m for m in members
        if isinstance(m, FStructure) and "SUBORD_TYPE" in m.feats
    ]
    return clause


# === Umalis siya para bumili ng kotse. "He left to buy a car." =============


@pytest.mark.parametrize(("text", "kind", "pred"), [
    ("Umalis siya para bumili ng kotse.", "PURP", "BUY <SUBJ, OBJ>"),
    ("Umalis siya para kumain.", "PURP", "EAT <SUBJ>"),
    ("Umalis siya upang bumili ng isda.", "PURP", "BUY <SUBJ, OBJ>"),
    ("Umupo si Ben habang naghihintay.", "TEMP_WHILE", "HINTAY <SUBJ>"),
    ("Umalis siya bago kumain.", "TEMP_BEFORE", "EAT <SUBJ>"),
    ("Nagtanong si Derek kay Marvin, bago umalis.", "TEMP_BEFORE",
     "ALIS <SUBJ>"),  # Ramos & Cena 1990, p. 151
    ("Umalis siya pagkatapos kumain.", "TEMP_AFTER", "EAT <SUBJ>"),
    ("Umalis siya matapos kumain ng isda.", "TEMP_AFTER", "EAT <SUBJ, OBJ>"),
    ("Lumabas siya pagkakain.", "TEMP_AFTER", "EAT <SUBJ>"),
    ("Umalis siya pagdating sa bahay.", "TEMP_WHEN", "DATING <SUBJ>"),
    ("Hindi pupunta si Juan sa miting kung pagod.", "COND", "ADJ <SUBJ>"),
    ("Malakas pa rin si Manuel kahit matanda na.", "CONC", "ADJ <SUBJ>"),
    ("Umuwi na si Oscar dahil pagod.", "REAS", "ADJ <SUBJ>"),
    ("Nagmatigas si Deo, imbis na humingi ng tawad.", "INSTEAD",
     "HINGI <SUBJ, OBJ>"),
    ("Nagmatigas si Deo, imbes na humingi ng tawad.", "INSTEAD",
     "HINGI <SUBJ, OBJ>"),
    ("Nagmatigas si Deo sa halip na humingi ng tawad.", "INSTEAD",
     "HINGI <SUBJ, OBJ>"),
    # The clause with the gap comes first
    ("Pagkatapos uminom ng gamot, umalis siya.", "TEMP_AFTER",
     "INOM <SUBJ, OBJ>"),
    ("Pagdating sa bahay, natulog siya.", "TEMP_WHEN", "DATING <SUBJ>"),
    ("Para bumili ng kotse, umalis siya.", "PURP", "BUY <SUBJ, OBJ>"),
    # The *ang* phrase of the first clause (Schachter & Otanes §6.14)
    ("Hindi ko bibilhin ang damit kung mahal.", "COND", "ADJ <SUBJ>"),
    ("Matamis ang prutas na ito kung mahinog.", "COND", "HINOG <SUBJ>"),
    # Ramos & Cena 1990, p. 152: Marvin left
    ("Tinanong ni Derek si Marvin bago umalis.", "TEMP_BEFORE",
     "ALIS <SUBJ>"),
])
def test_subject_of_both_clauses(text: str, kind: str, pred: str) -> None:
    f = best(text)
    clause = _clause(f)
    assert clause.feats["SUBORD_TYPE"] == kind
    assert clause.feats["PRED"] == pred
    assert sub(clause, "SUBJ").id == sub(f, "SUBJ").id


# === The one who acts in the main clause ==================================


@pytest.mark.parametrize(("text", "main", "own"), [
    # An *ang* phrase of its own, and no actor
    ("Umuwi siya pagkatapos basahin ang sulat.", ("SUBJ",), ("OBJ-AGENT",)),
    ("Umalis siya para bilhin ang isda.", ("SUBJ",), ("OBJ-AGENT",)),
    ("Umalis siya para hindi bilhin ang isda.", ("SUBJ",), ("OBJ-AGENT",)),
    ("Umalis siya para makita si Ana.", ("SUBJ",), ("OBJ-AGENT",)),
    ("Binuksan ni Ana ang pinto para tingnan ang aso.", ("OBJ-AGENT",),
     ("OBJ-AGENT",)),
    # The *ang* phrase is a thing, and the verb has an object
    ("Hinugasan niya ang mga plato bago uminom ng kape.", ("OBJ-AGENT",),
     ("SUBJ",)),
    # Both are left out: Ramos & Cena 1990, pp. 151-152
    ("Pinunit ni Satur ang sulat bago itinapon.", ("OBJ-AGENT",),
     ("OBJ-AGENT",)),
    ("Pinunit ni Satur ang sulat bago itinapon.", ("SUBJ",), ("SUBJ",)),
    ("Binili niya ang isda para kainin.", ("OBJ-AGENT",), ("OBJ-AGENT",)),
    ("Binili niya ang isda para kainin.", ("SUBJ",), ("SUBJ",)),
    ("Sinuntok ni Derek si Marvin, bago niya pinaalis.", ("SUBJ",),
     ("SUBJ",)),
    ("Uuwi si Bob kung tatawagan mo.", ("SUBJ",), ("SUBJ",)),
])
def test_shared_phrase(text: str, main: Path, own: Path) -> None:
    f = best(text)
    assert sub(_clause(f), *own).id == sub(f, *main).id


@pytest.mark.parametrize("text", [
    # Not the plates, the sweat, or what he drinks. The mango does get ripe,
    # but nothing tells that verb from the others.
    "Hinugasan niya ang mga plato bago umalis.",
    "Tumatagaktak ang pawis ni Nestor habang nag-iisip.",
    "Ano ang iniinom niya para tumaba?",
    # "If it's cold", not "if I'm cold"
    "Hindi ako aalis kung maginaw.",
    # "When it comes to money", not "when he arrives at the money"
    "Galante si Tom pagdating sa pera.",
    # *Para* takes the basic form (Schachter & Otanes §6.16)
    "Umalis siya para kumakain.",
])
def test_no_wrong_person(text: str) -> None:
    assert readings(text) == []


@pytest.mark.parametrize("text", [
    # I clean the house, but Rosa watches the child (compare Kroeger 1991
    # ch. 4, (26)). Only the verb of the main clause tells.
    "Tinawag ako ni Rosa para linisin ang bahay.",
    "Hinalikan ako ni Rosa para bantayan ang bata.",
])
def test_actor_left_open(text: str) -> None:
    for f in readings(text):
        assert word_at(_clause(f), "OBJ-AGENT") == "PRO"
    assert readings(text)


@pytest.mark.parametrize("text", [
    "Umalis siya para bumili ng kotse.",
    "Umupo si Ben habang naghihintay.",
    "Pinunit ni Satur ang sulat bago itinapon.",
    "Hindi ko bibilhin ang damit kung mahal.",
    "Umalis siya pagdating sa bahay.",
    "Nagmatigas si Deo sa halip na humingi ng tawad.",
])
def test_one_reading(text: str) -> None:
    assert len(readings(text)) == 1


@pytest.mark.parametrize(("text", "thing"), [
    # The fish or the coffee is hot. It isn't "it's hot": see
    # ``lmt/surroundings.py``.
    ("Kinain niya ang isda dahil mainit pa.", "isda"),
    ("Kakainin ko ang isda kapag malamig na.", "isda"),
    ("Masarap ang kape at mainit pa.", "kape"),
    ("Masarap ang kape at mainit ngayon.", "kape"),
    ("Dumating ang kape pero malamig na.", "kape"),
    ("Nang dumating ang kape, mainit pa.", "kape"),
    ("Pagkatapos dumating ang kape, mainit pa.", "kape"),
])
def test_what_is_hot_or_cold(text: str, thing: str) -> None:
    f = best(text)
    [adjective] = [
        c for c in (
            f, *members(f, "ADJUNCT"), *members(f, "CONJUNCTS")
        ) if c.feats.get("ADJ_LEMMA") in ("init", "lamig")
    ]
    assert word_at(adjective, "SUBJ") == thing


# === The second clause is the main one ====================================


@pytest.mark.parametrize(("text", "pred", "own"), [
    # Schachter & Otanes §6.14
    ("Kung mahal ang damit, hindi ko bibilhin.", "BUY <SUBJ, OBJ-AGENT>",
     "SUBJ"),
    ("Kung pagod si Juan, hindi pupunta sa miting.", "PUNTA <SUBJ>", "SUBJ"),
    ("Dahil luma ang kotse, mura.", "ADJ <SUBJ>", "SUBJ"),
    # Praised and criticized: Mike and Elizabeth (Ramos & Cena 1990, p. 151)
    ("Sa halip na tulungan ni Mike si Elizabeth, sinuntok.",
     "SUNTOK <SUBJ, OBJ-AGENT>", "SUBJ"),
    ("Sa halip na tulungan ni Mike si Elizabeth, sinuntok.",
     "SUNTOK <SUBJ, OBJ-AGENT>", "OBJ-AGENT"),
    # The main clause comes first here, as in the audit sentence *Mura kasi
    # luma ang kotseng nabili niya*
    ("Mura kasi luma ang kotse.", "ADJ <SUBJ>", "SUBJ"),
    ("Mura dahil luma ang kotse.", "ADJ <SUBJ>", "SUBJ"),
])
def test_main_clause_lacks_it(text: str, pred: str, own: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == pred
    assert sub(f, own).id == sub(_clause(f), own).id
    assert word_at(f, own) not in ("PRO", "NOM", "GEN")


@pytest.mark.parametrize("text", [
    # He may be the one who leaves, or a command
    "Kung kakainin niya ang isda, umalis.",
    "Kung pagod si Ana, matulog.",
    # Somebody else may be happy about it
    "Masaya kasi matalino ang bata.",
])
def test_main_clause_not_settled(text: str) -> None:
    assert readings(text) == []


@pytest.mark.parametrize(("text", "subject"), [
    ("Natulog si Minda, imbis na nagbantay siya.", "NOM"),
    ("Imbis na tumakbo si Marcial, umalis siya.", "marcial"),
])
def test_instead_of_a_whole_clause(text: str, subject: str) -> None:
    clause = _clause(best(text))
    assert clause.feats["SUBORD_TYPE"] == "INSTEAD"
    assert word_at(clause, "SUBJ") == subject


# === Joined verbs =========================================================


def _joined(f: FStructure) -> dict[str, FStructure]:
    """The clauses that *at* and the like join in `f`, by verb."""
    return {
        str(member.feats["PRED"]).split()[0]: member
        for member in members(f, "CONJUNCTS")
    }


@pytest.mark.parametrize(("text", "verbs"), [
    # The *ang* phrase comes last (Schachter & Otanes §7.19, Kroeger 1991
    # §2.8, (30))
    ("Kumain at uminom ang bata.", ["EAT", "INOM"]),
    ("Kumain at uminom ng tubig ang bata.", ["EAT", "INOM"]),
    ("Pumunta sa tindahan at bumili ang kapatid ko ng bigas.",
     ["PUNTA", "BUY"]),
    ("Kumanta, sumayaw at tumawa ang mga bata.", ["KANTA", "SAYAW", "TAWA"]),
    ("Kumanta, sumayaw, at tumawa ang mga bata.",
     ["KANTA", "SAYAW", "TAWA"]),
    # It comes after the first verb
    ("Kumain ang bata at uminom.", ["EAT", "INOM"]),
    ("Kumain siya ng isda at uminom ng tubig.", ["EAT", "INOM"]),
    ("Kumain siya, uminom, at natulog.", ["EAT", "INOM", "TULOG"]),
    ("Kakain ka o manonood ng sine?", ["EAT", "NOOD"]),
    # Two actors, one thing: Kroeger 1991 §2.8, (28)
    ("Huhugasan ko at pupunasan mo ang mga plato.", ["HUGAS", "PUNAS"]),
])
def test_joined_verbs_share_the_subject(text: str, verbs: list[str]) -> None:
    clauses = _joined(best(text))
    assert sorted(clauses) == sorted(verbs)
    assert len({sub(c, "SUBJ").id for c in clauses.values()}) == 1


@pytest.mark.parametrize(("text", "first", "second"), [
    # Kroeger 1991 ch. 5, note 58
    ("Niluto at kinain ko ang isda.", "LUTO", "EAT"),
    ("Niluto ko ang isda at kinain.", "LUTO", "EAT"),
])
def test_joined_verbs_share_both(text: str, first: str, second: str) -> None:
    clauses = _joined(best(text))
    for name in ("SUBJ", "OBJ-AGENT"):
        assert sub(clauses[first], name).id == sub(clauses[second], name).id
    assert word_at(clauses[first], "SUBJ") == "isda"
    assert word_at(clauses[first], "OBJ-AGENT") == "GEN"


@pytest.mark.parametrize(("text", "actor", "verb"), [
    # Kroeger 1991 §2.8, (31): David left. The one who acts goes on acting.
    ("Hinalikan ni David si Linda at umalis.", "david", "ALIS"),
    ("Hinalikan ni David si Linda at saka umalis.", "david", "ALIS"),
    ("Binuksan ni Ana ang pinto at umalis.", "ana", "ALIS"),
])
def test_second_verb_has_the_actor(text: str, actor: str, verb: str) -> None:
    clauses = _joined(best(text))
    assert word_at(clauses[verb], "SUBJ") == actor


@pytest.mark.parametrize(("text", "subject"), [
    # Schachter & Otanes §6.16, Kroeger 1991 §2.6, (22): the child cried
    ("Tinukso ni Juan ang bata, kaya umiyak.", "bata"),
    # Kroeger 1991 §2.8, after (30): scolded by the teacher
    ("Tinukso si Juan ng mga kaibigan at sinuntok ng guro.", "juan"),
    ("Luma ang bahay, pero maganda.", "bahay"),
    ("Matalino si Ana at mabait.", "ana"),
])
def test_second_clause_has_the_ang_phrase(text: str, subject: str) -> None:
    f = best(text)
    assert [word_at(c, "SUBJ") for c in members(f, "CONJUNCTS")] == [
        subject, subject,
    ]


def test_three_wanted_actions() -> None:
    f = best("Gusto kong matulog, kumain, at uminom.")
    clauses = _joined(sub(f, "XCOMP"))
    assert sorted(clauses) == ["EAT", "INOM", "TULOG"]
    assert {sub(c, "SUBJ").id for c in clauses.values()} == {
        sub(f, "SUBJ").id
    }


def test_joined_verbs_after_pagkatapos() -> None:
    f = best("Pagkatapos kumain at uminom ni Ana, umalis siya.")
    clauses = _joined(_clause(f))
    assert sorted(clauses) == ["EAT", "INOM"]
    assert {word_at(c, "SUBJ") for c in clauses.values()} == {"ana"}


@pytest.mark.parametrize("text", [
    "Pumunta at binili niya ang isda.",  # the fish didn't go
    "Pinitas niya ang mangga at nahulog.",  # she or the mango
    "Binigyan si Ben ng pabor, at umalis.",  # not the favor
    "Kumain kayo ng kendi at matatamis.",  # "sweets", not a verb
    "Nasira ang makinilya kaya natagalan.",  # not the typewriter
])
def test_joined_verbs_not_settled(text: str) -> None:
    assert readings(text) == []


@pytest.mark.parametrize("text", [
    "Kumain at uminom ang bata.",
    "Kumain ang bata at uminom.",
    "Kumanta, sumayaw, at tumawa ang mga bata.",
    "Niluto at kinain ko ang isda.",
    "Hinalikan ni David si Linda at umalis.",
])
def test_one_reading_of_joined_verbs(text: str) -> None:
    assert len(readings(text)) == 1


def test_one_who_does_both() -> None:
    f = best("Siya ang kumakain at kumakanta.")
    assert f.feats["PRED"] == "BE-PRON <SUBJ>"
    assert "COORD" not in f.feats


@pytest.mark.parametrize(("text", "case"), [
    # The pronoun belongs to the second clause
    ("Masarap ang isda pero busog na ako.", "NOM"),
    ("Kung gusto mo, isama mo sila.", "NOM"),
])
def test_pronoun_of_the_second_clause(text: str, case: str) -> None:
    f = best(text)
    clauses = [*members(f, "CONJUNCTS"), f]
    last = next(
        c for c in clauses
        if c.feats.get("ADJ_LEMMA") == "busog"
        or str(c.feats.get("PRED")).startswith("SAMA")
    )
    assert word_at(last, "SUBJ") == case


@pytest.mark.parametrize("text", [
    "Mayaman na siya, pero nagtatrabaho pa siya.",  # Ramos & Cena, p. 122
    "Mayaman na siya pero nagtatrabaho pa siya.",
    "Umalis na si Ana, at umiiyak pa si Ben.",
])
def test_each_clause_has_its_particle(text: str) -> None:
    f = best(text)
    assert "ADJ" not in f.feats
    assert [len(members(c, "ADJ")) for c in members(f, "CONJUNCTS")] == [1, 1]


def test_owner_is_not_the_actor_of_both() -> None:
    f = best("Pupunta siya sa Maynila kung papayagan siya ng Tatay.")
    assert word_at(_clause(f), "OBJ-AGENT") == "tatay"
