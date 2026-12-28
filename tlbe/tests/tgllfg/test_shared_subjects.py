# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""One person or thing in two clauses that is said only once (#332)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.lmt import members

from .fstructures import (
    best, joined_clauses, readings, sub, subordinate_clause, word_at,
)

Path = tuple[str, ...]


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
    ("Kahit pagod, nagluto si Ana.", "CONC", "ADJ <SUBJ>"),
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
    clause = subordinate_clause(f)
    assert clause.feats["SUBORD_TYPE"] == kind
    assert clause.feats["PRED"] == pred
    assert sub(clause, "SUBJ").id == sub(f, "SUBJ").id


# === The one who acts in the main clause ==================================


@pytest.mark.parametrize(("text", "main", "own"), [
    # An *ang* phrase of its own, and no actor
    ("Umuwi siya pagkatapos basahin ang sulat.", ("SUBJ",), ("OBJ-AGENT",)),
    ("Umalis siya para bilhin ang isda.", ("SUBJ",), ("OBJ-AGENT",)),
    ("Pagkatapos basahin ang sulat, umuwi siya.", ("SUBJ",),
     ("OBJ-AGENT",)),
    ("Bago basahin ang sulat, umuwi si Ana.", ("SUBJ",), ("OBJ-AGENT",)),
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
    assert sub(subordinate_clause(f), *own).id == sub(f, *main).id


@pytest.mark.parametrize("text", [
    # Not the plates, the sweat, or what he drinks. The mango does get ripe,
    # but nothing tells that verb from the others.
    "Hinugasan niya ang mga plato bago umalis.",
    "Tumatagaktak ang pawis ni Nestor habang nag-iisip.",
    "Ano ang iniinom niya para tumaba?",
    # "If it's cold", not "if I'm cold"
    "Hindi ako aalis kung maginaw.",
    "Kung maalon, umuwi tayo.",
    # "When it comes to money", not "when he arrives at the money"
    "Galante si Tom pagdating sa pera.",
    # *Para* takes the basic form (Schachter & Otanes §6.16)
    "Umalis siya para kumakain.",
    # The fish is eaten and is salty, and not the one who bought it
    "Bumili ako ng isda para kainin ni Ana.",
    "Bumili siya ng kotse dahil mura.",
    # The one who is hungry is a ng phrase, and the fish isn't hungry
    "Kinain niya ang isda dahil gutom.",
    "Binasa niya ang libro kahit pagod.",
    # Not "the car's child bought"
    "Bumili ang babae ng kotse dahil mura.",
    # What is washed isn't said, but nobody washes himself without *sarili*
    "Umalis ka bago mo hugasan.",
])
def test_no_wrong_person(text: str) -> None:
    assert readings(text) == []


@pytest.mark.parametrize(("text", "wanter"), [
    # "If you want to", not "if you like yourself", and not "if you like us"
    ("Kung gusto mo, kumain ka.", "GEN"),
    ("Kung gusto mo, kumain tayo.", "GEN"),
    ("Kung gusto mo, isama mo na rin sila.", "GEN"),
    ("Kung gusto mo, bilhin mo ang damit.", "GEN"),
    ("Aalis ako kung gusto mo.", "GEN"),
    ("Umalis si Ana kahit ayaw ni Ben.", "ben"),
    ("Umalis si Ana dahil gusto niya.", "GEN"),
    ("Bumili siya ng kotse dahil gusto niya.", "GEN"),
])
def test_wanting_to(text: str, wanter: str) -> None:
    [f] = readings(text)
    clause = subordinate_clause(f)
    assert word_at(clause, "OBJ-AGENT") == wanter
    assert word_at(clause, "SUBJ") == "PRO"


@pytest.mark.parametrize("text", [
    "Kumain siya ng isda dahil gutom.",
    "Uminom siya ng tubig dahil uhaw.",
    "Kapag pagod, umiinom siya ng kape.",
    "Kahit gutom, hindi siya kumain ng isda.",
    "Kahit pagod na, nagluto pa rin siya ng hapunan.",
])
def test_a_person_is_hungry_or_tired(text: str) -> None:
    f = best(text)
    assert sub(subordinate_clause(f), "SUBJ").id == sub(f, "SUBJ").id


@pytest.mark.parametrize("text", [
    "Kahit mahal, bumili siya ng kotse.",
    "Kahit malayo, huwag kang matakot.",
    "Kahit pagod, niluto niya ang isda.",
])
def test_adjective_left_open(text: str) -> None:
    """Nothing tells whether the car or something else is expensive."""
    [f] = readings(text)
    assert "SUBJ" not in subordinate_clause(f).feats


def test_wanting_the_thing_in_the_main_clause() -> None:
    [f] = readings("Binili ko ang damit dahil gusto ko.")
    assert word_at(subordinate_clause(f), "SUBJ") == "damit"


@pytest.mark.parametrize("text", [
    "Umalis siya dahil umuulan.",
    "Umalis siya at umuulan na.",
])
def test_nobody_rains(text: str) -> None:
    for f in readings(text):
        clauses = [*members(f, "ADJUNCT"), *members(f, "CONJUNCTS")]
        [rain] = [c for c in clauses if c.feats["PRED"] == "ULAN <SUBJ>"]
        assert word_at(rain, "SUBJ") == "PRO"
    assert readings(text)


@pytest.mark.parametrize(("text", "particle"), [
    ("Malakas pa rin si Manuel kahit matanda na.", "ALREADY"),
    ("Umalis siya dahil kumain na.", "ALREADY"),
    ("Kumain siya habang naghihintay pa.", "STILL"),
    ("Kahit pagod na, nagluto pa rin si Ana.", "ALREADY"),
])
def test_particle_of_a_clause_without_its_subject(
    text: str, particle: str
) -> None:
    f = best(text)
    clause = subordinate_clause(f)
    assert word_at(clause, "SUBJ") == word_at(f, "SUBJ")
    assert [p.feats.get("ASPECT_PART") for p in members(clause, "ADJ")] == [
        particle
    ]
    assert particle not in {
        p.feats.get("ASPECT_PART") for p in members(f, "ADJ")
    }


@pytest.mark.parametrize("text", [
    # I clean the house, but Rosa watches the child (compare Kroeger 1991
    # ch. 4, (26)). Only the verb of the main clause tells.
    "Tinawag ako ni Rosa para linisin ang bahay.",
    "Hinalikan ako ni Rosa para bantayan ang bata.",
    # Ana didn't steal the car, and nobody helps herself without *sarili*
    "Dahil ninakaw ang kotse, umiyak si Ana.",
    "Umiyak si Ana dahil ninakaw ang kotse.",
    "Dahil tinulungan siya, nagpasalamat siya.",
    "Kapag tinawag si Ana, umiiyak siya.",
    "Kapag niluto ang isda, masarap ito.",
])
def test_actor_left_open(text: str) -> None:
    for f in readings(text):
        assert word_at(subordinate_clause(f), "OBJ-AGENT") == "PRO"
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
    ("Kapag malamig na, inumin mo ang kape.", "kape"),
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


def test_the_coffee_that_she_said_was_cold() -> None:
    said = sub(best("Sinabi niya na dumating ang kape pero malamig na."), "SUBJ")
    assert {word_at(c, "SUBJ") for c in members(said, "CONJUNCTS")} == {"kape"}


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
    assert sub(f, own).id == sub(subordinate_clause(f), own).id
    assert word_at(f, own) not in ("PRO", "NOM", "GEN")


@pytest.mark.parametrize("text", [
    # He may be the one who leaves, or a command
    "Kung kakainin niya ang isda, umalis.",
    "Kung pagod si Ana, matulog.",
    # Somebody else may be happy about it
    "Masaya kasi matalino ang bata.",
    # What was seen isn't said, and nobody says "you" to me
    "Kung nakita mo, sabihin mo sa akin.",
])
def test_main_clause_not_settled(text: str) -> None:
    assert readings(text) == []


@pytest.mark.parametrize(("text", "subject"), [
    ("Natulog si Minda, imbis na nagbantay siya.", "NOM"),
    ("Imbis na tumakbo si Marcial, umalis siya.", "marcial"),
])
def test_instead_of_a_whole_clause(text: str, subject: str) -> None:
    clause = subordinate_clause(best(text))
    assert clause.feats["SUBORD_TYPE"] == "INSTEAD"
    assert word_at(clause, "SUBJ") == subject


# === Joined verbs =========================================================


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
    clauses = joined_clauses(best(text))
    assert sorted(clauses) == sorted(verbs)
    assert len({sub(c, "SUBJ").id for c in clauses.values()}) == 1


@pytest.mark.parametrize(("text", "first", "second"), [
    # Kroeger 1991 ch. 5, note 58
    ("Niluto at kinain ko ang isda.", "LUTO", "EAT"),
    ("Niluto ko ang isda at kinain.", "LUTO", "EAT"),
])
def test_joined_verbs_share_both(text: str, first: str, second: str) -> None:
    clauses = joined_clauses(best(text))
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
    clauses = joined_clauses(best(text))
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
    clauses = joined_clauses(sub(f, "XCOMP"))
    assert sorted(clauses) == ["EAT", "INOM", "TULOG"]
    assert {sub(c, "SUBJ").id for c in clauses.values()} == {
        sub(f, "SUBJ").id
    }


def test_joined_verbs_after_pagkatapos() -> None:
    f = best("Pagkatapos kumain at uminom ni Ana, umalis siya.")
    clauses = joined_clauses(subordinate_clause(f))
    assert sorted(clauses) == ["EAT", "INOM"]
    assert {word_at(c, "SUBJ") for c in clauses.values()} == {"ana"}


@pytest.mark.parametrize("text", [
    "Pumunta at binili niya ang isda.",  # the fish didn't go
    "Pinitas niya ang mangga at nahulog.",  # she or the mango
    "Binigyan si Ben ng pabor, at umalis.",  # not the favor
    "Kumain kayo ng kendi at matatamis.",  # "sweets", not a verb
    "Nasira ang makinilya kaya natagalan.",  # not the typewriter
    # The fish, and not the cook
    "Nagluto si Ana ng isda at kinain ni Ben.",
    "Bumili si Ana ng isda at niluto niya.",
    "Bumili si Ana ng isda kaya niluto ni Ben.",
    "Bumili siya ng baso pero nabasag.",
    "Kumain ako ng isda pero maalat.",
    "Bumili siya ng kotse at ibinenta ni Ben.",
    "Nagluto ang nanay ng isda at kinain ni Ben.",
    "Nagluto si Ana at kinain ni Ben.",
    "Sumulat si Ana at binasa ni Ben.",
    # Nobody does it to himself without *sarili*
    "Kumain ka at hugasan mo.",
    "Umalis ako at tinulungan ko.",
    "Umalis siya at tinulungan niya.",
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


@pytest.mark.parametrize(("text", "who"), [
    ("Umiyak ang bata at niyakap ng nanay.", "bata"),
    ("Dumating siya at niyakap ko.", "NOM"),
    ("Humingi siya ng tulong at tinulungan ni Ana.", "NOM"),
    ("Humingi siya ng pera at binigyan ko.", "NOM"),
    ("Umiyak ang bata at pinakain ng nanay.", "bata"),
    ("Umalis si Ana at sinulatan ni Ben.", "ana"),
    ("Kumain si Ana ng isda at uminom ng tubig.", "ana"),
])
def test_ang_phrase_of_both(text: str, who: str) -> None:
    f = best(text)
    assert {word_at(c, "SUBJ") for c in members(f, "CONJUNCTS")} == {who}


@pytest.mark.parametrize("text", [
    "Inulan ang Maynila, at nilindol pa.",
    "Binaha at nilindol ang Maynila.",
])
def test_a_city_can_be_flooded(text: str) -> None:
    f = best(text)
    assert {word_at(c, "SUBJ") for c in members(f, "CONJUNCTS")} == {"maynila"}


@pytest.mark.parametrize("text", [
    "Hindi kumain at uminom si Ana.",
    "Hindi siya kumain at uminom.", "Hindi ka ba kumain at uminom?",
    # Ramos & Goulet 1981 (Conversational), p. 55
    "Hindi ako tumakbo, kumanta, at umalis.",
])
def test_hindi_is_about_all_the_verbs(text: str) -> None:
    f = best(text)
    assert f.feats["POLARITY"] == "NEG"
    assert not any("POLARITY" in c.feats for c in members(f, "CONJUNCTS"))


def test_hindi_before_a_whole_clause() -> None:
    """The child didn't listen, but left. With *o* neither is true."""
    f = best("Hindi nakinig ang bata at umalis.")
    assert "POLARITY" not in f.feats
    assert {
        str(c.feats["PRED"]).split()[0]: c.feats.get("POLARITY")
        for c in members(f, "CONJUNCTS")
    } == {"KINIG": "NEG", "ALIS": None}
    assert best("Hindi umalis si Ana o kumain.").feats["POLARITY"] == "NEG"


@pytest.mark.parametrize("text", [
    "Hindi siya umalis at hindi rin natulog.",
    "Hindi kumain si Ana at hindi natulog.",
    "Huwag kang umalis at huwag umiyak.",
])
def test_each_verb_has_its_hindi(text: str) -> None:
    f = best(text)
    assert "POLARITY" not in f.feats
    assert {c.feats["POLARITY"] for c in members(f, "CONJUNCTS")} == {"NEG"}


def test_hindi_is_about_the_second_verb() -> None:
    # Ramos & Cena 1990, "Conjoining"
    f = best("Itaas mo ang laruan mo at nang hindi niya maabot.")
    assert "POLARITY" not in f.feats
    clauses = joined_clauses(f)
    assert clauses["ABOT"].feats["POLARITY"] == "NEG"
    assert "POLARITY" not in clauses["TAAS"].feats


def _verbs_joined_inside(f: FStructure, *path: str) -> list[str]:
    assert "CONJUNCTS" not in f.feats
    return sorted(joined_clauses(sub(f, *path)))


@pytest.mark.parametrize(("text", "where", "verbs"), [
    ("Sinabi ni Ana na umalis si Ben at kumain ng isda.", "SUBJ",
     ["ALIS", "EAT"]),
    ("Alam ko na umalis si Ben at kumain ng isda.", "COMP", ["ALIS", "EAT"]),
    ("Akala ko umalis si Ben at kumain ng isda.", "COMP", ["ALIS", "EAT"]),
    ("Gusto kong umalis si Ben at matulog.", "COMP", ["ALIS", "TULOG"]),
    ("Gusto ko siyang umalis at matulog.", "COMP", ["ALIS", "TULOG"]),
    ("Gusto niya akong umalis at matulog.", "COMP", ["ALIS", "TULOG"]),
    ("Inutusan ko si Ben na pumunta sa palengke at bumili ng isda.", "XCOMP",
     ["BUY", "PUNTA"]),
    ("Pinilit niya akong umalis at matulog.", "XCOMP", ["ALIS", "TULOG"]),
    ("Hayaan mo siyang umalis at matulog.", "XCOMP", ["ALIS", "TULOG"]),
    ("Naisip ni Ana na umuwi at matulog.", "SUBJ", ["TULOG", "UWI"]),
])
def test_verb_joined_inside_the_clause(
    text: str, where: str, verbs: list[str]
) -> None:
    """The second verb goes with the nearest one: Ben ate the fish."""
    f = best(text)
    assert _verbs_joined_inside(f, where) == verbs


def test_verb_that_cannot_be_inside() -> None:
    """*Nagluto* isn't what somebody should do. That would be *magluto*."""
    f = best("Pinilit niya akong umalis at nagluto ng isda.")
    assert sorted(joined_clauses(f)) == ["FORCE", "LUTO"]


def test_time_clause_goes_with_the_nearest_verb() -> None:
    f = best("Gusto ni Ana na umalis si Ben pagkatapos kumain.")
    assert "ADJUNCT" not in f.feats
    assert word_at(subordinate_clause(sub(f, "COMP")), "SUBJ") == "ben"
    # No rule has a clause of time inside this one yet
    assert readings("Gusto ko siyang umalis pagkatapos kumain.") == []


def test_who_eats_is_who_helps() -> None:
    f = best("Gusto kong tulungan si Ben pagkatapos kumain.")
    assert sub(subordinate_clause(f), "SUBJ").id == sub(f, "SUBJ").id


def test_clause_after_pero_is_outside() -> None:
    f = best("Gusto kong kumain pero pagod ako.")
    assert f.feats["COORD"] == "BUT"
    assert sorted(joined_clauses(f)) == ["WANT", "pagod"]


@pytest.mark.parametrize("text", [
    "Umuwi siya dahil umulan at bumaha.",
    "Handa kayo sakali mang umulan at bumaha.",
])
def test_two_weather_verbs_are_one_reason(text: str) -> None:
    f = best(text)
    assert sorted(joined_clauses(subordinate_clause(f))) == ["BAHA", "ULAN"]


def test_weather_in_a_clause_of_a_clause() -> None:
    f = best("Magbotas kayo para nakahanda kayo sakali mang umulan at bumaha.")
    assert "CONJUNCTS" not in f.feats
    rain = subordinate_clause(subordinate_clause(f))
    assert sorted(joined_clauses(rain)) == ["BAHA", "ULAN"]


@pytest.mark.parametrize("text", [
    "Ano ang sinabi ni Ana para ipagtanggol si Ben?",
    "Ano ang ginawa ni Ana para ipakita ang isda?",
])
def test_what_is_said_does_not_act(text: str) -> None:
    """It is Ana who defends Ben. She is inside the *ang* phrase, so the clause
    can't have her as its actor."""
    for f in readings(text):
        assert word_at(subordinate_clause(f), "OBJ-AGENT") == "PRO"
    assert readings(text)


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
    assert word_at(subordinate_clause(f), "OBJ-AGENT") == "tatay"


# === What is done to people, and what is done to things ===================


@pytest.mark.parametrize(("text", "verb", "whom"), [
    ("Nagnakaw ng pera si Ben at hinuli ng pulis.", "HULI", "ben"),
    ("Kumain ng kendi ang bata kaya pinagalitan ng nanay.", "GALIT", "bata"),
    ("Uminom siya ng gatas at pinatulog ng nanay.", "CAUSE-TULOG", "NOM"),
])
def test_somebody_has_it_done_to_him(text: str, verb: str, whom: str) -> None:
    """Nobody catches money or scolds candy."""
    clause = joined_clauses(best(text))[verb]
    assert word_at(clause, "SUBJ") == whom


def test_somebody_is_called() -> None:
    f = best("Kumain siya ng isda habang tinatawag ni Ana.")
    clause = subordinate_clause(f)
    assert word_at(clause, "OBJ-AGENT") == "ana"
    assert sub(clause, "SUBJ").id == sub(f, "SUBJ").id


@pytest.mark.parametrize("text", [
    # The fish gets cold, and the ball falls
    "Sinubukan niyang kainin ang isda bago lumamig.",
    "Subukan mong kunin ang bola bago mahulog.",
    "Sinubukan niyang ayusin ang kotse dahil nasira.",
    "Gusto kong ayusin ang kotse dahil nasira.",
    "Gusto kong bilhin ang kotse dahil mura.",
    # Ben goes home
    "Sinubukan niyang tulungan si Ben para makauwi.",
    # Nobody sleeps before being eaten
    "Umalis si Ana para kainin ni Ben.",
    "Umiiyak si Ana tuwing umalis.",
])
def test_who_or_what_is_left_open(text: str) -> None:
    assert readings(text) == []


def test_not_the_food_sleeps() -> None:
    for f in readings("Ano ang gusto mong kainin bago matulog?"):
        assert word_at(subordinate_clause(f), "SUBJ") == "GEN"


def test_ben_calls_her() -> None:
    f = best("Umalis siya bago tawagin siya ni Ben.")
    assert word_at(subordinate_clause(f), "OBJ-AGENT") == "ben"


def test_is_he_tired() -> None:
    [f] = readings("Umalis siya dahil pagod ba.")
    assert "ADJ" not in subordinate_clause(f).feats
