# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Verbs that take a clause: saying, thinking and perceiving (#318).

R&C 1990 p. 159 lists verbs of reporting. The clause has the function that
the thing said or noticed has with a noun phrase: the subject outside the
actor voice (*Nalasahan ko ang sinigang.*), and the object in it.
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _top(text: str) -> FStructure:
    parses = parse_text(text)
    assert parses, f"{text!r} does not parse"
    return parses[0][1]


def _at(f: FStructure, path: str) -> object:
    value: object = f
    for name in path.split():
        assert isinstance(value, FStructure), f"no {path} in {f}"
        value = value.feats.get(name)
    return value


def _is_about(f: FStructure, path: str, lemma: str) -> bool:
    """True if the PRED or a LEMMA of the f-structure at `path` is `lemma`."""
    clause = _at(f, path)
    assert isinstance(clause, FStructure), f"no {path} in {f}"
    pred = str(clause.feats.get("PRED"))
    return lemma in (
        pred.partition(" ")[0],
        *(clause.feats.get(k) for k in ("ADJ_LEMMA", "N_LEMMA", "LEMMA")),
    )


# Sentence, where the clause is, its predicate, and its subject (None for a
# pronoun or no subject)
CLAUSES = [
    # Perceiving
    ("Nalasahan ni Marcial na maasim ang sinigang.", "SUBJ", "asim", "sinigang"),
    ("Naamoy ni Tarcila na nasusunog ang pizza.", "SUBJ", "SUNOG", "pizza"),
    ("Napansin ni Juan na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Naramdaman ni Magno na sumakit ang ulo niya.", "SUBJ", "SAKIT", "ulo"),
    ("Nakita ko na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Nakita kong umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Narinig ko na mag-aasawa si Gilda.", "SUBJ", "ASAWA", "gilda"),
    ("Nabasa ni Larry na umuwi si Maria.", "SUBJ", "UWI", "maria"),
    # Knowing and thinking
    ("Nalaman ni Juan na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Naalala ko na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Naisip ni Ana na maganda ang bahay.", "SUBJ", "ganda", "bahay"),
    ("Napanaginipan ni Joaquin na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Pinaniwalaan ni Dexter na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Ipagpalagay natin na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    # Saying
    ("Sinabi ni Rosie na bumili si Jimmy ng alak.", "SUBJ", "BUY", "jimmy"),
    ("Sinabi ng guro na aalis ang kapatid ng bata.",
     "SUBJ", "ALIS", "kapatid"),
    ("Itinatwa ni Marvin na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Ikinaila ng gobyerno na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Ikinalat ni Jasmine na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Isinulat ni Ramon na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Ibinalita ni Ramon na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Ibinulong ni Ramon na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Isinigaw ni Ramon na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Binanggit ni Ramon na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Inamin ni Ramon na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    ("Ipinipilit ni Juan na umalis si Maria.", "SUBJ", "ALIS", "maria"),
    # Actor voice: the clause is the object, or COMP if the verb has none
    ("Nagsabi si Maria na kumain si Juan.", "OBJ", "EAT", "juan"),
    ("Nagpilit si Scotty na umalis si Maria.", "OBJ", "ALIS", "maria"),
    ("Umaasa ako na umalis si Maria.", "OBJ", "ALIS", "maria"),
    ("Naniwala si Greg na mahal ang bahay sa Honolulu.",
     "COMP", "mahal", "bahay"),
    ("Naniwala ang nanay na umalis si Maria.", "COMP", "ALIS", "maria"),
    ("Naniwala si Helga na maagang matatapos ang trabaho.",
     "COMP", "TAPOS", "trabaho"),
]


@pytest.mark.parametrize(("text", "path", "pred", "subject"), CLAUSES)
def test_clause_of_a_verb(text: str, path: str, pred: str, subject: str) -> None:
    f = _top(text)
    assert _is_about(f, path, pred), f
    assert _at(f, f"{path} COMP_TYPE") == "DECLARATIVE"
    assert _at(f, f"{path} SUBJ LEMMA") == subject


def test_whose_head_ached() -> None:
    f = _top("Naramdaman ni Magno na sumakit ang ulo niya.")
    assert _at(f, "SUBJ PRED") == "SAKIT <SUBJ>"
    assert _at(f, "SUBJ SUBJ POSS CASE") == "GEN"


def test_the_one_who_noticed_is_not_described_by_the_clause() -> None:
    f = _top("Nalasahan ni Marcial na maasim ang sinigang.")
    assert _at(f, "OBJ-AGENT LEMMA") == "marcial"
    assert _at(f, "OBJ-AGENT ADJ-MOD") is None


# A clause with a pronoun, or without a verb. The pronoun must stay in it.
@pytest.mark.parametrize(("text", "path", "pred"), [
    ("Sinabi ni Danny na mamimili siya sa Maynila.", "SUBJ", "BUY"),
    ("Sinabi niya na maganda siya.", "SUBJ", "ganda"),
    ("Sinabi niya na nasa bahay siya.", "SUBJ", "LOC"),
    ("Sinabi niya na hindi siya maganda.", "SUBJ", "ganda"),
    ("Sinabi niyang umalis siya.", "SUBJ", "ALIS"),
    ("Sinabi niyang kahapon siya umalis.", "SUBJ", "ALIS"),
    ("Narinig ni Marsha na pinulaan siya ni Regina.", "SUBJ", "PULA"),
    ("Alam ko na maganda siya.", "COMP", "ganda"),
    ("Naniniwala siya na aalis sila.", "COMP", "ALIS"),
])
def test_clause_with_a_pronoun(text: str, path: str, pred: str) -> None:
    f = _top(text)
    assert _is_about(f, path, pred), f
    assert _at(f, f"{path} SUBJ CASE") == "NOM"


# *Na* may also join a word to the noun before it.
@pytest.mark.parametrize(("text", "actor", "subject"), [
    ("Nakita ng anak na babae ang pusa.", "anak", "pusa"),
    ("Isinulat ng anak na lalaki ang liham.", "anak", "liham"),
    ("Nakita ng titser na iyon ang bata.", "titser", "bata"),
    ("Isinulat ng doktor na Amerikano ang aklat.", "doktor", "aklat"),
    ("Binasa ng kapatid na masipag ang aklat.", "kapatid", "aklat"),
])
def test_word_joined_to_the_actor(text: str, actor: str, subject: str) -> None:
    f = _top(text)
    [case] = {"OBJ", "OBJ-AGENT"} & f.feats.keys()
    assert _at(f, f"{case} LEMMA") == actor
    assert _at(f, "SUBJ LEMMA") == subject


def test_a_saying_is_not_about_the_speaker() -> None:
    """Nobody says a thing, so after *sabi* the clause comes first."""
    f = _top("Sinabi ng bata na maganda ang bahay.")
    assert _is_about(f, "SUBJ", "ganda")


@pytest.mark.parametrize("text", [
    "Napansin mo ba na umalis si Maria?",
    "Sinabi mo rin na umalis si Maria.",
    "Hindi ko nakita na umalis si Maria.",
    "Hindi ko narinig na umalis si Maria.",
    "Hindi niya sinabi na umalis si Maria.",
])
def test_clause_after_a_particle_or_the_verb(text: str) -> None:
    f = _top(text)
    assert _is_about(f, "SUBJ", "ALIS"), f
    assert "ALREADY" not in str(f)


@pytest.mark.parametrize("text", [
    "Sinabi ni Juan na hindi na siya aalis.",
    "Alam ko na hindi na siya aalis.",
])
def test_no_longer_in_a_clause(text: str) -> None:
    f = _top(text)
    path = "COMP" if text.startswith("Alam") else "SUBJ"
    assert _is_about(f, path, "ALIS")
    assert _at(f, f"{path} POLARITY") == "NEG"


def test_two_pronouns_in_a_clause() -> None:
    f = _top("Sinabi niya na mahal ko siya.")
    assert _at(f, "SUBJ OBJ-AGENT CASE") == "GEN"
    assert _at(f, "SUBJ SUBJ POSS") is None


@pytest.mark.parametrize("text", [
    "Nakita ko na kahapon si Maria.",
    "Nabasa ko na ngayon ang aklat.",
    "Nabasa ko na lahat ng aklat.",
])
def test_time_or_amount_is_not_a_clause(text: str) -> None:
    assert not any(
        "DECLARATIVE" in str(f) for _, f, _, _ in parse_text(text)
    )


def test_no_unnamed_subject_for_what_is_seen() -> None:
    """Only *masasabi* "it can be said" has nobody as its subject."""
    assert not any(
        _at(f, "SUBJ PRED") == "PRO"
        for _, f, _, _ in parse_text("Nakitang umalis si Maria.")
    )


# A clause that begins with its subject
@pytest.mark.parametrize(("text", "pred"), [
    ("Sinabi niya na siya ang umalis.", "BE-PRON"),
    ("Sinabi niya na si Maria ang umalis.", "BE-NP"),
    ("Sinabi niya na ako ay umalis.", "ALIS"),
    ("Sinabi niya na si Maria ay umalis.", "ALIS"),
    ("Naniniwala ako na ang bahay ay maganda.", "ganda"),
])
def test_clause_that_begins_with_its_subject(text: str, pred: str) -> None:
    f = _top(text)
    path = "COMP" if text.startswith("Naniniwala") else "SUBJ"
    assert _is_about(f, path, pred), f
    assert "ALREADY" not in str(f)


# The person who is told may stand on either side of the one who tells.
@pytest.mark.parametrize("text", [
    "Sinabi ko sa kanya na umalis si Maria.",
    "Sinabi sa akin ni Mario na umalis si Maria.",
    "Sinabi ni Mario sa akin na umalis si Maria.",
    "Ibinulong ni Mario kay Ana na umalis si Maria.",
])
def test_clause_after_the_one_who_is_told(text: str) -> None:
    f = _top(text)
    assert _is_about(f, "SUBJ", "ALIS"), f
    assert _at(f, "SUBJ SUBJ LEMMA") == "maria"
    adjunct = f.feats["ADJUNCT"]
    assert isinstance(adjunct, frozenset)
    assert {m.feats.get("CASE") for m in adjunct} == {"DAT"}


@pytest.mark.parametrize("text", [
    "Sinabi niya kung sino ang umalis.",
    "Narinig namin kung sino ang umalis.",
    "Ibinalita nila sa amin kung sino ang umalis.",
    "Itinanong ni Juan kung sino ang umalis.",
    "Humula siya kung sino ang umalis.",
])
def test_question_as_the_clause(text: str) -> None:
    f = _top(text)
    path = "OBJ" if text.startswith("Humula") else "SUBJ"
    assert _at(f, f"{path} COMP_TYPE") == "INTERROG"
    assert _at(f, f"{path} Q_TYPE") == "WH"


@pytest.mark.parametrize(("text", "subject"), [
    ("Nakita ko na ang bahay.", "bahay"),
    ("Nakita ko na si Maria sa bahay.", "maria"),
    ("Sinabi ko na ang sekreto kay Maria.", "sekreto"),
    ("Nalaman na niya ang sekreto.", "sekreto"),
])
def test_na_is_still_already(text: str, subject: str) -> None:
    f = _top(text)
    assert _at(f, "SUBJ LEMMA") == subject
    assert "ALREADY" in str(f)


@pytest.mark.parametrize("text", [
    "Alam na ba ninyo kung sino ang umalis?",
    "Alam na niya na umalis si Maria.",
    "Nakita na niya na umalis si Maria.",
    "Ipagpalagay na natin na hindi siya darating bukas.",
    "Gusto na niyang umuwi.",
    "Kailangan na nating umuwi.",
    "Puwede na ba siyang umuwi?",
])
def test_already_before_a_pronoun(text: str) -> None:
    """The first *na* is "already" also after a verb that takes a linker."""
    particles = _top(text).feats["ADJ"]
    assert isinstance(particles, frozenset)
    assert "ALREADY" in {p.feats.get("ASPECT_PART") for p in particles}


def test_na_before_the_subject_of_a_clause() -> None:
    f = _top("Dapat na siya ang umalis.")
    assert _at(f, "XCOMP PRED") == "BE-PRON <SUBJ>"
    assert "ALREADY" not in str(f)


def test_child_who_left_after_the_linker_on_a_noun() -> None:
    f = _top("Nakita ng batang umalis si Maria.")
    assert _at(f, "SUBJ LEMMA") == "maria"


def test_manner_is_not_a_clause() -> None:
    f = _top("Isinulat niya nang maganda ang aklat.")
    assert _at(f, "SUBJ LEMMA") == "aklat"


def test_forcing_is_not_insisting() -> None:
    """*Pinilit* "forced" has the person who acts as its subject. Only
    *ipinilit* and *nagpilit* "insisted" take a clause."""
    f = _top("Pinilit ni Juan si Maria na kumain.")
    assert _at(f, "PRED") == "FORCE <SUBJ, OBJ-AGENT, XCOMP>"
    assert _at(f, "SUBJ LEMMA") == "maria"


def test_eating_takes_no_clause() -> None:
    assert not any(
        _at(f, "SUBJ COMP_TYPE") == "DECLARATIVE"
        for _, f, _, _ in parse_text("Kinain ni Juan na umalis si Maria.")
    )


def test_sooner_or_later() -> None:
    f = _top("Malao't madali, babagsak din siya sa mga kamay ko.")
    assert _at(f, "PRED") == "BAGSAK <SUBJ>"
    assert "'EVENTUAL'" in str(f)
    f = _top("Malao't madali aalis siya.")
    assert _at(f, "PRED") == "ALIS <SUBJ>"
