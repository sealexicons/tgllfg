# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Time phrases with *noong* and *tuwing*: what can follow the two words, and
where the phrase goes (#334)."""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, subordinate_clause, word_at


def _time(clause: FStructure | str) -> FStructure:
    """The one *noong* or *tuwing* phrase of `clause`, or of the best analysis
    of a text."""
    if isinstance(clause, str):
        clause = best(clause)
    members = clause.feats["ADJUNCT"]
    assert isinstance(members, frozenset)
    [time] = [
        m for m in members
        if isinstance(m, FStructure) and "TIME_FRAME" in m.feats
    ]
    return time


def _days(time: FStructure) -> set[str]:
    members = sub(time, "OBJ").feats["CONJUNCTS"]
    assert isinstance(members, frozenset)
    return {str(m.feats["LEMMA"]) for m in members}


# === Before the clause =====================================================


@pytest.mark.parametrize(("text", "word", "frame"), [
    ("Noong Lunes, umalis si Ana.", "lunes", "PAST"),
    ("Noong Hunyo, umalis si Ana.", "hunyo", "PAST"),
    ("Noong isang taon, umalis si Ana.", "taon", "PAST"),
    ("Tuwing umaga, umaalis si Ana.", "umaga", "PERIODIC"),
    ("Tuwing Sabado at Linggo, umaalis si Ana.", None, "PERIODIC"),
])
def test_time_and_comma(text: str, word: str | None, frame: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "ALIS <SUBJ>"
    assert word_at(clause, "SUBJ") == "ana"
    time = _time(clause)
    assert time.feats["TIME_FRAME"] == frame
    assert sub(time, "OBJ").feats.get("LEMMA") == word
    # As with *Bukas, umaalis si Ana*
    assert sub(clause, "TOPIC") is time


@pytest.mark.parametrize("text", [
    "Tuwing umaga, kumakain ako.",
    "Noong Lunes, wala siya sa bahay.",
    "Noong Lunes, masaya ang bata.",
    "Noong unang panahon, may isang batang mabait.",
])
def test_any_clause_after_the_comma(text: str) -> None:
    clause = best(text)
    assert _time(clause).feats["TIME_FRAME"] in ("PAST", "PERIODIC")
    assert "SUBJ" in clause.feats


@pytest.mark.parametrize(("text", "verb"), [
    ("Tuwing araw ng Pasko siya umuuwi.", "UWI <SUBJ>"),
    ("Noong Pasko siya umalis.", "ALIS <SUBJ>"),
    ("Noong Pasko ka ba umalis?", "ALIS <SUBJ>"),
    ("Tuwing Lunes ng umaga ako umaalis.", "ALIS <SUBJ>"),
    ("Tuwing Lunes, Martes at Biyernes ako umaalis.", "ALIS <SUBJ>"),
    ("Noong nakaraang dalawang taon siya umalis.", "ALIS <SUBJ>"),
    # Schachter & Otanes §7.19
    ("Noong Sabado o noong Linggo namin nakita si Rosa.", "KITA <SUBJ, OBJ>"),
])
def test_pronoun_after_the_whole_phrase(text: str, verb: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == verb
    assert "OBJ" in _time(clause).feats


# === The time as the predicate (Schachter & Otanes §6.8) ===================


@pytest.mark.parametrize(("text", "time", "event"), [
    ("Tuwing Hunyo ang piyesta.", "hunyo", "piyesta"),
    ("Noong isang taon ang lindol.", "taon", "lindol"),
    ("Tuwing Lunes ang klase ko.", "lunes", "klase"),
    ("Tuwing Hunyo ba ang piyesta?", "hunyo", "piyesta"),
    ("Hindi tuwing Hunyo ang piyesta.", "hunyo", "piyesta"),
    ("Ang piyesta ay tuwing Hunyo.", "hunyo", "piyesta"),
    ("Hindi noong Lunes ang piyesta.", "lunes", "piyesta"),
])
def test_time_as_the_predicate(text: str, time: str, event: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "BE-PP <SUBJ>"
    assert word_at(clause, "PRED-PP", "OBJ") == time
    assert word_at(clause, "SUBJ") == event


def test_denied_time() -> None:
    clause = best("Hindi tuwing Hunyo ang piyesta.")
    assert clause.feats["POLARITY"] == "NEG"


def test_the_year_as_the_predicate() -> None:
    clause = best("Noong 1990 iyon.")
    assert sub(clause, "PRED-PP").feats["YEAR"] == "1990"
    assert sub(clause, "SUBJ").feats["DEIXIS"] == "DIST"


@pytest.mark.parametrize("text", [
    # Only an event can be at a time. *Noong bata siya* is "when he was a
    # child".
    "Tuwing Hunyo siya.",
    "Noong Lunes si Ana.",
])
def test_a_person_is_not_at_a_time(text: str) -> None:
    assert readings(text) == []


# === Several times =========================================================


@pytest.mark.parametrize(("text", "days"), [
    ("Kumain siya tuwing Lunes, Miyerkules at Biyernes.",
     {"lunes", "miyerkules", "biyernes"}),
    ("Kumain siya tuwing Lunes, Miyerkules, at Biyernes.",
     {"lunes", "miyerkules", "biyernes"}),
    ("Kumain siya noong Lunes, Martes, Huwebes at Biyernes.",
     {"lunes", "martes", "huwebes", "biyernes"}),
    ("Kumakain siya tuwing umaga at gabi.", {"umaga", "gabi"}),
    ("Kumakain siya tuwing Sabado o Linggo.", {"sabado", "linggo"}),
    ("Kumain siya noong Sabado o noong Linggo.", {"sabado", "linggo"}),
])
def test_joined_times(text: str, days: set[str]) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "EAT <SUBJ>"
    time = _time(clause)
    assert _days(time) == days
    assert sub(time, "OBJ").feats["COORD"] == ("OR" if " o " in text else "AND")


def test_three_days_as_the_predicate() -> None:
    """Not "every Monday, the class is Tuesday and Friday"."""
    [clause] = readings("Tuwing Lunes, Martes at Biyernes ang klase ko.")
    assert _days(sub(clause, "PRED-PP")) == {"lunes", "martes", "biyernes"}


def test_three_days_and_a_comma() -> None:
    [clause] = readings("Tuwing Lunes, Martes at Biyernes, umaalis ako.")
    assert _days(_time(clause)) == {"lunes", "martes", "biyernes"}


def test_a_day_before_two_nouns() -> None:
    clause = best("Noong Lunes, guro at doktor si Ana.")
    assert sub(clause, "TOPIC", "OBJ").feats["LEMMA"] == "lunes"


# === A time with an owner ==================================================


@pytest.mark.parametrize(("text", "time", "owner"), [
    ("Umuuwi ako tuwing araw ng Pasko.", "araw", "pasko"),
    ("Tuwing araw ng Pasko, umuuwi ako.", "araw", "pasko"),
    ("Umuuwi ako tuwing katapusan ng buwan.", "katapusan", "buwan"),
    ("Umalis siya noong panahon ng giyera.", "panahon", "giyera"),
    ("Umalis siya noong umaga ng piyesta.", "umaga", "piyesta"),
    ("Umalis siya tuwing a-katorse ng Pebrero.", "a-katorse", "pebrero"),
    # Schachter & Otanes §6.8: *buwan* and *oras* only with an owner
    ("Umuulan tuwing buwan ng Agosto.", "buwan", "agosto"),
    ("Umaalis siya tuwing oras ng tanghalian.", "oras", "tanghalian"),
])
def test_time_with_an_owner(text: str, time: str, owner: str) -> None:
    phrase = _time(text)
    assert word_at(phrase, "OBJ") == time
    assert word_at(phrase, "OBJ", "POSS") == owner


def test_christmas_is_not_eaten() -> None:
    clause = best("Kumain ang bata ng isda noong araw ng Pasko.")
    assert word_at(clause, "OBJ") == "isda"
    assert word_at(_time(clause), "OBJ", "POSS") == "pasko"


@pytest.mark.parametrize("text", [
    "Umalis siya tuwing Lunes ng umaga.",
    "Umalis siya noong Lunes ng umaga.",
    "Tuwing Lunes ng umaga, umaalis siya.",
])
def test_part_of_the_day(text: str) -> None:
    # As in *bukas ng umaga* and *alas otso ng umaga*
    phrase = _time(text)
    assert word_at(phrase, "OBJ") == "lunes"
    assert word_at(phrase, "OBJ", "TIME_N") == "umaga"
    assert "POSS" not in sub(phrase, "OBJ").feats


@pytest.mark.parametrize("text", [
    "Umuuwi ako tuwing buwan.",
    "Umuuwi ako tuwing taon.",
    "Umuuwi ako tuwing oras.",
    "Umuuwi ako tuwing bahay.",
    "Umuuwi ako tuwing bahay ng doktor.",
])
def test_not_with_tuwing(text: str) -> None:
    assert readings(text) == []


def test_the_owner_is_not_the_object() -> None:
    clause = best("Kumain ang bata noong Lunes ng isda.")
    assert word_at(clause, "OBJ") == "isda"
    assert "POSS" not in sub(_time(clause), "OBJ").feats


# === Other words after *noong* and *tuwing* ================================


@pytest.mark.parametrize(("text", "word"), [
    # Zamar 2023 §9.1.1: "last Christmas"
    ("Umalis siya noong Pasko.", "pasko"),
    ("May dayaan noong eleksyon.", "eleksiyon"),
    ("Umuuwi ako tuwing piyesta.", "piyesta"),
    # Schachter & Otanes §6.8: "the day before yesterday"
    ("Umalis siya noong makalawa.", "makalawa"),
    ("Noong minsan, umalis si Ana.", "minsan"),
    ("Umalis siya noong nakaraan.", "nakaraan"),
])
def test_feasts_events_and_adverbs(text: str, word: str) -> None:
    assert word_at(_time(text), "OBJ") == word


@pytest.mark.parametrize(("text", "noun", "number"), [
    ("Umalis si Ana noong unang panahon.", "panahon", "1"),
    ("Umalis siya noong unang gabi.", "gabi", "1"),
    ("Umuuwi ako tuwing ikalawang Lunes.", "lunes", "2"),
])
def test_ordinals(text: str, noun: str, number: str) -> None:
    time = sub(_time(text), "OBJ")
    assert time.feats["LEMMA"] == noun
    assert time.feats["ORDINAL_VALUE"] == number


def test_the_past_two_years() -> None:
    time = sub(_time("Umalis siya noong nakaraang dalawang taon."), "OBJ")
    assert time.feats["LEMMA"] == "taon"
    assert time.feats["CARDINAL_VALUE"] == "2"
    assert only(time, "ADJ-MOD").feats["LEMMA"] == "nakaraan"


def test_a_number_without_nakaraan_is_an_age() -> None:
    # See ``test_time_expressions.py``
    assert readings("Umalis siya noong dalawang taon.") == []


@pytest.mark.parametrize(("text", "last"), [
    ("Umuulan tuwing Hunyo hanggang Setyembre.", "setyembre"),
    ("Kumakain ako tuwing Lunes hanggang Biyernes.", "biyernes"),
])
def test_from_one_time_to_another(text: str, last: str) -> None:
    times = sub(_time(text), "OBJ")
    assert word_at(times, "RANGE_HI") == last
    assert "RANGE_LO" in times.feats


@pytest.mark.parametrize("text", [
    "Mainit tuwing Abril.",
    "Mainit noong Abril.",
])
def test_the_weather_at_a_time(text: str) -> None:
    clause = best(text)
    assert clause.feats["ADJ_LEMMA"] == "init"
    assert clause.feats["IMPERSONAL"] is True
    assert word_at(_time(clause), "OBJ") == "abril"


# === *Noong madilim na* ====================================================


@pytest.mark.parametrize("text", [
    "Umuwi siya noong madilim na.",
    "Umuwi si Ana noong madilim na.",
    "Umuwi ang bata noong madilim na.",
    "Umuwi siya dahil madilim na.",
    "Umuuwi siya kapag madilim na.",
    "Umuwi siya noong hindi pa madilim.",
])
def test_when_it_was_dark(text: str) -> None:
    clause = subordinate_clause(best(text))
    assert clause.feats["ADJ_LEMMA"] == "dilim"
    assert sub(clause, "SUBJ").feats == {"PRED": "PRO"}


@pytest.mark.parametrize("text", [
    # The room, that, or the food
    "Nakita niya ang kuwarto noong madilim na.",
    "Nakita niya iyon noong madilim na.",
    "Kumain na siya habang mainit pa.",
    # A person can be quiet
    "Umuwi siya noong tahimik na.",
])
def test_not_when_something_else_is_dark(text: str) -> None:
    for reading in readings(text):
        clause = subordinate_clause(reading)
        assert "IMPERSONAL" not in clause.feats


# === Beside other phrases ==================================================


@pytest.mark.parametrize("text", [
    "Kumain nang mabilis kahapon ang bata.",
    "Kumain kahapon nang mabilis ang bata.",
    "Kumain nang mabilis kahapon ng isda ang bata.",
    "Kinain ng bata kahapon nang mabilis ang isda.",
])
def test_time_beside_how(text: str) -> None:
    clause = best(text)
    assert only(clause, "ADJ").feats["LEMMA"] == "bilis"
    assert word_at(only(clause, "ADJUNCT")) == "kahapon"
    eater = "SUBJ" if text.startswith("Kumain") else "OBJ-AGENT"
    assert word_at(clause, eater) == "bata"


@pytest.mark.parametrize("text", [
    "Umalis siya kahapon ng bahay.",
    "Umalis kahapon ng bahay si Ana.",
    "Umalis si Ana noong Lunes ng bahay.",
])
def test_time_before_the_place_left(text: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "ALIS <SUBJ>"
    members = clause.feats["ADJUNCT"]
    assert isinstance(members, frozenset)
    [place] = [m for m in members if m.feats.get("CASE") == "GEN"]
    assert place.feats["LEMMA"] == "bahay"
    assert len(members) == 2


@pytest.mark.parametrize("text", [
    "Noong Lunes, umalis si Ana.",
    "Tuwing Hunyo ang piyesta.",
    "Umuuwi ako tuwing araw ng Pasko.",
    "Umalis siya tuwing Lunes ng umaga.",
    "Umalis si Ana noong unang panahon.",
    "Kumain siya tuwing Lunes, Miyerkules at Biyernes.",
    "Kumain nang mabilis kahapon ang bata.",
    "Umalis siya kahapon ng bahay.",
    "Umuwi siya noong madilim na.",
])
def test_one_reading(text: str) -> None:
    assert len(readings(text)) == 1
