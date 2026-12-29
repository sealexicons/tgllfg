# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""How long something takes (#334): *Dalawang taon na akong nagtatrabaho*,
*Tatlong oras nang kumakain si Ana*, *Buong araw siyang natulog*, *Natulog siya
nang tatlong oras* and *Umalis siya tatlong araw pagkatapos ng klase*.

* Before the clause, a length of time takes a linker or none, like *magdamag*
  (Schachter & Otanes 1972 §6.8 (1.a) and §7.2; Zamar 2023 §5.2; Ramos & Cena
  1990, who write *nang* for *na* and the linker).
* Behind the verb it takes *nang*, which *buong araw* can do without (Schachter
  & Otanes 1972 §6.8 (1.a), §6.11 (3)).
* With a subject and a place it is the predicate: ``Dalawang taon na siya sa
  Maynila.``
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import (
    aspect_particles, best, joined_clauses, members, readings, sub,
    subordinate_clause,
)

_KUMAIN, _TULOG = "EAT <SUBJ>", "TULOG <SUBJ>"


def _length(phrase: FStructure) -> tuple[str, str | None]:
    """The noun of a length of time, and its number or *whole*."""
    value = phrase.feats.get("CARDINAL_VALUE") or phrase.feats.get("QUANT")
    return str(phrase.feats["LEMMA"]), None if value is None else str(value)


def _lengths(clause: FStructure) -> list[tuple[str, str | None]]:
    """The lengths of time that say how long `clause` goes on."""
    return [
        _length(m) for m in members(clause, "ADJUNCT")
        if m.feats.get("LENGTH") is True
    ]


def _name(phrase: FStructure) -> str:
    return str(phrase.feats.get("LEMMA") or phrase.feats.get("CASE"))


# === Before the clause =====================================================


@pytest.mark.parametrize(("text", "length", "pred", "subject"), [
    ("Dalawang taon na akong nagtatrabaho.", ("taon", "2"),
     "TRABAHO <SUBJ>", "NOM"),
    ("Dalawang taon akong nagtrabaho.", ("taon", "2"), "TRABAHO <SUBJ>", "NOM"),
    ("Tatlong oras na siyang kumakain.", ("oras", "3"), _KUMAIN, "NOM"),
    ("Tatlong oras nang kumakain si Ana.", ("oras", "3"), _KUMAIN, "ana"),
    ("Tatlong oras ka nang kumakain.", ("oras", "3"), _KUMAIN, "NOM"),
    ("Dalawang oras nang naglilinis ng garahe si Jim.", ("oras", "2"),
     "LINIS <SUBJ, OBJ>", "jim"),
    ("Ilang oras na silang natutulog.", ("oras", "FEW"), _TULOG, "NOM"),
    ("Dalawang araw na naming hinahanap si Ana.", ("araw", "2"),
     "HANAP <SUBJ, OBJ-AGENT>", "ana"),
    ("Tatlong taon ko nang ginagawa ang bahay.", ("taon", "3"),
     "MAKE <SUBJ, OBJ-AGENT>", "bahay"),
    ("Tatlong linggo na akong natutulog.", ("linggo", "3"), _TULOG, "NOM"),
    ("Limang minuto na siyang kumakain.", ("minuto", "5"), _KUMAIN, "NOM"),
    ("Halos tatlong oras na siyang kumakain.", ("oras", "3"), _KUMAIN, "NOM"),
    ("Mga tatlong oras na siyang kumakain.", ("oras", "3"), _KUMAIN, "NOM"),
    ("Mahigit dalawang taon na akong nagtatrabaho.", ("taon", "2"),
     "TRABAHO <SUBJ>", "NOM"),
    ("Kalahating oras siyang natulog.", ("oras", "HALF"), _TULOG, "NOM"),
    ("Maraming taon na siyang nagtatrabaho.", ("taon", "MANY"),
     "TRABAHO <SUBJ>", "NOM"),
    ("Dalawang taon na raw siyang nagtatrabaho.", ("taon", "2"),
     "TRABAHO <SUBJ>", "NOM"),
    ("Buong araw akong nagtrabaho kahapon.", ("araw", "WHOLE"),
     "TRABAHO <SUBJ>", "NOM"),
    ("Tatlong oras nang umuulan.", ("oras", "3"), "ULAN <SUBJ>", "None"),
    ("Buong araw nang umuulan.", ("araw", "WHOLE"), "ULAN <SUBJ>", "None"),
    # a whole time
    ("Buong araw siyang natulog.", ("araw", "WHOLE"), _TULOG, "NOM"),
    ("Buong umagang natulog si Ana.", ("umaga", "WHOLE"), _TULOG, "ana"),
    ("Buong maghapon siyang natulog.", ("maghapon", "WHOLE"), _TULOG, "NOM"),
    ("Buong gabi siyang kumain.", ("gabi", "WHOLE"), _KUMAIN, "NOM"),
])
def test_with_a_linker(
    text: str, length: tuple[str, str], pred: str, subject: str
) -> None:
    f = best(text)
    assert f.feats["PRED"] == pred
    assert _name(sub(f, "SUBJ")) == subject
    assert "ADJ" not in sub(f, "SUBJ").feats
    assert _lengths(f) == [length]
    assert "FOCUS" not in f.feats


