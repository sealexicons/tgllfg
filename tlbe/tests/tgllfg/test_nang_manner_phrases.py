# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Manner phrases with *nang* after the subject (issue #268).

``Tumakbo siya nang mabilis.`` "He ran fast." The adjective describes
the action, so it belongs in the clause's ``ADJ``, where the older
pre-subject rule (``Tumakbo nang mabilis ang bata.``) puts it. It never
modifies the noun before *nang*: that takes the linker *na* / *-ng*.
"""

from collections.abc import Iterator

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _nodes(
    f: FStructure, seen: set[int] | None = None
) -> Iterator[FStructure]:
    """Every distinct f-structure reachable from ``f``."""
    seen = set() if seen is None else seen
    if id(f) in seen:
        return
    seen.add(id(f))
    yield f
    for value in f.feats.values():
        members = value if isinstance(value, frozenset) else [value]
        for member in members:
            if isinstance(member, FStructure):
                yield from _nodes(member, seen)


def _lemmas(f: FStructure, slot: str) -> list[str]:
    return [m.feats.get("LEMMA") for m in f.feats.get(slot, ())]


def _clauses(sentence: str) -> list[FStructure]:
    parses = parse_text(sentence, n_best=50)
    assert parses, f"{sentence!r} did not parse"
    return [p[1] for p in parses]


def _assert_modifies_clause_only(
    sentence: str, pred: str, manner: str
) -> None:
    """In every parse, ``manner`` modifies the clause and no noun."""
    for f in _clauses(sentence):
        assert f.feats["PRED"].split()[0] == pred
        assert _lemmas(f, "ADJ").count(manner) == 1
        assert not any(manner in _lemmas(n, "ADJ-MOD") for n in _nodes(f))


class TestActorVoice:
    @pytest.mark.parametrize("sentence, pred, manner", [
        # Pronoun subject. *Lumakad*, *Kumanta* and *Sumigaw* are
        # attested.
        ("Tumakbo siya nang mabilis.", "TAKBO", "bilis"),
        ("Lumakad siya nang mabilis.", "WALK", "bilis"),
        ("Kumanta siya nang maganda.", "KANTA", "ganda"),
        ("Sumigaw siya nang malakas.", "SHOUT", "lakas"),
        ("Kumain ako nang mabilis.", "EAT", "bilis"),
        ("Hindi siya tumakbo nang mabilis.", "TAKBO", "bilis"),
        # Noun subject.
        ("Tumakbo ang bata nang mabilis.", "TAKBO", "bilis"),
        ("Naglakad si Pedro nang mabilis.", "WALK", "bilis"),
        ("Hindi tumakbo ang bata nang mabilis.", "TAKBO", "bilis"),
        # With an object or a place phrase between.
        ("Kumain siya ng isda nang mabilis.", "EAT", "bilis"),
        ("Tumakbo siya sa bahay nang mabilis.", "TAKBO", "bilis"),
        # Before the subject, alone or after another phrase.
        ("Tumakbo nang mabilis ang bata.", "TAKBO", "bilis"),
        ("Kumain ng isda nang mabilis ang bata.", "EAT", "bilis"),
        ("Tumakbo sa bahay nang mabilis ang bata.", "TAKBO", "bilis"),
    ])
    def test_manner_modifies_clause_only(
        self, sentence: str, pred: str, manner: str
    ) -> None:
        _assert_modifies_clause_only(sentence, pred, manner)


class TestObjectVoice:
    """Clause-final only; the other positions are issue #269."""

    @pytest.mark.parametrize("sentence", [
        "Kinain ko ang isda nang mabilis.",
        "Kinain ng bata ang isda nang mabilis.",
    ])
    def test_manner_modifies_clause_only(self, sentence: str) -> None:
        _assert_modifies_clause_only(sentence, "EAT", "bilis")


class TestControlComplement:
    """``Gusto kong tumakbo nang mabilis.`` "I want to run fast": the
    running is fast, not the wanting."""

    @pytest.mark.parametrize("sentence, pred", [
        ("Gusto kong tumakbo nang mabilis.", "TAKBO"),
        ("Gusto kong kainin ang isda nang mabilis.", "EAT"),
        ("Hindi ko gustong tumakbo nang mabilis.", "TAKBO"),
    ])
    def test_manner_modifies_complement(
        self, sentence: str, pred: str
    ) -> None:
        for f in _clauses(sentence):
            assert f.feats["PRED"].startswith("WANT ")
            assert "bilis" not in _lemmas(f, "ADJ")
            xcomp = f.feats["XCOMP"]
            assert xcomp.feats["PRED"].split()[0] == pred
            assert _lemmas(xcomp, "ADJ") == ["bilis"]


class TestRelativeClause:
    def test_manner_can_modify_either_clause(self) -> None:
        # "The child who ran ate fast" / "The child who ran fast ate"
        held_by = []
        for f in _clauses("Kumain ang batang tumakbo nang mabilis."):
            (rc,) = f.feats["SUBJ"].feats["ADJ"]
            held_by.append(
                ("bilis" in _lemmas(f, "ADJ"), "bilis" in _lemmas(rc, "ADJ"))
            )
        assert sorted(held_by) == [(False, True), (True, False)]

    def test_manner_inside_existential(self) -> None:
        for f in _clauses("May batang tumakbo nang mabilis."):
            (rc,) = f.feats["SUBJ"].feats["ADJ"]
            assert _lemmas(rc, "ADJ") == ["bilis"]

    def test_fronted_topic_has_one_reading(self) -> None:
        (f,) = _clauses("Ang bata ay tumakbo nang mabilis.")
        assert _lemmas(f, "ADJ") == ["bilis"]


class TestOtherUsesUnchanged:
    def test_linked_adjective_modifies_noun(self) -> None:
        (f,) = _clauses("Tumakbo ang batang mabilis.")
        assert _lemmas(f.feats["SUBJ"], "ADJ-MOD") == ["bilis"]
        assert "ADJ" not in f.feats

    def test_repeated_noun(self) -> None:
        # "The mailman walks and walks." (attested)
        assert len(_clauses("Lakad nang lakad ang kartero.")) == 1

    def test_repeated_adjective(self) -> None:
        assert len(_clauses("Mura nang mura siya.")) == 4

    @pytest.mark.parametrize("sentence, subord_type", [
        ("Nang kumain si Maria, pumunta si Juan.", "TEMP_WHEN"),
        ("Mula nang kumain si Maria, pumunta si Juan.", "TEMP_SINCE"),
    ])
    def test_time_clause(self, sentence: str, subord_type: str) -> None:
        for f in _clauses(sentence):
            assert f.feats["PRED"].startswith("PUNTA ")
            assert subord_type in {
                n.feats.get("SUBORD_TYPE") for n in _nodes(f)
            }

    def test_non_verbal_clause_has_no_manner_phrase(self) -> None:
        assert parse_text("Maganda ang bata nang mabilis.") == []
