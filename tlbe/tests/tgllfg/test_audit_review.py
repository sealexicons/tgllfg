# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The questions for fluent speakers (``docs/speaker-review.md``, #338)."""

import json
from pathlib import Path

import pytest

from tgllfg.audit.correctness import Judgement, default_judgements_path, load_judgements
from tgllfg.audit.review import (
    Answer,
    Choice,
    Goes,
    SentenceChoices,
    build_questions,
    check_answers,
    default_choices_path,
    load_answers,
    load_choices,
    write_answers,
)
from tgllfg.cli.main import main


def _judged(text: str, **kw: object) -> Judgement:
    base: dict = {
        "wave": "wave3-so1972",
        "source": "so1972",
        "locator": "p1",
        "text": text,
        "translation": "He ate.",
        "relations": ["ROOT kumain"],
        "certainty": "clear",
        "evidence": "supported",
        "result": "top",
    }
    return Judgement(**{**base, **kw})


def _choices(text: str, **kw: object) -> SentenceChoices:
    base: dict = {
        "text": text,
        "meaning": [Choice("reading", "He ate."), Choice("other", "He will eat.")],
    }
    return SentenceChoices(**{**base, **kw})


def _many(n: int, doubtful: set[int]) -> tuple[list[Judgement], list[SentenceChoices]]:
    texts = [f"Kumain si A{i}." for i in range(n)]
    judged = [
        _judged(t, certainty="doubtful" if i in doubtful else "clear")
        for i, t in enumerate(texts)
    ]
    return judged, [_choices(t) for t in texts]


# --- building the questions --------------------------------------------------


def test_the_same_input_gives_the_same_questions() -> None:
    judged, choices = _many(100, {90, 95})
    questions = build_questions(judged, choices)
    assert questions == build_questions(judged[::-1], choices[::-1])
    texts = [q["text"] for q in questions["questions"]]
    assert sorted(texts) == sorted(j.text for j in judged)
    assert texts != [j.text for j in judged]


def test_doubtful_sentences_are_among_the_first_sixty() -> None:
    judged, choices = _many(100, {90, 95})
    first = [q["text"] for q in build_questions(judged, choices)["questions"][:60]]
    assert {"Kumain si A90.", "Kumain si A95."} <= set(first)
    assert first[:2] != ["Kumain si A90.", "Kumain si A95."]


def test_a_question_does_not_show_where_its_choices_are_from() -> None:
    goes = Goes("What does sa bahay tell you?", [Choice("reading", "where"), Choice("parser", "which")])
    judged = [_judged("Kumain siya sa bahay.", certainty="doubtful", result="none", wrong="attachment")]
    choices = [_choices("Kumain siya sa bahay.", goes=goes, before=["Gutom siya."])]
    (question,) = build_questions(judged, choices)["questions"]
    assert set(question) == {"id", "text", "before", "after", "meaning", "goes"}
    assert question["before"] == ["Gutom siya."]
    assert question["goes"]["ask"] == "What does sa bahay tell you?"
    for choice in question["meaning"] + question["goes"]["choices"]:
        assert set(choice) == {"id", "english"}
    shown = json.dumps(question)
    for word in ("reading", "parser", "other", "doubtful", "attachment"):
        assert word not in shown


def test_the_reading_on_record_has_no_fixed_place() -> None:
    judged, choices = _many(100, set())
    first = [q["meaning"][0]["english"] for q in build_questions(judged, choices)["questions"]]
    assert 30 < first.count("He ate.") < 70


def test_every_sentence_needs_choices() -> None:
    with pytest.raises(ValueError, match="Kumain siya"):
        build_questions([_judged("Kumain siya.")], [])
    with pytest.raises(ValueError, match="Umalis siya"):
        build_questions([], [_choices("Umalis siya.")])


# --- the file with the choices -----------------------------------------------