@pytest.mark.parametrize("text", [
    "Tatlong oras nang kumakain si Ana.", "Tatlong oras ka nang kumakain.",
    "Tatlong oras na siyang kumakain.",
])
def test_na_is_already(text: str) -> None:
    """*Nang* is *na* and the linker (Ramos & Cena 1990)."""
    assert aspect_particles(best(text)) == {"ALREADY"}


@pytest.mark.parametrize(("text", "length", "pred", "subject"), [
    ("Tatlong oras pala naghintay si Ana.", ("oras", "3"),
     "HINTAY <SUBJ>", "ana"),
    ("Dalawang oras lamang ako nakatulog.", ("oras", "2"), _TULOG, "NOM"),
    ("Tatlong oras kumain si Ana.", ("oras", "3"), _KUMAIN, "ana"),
    ("Buong araw natulog si Ana.", ("araw", "WHOLE"), _TULOG, "ana"),
    ("Buong magdamag natulog si Ana.", ("magdamag", "WHOLE"), _TULOG, "ana"),
])
def test_without_a_linker_it_is_the_focus(
    text: str, length: tuple[str, str], pred: str, subject: str
) -> None:
    f = best(text)
    assert f.feats["PRED"] == pred
    assert _name(sub(f, "SUBJ")) == subject
    assert _lengths(f) == [length]
    assert _length(sub(f, "FOCUS")) == length


def test_two_parts() -> None:
    f = best("Isang oras at labinlimang minuto siyang natulog.")
    [length] = [m for m in members(f, "ADJUNCT") if "LENGTH" in m.feats]
    assert {_length(m) for m in members(length, "CONJUNCTS")} == {
        ("oras", "1"), ("minuto", "15"),
    }


def test_in_a_relative_clause() -> None:
    f = best("Ang batang tatlong oras nang natutulog ay si Ana.")
    [clause] = members(sub(f, "SUBJ"), "ADJ")
    assert _lengths(clause) == [("oras", "3")]


def test_before_a_noun_as_the_predicate() -> None:
    f = best("Dalawang taon na akong guro.")
    assert f.feats["N_LEMMA"] == "guro"
    assert _lengths(f) == [("taon", "2")]


def test_with_ay() -> None:
    f = best("Buong araw ay naglinis ako ng kuwarto.")
    assert f.feats["PRED"] == "LINIS <SUBJ, OBJ>"
    assert _length(sub(f, "TOPIC")) == ("araw", "WHOLE")
    assert _lengths(f) == [("araw", "WHOLE")]


