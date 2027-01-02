# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The commands with which the owner manages links and gets the answers."""

import json
from pathlib import Path

import pytest

from tgllfg_review.cli import main
from tgllfg_review.links import find_speaker
from tgllfg_review.store import FileStore


@pytest.fixture
def db(
    tmp_path: Path, questions: dict, monkeypatch: pytest.MonkeyPatch
) -> Path:
    path = tmp_path / "questions.json"
    path.write_text(json.dumps(questions), encoding="utf-8")
    monkeypatch.setenv("REVIEW_QUESTIONS", str(path))
    monkeypatch.setenv("REVIEW_STORE", str(tmp_path / "review.db"))
    return tmp_path / "review.db"


def _link(capsys: pytest.CaptureFixture[str], letter: str = "A") -> str:
    main(["link", letter, "--url", "https://example.org/"])
    link = capsys.readouterr().out.strip()
    assert link.startswith("https://example.org/r/")
    return link.rpartition("/")[2]


def test_link_makes_a_link_that_opens(
    db: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    key = _link(capsys)
    assert len(key) >= 32
    found = find_speaker(FileStore(db), key)
    assert found is not None
    assert found.letter == "A"
    # Whoever reads the database can't open the pages.
    assert key.encode() not in db.read_bytes()


def test_a_second_link_cancels_the_first(
    db: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    first, second = _link(capsys), _link(capsys)
    assert find_speaker(FileStore(db), first) is None
    assert find_speaker(FileStore(db), second) is not None


def test_cancel(db: Path, capsys: pytest.CaptureFixture[str]) -> None:
    key = _link(capsys)
    main(["cancel", "A"])
    assert find_speaker(FileStore(db), key) is None


def test_cancel_of_an_unknown_speaker_fails(db: Path) -> None:
    with pytest.raises(SystemExit, match="no speaker B"):
        main(["cancel", "B"])
    assert FileStore(db).speakers() == []


@pytest.mark.parametrize("name", ["Ana", "a", "AB", ""])
def test_a_speaker_is_a_letter_and_not_a_name(db: Path, name: str) -> None:
    with pytest.raises(SystemExit):
        main(["link", name])
    assert FileStore(db).speakers() == []


def test_status_shows_how_far_each_speaker_is(
    db: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _link(capsys)
    _link(capsys, "B")
    main(["cancel", "B"])
    answer = {"natural": "yes", "meaning": ["ccccccc1"], "goes": [], "comment": ""}
    FileStore(db).save("A", "2000000000", answer)
    capsys.readouterr()
    main(["status"])
    assert capsys.readouterr().out.splitlines() == [
        "A: 1 of 3 answered",
        "B: 0 of 3 answered, link cancelled",
    ]


def test_export_writes_the_answers_in_the_order_of_the_questions(
    db: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _link(capsys)
    store = FileStore(db)
    at = "2027-01-05T10:00:00Z"
    full = {"natural": "odd", "meaning": ["aaaaaaa2"], "goes": ["else"], "at": at}
    bare = {"natural": "yes", "meaning": ["ccccccc1"], "goes": [], "at": at}
    stale = {"natural": "yes", "meaning": ["99999999"], "goes": [], "at": at}
    store.save("A", "2000000000", bare | {"comment": ""})
    store.save("A", "1000000000", full | {"comment": "Ñ"})
    store.save("A", "3000000000", stale | {"comment": ""})
    out = tmp_path / "answers.jsonl"
    main(["export", "--out", str(out)])
    rows = [json.loads(line) for line in out.read_text("utf-8").splitlines()]
    assert rows == [
        {"speaker": "A", "question": "1000000000"} | full | {"comment": "Ñ"},
        {"speaker": "A", "question": "2000000000", "natural": "yes"}
        | {"meaning": ["ccccccc1"], "at": at},
    ]
    printed = capsys.readouterr().out
    assert "2 answers" in printed
    assert "left out 1" in printed
