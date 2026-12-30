# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""How the parser does on sentences it was not developed with.

``docs/measuring-correctness.md`` says how the set was chosen and how it
stays unseen. So nothing here shows a sentence: only counts, or its
group and locator.
"""

import json
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from tgllfg.audit.common import is_success, parse_tasks
from tgllfg.audit.correctness import (
    NOT_CHECKED_YET,
    Figures,
    Judgement,
    default_judgements_path,
    figures,
    first_relations,
    share,
)


@dataclass(frozen=True)
class UnseenSentence:
    """A sentence of the set, its translation, and where both are from.

    ``locator`` is the number on Tatoeba, or the article and sentence of
    Global Voices. ``used`` says when and why somebody looked at it: it
    no longer counts then.
    """

    group: str
    locator: str
    text: str
    english: str
    english_locator: str
    writer: str = ""
    english_writer: str = ""
    used: str = ""


def default_sentences_path() -> Path:
    """The tracked set of unseen sentences."""
    return default_judgements_path().with_name("unseen.jsonl")


def default_unseen_judgements_path() -> Path:
    """The tracked judgements of the unseen sentences that parsed."""
    return default_judgements_path().with_name("unseen-judgements.jsonl")


def load_unseen(path: Path) -> list[UnseenSentence]:
    with Path(path).open(encoding="utf-8") as f:
        return [UnseenSentence(**json.loads(line)) for line in f if line.strip()]


# --- finding a sentence where it shouldn't be --------------------------------

_WORD = re.compile(r"[^\W_]+(?:['-][^\W_]+)*")


def _words(text: str) -> str:
    """The words of ``text`` with a space around each."""
    return " ".join(["", *_WORD.findall(text.lower().replace("’", "'")), ""])


_sentence_words = lru_cache(maxsize=None)(_words)


def find_unseen(sentences: Iterable[UnseenSentence], text: str) -> list[str]:
    """Group and locator of each sentence whose words occur in ``text``,
    one after the other. Capitals and punctuation make no difference."""
    words = _words(text)
    return [f"{s.group} {s.locator}" for s in sentences if _sentence_words(s.text) in words]


# --- running the set ---------------------------------------------------------


@dataclass
class UnseenRun:
    """Counts by group: ``parsed`` has the sentences that parse and all
    of them, ``strict`` those that parse without leaving out an unknown
    word, ``known`` those without an unknown word, parsed or not,
    ``correct`` the figures of the judgements, ``wrong`` the
    kinds of error, and ``unchanged`` the parses judged right that are
    still the same, and all of those."""

    parsed: dict[str, tuple[int, int]] = field(default_factory=dict)
    strict: dict[str, int] = field(default_factory=dict)
    known: dict[str, int] = field(default_factory=dict)
    correct: dict[str, dict[str, Figures]] = field(default_factory=dict)
    wrong: dict[str, Counter[str]] = field(default_factory=dict)
    unchanged: dict[str, tuple[int, int]] = field(default_factory=dict)


def run_unseen(
    sentences: Iterable[UnseenSentence],
    judgements: Iterable[Judgement],
    workers: int | None = None,
) -> UnseenRun:
    """Parse the set and count, without the sentences that were used."""
    counted = [s for s in sentences if not s.used]
    keys = {(s.group, s.locator) for s in counted}
    judged = [j for j in judgements if (j.wave, j.locator) in keys]
    records = parse_tasks([(s.group, s.writer, s.locator, s.text) for s in counted], workers)
    run = UnseenRun()
    for group in dict.fromkeys(s.group for s in counted):
        found = [r for r in records if r.wave == group]
        run.parsed[group] = sum(is_success(r.bucket) for r in found), len(found)
        run.strict[group] = sum(r.is_strict for r in found)
        run.known[group] = sum(not r.unknown for r in found)
        members = [j for j in judged if j.wave == group]
        if not members:
            continue
        run.correct[group] = figures(members)
        run.wrong[group] = Counter(
            j.wrong.split(":")[0] for j in members if j.wrong and j.certainty == "clear"
        )
        right = [j for j in members if j.result == "top"]
        same = sum(first_relations(j.text) == j.fstructure for j in right)
        run.unchanged[group] = same, len(right)
    return run


def format_unseen(run: UnseenRun) -> str:
    """The counts as text, with their 95% intervals."""
    lines = []
    for group, (ok, n) in run.parsed.items():
        strict, known = run.strict[group], run.known[group]
        lines.append(
            f"{group}: parsed {ok} of {n}, {share(ok, n)};"
            f" strict {strict} of {n}, {share(strict, n)};"
            f" all words known {known} of {n}, {share(known, n)}"
        )
        if group not in run.correct:
            continue
        for name in ("clear", "doubtful", "translated", "supported"):
            g = run.correct[group][name]
            lines.append(
                f"  {name:10} first parse right {g.top} of {g.n}, {share(g.top, g.n)};"
                f" another right {g.other}, none right {g.none}"
            )
        kinds = ", ".join(f"{k} {c}" for k, c in run.wrong[group].most_common())
        lines.append(f"  kinds of error in the clear ones: {kinds or 'none'}")
        same, right = run.unchanged[group]
        lines.append(f"  judged right and still the same parse: {same} of {right}")
    lines.append(NOT_CHECKED_YET)
    return "\n".join(lines)