@pytest.mark.parametrize("text", [
    "Ilang oras ka natulog?", "Ilang oras siyang natulog?",
    "Ilang oras na bang natutulog si Ana?",
])
def test_a_question_asks_how_long(text: str) -> None:
    f = best(text)
    assert (f.feats["PRED"], f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == (
        _TULOG, "WH", "ilan",
    )
    assert [name for name, _ in _lengths(f)] == ["oras"]


@pytest.mark.parametrize(("text", "denied", "clause"), [
    ("Tatlong oras na siyang hindi kumakain.", None, "NEG"),
    ("Hindi buong araw siyang natulog.", "NEG", None),
])
def test_hindi_denies_what_follows(
    text: str, denied: str | None, clause: str | None
) -> None:
    f = best(text)
    [length] = [m for m in members(f, "ADJUNCT") if "LENGTH" in m.feats]
    assert length.feats.get("POLARITY") == denied
    assert f.feats.get("POLARITY") == clause


@pytest.mark.parametrize("text", [
    "Buong araw akong wala sa bahay.", "Dalawang araw siyang wala sa bahay.",
])
def test_before_a_place(text: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "BE-LOC <SUBJ>"
    assert sub(f, "SUBJ").feats["CASE"] == "NOM"
    assert sub(f, "LOC").feats["LEMMA"] == "bahay"
    assert len(_lengths(f)) == 1


def test_before_nasa() -> None:
    f = best("Dalawang oras na akong nasa bahay.")
    assert f.feats["PRED"] == "LOC <SUBJ>"
    assert sub(f, "LOCATION").feats["LEMMA"] == "bahay"
    assert _lengths(f) == [("oras", "2")]


def test_matagal() -> None:
    """"I have been listening for a long time", not "I, who listen, am long"
    (Zamar 2023 §5.2.2)."""
    f = best("Matagal na akong nakikinig.")
    assert f.feats["PRED"] == "KINIG <SUBJ>"
    assert aspect_particles(f) == {"ALREADY"}
    assert "tagal" in {m.feats.get("LEMMA") for m in members(f, "ADJ")}


# === Behind the verb =======================================================


@pytest.mark.parametrize(("text", "length", "pred", "subject"), [
    ("Natulog siya nang tatlong oras.", ("oras", "3"), _TULOG, "NOM"),
    ("Natulog nang walong oras ang mga bata.", ("oras", "8"), _TULOG, "bata"),
    ("Naghintay kami nang dalawang oras.", ("oras", "2"),
     "HINTAY <SUBJ>", "NOM"),
    ("Tumagal ang pista nang isang linggo.", ("linggo", "1"),
     "TAGAL <SUBJ>", "piyesta"),
    ("Natulog siya buong araw.", ("araw", "WHOLE"), _TULOG, "NOM"),
    ("Natulog siya nang buong araw.", ("araw", "WHOLE"), _TULOG, "NOM"),
    ("Natulog buong araw si Ana.", ("araw", "WHOLE"), _TULOG, "ana"),
    ("Natulog sila buong maghapon.", ("maghapon", "WHOLE"), _TULOG, "NOM"),
    ("Natulog sila nang buong magdamag.", ("magdamag", "WHOLE"), _TULOG, "NOM"),
])
def test_behind_the_verb(
    text: str, length: tuple[str, str], pred: str, subject: str
) -> None:
    f = best(text)
    assert f.feats["PRED"] == pred
    assert _name(sub(f, "SUBJ")) == subject
    assert not sub(f, "SUBJ").feats.keys() & {"POSS", "N-MOD", "ADJ"}
    assert _lengths(f) == [length]


def test_not_the_age_of_a_place() -> None:
    """Not "Dubai, which is nine years"."""
    f = best("Nagtrabaho si Raffy sa Dubai nang siyam na taon.")
    assert _lengths(f) == [("taon", "9")]
    assert not any("N-MOD" in m.feats for m in members(f, "ADJUNCT"))


@pytest.mark.parametrize(("text", "length"), [
    ("Wala siya nang dalawang araw.", ("araw", "2")),
    ("Nasa bahay ako buong araw.", ("araw", "WHOLE")),
    ("Sa bahay ka lang ba buong araw?", ("araw", "WHOLE")),
])
def test_behind_a_place(text: str, length: tuple[str, str]) -> None:
    """"Are you at home all day?", not "At home, are you the whole day?\""""
    f = best(text)
    assert sub(f, "SUBJ").feats["CASE"] == "NOM"
    assert _lengths(f) == [length]


# === As the predicate ======================================================


@pytest.mark.parametrize(("text", "subject"), [
    ("Dalawang taon na siya sa Maynila.", "NOM"),
    ("Dalawang taon na si Maria sa Maynila.", "maria"),
    ("Tatlong araw na kami rito.", "NOM"),
    ("Ilang araw lang si Ana dito.", "ana"),
    ("Tatlong minuto siya sa ilalim ng tubig.", "NOM"),
])
def test_how_long_somebody_is_somewhere(text: str, subject: str) -> None:
    """The place belongs to the stay, and not to the person."""
    f = best(text)
    assert f.feats["PRED"] == "BE-N <SUBJ>"
    assert _name(sub(f, "SUBJ")) == subject
    assert "ADJUNCT" not in sub(f, "SUBJ").feats
    [place] = members(f, "ADJUNCT")
    assert place.feats["CASE"] == "DAT"


def test_a_question_about_a_stay() -> None:
    f = best("Ilang araw ka pa sa Maynila?")
    assert (f.feats["Q_TYPE"], f.feats["WH_LEMMA"]) == ("WH", "ilan")
    assert f.feats["N_LEMMA"] == "araw"


@pytest.mark.parametrize("text", [
    "Dalawang taon na siya.", "Dalawang taon na si Maria.",
    "Apat na buwan ang bata.", "Tatlong oras ang klase.",
])
def test_age_and_length_stay_as_they_are(text: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "BE-N <SUBJ>"
    assert "ADJUNCT" not in f.feats


@pytest.mark.parametrize("text", [
    "Limang taon ako nang umalis si Ana.",
    "Dalawang taon na siya nang umalis si Ana.",
])
def test_age_when_something_happened(text: str) -> None:
    """Before a clause with its own subject, *nang* is "when"."""
    f = best(text)
    assert (f.feats["PRED"], f.feats["N_LEMMA"]) == ("BE-N <SUBJ>", "taon")
    [when] = members(f, "ADJUNCT")
    assert when.feats["SUBORD_TYPE"] == "TEMP_WHEN"
    assert sub(when, "SUBJ").feats["LEMMA"] == "ana"


@pytest.mark.parametrize(("text", "quality"), [
    ("Isang buwan nang sira ang bintana.", "sira"),
    ("Maaga nang dalawang minuto ang relo.", "aga"),
])
def test_with_an_adjective(text: str, quality: str) -> None:
    f = best(text)
    assert f.feats["ADJ_LEMMA"] == quality
    assert len(_lengths(f)) == 1


def test_a_whole_time_is_still_a_predicate() -> None:
    f = best("Buong linggo ang piyesta.")
    assert f.feats["PRED"] == "BE-NP <SUBJ>"
    assert sub(f, "SUBJ").feats["LEMMA"] == "piyesta"


# === How long before or after ==============================================


@pytest.mark.parametrize(("text", "length", "event"), [
    ("Umalis siya tatlong araw pagkatapos ng klase.", ("araw", "3"), "klase"),
    ("Umalis siya tatlong araw bago ang klase.", ("araw", "3"), "klase"),
    ("Tatlong oras bago ang klase, umalis siya.", ("oras", "3"), "klase"),
    ("Tatlong oras pagkatapos ng klase, umalis siya.", ("oras", "3"), "klase"),
])
def test_before_or_after_an_event(
    text: str, length: tuple[str, str], event: str
) -> None:
    f = best(text)
    assert f.feats["PRED"] == "ALIS <SUBJ>"
    [when] = [
        m for name in ("ADJUNCT", "ADJ") for m in members(f, name)
        if "OFFSET" in m.feats
    ]
    assert _length(sub(when, "OFFSET")) == length
    assert sub(when, "OBJ").feats["LEMMA"] == event
    assert _lengths(f) == []


@pytest.mark.parametrize(("text", "kind", "pred"), [
    ("Umalis siya dalawang oras pagkatapos kumain ni Ana.", "TEMP_AFTER",
     _KUMAIN),
    ("Umalis siya isang oras bago kumain si Ana.", "TEMP_BEFORE", _KUMAIN),
    ("Isang oras bago kumain si Ana, umalis siya.", "TEMP_BEFORE", _KUMAIN),
])
def test_before_or_after_a_clause(text: str, kind: str, pred: str) -> None:
    f = best(text)
    assert f.feats["PRED"] == "ALIS <SUBJ>"
    [when] = [m for m in members(f, "ADJUNCT") if "SUBORD_TYPE" in m.feats]
    assert (when.feats["SUBORD_TYPE"], when.feats["PRED"]) == (kind, pred)
    assert sub(when, "OFFSET").feats["LEMMA"] == "oras"
    # She didn't eat for an hour
    assert _lengths(when) == []


# === What stays without a parse, or as it was ==============================


@pytest.mark.parametrize("text", [
    # A pronoun doesn't stand inside the phrase (Kroeger 1991 ch. 5)
    "Tatlong siya oras kumain.",
])
def test_no_parse(text: str) -> None:
    assert not readings(text)


@pytest.mark.parametrize(("text", "function"), [
    ("Isang araw, umalis si Ana.", "TOPIC"),
    ("Isang araw umalis si Ana.", "FOCUS"),
])
def test_one_day_is_not_a_length(text: str, function: str) -> None:
    f = best(text)
    assert sub(f, function).feats["LEMMA"] == "araw"
    assert _lengths(f) == []


@pytest.mark.parametrize("text", [
    "Bago gumaling si Ana, umalis siya.",
    "Tumira ako sa Cebu nang sampung taon bago dumating sa Maynila.",
])
def test_bago_is_before(text: str) -> None:
    """Not "new to getting well"."""
    for f in readings(text):
        assert subordinate_clause(f).feats["SUBORD_TYPE"] == "TEMP_BEFORE"


@pytest.mark.parametrize("text", [
    "Bago linisin ang bahay.", "Bago puntahan ni Ben ang opisina.",
    "Bago ibili si Mario ng sapatos.",
])
def test_bago_before_a_verb_is_not_new(text: str) -> None:
    """Only a part of a sentence: "before ..."."""
    assert readings(text) == []


def test_tapos_is_then() -> None:
    """*Tapos* "finished" took so many trees that the right one was beyond the
    limit: *sibuyas* belongs to what is sautéed."""
    f = best(
        "Pagkatapos, kailangan mong igisa ang bawang at sibuyas, tapos ihalo "
        "mo na ang baboy at kaunting sili."
    )
    sauteed = joined_clauses(f)["KAILANGAN"]
    things = members(sub(sauteed, "XCOMP", "SUBJ"), "CONJUNCTS")
    assert {t.feats["LEMMA"] for t in things} == {"bawang", "sibuyas"}
