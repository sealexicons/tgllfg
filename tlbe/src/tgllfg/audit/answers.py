# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""What fluent speakers' answers say about the readings on record.

``docs/speaker-review.md`` says how the answers count. This module
imports them from the review app, counts them, and lists the sentences
that need another look.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from tgllfg.audit.correctness import Judgement, default_judgements_path, share
from tgllfg.audit.review import (
    NOT_SURE,
    SOMETHING_ELSE,
    Answer,
    Choice,
    SentenceChoices,
    choice_id,
    load_answers,
    question_id,
    write_answers,
)

# For trying out the app. No speaker gets this letter.
TEST_SPEAKER = "Z"

CONFIRMED = "confirmed"
CONTRADICTED = "contradicted"
UNSURE = "not sure"

_ON_RECORD = ("reading", "also")


def default_answers_path() -> Path:
    """The tracked answers of the speakers."""
    return default_judgements_path().with_name("speaker-answers.jsonl")


def import_answers(export: Path, saved: Path, questions: dict) -> tuple[int, int]:
    """Check the answers that the app exported and save them in place of
    the earlier ones. Returns how many were saved, and how many were
    left out because they are from a trial."""
    try:
        answers = load_answers(export, questions)
    except ValueError as err:
        raise ValueError(f"{Path(export).name}: {err}") from err
    real = [a for a in answers if a.speaker != TEST_SPEAKER]
    if not real:
        raise ValueError(f"{Path(export).name}: no answers of a speaker")
    place = {q["id"]: i for i, q in enumerate(questions["questions"])}
    write_answers(sorted(real, key=lambda a: (a.speaker, place[a.question])), saved)
    return len(real), len(answers) - len(real)


# --- counting ------------------------------------------------------------------


@dataclass(frozen=True)
class Tally:
    """How many readings a speaker confirms and contradicts."""

    confirmed: int = 0
    contradicted: int = 0
    unsure: int = 0


@dataclass(frozen=True)
class Speaker:
    """The counts of one speaker. ``natural_known`` and ``made_up_asked``
    leave out the answers "Not sure", and ``made_up`` is only about
    meanings."""

    letter: str
    answered: int
    clear: Tally
    doubtful: Tally
    phrases: Tally
    odd: int
    unnatural: int
    natural_known: int
    made_up: int
    made_up_asked: int


@dataclass(frozen=True)
class Pair:
    """How two speakers compare in the sentences that both answered."""

    first: str
    second: str
    both_confirm: int = 0
    both_contradict: int = 0
    differ: int = 0
    unsure: int = 0


@dataclass(frozen=True)
class Counts:
    sentences: int
    speakers: list[Speaker]
    pairs: list[Pair]


def _picked(text: str, picked: list[str], choices: list[Choice]) -> list[Choice]:
    """The choices with these ids, without "Something else" and "Not sure"."""
    return [c for c in choices if choice_id(text, c.english) in picked]


def _result(text: str, picked: list[str], choices: list[Choice]) -> str:
    if NOT_SURE in picked:
        return UNSURE
    on_record = any(c.role in _ON_RECORD for c in _picked(text, picked, choices))
    return CONFIRMED if on_record else CONTRADICTED


def _tally(results: Iterable[str]) -> Tally:
    n = Counter(results)
    return Tally(n[CONFIRMED], n[CONTRADICTED], n[UNSURE])


def _speaker(
    letter: str, answers: list[Answer], asked: dict[str, SentenceChoices], doubtful: set[str]
) -> Speaker:
    results = {a.question: _meaning_result(a, asked[a.question]) for a in answers}
    natural = Counter(a.natural for a in answers)
    roles = [
        {c.role for c in _picked(asked[a.question].text, a.meaning, asked[a.question].meaning)}
        for a in answers
    ]
    return Speaker(
        letter=letter,
        answered=len(answers),
        clear=_tally(r for q, r in results.items() if q not in doubtful),
        doubtful=_tally(r for q, r in results.items() if q in doubtful),
        phrases=_tally(r for a in answers if (r := _phrase_result(a, asked[a.question]))),
        odd=natural["odd"],
        unnatural=natural["no"],
        natural_known=len(answers) - natural["unsure"],
        made_up=sum("other" in r for r in roles),
        made_up_asked=sum(
            results[a.question] != UNSURE
            and any(c.role == "other" for c in asked[a.question].meaning)
            for a in answers
        ),
    )


def _meaning_result(a: Answer, sentence: SentenceChoices) -> str:
    return _result(sentence.text, a.meaning, sentence.meaning)


def _phrase_result(a: Answer, sentence: SentenceChoices) -> str | None:
    """The result for the question about a phrase, if there is one."""
    return _result(sentence.text, a.goes, sentence.goes.choices) if sentence.goes else None


def _pair(first: str, second: str, results: dict[str, dict[str, str]]) -> Pair:
    a, b = results[first], results[second]
    both = [{a[q], b[q]} for q in a.keys() & b.keys()]
    return Pair(
        first,
        second,
        both_confirm=both.count({CONFIRMED}),
        both_contradict=both.count({CONTRADICTED}),
        differ=both.count({CONFIRMED, CONTRADICTED}),
        unsure=sum(UNSURE in r for r in both),
    )


