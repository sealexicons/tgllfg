# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Manner phrases with *nang* (issues #268 and #269).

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


class TestNonActorVoice:
    """Object, dative and instrumental voice (issue #269)."""

    @pytest.mark.parametrize("sentence, pred, manner", [
        # Object voice.
        ("Kinain niya nang mabilis ang isda.", "EAT", "bilis"),
        ("Kinain nang mabilis ng bata ang isda.", "EAT", "bilis"),
        ("Kinain ng bata nang mabilis ang isda.", "EAT", "bilis"),
        ("Kinain ng bata ang isda nang mabilis.", "EAT", "bilis"),
        ("Kinain niya ang isda nang mabilis.", "EAT", "bilis"),
        ("Hindi niya kinain nang mabilis ang isda.", "EAT", "bilis"),
        # Dative voice.
        ("Sinulatan niya nang maganda ang bata.", "WRITE", "ganda"),
        ("Sinulatan nang maganda ng guro ang bata.", "WRITE", "ganda"),
        ("Sinulatan niya ang bata nang maganda.", "WRITE", "ganda"),
        # Instrumental voice.
        ("Isinulat niya nang maganda ang aklat.", "WRITE", "ganda"),
        ("Isinulat nang maganda ng guro ang aklat.", "WRITE", "ganda"),
        ("Isinulat niya ang aklat nang maganda.", "WRITE", "ganda"),
    ])
    def test_manner_modifies_clause_only(
        self, sentence: str, pred: str, manner: str
    ) -> None:
        _assert_modifies_clause_only(sentence, pred, manner)

    @pytest.mark.parametrize("sentence", [
        "Kinain nang mabilis ng bata ang isda.",
        "Kinain ng bata nang mabilis ang isda.",
    ])
    def test_arguments_keep_their_functions(self, sentence: str) -> None:
        (f,) = _clauses(sentence)
        assert f.feats["SUBJ"].feats["LEMMA"] == "isda"
        assert f.feats["OBJ-AGENT"].feats["LEMMA"] == "bata"

    def test_actor_after_subject(self) -> None:
        # "The child ate the fish quickly" / "The child's fish was
        # eaten quickly", as without the manner phrase.
        actors = []
        for f in _clauses("Kinain nang mabilis ang isda ng bata."):
            assert _lemmas(f, "ADJ") == ["bilis"]
            actors.append(f.feats["OBJ-AGENT"].feats.get("LEMMA"))
        assert sorted(actors, key=str) == [None, "bata"]

    def test_attested(self) -> None:
        # "Slice the onion thinly."
        (f,) = _clauses("Hiwain mo nang manipis ang sibuyas.")
        assert f.feats["PRED"].startswith("HIWA ")
        assert _lemmas(f, "ADJ") == ["nipis"]

    @pytest.mark.parametrize("sentence", [
        # "The teacher fed the child quickly."
        "Pinakain ng guro nang mabilis ang bata.",
        "Pinakain nang mabilis ng guro ang bata.",
    ])
    def test_causative_actor_is_causer(self, sentence: str) -> None:
        (f,) = _clauses(sentence)
        assert _lemmas(f, "ADJ") == ["bilis"]
        assert f.feats["SUBJ"].feats["LEMMA"] == "bata"
        assert f.feats["OBJ-CAUSER"].feats["LEMMA"] == "guro"

    @pytest.mark.parametrize("sentence, manner, patient", [
        # "He wrote the child a letter beautifully", "He gave the child
        # money quickly", "He fed the child fish quickly".
        ("Sinulatan niya ng liham nang maganda ang bata.", "ganda", "liham"),
        ("Sinulatan niya nang maganda ng liham ang bata.", "ganda", "liham"),
        ("Sinulatan niya nang maganda ang bata ng liham.", "ganda", "liham"),
        ("Binigyan niya ng pera nang mabilis ang bata.", "bilis", "pera"),
        ("Binigyan niya nang mabilis ng pera ang bata.", "bilis", "pera"),
        ("Pinakain niya ng isda nang mabilis ang bata.", "bilis", "isda"),
        ("Pinakain niya nang mabilis ng isda ang bata.", "bilis", "isda"),
    ])
    def test_patient(self, sentence: str, manner: str, patient: str) -> None:
        patients = []
        for f in _clauses(sentence):
            assert _lemmas(f, "ADJ") == [manner]
            assert f.feats["SUBJ"].feats["LEMMA"] == "bata"
            if "OBJ-PATIENT" in f.feats:
                patients.append(f.feats["OBJ-PATIENT"].feats["LEMMA"])
        assert patients == [patient]

    @pytest.mark.parametrize("sentence", [
        "Kinain nang mabilis ang isda.",
        "Sinulatan nang mabilis ang bata.",
        "Isinulat nang mabilis ang aklat.",
    ])
    def test_unexpressed_actor(self, sentence: str) -> None:
        # "The fish was eaten quickly."
        (f,) = _clauses(sentence)
        assert _lemmas(f, "ADJ") == ["bilis"]
        assert f.feats["OBJ-AGENT"].feats["PRED"] == "PRO"

    @pytest.mark.parametrize("sentence", [
        "Ibinigay niya nang mabilis ang pera sa bata.",
        "Ibinigay nang mabilis ng guro ang pera sa bata.",
    ])
    def test_place_or_recipient_phrase(self, sentence: str) -> None:
        # The *sa*-phrase can belong to the clause, not only the noun.
        plain = "Ibinigay niya ang pera sa bata."
        assert len(_clauses(sentence)) == len(_clauses(plain))
        assert all(_lemmas(f, "ADJ") == ["bilis"] for f in _clauses(sentence))

    @pytest.mark.parametrize("sentence", [
        "Ang isda ay kinain nang mabilis ng bata.",
        "Ano ang kinain nang mabilis ng bata?",
        "Ang isdang kinain nang mabilis ng bata ay malaki.",
    ])
    def test_subject_extracted(self, sentence: str) -> None:
        for f in _clauses(sentence):
            (clause,) = [
                n for n in _nodes(f) if "bilis" in _lemmas(n, "ADJ")
            ]
            assert clause.feats["PRED"].startswith("EAT ")
            assert clause.feats["OBJ-AGENT"].feats["LEMMA"] == "bata"

    def test_linked_form_before_verb(self) -> None:
        (f,) = _clauses("Mabilis niyang kinain ang isda.")
        assert _lemmas(f, "ADJ") == ["bilis"]


class TestControlComplement:
    """``Gusto kong tumakbo nang mabilis.`` "I want to run fast": the
    running is fast, not the wanting."""

    @pytest.mark.parametrize("sentence, pred", [
        ("Gusto kong tumakbo nang mabilis.", "TAKBO"),
        ("Gusto kong kainin ang isda nang mabilis.", "EAT"),
        ("Gusto kong kainin nang mabilis ang isda.", "EAT"),
        ("Gusto kong sulatan nang mabilis ang bata.", "WRITE"),
        ("Gusto kong pakainin nang mabilis ang bata.", "CAUSE-EAT"),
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
