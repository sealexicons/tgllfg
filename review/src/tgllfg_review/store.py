# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Where the links and the answers are kept.

This is the only module that knows a database. To move the app to another
one, write a class with the four methods of :class:`Store`.
"""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class Speaker:
    """A speaker is only a letter here. ``answers`` has the last answer to
    each question, by the id of the question."""

    letter: str
    active: bool
    answers: dict[str, dict]


class Store(Protocol):
    def set_link(self, letter: str, link: str | None) -> None:
        """Give the speaker this link in place of any other, or none.
        Adds the speaker if they are new, and keeps their answers."""
        ...

    def find(self, link: str) -> Speaker | None:
        """The speaker with this link."""
        ...

    def save(self, letter: str, question: str, answer: dict) -> None:
        """Keep the answer in place of an earlier one to the question."""
        ...

    def speakers(self) -> list[Speaker]:
        """All speakers, by letter."""
        ...


def open_store(where: str) -> Store:
    """``firestore``, or the path of a file."""
    return FirestoreStore() if where == "firestore" else FileStore(Path(where))


_TABLES = """
CREATE TABLE IF NOT EXISTS speaker (letter TEXT PRIMARY KEY, link TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS answer (
    letter TEXT NOT NULL REFERENCES speaker,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    PRIMARY KEY (letter, question)
);
"""


class FileStore:
    """One file, for tests and trials on the developer's own machine."""

    def __init__(self, path: Path) -> None:
        self._path = path
        with self._open() as db:
            db.executescript(_TABLES)

    @contextmanager
    def _open(self) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(self._path)
        try:
            with db:
                yield db
        finally:
            db.close()

    def set_link(self, letter: str, link: str | None) -> None:
        with self._open() as db:
            db.execute(
                "INSERT INTO speaker VALUES (?, ?)"
                " ON CONFLICT (letter) DO UPDATE SET link = excluded.link",
                (letter, link),
            )

    def find(self, link: str) -> Speaker | None:
        with self._open() as db:
            row = db.execute(
                "SELECT letter, link FROM speaker WHERE link = ?", (link,)
            ).fetchone()
            return self._speaker(db, *row) if row else None

    def save(self, letter: str, question: str, answer: dict) -> None:
        with self._open() as db:
            db.execute(
                "INSERT OR REPLACE INTO answer VALUES (?, ?, ?)",
                (letter, question, json.dumps(answer, ensure_ascii=False)),
            )

    def speakers(self) -> list[Speaker]:
        with self._open() as db:
            rows = db.execute("SELECT letter, link FROM speaker ORDER BY letter")
            return [self._speaker(db, *row) for row in rows.fetchall()]

    @staticmethod
    def _speaker(db: sqlite3.Connection, letter: str, link: str | None) -> Speaker:
        rows = db.execute(
            "SELECT question, answer FROM answer WHERE letter = ?", (letter,)
        )
        return Speaker(letter, link is not None, {q: json.loads(a) for q, a in rows})


class FirestoreStore:
    """Google's Firestore, for the app in the cloud.

    Each speaker is one document with all their answers. So a page costs one
    read, where one document for each answer would cost up to 200, and the
    free allowance is counted in reads. The document stays far below
    Firestore's limit of 1 MiB, because comments have a greatest length.
    """

    def __init__(self, project: str | None = None) -> None:
        # Imported here because it is slow and only the cloud needs it.
        from google.cloud import firestore

        self._filter = firestore.FieldFilter
        self._speakers = firestore.Client(project=project).collection("speakers")

    def set_link(self, letter: str, link: str | None) -> None:
        self._speakers.document(letter).set({"link": link}, merge=True)

    def find(self, link: str) -> Speaker | None:
        has_link = self._filter("link", "==", link)
        for found in self._speakers.where(filter=has_link).limit(1).stream():
            return self._speaker(found)
        return None

    def save(self, letter: str, question: str, answer: dict) -> None:
        # With merge, the answers to other questions stay.
        self._speakers.document(letter).set({"answers": {question: answer}}, merge=True)

    def speakers(self) -> list[Speaker]:
        found = [self._speaker(s) for s in self._speakers.stream()]
        return sorted(found, key=lambda s: s.letter)

    @staticmethod
    def _speaker(found) -> Speaker:
        row = found.to_dict()
        return Speaker(found.id, row["link"] is not None, row.get("answers", {}))