def _by_question(choices: Iterable[SentenceChoices]) -> dict[str, SentenceChoices]:
    return {question_id(c.text): c for c in choices}


def count_answers(
    answers: Iterable[Answer],
    judgements: Iterable[Judgement],
    choices: Iterable[SentenceChoices],
) -> Counts:
    """Count the answers by speaker and by pair of speakers."""
    asked = _by_question(choices)
    doubtful = {question_id(j.text) for j in judgements if j.certainty != "clear"}
    by_speaker: dict[str, list[Answer]] = {}
    for a in sorted(answers, key=lambda a: a.speaker):
        by_speaker.setdefault(a.speaker, []).append(a)
    results = {
        letter: {a.question: _meaning_result(a, asked[a.question]) for a in said}
        for letter, said in by_speaker.items()
    }
    return Counts(
        sentences=len(asked),
        speakers=[_speaker(s, said, asked, doubtful) for s, said in by_speaker.items()],
        pairs=[_pair(s, t, results) for s, t in combinations(by_speaker, 2)],
    )


# --- the report ------------------------------------------------------------------


def _of(k: int, n: int) -> str:
    return f"{k} of {n}, {share(k, n)}"


def _confirmed(t: Tally) -> str:
    return f"{_of(t.confirmed, t.confirmed + t.contradicted)}; not sure: {t.unsure}"


def format_counts(counts: Counts) -> str:
    """The counts as text, with their 95% intervals."""
    if not counts.speakers:
        return "No speaker has answered yet."
    lines = []
    for s in counts.speakers:
        lines += [
            f"{s.letter}: {s.answered} of {counts.sentences} sentences answered",
            f"  clear readings confirmed: {_confirmed(s.clear)}",
            f"  doubtful readings confirmed: {_confirmed(s.doubtful)}",
            f"  phrases confirmed: {_confirmed(s.phrases)}",
            f"  sounds a bit odd: {_of(s.odd, s.natural_known)}",
            f"  doesn't sound natural: {_of(s.unnatural, s.natural_known)}",
            f"  chose a made-up meaning: {_of(s.made_up, s.made_up_asked)}",
        ]
    for p in counts.pairs:
        same = p.both_confirm + p.both_contradict
        lines += [
            f"{p.first} and {p.second}: same result for {_of(same, same + p.differ)}",
            f"  both confirm: {p.both_confirm}; both contradict: {p.both_contradict};"
            f" one or both not sure: {p.unsure}",
        ]
    return "\n".join(lines)


# --- what to look at again ---------------------------------------------------------


def _needs_a_look(a: Answer, sentence: SentenceChoices) -> bool:
    """Whether the record may have to change because of this answer, or
    somebody has to read its comment."""
    roles = {c.role for c in _picked(sentence.text, a.meaning, sentence.meaning)}
    if sentence.goes:
        phrase = {c.role for c in _picked(sentence.text, a.goes, sentence.goes.choices)}
    else:
        phrase = set()
    return (
        bool(a.comment)
        or CONTRADICTED in (_meaning_result(a, sentence), _phrase_result(a, sentence))
        or any("parser" in r and "reading" not in r for r in (roles, phrase))
    )


def _said(text: str, picked: list[str], choices: list[Choice]) -> str:
    said = [f"{c.english} ({c.role})" for c in _picked(text, picked, choices)]
    said += ["something else"] if SOMETHING_ELSE in picked else []
    return " | ".join([f"{_result(text, picked, choices)}: {said[0]}", *said[1:]]) if said else UNSURE


def _entry(judgement: Judgement, sentence: SentenceChoices, answers: list[Answer]) -> str:
    def on_record(choices: list[Choice]) -> str:
        return " | ".join(c.english for c in choices if c.role in _ON_RECORD)

    text, goes = sentence.text, sentence.goes
    lines = [
        f"{judgement.source} {judgement.locator}: {text}",
        f"  on record: {on_record(sentence.meaning)}",
    ]
    if goes:
        lines.append(f"  {goes.ask} {on_record(goes.choices)}")
    for a in sorted(answers, key=lambda a: a.speaker):
        lines.append(f"  {a.speaker}: {_said(text, a.meaning, sentence.meaning)}")
        if goes:
            lines.append(f"     phrase: {_said(text, a.goes, goes.choices)}")
        if a.natural in ("odd", "no"):
            lines.append(f"     sounds: {'odd' if a.natural == 'odd' else 'not natural'}")
        if a.comment:
            lines.append(f"     comment: {a.comment}")
    return "\n".join(lines)


def to_look_at(
    answers: Iterable[Answer],
    judgements: Iterable[Judgement],
    choices: Iterable[SentenceChoices],
) -> list[str]:
    """What the speakers said about each answered sentence that is
    doubtful, or has an answer that needs a look."""
    asked = _by_question(choices)
    by_question: dict[str, list[Answer]] = {}
    for a in answers:
        by_question.setdefault(a.question, []).append(a)
    out = []
    for j in judgements:
        q = question_id(j.text)
        said = by_question.get(q, [])
        if said and (j.certainty != "clear" or any(_needs_a_look(a, asked[q]) for a in said)):
            out.append(_entry(j, asked[q], said))
    return out
