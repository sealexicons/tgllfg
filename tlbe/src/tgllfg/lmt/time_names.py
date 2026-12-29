# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/time_names.py

"""What belongs to a time (#334).

*Noong* and *tuwing* stand before a time (*noong Lunes*) or a clause (*noong bata
siya* "when he was a child"). A time can be a clause of its own (*Umaga at gabi
na*, *Lunes ang piyesta*), so

* *noong umaga at gabi* could be "when it was morning and it was evening";
* *Hindi tuwing Hunyo ang piyesta* could be "No, every time that the feast is
  June".

:mod:`tgllfg.cfg.time_phrases` has the rules for the right readings. *Noong
pitong taon siya* "when she was seven" has a number, and stays a clause.

Three more wrong readings end the time too early:

* *Tuwing Lunes, Martes at Biyernes ang klase* as "every Monday, the class is
  Tuesday and Friday" is rejected;
* *Kumain siya noong araw ng piyesta* as "he ate the feast in the old days" is
  only less likely (:func:`split_times`), because *Nagdaos sila noong umaga ng
  miting* does say what they held;
* *Kumain ang bata nang alas otso ng umaga o alas nuwebe* as "at eight, the
  child ate the morning or nine o'clock" is rejected.
"""

from collections.abc import Iterator

from ..core.common import FStructure
from ..core.feats import TIME_CLASSES
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import LexItems, lemmas_where, members


def _is_time_name(clause: FStructure, times: set[str]) -> bool:
    if clause.feats.get("PRED") == "BE-N <SUBJ>":
        return (
            clause.feats.get("N_LEMMA") in times
            and "CARDINAL_VALUE" not in clause.feats
        )
    joined = members(clause, "CONJUNCTS")
    return bool(joined) and all(
        m.feats.get("PRED") == "BE-TIME" for m in joined
    )


def _names_of_times(lex_items: LexItems) -> set[str]:
    return lemmas_where(lex_items, lambda ma: ma.pos == "NOUN" and (
        ma.feats.get("SEM_CLASS") in TIME_CLASSES
        or ma.feats.get("EVENT") is True
    ))


def _splits_list(clause: FStructure, times: set[str]) -> bool:
    """Whether `clause` starts with a time and a comma, and then has joined
    nouns as its predicate, which are more times."""
    topic = clause.feats.get("TOPIC")
    return (
        isinstance(topic, FStructure)
        and "TIME_FRAME" in topic.feats
        and clause.feats.get("PRED") == "BE-N <SUBJ>"
        and "N_LEMMA" not in clause.feats
        and len(times) > 2
    )


def _has_clock_time_as_object(clause: FStructure) -> bool:
    thing = clause.feats.get("OBJ")
    return isinstance(thing, FStructure) and any(
        "TIME_VALUE" in m.feats for m in members(thing, "CONJUNCTS")
    )


def check_time_names(f: FStructure, lex_items: LexItems) -> list[Diagnostic]:
    """Return a blocking diagnostic for each time after *noong* or *tuwing*
    in `f` that is read as a clause, and for each clock time that is one of the
    things somebody eats or the like."""
    objects = [
        Diagnostic(
            kind="time-read-as-object",
            message="a clock time says when something happens",
            path=path,
        )
        for node, path in walk_fstructures(f)
        if _has_clock_time_as_object(node)
    ]
    kinds = lemmas_where(
        lex_items, lambda ma: ma.feats.get("LEMMA") in ("noong", "tuwing")
    )
    # *Nang umaga at gabi* is a clause (cfg/coordination.py)
    subordinate = {
        kind for word, kind in (("noong", "TEMP_WHEN"), ("tuwing", "TEMP_EVERY"))
        if word in kinds
    }
    if not subordinate:
        return objects
    times = _names_of_times(lex_items)
    return objects + [
        Diagnostic(
            kind="time-read-as-clause",
            message="noong and tuwing are followed by the name of a time",
            path=path,
        )
        for node, path in walk_fstructures(f)
        if (
            node.feats.get("SUBORD_TYPE") in subordinate
            and _is_time_name(node, times)
        ) or _splits_list(node, times)
    ]


def split_times(f: FStructure, lex_items: LexItems) -> int:
    """How many times such as *noong araw* are followed by *ng* and an event
    that isn't read as part of the time."""
    lemmas = [{ma.lemma for ma, _ in word} for word in lex_items]
    events = {
        i for i, word in enumerate(lex_items)
        if any(ma.feats.get("EVENT") is True for ma, _ in word)
    }
    if not events:
        return 0
    before_event = set().union(*(
        lemmas[i - 2] for i in events
        if i > 1 and any(ma.feats.get("MARKER") == "NG" for ma, _ in lex_items[i - 1])
    ))
    return sum(
        isinstance(time := phrase.feats.get("OBJ"), FStructure)
        and time.feats.get("LEMMA") in before_event
        and time.feats.keys().isdisjoint({"POSS", "DAY_VALUE"})
        for phrase, _ in walk_fstructures(f)
        if "TIME_FRAME" in phrase.feats
    )


def _is_time(phrase: FStructure) -> bool:
    return phrase.feats.get("ADV_TYPE") in ("TIME", "FREQUENCY") or not (
        phrase.feats.keys().isdisjoint({"TIME_FRAME", "TIME_VALUE"})
    )


def _about_events(
    f: FStructure,
) -> Iterator[tuple[FStructure, FStructure, list[FStructure]]]:
    """Clauses whose predicate is no verb, with their subject and what happens
    to it: *ang binili mo*, *ang librong binili mo*."""
    for clause, _ in walk_fstructures(f):
        subject = clause.feats.get("SUBJ")
        if "VOICE" in clause.feats or not isinstance(subject, FStructure):
            continue
        events = [m for m in members(subject, "ADJ") if "VOICE" in m.feats]
        if events:
            yield clause, subject, events


def _later_adjuncts(clause: FStructure) -> list[FStructure]:
    """Those behind the predicate: ``Kahapon, sino ang umalis?`` is fine."""
    first = clause.feats.get("FOCUS"), clause.feats.get("TOPIC")
    return [
        m for m in members(clause, "ADJUNCT")
        if not any(m is phrase for phrase in first) and "WH" not in m.feats
    ]


def times_outside(f: FStructure) -> int:
    """How many times are read with a predicate that is no verb, although the
    subject is somebody who does something, or what is done. In ``Ano ang
    binili mo kahapon?`` it was bought yesterday. With a noun (``Maganda ang
    librong binili ko kahapon.``) nothing is counted."""
    return sum(
        _is_time(m)
        for clause, subject, _ in _about_events(f)
        if subject.feats.get("PRED") == "PRO"
        for m in _later_adjuncts(clause)
    )


def places_split_from_times(f: FStructure) -> int:
    """How many places are read with such a predicate, although the time before
    them belongs to the subject: ``Maganda ang binili ko kahapon sa tindahan.``
    as "What I bought yesterday is beautiful in the store"."""
    return sum(
        m.feats.get("CASE") == "DAT" and not _is_time(m)
        for clause, _, events in _about_events(f)
        if any(_is_time(t) for event in events for t in members(event, "ADJUNCT"))
        for m in _later_adjuncts(clause)
    )


__all__ = [
    "check_time_names", "places_split_from_times", "split_times",
    "times_outside",
]
