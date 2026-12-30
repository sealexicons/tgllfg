# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The unseen sentences (``docs/measuring-correctness.md``, #336).

No failure here may show a sentence of the set: name it by its group and
locator only.
"""

import json
from collections import Counter
from pathlib import Path

import pytest

from tgllfg.audit.correctness import Judgement, load_judgements
from tgllfg.audit.unseen import (
    UnseenSentence,
    default_sentences_path,
    default_unseen_judgements_path,
    find_unseen,
    format_unseen,
    load_unseen,
    run_unseen,
)
from tgllfg.cli.main import _build_parser

TLBE = Path(__file__).resolve().parents[2]


def _s(text: str, group: str = "tatoeba", locator: str = "1", **kw: str) -> UnseenSentence:
    return UnseenSentence(group=group, locator=locator, text=text, english="?", english_locator="9", **kw)


def _j(s: UnseenSentence, result: str = "top", **kw: object) -> Judgement:
    base: dict = {
        "wave": s.group,
        "source": s.writer,
        "locator": s.locator,
        "text": s.text,
        "translation": "?",
        "relations": ["ROOT x"],
        "certainty": "clear",
        "evidence": "translated",
        "result": result,
    }
    return Judgement(**{**base, **kw})


# --- running the set ---------------------------------------------------------


def test_run_counts_what_parses_by_group() -> None:
    run = run_unseen(
        [
            _s("Kumain ang bata.", locator="1"),
            _s("Bata ng ang ng sa kumain.", locator="2"),
            _s("Umalis si Ana.", group="global-voices", locator="a 1.1"),
        ],
        [],
        workers=1,
    )
    assert run.parsed == {"tatoeba": (1, 2), "global-voices": (1, 1)}


def test_strict_coverage_leaves_out_parses_that_skip_an_unknown_word() -> None:
    run = run_unseen(
        [_s("Kumain ang bata."), _s("Kumain ang bata blorpe.", locator="2")], [], workers=1
    )
    assert run.parsed == {"tatoeba": (2, 2)}
    assert run.strict == {"tatoeba": 1}
    assert run.known == {"tatoeba": 1}
    text = format_unseen(run)
    assert "strict 1 of 2" in text
    assert "all words known 1 of 2" in text
    assert "blorpe" not in text


def test_a_used_sentence_no_longer_counts() -> None:
    used = _s("Kumain ang bata.", used="2027-01-01: parsed to find a bug")
    other = _s("Umalis si Ana.", locator="2")
    run = run_unseen([used, other], [_j(used), _j(other, "none")], workers=1)
    assert run.parsed == {"tatoeba": (1, 1)}
    assert run.correct["tatoeba"]["clear"].n == 1
    assert run.correct["tatoeba"]["clear"].none == 1


def test_run_counts_right_parses_that_are_still_the_same() -> None:
    a, b, c = _s("Kumain ang bata."), _s("Umalis si Ana.", locator="2"), _s("Natulog siya.", locator="3")
    same = ["ROOT eat", "eat ASPECT PFV", "eat SUBJ bata", "eat VOICE AV"]
    judged = [_j(a, fstructure=same), _j(b, fstructure=["ROOT eat"]), _j(c, "none")]
    run = run_unseen([a, b, c], judged, workers=1)
    assert run.unchanged == {"tatoeba": (1, 2)}


def test_groups_are_reported_apart_and_without_a_sentence() -> None:
    a, b = _s("Kumain ang bata."), _s("Umalis si Ana.", group="global-voices", locator="a 1.1")
    text = format_unseen(run_unseen([a, b], [_j(a), _j(b, "none")], workers=1))
    lines = text.splitlines()
    assert lines[0].startswith("tatoeba")
    assert "parsed 1 of 1" in lines[0]
    assert any(line.startswith("global-voices") for line in lines)
    assert "no fluent speaker" in text
    assert "Kumain" not in text and "Umalis" not in text


def test_cli_has_an_unseen_command() -> None:
    args = _build_parser().parse_args(["audit", "unseen", "--workers", "1"])
    assert (args.audit_cmd, args.workers) == ("unseen", 1)


# --- finding a sentence where it shouldn't be --------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "Kumain na ang mga bata.",
        "He said: “KUMAIN na ang mga bata!” Then he left.",
        "- text: kumain na\n  ang mga bata",
    ],
)
def test_find_unseen_ignores_capitals_and_punctuation(text: str) -> None:
    assert find_unseen([_s("Kumain na ang mga bata!", locator="7")], text) == ["tatoeba 7"]


def test_find_unseen_needs_all_the_words() -> None:
    s = [_s("Kumain na ang mga bata.")]
    assert find_unseen(s, "Kumain na ang mga aso.") == []
    assert find_unseen(s, "Kumain na ang mga batas.") == []


# --- the tracked files -------------------------------------------------------

SENTENCES = load_unseen(default_sentences_path())
JUDGEMENTS = load_judgements(default_unseen_judgements_path())


def test_the_set_follows_the_method() -> None:
    groups = Counter(s.group for s in SENTENCES)
    assert groups == {"tatoeba": 400, "global-voices": 200}
    assert len({(s.group, s.locator) for s in SENTENCES}) == 600
    writers = Counter(s.writer for s in SENTENCES if s.group == "tatoeba")
    assert "" not in writers and max(writers.values()) <= 100
    articles = Counter(s.locator.split()[0] for s in SENTENCES if s.group == "global-voices")
    assert max(articles.values()) <= 2
    assert [s.locator for s in SENTENCES if not s.english] == []


def test_judgements_follow_the_method() -> None:
    bad = []
    texts = {(s.group, s.locator): s.text for s in SENTENCES}
    for j in JUDGEMENTS:
        ok = (
            texts.get((j.wave, j.locator)) == j.text
            and j.translation
            and j.relations
            and j.second
            and j.result in {"top", "other", "none"}
            and j.certainty in {"clear", "doubtful"}
            and j.evidence in {"translated", "supported", "own"}
            and not (j.certainty == "clear" and j.evidence == "own")
            and bool(j.doubt) == (j.certainty == "doubtful")
            and bool(j.wrong) == (j.result != "top")
            and bool(j.fstructure) == (j.result == "top")
            and (j.evidence != "supported" or j.cites)
        )
        if not ok:
            bad.append(f"{j.wave} {j.locator}")
    assert bad == []
    # Counted first: a failing assert shows what ``len`` was given.
    different, judged = len({(j.wave, j.locator) for j in JUDGEMENTS}), len(JUDGEMENTS)
    assert different == judged


def test_no_unseen_sentence_is_used_for_development() -> None:
    """The set stays unseen: none of it is in the exemplars, the lexicon,
    the grammar, the tests or the documents."""
    unused = [s for s in SENTENCES if not s.used]
    root = TLBE.parent
    folders = [TLBE / name for name in ("data/tgl", "src", "tests", "docs", "scripts")]
    folders += [root / "docs", root / "tlfe" / "src"]
    kinds = {".jsonl", ".yaml", ".yml", ".py", ".md", ".txt", ".json", ".ts", ".tsx"}
    skip = {TLBE / "data" / "tgl" / "references", TLBE / "data" / "tgl" / "correctness"}
    paths = [*root.glob("*.md"), *TLBE.glob("*.md"), *(p for folder in folders for p in sorted(folder.rglob("*")))]
    found = []
    for path in paths:
        if path.suffix not in kinds or skip & set(path.parents) or path.name.endswith("-parse-results.jsonl"):
            continue
        found += [f"{path.relative_to(root)}: {n}" for n in find_unseen(unused, path.read_text("utf-8"))]
    assert found == []


def test_records_have_one_line_each() -> None:
    texts = [json.loads(line)["text"] for line in default_sentences_path().read_text("utf-8").splitlines()]
    lines, empty, sentences = len(texts), texts.count(""), len(SENTENCES)
    assert (lines, empty) == (sentences, 0)
