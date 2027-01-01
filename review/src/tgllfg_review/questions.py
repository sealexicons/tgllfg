# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The questions, and which answers fit them.

``tlbe/docs/speaker-review.md`` has the formats. ``tgllfg audit questions``
writes the questions.
"""

import json
from pathlib import Path

FORMAT = 1
NATURAL = {"yes": "Yes", "odd": "A bit odd", "no": "No", "unsure": "Not sure"}
SOMETHING_ELSE = "else"
NOT_SURE = "unsure"
# In characters. It also keeps a speaker's document in Firestore small.
LONGEST_COMMENT = 1000


def check_format(questions: dict) -> None:
    if questions.get("format") != FORMAT:
        raise ValueError(f"the questions aren't in format {FORMAT}")


def load_questions(path: Path) -> dict:
    questions = json.loads(Path(path).read_text(encoding="utf-8"))
    check_format(questions)
    return questions


def _picked_problem(picked: list[str], choices: list[dict]) -> str | None:
    if not picked:
        return "Please choose at least one answer."
    if NOT_SURE in picked and len(picked) > 1:
        return 'Please choose either "Not sure" or the other answers.'
    allowed = {c["id"] for c in choices} | {SOMETHING_ELSE, NOT_SURE}
    if set(picked) - allowed or len(set(picked)) < len(picked):
        return "Please choose again."
    return None


def problems(question: dict, answer: dict) -> dict[str, str]:
    """What is missing or wrong, by field, in words for the speaker."""
    found: dict[str, str | None] = {
        "meaning": _picked_problem(answer["meaning"], question["meaning"])
    }
    if answer["natural"] not in NATURAL:
        found["natural"] = "Please choose an answer."
    if "goes" in question:
        found["goes"] = _picked_problem(answer["goes"], question["goes"]["choices"])
    if len(answer["comment"]) > LONGEST_COMMENT:
        found["comment"] = f"Please use at most {LONGEST_COMMENT} characters."
    return {field: problem for field, problem in found.items() if problem}


def is_answered(question: dict, answers: dict[str, dict]) -> bool:
    """Whether there is an answer that still fits. It doesn't if the wording
    of a choice was changed later, because that changes its id."""
    answer = answers.get(question["id"])
    return answer is not None and not problems(question, answer)
