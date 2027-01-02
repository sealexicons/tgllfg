# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""What the speakers' answers say about the readings (``docs/speaker-review.md``, #338).

All answers here are made up.
"""

from pathlib import Path

import pytest

from tgllfg.audit.answers import (
    Pair,
    Speaker,
    Tally,
    count_answers,
    format_counts,
    import_answers,
    to_look_at,
)
from tgllfg.audit.correctness import Judgement, default_judgements_path, load_judgements
from tgllfg.audit.review import (
    Answer,
    Choice,
    Goes,
    SentenceChoices,
    build_questions,
    choice_id,
    default_choices_path,
    load_answers,
    load_choices,
    question_id,
    write_answers,
)
from tgllfg.cli.main import main

MEANINGS = [
    Choice("reading", "He ate."),
    Choice("also", "She has eaten."),
    Choice("parser", "He is food."),
    Choice("other", "He will eat."),
]
PHRASES = Goes("What does sa bahay tell you?", [Choice("reading", "where"), Choice("other", "when")])
PLAIN = ["Kumain si A.", "Kumain si B.", "Kumain si C."]
PHRASE = "Kumain siya sa bahay."
DOUBTFUL = "Kumain daw siya."
TEXTS = [*PLAIN, PHRASE, DOUBTFUL]

CHOICES = [
    SentenceChoices(text=t, meaning=MEANINGS, goes=PHRASES if t == PHRASE else None) for t in TEXTS
]
JUDGEMENTS = [
    Judgement(
        wave="wave3-so1972",
        source="so1972",
        locator=f"p{i}",
        text=t,
        translation="He ate.",
        relations=["ROOT kumain"],
        certainty="doubtful" if t == DOUBTFUL else "clear",
        evidence="supported",
        result="other",
    )
    for i, t in enumerate(TEXTS)
]


def _says(speaker: str, text: str, *picked: str, goes: str = "", **kw: str) -> Answer:
    """An answer with the English of the choices, or ``else``, or ``unsure``."""

    def ids(words: tuple[str, ...]) -> list[str]:
        return [w if w in ("else", "unsure") else choice_id(text, w) for w in words]

    return Answer(
        speaker=speaker,
        question=question_id(text),
        natural=kw.get("natural", "yes"),
        meaning=ids(picked),
        goes=ids((goes,)) if goes else [],
        comment=kw.get("comment", ""),
        at="2027-01-05T10:00:00Z",
    )


def _speaker(*answers: Answer) -> Speaker:
    (speaker,) = count_answers(answers, JUDGEMENTS, CHOICES).speakers
    return speaker


# --- one speaker ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("picked", "tally"),
    [
        (["He ate."], Tally(confirmed=1)),
        (["She has eaten."], Tally(confirmed=1)),
        (["He ate.", "He will eat.", "else"], Tally(confirmed=1)),
        (["He is food."], Tally(contradicted=1)),
        (["He will eat."], Tally(contradicted=1)),
        (["else"], Tally(contradicted=1)),
        (["unsure"], Tally(unsure=1)),
    ],
)
def test_an_answer_confirms_or_contradicts_the_reading(picked: list[str], tally: Tally) -> None:
    assert _speaker(_says("A", PLAIN[0], *picked)).clear == tally


def test_doubtful_sentences_are_counted_apart() -> None:
    speaker = _speaker(_says("A", DOUBTFUL, "else"), _says("A", PLAIN[0], "He ate."))
    assert speaker.answered == 2
    assert speaker.clear == Tally(confirmed=1)
    assert speaker.doubtful == Tally(contradicted=1)


def test_the_question_about_a_phrase_is_counted_apart() -> None:
    speaker = _speaker(_says("A", PHRASE, "He ate.", goes="when"))
    assert speaker.clear == Tally(confirmed=1)
    assert speaker.phrases == Tally(contradicted=1)


def test_odd_and_unnatural_sentences_change_no_result() -> None:
    speaker = _speaker(
        _says("A", PLAIN[0], "He ate.", natural="odd"),
        _says("A", PLAIN[1], "He ate.", natural="no"),
        _says("A", PLAIN[2], "He ate.", natural="unsure"),
        _says("A", DOUBTFUL, "He ate."),
    )
    assert (speaker.odd, speaker.unnatural, speaker.natural_known) == (1, 1, 3)
    assert speaker.clear == Tally(confirmed=3)


def test_made_up_meanings_are_counted_even_beside_the_reading() -> None:
    speaker = _speaker(
        _says("A", PLAIN[0], "He ate.", "He will eat."),
        _says("A", PLAIN[1], "He will eat."),
        _says("A", PLAIN[2], "He ate."),
        _says("A", DOUBTFUL, "unsure"),
    )
    assert (speaker.made_up, speaker.made_up_asked) == (2, 3)


# --- two speakers ----------------------------------------------------------------


def test_two_speakers_are_compared_where_both_know() -> None:
    answers = [
        _says("A", PLAIN[0], "He ate."),
        _says("B", PLAIN[0], "She has eaten."),
        _says("A", PLAIN[1], "else"),
        _says("B", PLAIN[1], "He will eat."),
        _says("A", PLAIN[2], "He ate."),
        _says("B", PLAIN[2], "else"),
        _says("A", DOUBTFUL, "unsure"),
        _says("B", DOUBTFUL, "He ate."),
        _says("A", PHRASE, "He ate.", goes="where"),
    ]
    assert count_answers(answers, JUDGEMENTS, CHOICES).pairs == [
        Pair("A", "B", both_confirm=1, both_contradict=1, differ=1, unsure=1)
    ]


def test_three_speakers_make_three_pairs() -> None:
    answers = [_says(s, PLAIN[0], "He ate.") for s in "CAB"]
    counts = count_answers(answers, JUDGEMENTS, CHOICES)
    assert [s.letter for s in counts.speakers] == ["A", "B", "C"]
    assert [(p.first, p.second) for p in counts.pairs] == [("A", "B"), ("A", "C"), ("B", "C")]


# --- the report ------------------------------------------------------------------


def test_the_report_has_margins_of_error() -> None:
    answers = [
        _says("A", PLAIN[0], "He ate."),
        _says("A", PLAIN[1], "He ate."),
        _says("A", PLAIN[2], "else"),
        _says("A", DOUBTFUL, "unsure"),
        _says("B", PLAIN[0], "He ate."),
        _says("B", PLAIN[2], "He ate."),
    ]
    report = format_counts(count_answers(answers, JUDGEMENTS, CHOICES))
    assert "A: 4 of 5 sentences answered" in report
    # Wilson 1927 for 2 of 3 and for 1 of 2.
    assert "clear readings confirmed: 2 of 3, 66.7% (21% to 94%); not sure: 0" in report
    assert "doubtful readings confirmed: 0 of 0, no sentences; not sure: 1" in report
    assert "A and B: same result for 1 of 2, 50.0% (9% to 91%)" in report


def test_the_report_without_answers() -> None:
    assert "No speaker has answered yet" in format_counts(count_answers([], JUDGEMENTS, CHOICES))


# --- what to look at again ---------------------------------------------------------


@pytest.mark.parametrize(
    "answer",
    [
        _says("A", PLAIN[0], "else"),
        _says("A", PLAIN[0], "She has eaten.", "He is food."),
        _says("A", PLAIN[0], "He ate.", comment="Mas natural ang iba."),
        _says("A", DOUBTFUL, "He ate."),
        _says("A", PHRASE, "He ate.", goes="else"),
    ],
    ids=["contradicted", "parser", "comment", "doubtful", "phrase"],
)
def test_a_sentence_to_look_at_again(answer: Answer) -> None:
    assert to_look_at([answer], JUDGEMENTS, CHOICES)


@pytest.mark.parametrize(
    "picked", [["He ate."], ["She has eaten."], ["He ate.", "He is food."], ["unsure"]]
)
def test_a_sentence_that_needs_no_second_look(picked: list[str]) -> None:
    assert to_look_at([_says("A", PLAIN[0], *picked)], JUDGEMENTS, CHOICES) == []


def test_the_list_has_what_every_speaker_said() -> None:
    answers = [
        _says("B", PLAIN[1], "He ate.", natural="odd"),
        _says("A", PLAIN[1], "He is food.", "else", comment="Hindi ito tama."),
    ]
    (entry,) = to_look_at(answers, JUDGEMENTS, CHOICES)
    assert entry.splitlines() == [
        "so1972 p1: Kumain si B.",
        "  on record: He ate. | She has eaten.",
        "  A: contradicted: He is food. (parser) | something else",
        "     comment: Hindi ito tama.",
        "  B: confirmed: He ate. (reading)",
        "     sounds: odd",
    ]


# --- importing -----------------------------------------------------------------------


def test_an_import_leaves_out_the_test_letter(tmp_path: Path) -> None:
    export, saved = tmp_path / "export.jsonl", tmp_path / "saved.jsonl"
    questions = build_questions(JUDGEMENTS, CHOICES)
    mine = [_says("B", PLAIN[0], "He ate."), _says("A", PLAIN[0], "else", comment="Oo.")]
    write_answers([*mine, _says("Z", PLAIN[0], "unsure")], export)
    assert import_answers(export, saved, questions) == (2, 1)
    assert load_answers(saved, questions) == [mine[1], mine[0]]


@pytest.mark.parametrize("line", ['{"speaker": "A"}', "not JSON", "[]", ""])
def test_a_bad_import_changes_nothing(tmp_path: Path, line: str) -> None:
    export, saved = tmp_path / "export.jsonl", tmp_path / "saved.jsonl"
    saved.write_text("as before", encoding="utf-8")
    export.write_text(line + "\n" if line else "", encoding="utf-8")
    with pytest.raises(ValueError, match="export.jsonl"):
        import_answers(export, saved, build_questions(JUDGEMENTS, CHOICES))
    assert saved.read_text(encoding="utf-8") == "as before"


def test_the_command_imports_and_reports(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    choices = load_choices(default_choices_path())
    judged = {j.text: j for j in load_judgements(default_judgements_path())}
    asked = [c for c in choices if judged[c.text].certainty == "clear" and not c.goes][:10]
    answers = []
    for speaker in "AB":
        for i, c in enumerate(asked):
            reading = next(m.english for m in c.meaning if m.role == "reading")
            wrong = speaker == "B" and i == 0
            answers.append(_says(speaker, c.text, "else" if wrong else reading))
    export, saved = tmp_path / "export.jsonl", tmp_path / "saved.jsonl"
    write_answers(answers, export)

    main(["audit", "answers", "--import", str(export), "--answers", str(saved), "--list"])
    out = capsys.readouterr().out
    assert "20 answers saved" in out
    assert "clear readings confirmed: 10 of 10, 100.0% (72% to 100%)" in out
    assert "A and B: same result for 9 of 10" in out
    assert asked[0].text in out
    assert asked[1].text not in out

    main(["audit", "answers", "--answers", str(saved)])
    assert "A and B: same result for 9 of 10" in capsys.readouterr().out


def test_the_command_says_what_is_wrong(tmp_path: Path) -> None:
    export = tmp_path / "export.jsonl"
    export.write_text('{"speaker": "Ana"}\n', encoding="utf-8")
    with pytest.raises(SystemExit, match="line 1"):
        main(["audit", "answers", "--import", str(export), "--answers", str(tmp_path / "saved")])


def test_the_command_without_answers(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["audit", "answers", "--answers", str(tmp_path / "none.jsonl")])
    assert "No speaker has answered yet" in capsys.readouterr().out
