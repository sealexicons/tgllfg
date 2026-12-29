# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""What time or day it is (#334): *Alas dos na*, *Ala una na ba?*, *Lunes
ngayon*, *Alas otso na at umalis siya* and *Umalis siya bago mag-alas singko*.

Such a sentence has no subject. Schachter & Otanes 1972 §7.21 find that *na*,
*pa* or a time such as *ngayon* goes with it "more or less obligatorily"; see
also Ramos & Cena 1990, "Subjectless Sentences". *Mag-alas singko* "be five
o'clock" is for a time that is still to come, after *bago* or as *mag-aalas
singko na* (Schachter & Otanes 1972 §6.15 (4.a) and §7.21).
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, joined_clauses, readings, sub, subordinate_clause


def _members(f: FStructure, name: str) -> list[FStructure]:
    members = f.feats.get(name, frozenset())
    assert isinstance(members, frozenset)
    return [m for m in members if isinstance(m, FStructure)]


def _particles(clause: FStructure) -> set[object]:
    return {
        m.feats["ASPECT_PART"] for m in _members(clause, "ADJ")
        if "ASPECT_PART" in m.feats
    }


@pytest.mark.parametrize(("text", "hour", "particle"), [
    ("Alas dos na.", "2", "ALREADY"),
    ("Alas-tres na pala.", "3", "ALREADY"),
    ("Ala una na.", "1", "ALREADY"),
    ("Ala una na ba?", "1", "ALREADY"),
    ("Alas dose na ba?", "12", "ALREADY"),
    ("Alas dose y medya na ba?", "12", "ALREADY"),
    ("Alas singko pa lang.", "5", "STILL"),
    ("Alas singko na ngayon.", "5", "ALREADY"),
    ("Alas singko na ngayon sa Los Angeles.", "5", "ALREADY"),
    ("Alas otso na ng gabi.", "8", "ALREADY"),
    ("Mga alas otso na.", "8", "ALREADY"),
])
def test_clock_time(text: str, hour: str, particle: str) -> None:
    f = best(text)
    assert (f.feats["PRED"], f.feats["TIME_VALUE"]) == ("BE-TIME", hour)
    assert _particles(f) == {particle}
    assert "SUBJ" not in f.feats


@pytest.mark.parametrize(("text", "name"), [
    ("Lunes ngayon.", "lunes"), ("Lunes na ngayon.", "lunes"),
    ("Lunes ba ngayon?", "lunes"), ("Pasko bukas.", "pasko"),
    ("Ngayon ay Lunes.", "lunes"), ("Bukas ay Pasko.", "pasko"),
])
def test_day(text: str, name: str) -> None:
    f = best(text)
    assert (f.feats["PRED"], f.feats["LEMMA"]) == ("BE-TIME", name)
    [when] = _members(f, "ADJUNCT")
    assert when.feats["LEMMA"] in ("ngayon", "bukas")
    assert "SUBJ" not in f.feats


@pytest.mark.parametrize("text", ["Lunes na.", "Lunes na ba?", "Pasko na."])
def test_day_with_na(text: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "BE-TIME"
    assert _particles(f) == {"ALREADY"}


@pytest.mark.parametrize(("text", "verb"), [
    ("Alas otso na at umalis siya.", "ALIS"),
    ("Alas otso na at umalis si Ana.", "ALIS"),
    ("Alas dose na pero kumakain pa siya.", "EAT"),
])
def test_joined_to_a_clause(text: str, verb: str) -> None:
    clauses = joined_clauses(best(text))
    assert clauses.keys() == {"BE-TIME", verb}
    assert _particles(clauses["BE-TIME"]) == {"ALREADY"}
    assert "ALREADY" not in _particles(clauses[verb])


def test_beside_another_clause() -> None:
    """The particles stay with the time."""
    f = best("Alas singko pa lang, madilim na.")
    clauses = joined_clauses(f)
    assert f.feats["COORD"] == "JUXT"
    assert _particles(clauses["BE-TIME"]) == {"STILL"}
    assert _particles(clauses["dilim"]) == {"ALREADY"}


def test_joined_without_na() -> None:
    """A bare clock time isn't a sentence that another one can be joined to
    (Schachter & Otanes 1972 §7.21)."""
    assert not readings("Alas otso at umalis siya.")


@pytest.mark.parametrize("text", [
    "Umuwi ako nang alas otso at umalis siya.",
    "Pumapasok ako nang alas otso at umuuwi ako nang alas singko.",
])
def test_when_it_happened_is_no_joined_clause(text: str) -> None:
    for f in readings(text):
        for clause in _members(f, "CONJUNCTS") or [f]:
            assert clause.feats["PRED"] != "BE-TIME"
            for when in _members(clause, "ADJUNCT"):
                assert "CONJUNCTS" not in when.feats


@pytest.mark.parametrize(("text", "hour"), [
    ("Alas otso na nang umalis siya.", "8"),
    ("Alas dose na nang dumating si Ana.", "12"),
])
def test_with_a_clause_that_says_what_happened_then(
    text: str, hour: str
) -> None:
    """"It was already eight when she left.\""""
    f = best(text)
    assert (f.feats["PRED"], f.feats["TIME_VALUE"]) == ("BE-TIME", hour)
    assert subordinate_clause(f).feats["SUBORD_TYPE"] == "TEMP_WHEN"


@pytest.mark.parametrize(("text", "hour"), [
    ("Umalis siya bago mag-alas singko.", "5"),
    ("Umalis siya bago mag-ala una.", "1"),
    ("Magpasyal tayo bago mag-ala-una.", "1"),
    ("Bago mag-alas singko, umalis siya.", "5"),
    ("Umalis siya bago mag-alas singko ng hapon.", "5"),
])
def test_before_a_clock_time(text: str, hour: str) -> None:
    f = best(text)
    assert f.feats["PRED"] != "BE-TIME"
    when = subordinate_clause(f)
    assert (
        when.feats["SUBORD_TYPE"], when.feats["PRED"],
        when.feats["TIME_VALUE"], when.feats["ASPECT"], when.feats["MOOD"],
    ) == ("TEMP_BEFORE", "BE-TIME", hour, "CTPL", "SOC")


@pytest.mark.parametrize(("text", "hour"), [
    ("Mag-aalas dos na.", "2"), ("Mag-aala una na.", "1"),
])
def test_soon(text: str, hour: str) -> None:
    f = best(text)
    assert (
        f.feats["PRED"], f.feats["TIME_VALUE"], f.feats["ASPECT"],
        f.feats["MOOD"],
    ) == ("BE-TIME", hour, "CTPL", "IND")
    assert _particles(f) == {"ALREADY"}


def test_a_time_before_the_verb_is_still_the_focus() -> None:
    f = best("Alas otso na siya kumain.")
    assert f.feats["PRED"] == "EAT <SUBJ>"
    assert sub(f, "FOCUS").feats["TIME_VALUE"] == "8"