@pytest.mark.parametrize(
    ("row", "message"),
    [
        ({"meaning": [{"role": "reading", "english": "He ate."}]}, "two to four"),
        (
            {"meaning": [{"role": "other", "english": "x"}, {"role": "other", "english": "y"}]},
            "one reading",
        ),
        (
            {"meaning": [{"role": "reading", "english": "x"}, {"role": "other", "english": "x"}]},
            "twice",
        ),
        (
            {"meaning": [{"role": "reading", "english": "x"}, {"role": "wrong", "english": "y"}]},
            "role",
        ),
    ],
)
def test_malformed_choices_are_rejected(tmp_path: Path, row: dict, message: str) -> None:
    path = tmp_path / "choices.jsonl"
    path.write_text(json.dumps({"text": "Kumain siya.", **row}) + "\n")
    with pytest.raises(ValueError, match=message):
        load_choices(path)


# --- answers -------------------------------------------------------------------


def _asked() -> tuple[dict, dict]:
    goes = Goes("What does sa bahay tell you?", [Choice("reading", "where"), Choice("also", "which")])
    text = "Kumain siya sa bahay."
    questions = build_questions([_judged(text)], [_choices(text, goes=goes)])
    return questions, questions["questions"][0]


def _answer(question: dict, /, **kw: object) -> Answer:
    base: dict = {
        "speaker": "A",
        "question": question["id"],
        "natural": "yes",
        "meaning": [question["meaning"][0]["id"]],
        "goes": [question["goes"]["choices"][0]["id"]],
        "at": "2027-01-05T10:00:00Z",
    }
    return Answer(**{**base, **kw})


def test_answers_survive_the_file(tmp_path: Path) -> None:
    questions, question = _asked()
    both = [c["id"] for c in question["meaning"]]
    answers = [
        _answer(question, comment="Mas natural ang “sa bahay siya kumain”."),
        _answer(question, speaker="B", natural="odd", meaning=[*both, "else"], goes=["unsure"]),
    ]
    write_answers(answers, tmp_path / "answers.jsonl")
    assert load_answers(tmp_path / "answers.jsonl", questions) == answers


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"question": "0000000000"}, "unknown question"),
        ({"natural": "maybe"}, "natural"),
        ({"meaning": []}, "meaning"),
        ({"meaning": ["00000000"]}, "meaning"),
        ({"meaning": ["unsure", "else"]}, "meaning"),
        ({"goes": []}, "goes"),
        ({"speaker": "Ana Cruz"}, "speaker"),
        ({"at": "yesterday"}, "time"),
        ({"speaker": 1}, "speaker"),
        ({"question": ["0000000000"]}, "question"),
        ({"at": 20270105}, "at"),
        ({"meaning": "else"}, "meaning"),
        ({"goes": [1]}, "goes"),
        ({"comment": 5}, "comment"),
        ({"comment": "a" * 1001}, "comment"),
    ],
)
def test_malformed_answers_are_rejected(change: dict, message: str) -> None:
    questions, question = _asked()
    with pytest.raises(ValueError, match=message):
        check_answers([_answer(question, **change)], questions)


def test_a_speaker_answers_a_question_once() -> None:
    questions, question = _asked()
    with pytest.raises(ValueError, match="twice"):
        check_answers([_answer(question), _answer(question)], questions)


# --- the tracked choices -----------------------------------------------------

CHOICES = {c.text: c for c in load_choices(default_choices_path())}
JUDGEMENTS = load_judgements(default_judgements_path())


@pytest.mark.parametrize("j", JUDGEMENTS, ids=lambda j: f"{j.source}-{j.locator}")
def test_choices_cover_what_the_record_says(j: Judgement) -> None:
    choices = CHOICES[j.text]
    goes = choices.goes.choices if choices.goes else []
    roles = {c.role for c in [*choices.meaning, *goes]}
    assert "other" in roles, "no choice shows whether the speaker reads with care"
    if j.also:
        assert "also" in roles or choices.not_asked.get("also")
    if j.wrong:
        assert "parser" in roles or choices.not_asked.get("parser")
    else:
        assert "parser" not in roles


def test_the_command_writes_the_questions(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "questions.json"
    main(["audit", "questions", "--out", str(out)])
    questions = json.loads(out.read_text(encoding="utf-8"))
    assert len(questions["questions"]) == 200
    assert len({q["id"] for q in questions["questions"]}) == 200
    assert "200 questions" in capsys.readouterr().out
