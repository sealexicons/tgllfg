# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Questions with which fluent speakers check the readings, and their answers.

``docs/speaker-review.md`` has the method and the formats. The questions
go to an app that knows nothing else, so they don't show which choice is
on record, which is the parser's, or which sentences are doubtful.
"""

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

from tgllfg.audit.correctness import Judgement, default_judgements_path

FORMAT = 1
ROLES = ("reading", "also", "parser", "other")
NATURAL = ("yes", "odd", "no", "unsure")
# Answers that every list of choices ends with.
SOMETHING_ELSE = "else"
NOT_SURE = "unsure"
MAX_COMMENT = 1000

_SEED = "338"
# The doubtful sentences are mixed into this many, so that a speaker who
# stops early has seen them.
_FIRST_PART = 60


def default_choices_path() -> Path:
    """The tracked meanings to choose from for the audit sample."""
    return default_judgements_path().with_name("review-choices.jsonl")


# --- the choices -------------------------------------------------------------


@dataclass(frozen=True)
class Choice:
    """Something to choose, and where it is from: ``reading`` and
    ``also`` are on record, ``parser`` is what a wrong first parse says,
    and ``other`` is made up."""

    role: str
    english: str


@dataclass(frozen=True)
class Goes:
    """A question about what goes with what."""

    ask: str
    choices: list[Choice]


@dataclass(frozen=True)
class SentenceChoices:
    """The choices for one sentence, and the lines around it if they
    help. ``not_asked`` says why a role has no choice."""

    text: str
    meaning: list[Choice]
    goes: Goes | None = None
    before: list[str] = field(default_factory=list)
    after: list[str] = field(default_factory=list)
    not_asked: dict[str, str] = field(default_factory=dict)


def _check_choices(text: str, choices: list[Choice]) -> None:
    roles = [c.role for c in choices]
    if not 2 <= len(choices) <= 4:
        raise ValueError(f"{text}: needs two to four choices")
    if unknown := set(roles) - set(ROLES):
        raise ValueError(f"{text}: unknown role {unknown}")
    if roles.count("reading") != 1:
        raise ValueError(f"{text}: needs one reading")
    if len({c.english for c in choices}) < len(choices):
        raise ValueError(f"{text}: has a choice twice")


def load_choices(path: Path) -> list[SentenceChoices]:
    """Read and check the choices, one sentence a line."""
    out = []
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            row["meaning"] = [Choice(**c) for c in row["meaning"]]
            _check_choices(row["text"], row["meaning"])
            if goes := row.get("goes"):
                row["goes"] = Goes(goes["ask"], [Choice(**c) for c in goes["choices"]])
                _check_choices(row["text"], row["goes"].choices)
            out.append(SentenceChoices(**row))
    return out


# --- the questions -------------------------------------------------------------


def _hash(*parts: str) -> str:
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def _rank(*parts: str) -> str:
    """Puts things in an order that looks random and is always the same."""
    return _hash(_SEED, *parts)


def question_id(text: str) -> str:
    return _hash(text)[:10]


def choice_id(text: str, english: str) -> str:
    return _hash(text, english)[:8]


def _shown(text: str, choices: list[Choice]) -> list[dict]:
    ordered = sorted(choices, key=lambda c: _rank(text, c.english))
    return [{"id": choice_id(text, c.english), "english": c.english} for c in ordered]


def _question(c: SentenceChoices) -> dict:
    question: dict = {
        "id": question_id(c.text),
        "text": c.text,
        "before": c.before,
        "after": c.after,
        "meaning": _shown(c.text, c.meaning),
    }
    if c.goes:
        question["goes"] = {"ask": c.goes.ask, "choices": _shown(c.text, c.goes.choices)}
    return question


def build_questions(
    judgements: Iterable[Judgement], choices: Iterable[SentenceChoices]
) -> dict:
    """The questions, in the order in which every speaker gets them."""
    by_text = {c.text: c for c in choices}
    judged = sorted(judgements, key=lambda j: _rank(j.text))
    if differ := by_text.keys() ^ {j.text for j in judged}:
        raise ValueError(f"only choices or only a judgement: {sorted(differ)}")
    doubtful = [j for j in judged if j.certainty != "clear"]
    clear = [j for j in judged if j.certainty == "clear"]
    cut = max(0, _FIRST_PART - len(doubtful))
    first = sorted([*doubtful, *clear[:cut]], key=lambda j: _rank(j.text))
    return {
        "format": FORMAT,
        "questions": [_question(by_text[j.text]) for j in [*first, *clear[cut:]]],
    }


# --- the answers ---------------------------------------------------------------


@dataclass(frozen=True)
class Answer:
    """What one speaker says about one sentence. ``meaning`` and
    ``goes`` have the ids of all the choices that fit, and may have
    ``else``. ``unsure`` stands alone."""

    speaker: str
    question: str
    natural: str
    meaning: list[str]
    at: str
    goes: list[str] = field(default_factory=list)
    comment: str = ""


def _check_types(a: Answer) -> None:
    """The file can have been edited by hand, so any field can be anything."""
    for name, value in asdict(a).items():
        if name in ("meaning", "goes"):
            fits = isinstance(value, list) and all(isinstance(v, str) for v in value)
        else:
            fits = isinstance(value, str)
        if not fits:
            raise ValueError(f"{name}: {value!r} has the wrong type")


def _check_picked(name: str, picked: list[str], choices: list[dict]) -> None:
    allowed = {c["id"] for c in choices} | {SOMETHING_ELSE, NOT_SURE}
    alone = NOT_SURE not in picked or len(picked) == 1
    if not picked or not alone or len(set(picked)) < len(picked) or set(picked) - allowed:
        raise ValueError(f"{name}: {picked} is not an answer")


def check_answers(answers: Iterable[Answer], questions: dict) -> None:
    """Raise ``ValueError`` if an answer doesn't fit the questions."""
    by_id = {q["id"]: q for q in questions["questions"]}
    seen = set()
    for a in answers:
        _check_types(a)
        if len(a.comment) > MAX_COMMENT:
            raise ValueError(f"comment: longer than {MAX_COMMENT} characters")
        # A letter, so that no name gets into the repository.
        if not re.fullmatch("[A-Z]", a.speaker):
            raise ValueError("a speaker is named by a capital letter")
        if a.question not in by_id:
            raise ValueError(f"unknown question {a.question}")
        if (a.speaker, a.question) in seen:
            raise ValueError(f"{a.speaker} answers {a.question} twice")
        seen.add((a.speaker, a.question))
        if a.natural not in NATURAL:
            raise ValueError(f"natural: {a.natural} is not an answer")
        question = by_id[a.question]
        _check_picked("meaning", a.meaning, question["meaning"])
        if "goes" in question:
            _check_picked("goes", a.goes, question["goes"]["choices"])
        elif a.goes:
            raise ValueError(f"goes: {a.question} doesn't ask this")
        try:
            datetime.fromisoformat(a.at)
        except ValueError:
            raise ValueError(f"{a.at} is not a time") from None


def load_answers(path: Path, questions: dict) -> list[Answer]:
    """Read the answers, one a line, and check them."""
    answers = []
    with Path(path).open(encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            try:
                answers.append(Answer(**json.loads(line)))
            except (TypeError, ValueError) as err:
                raise ValueError(f"line {number}: {err}") from err
    check_answers(answers, questions)
    return answers


def write_answers(answers: Iterable[Answer], path: Path) -> None:
    """Write one answer a line, without the empty fields."""
    with Path(path).open("w", encoding="utf-8") as f:
        for a in answers:
            row = {k: v for k, v in asdict(a).items() if v not in ([], "")}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
