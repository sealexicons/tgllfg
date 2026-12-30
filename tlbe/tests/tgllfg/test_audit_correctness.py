# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The judged correctness sample (``docs/measuring-correctness.md``, #336)."""

import json
from pathlib import Path

import pytest

from tgllfg.audit import text_fingerprint
from tgllfg.audit.correctness import (
    Judgement,
    default_judgements_path,
    draw_sample,
    figures,
    first_relations,
    format_figures,
    load_judgements,
    main_relations,
    population,
    wilson,
    write_judgements,
)
from tgllfg.cli.main import _build_parser, main
from tgllfg.core.common import FStructure

# --- drawing the sample ----------------------------------------------------


def _corpus(tmp_path: Path, waves: dict[str, list[dict]]) -> tuple[Path, Path]:
    """An exemplar directory and a baseline in which everything but the
    sentences that start with "Bad" parses."""
    rows = []
    for wave, exemplars in waves.items():
        with (tmp_path / f"{wave}.jsonl").open("w") as f:
            for i, ex in enumerate(exemplars):
                ex = {"source": wave, "locator": f"s{i}", **ex}
                f.write(json.dumps(ex) + "\n")
                bucket = "zero-parse-fragment" if ex["text"].startswith("Bad") else "parse-success-1"
                rows.append(
                    {
                        "wave": wave,
                        "source": wave,
                        "locator": f"s{i}",
                        "text_sha": text_fingerprint(ex["text"]),
                        "bucket": bucket,
                    }
                )
    baseline = tmp_path / "baseline.jsonl"
    baseline.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path, baseline


def test_population_leaves_out_what_the_method_excludes(tmp_path: Path) -> None:
    corpus, baseline = _corpus(
        tmp_path,
        {
            "wave2-rc1990": [
                {"text": "Kumain siya."},
                {"text": "Bad one."},
                {"text": "Kumain siya."},
                {"text": "Tulog siya.", "curate": {"doubt": "?", "reading": None, "page": "1"}},
            ],
            "wave3-so1972": [{"text": "Kumain siya."}, {"text": "Umalis siya."}],
            "unattributed-constructions": [{"text": "Dumating siya."}],
        },
    )
    assert [(s.wave, s.text) for s in population(corpus, baseline)] == [
        ("wave2-rc1990", "Kumain siya."),
        ("wave3-so1972", "Umalis siya."),
    ]


def test_sample_is_spread_over_the_sources_and_repeatable(tmp_path: Path) -> None:
    corpus, baseline = _corpus(
        tmp_path,
        {
            "wave2-rc1990": [{"text": f"Kumain si A{i}."} for i in range(60)],
            "wave3-so1972": [{"text": f"Umalis si B{i}."} for i in range(30)],
            "wave4-kroeger1991": [{"text": f"Natulog si C{i}."} for i in range(10)],
        },
    )
    people = population(corpus, baseline)
    sample = draw_sample(people, size=20, seed="336")
    waves = [s.wave for s in sample]
    assert (waves.count("wave2-rc1990"), waves.count("wave3-so1972"), waves.count("wave4-kroeger1991")) == (12, 6, 2)
    assert draw_sample(list(reversed(people)), size=20, seed="336") == sample
    assert draw_sample(people, size=20, seed="337") != sample
    assert len({s.text for s in sample}) == 20


# --- reading an f-structure ------------------------------------------------


def _f(**feats: object) -> FStructure:
    return FStructure(feats={k.replace("__", "-"): v for k, v in feats.items()})


def test_main_relations_name_who_does_what() -> None:
    siya = _f(CASE="NOM", NUM="SG")
    f = _f(
        PRED="KAIN <SUBJ, OBJ>",
        ASPECT="PFV",
        VOICE="AV",
        POLARITY="NEG",
        SUBJ=siya,
        TOPIC=siya,
        OBJ=_f(PRED="NOUN(↑ FORM)", LEMMA="isda", CASE="GEN", MARKER="NG"),
        ADJUNCT=frozenset({_f(LEMMA="kahapon", ADV_TYPE="TIME")}),
    )
    assert main_relations(f) == [
        "ROOT kain",
        "kain ASPECT PFV",
        "kain MOD kahapon",
        "kain OBJ isda",
        "kain POLARITY NEG",
        "kain SUBJ pro-nom-sg",
        "kain VOICE AV",
    ]


def test_adj_and_adjunct_are_the_same_relation() -> None:
    maganda = _f(LEMMA="ganda")
    a = _f(PRED="NOUN(↑ FORM)", LEMMA="bata", ADJ=frozenset({maganda}))
    b = _f(PRED="NOUN(↑ FORM)", LEMMA="bata", ADJUNCT=frozenset({maganda}))
    assert main_relations(a) == main_relations(b) == ["ROOT bata", "bata MOD ganda"]


def test_a_question_is_named_by_its_verb() -> None:
    f = _f(PRED="ALIS <SUBJ>", WH_LEMMA="bakit", Q_TYPE="WH", SUBJ=_f(LEMMA="bata"))
    assert main_relations(f) == ["ROOT alis", "alis Q_TYPE WH", "alis SUBJ bata", "alis WH_LEMMA bakit"]
    ano = _f(PRED="WH <SUBJ>", WH_LEMMA="ano", SUBJ=_f(LEMMA="bata"))
    assert main_relations(ano) == ["ROOT ano", "ano SUBJ bata"]
    ilang_taon = _f(PRED="WH <SUBJ>", N_LEMMA="taon", WH_LEMMA="ilan")
    assert main_relations(ilang_taon) == ["ROOT taon", "taon WH_LEMMA ilan"]


def test_a_phrase_without_a_name_is_kept_if_it_holds_words() -> None:
    tuwing = _f(TIME_FRAME="PERIODIC", OBJ=_f(LEMMA="sabado", DAY_VALUE="6"))
    particle = _f(ASPECT_PART="ALREADY")
    f = _f(PRED="ALIS <SUBJ>", ADJUNCT=frozenset({tuwing}), ADJ=frozenset({particle}))
    assert main_relations(f) == [
        "ROOT alis",
        "alis MOD unnamed",
        "sabado DAY_VALUE 6",
        "unnamed OBJ sabado",
        "unnamed TIME_FRAME PERIODIC",
    ]


def test_a_verb_inside_a_noun_names_it() -> None:
    naisip = _f(NOMINALIZED=True, V_PRED="ISIP <SUBJ, OBJ-AGENT>", POSSESSOR=_f(LEMMA="mama"))
    assert main_relations(_f(PRED="EXIST <SUBJ>", SUBJ=naisip)) == [
        "ROOT exist",
        "exist SUBJ isip",
        "isip POSSESSOR mama",
    ]


def test_main_relations_stop_at_a_loop() -> None:
    noun = _f(PRED="NOUN(↑ FORM)", LEMMA="bata")
    verb = _f(PRED="ALIS <SUBJ>", SUBJ=noun)
    noun.feats["ADJ"] = frozenset({verb})
    assert main_relations(noun) == ["ROOT bata", "alis SUBJ bata", "bata MOD alis"]


# --- figures ---------------------------------------------------------------


def test_wilson_interval() -> None:
    # Values from the closed formula in Wilson 1927, worked by hand.
    assert wilson(100, 200) == pytest.approx((0.4314, 0.5686), abs=1e-4)
    assert wilson(0, 10) == pytest.approx((0.0, 0.2775), abs=1e-4)
    assert wilson(0, 0) == (0.0, 1.0)


def _judged(**kw: object) -> Judgement:
    base: dict = {
        "wave": "wave3-so1972",
        "source": "so1972",
        "locator": "p1",
        "text": "Kumain siya.",
        "translation": "He ate.",
        "relations": ["ROOT kumain", "kumain SUBJ siya"],
        "certainty": "clear",
        "evidence": "supported",
        "cites": ["Ramos: kain"],
        "result": "top",
        "fstructure": ["ROOT kain"],
    }
    return Judgement(**{**base, **kw})


def test_figures_keep_doubtful_sentences_apart() -> None:
    f = figures(
        [
            _judged(evidence="translated", left_out=["pala"]),
            _judged(result="other", fstructure=[], wrong="wrong owner"),
            _judged(result="none", fstructure=[], wrong="wrong owner"),
            _judged(certainty="doubtful", evidence="own", doubt="two meanings"),
        ]
    )
    assert (f["clear"].n, f["clear"].top, f["clear"].other, f["clear"].none) == (3, 1, 1, 1)
    assert (f["doubtful"].n, f["doubtful"].top) == (1, 1)
    assert (f["translated"].n, f["translated"].top) == (1, 1)
    assert (f["supported"].n, f["supported"].top) == (2, 0)
    assert f["clear"].left_out == 1
    text = format_figures(f)
    assert "1 of 3" in text
    assert "no fluent speaker" in text


# --- the command -----------------------------------------------------------


def test_cli_prints_the_figures(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "judged.jsonl"
    write_judgements([_judged(), _judged(result="none", fstructure=[], wrong="x")], path)
    main(["audit", "correctness", "--judgements", str(path)])
    assert "1 of 2" in capsys.readouterr().out


def test_cli_has_a_sample_command() -> None:
    args = _build_parser().parse_args(["audit", "sample", "--size", "5", "--seed", "x"])
    assert (args.audit_cmd, args.size, args.seed) == ("sample", 5, "x")


# --- the tracked judgements ------------------------------------------------

JUDGEMENTS = load_judgements(default_judgements_path())

KINDS = {"aspect", "attachment", "clause", "function", "joined", "missing", "word"}


def test_there_are_two_hundred_judgements() -> None:
    assert len(JUDGEMENTS) == 200
    assert len({j.text for j in JUDGEMENTS}) == 200


@pytest.mark.parametrize("j", JUDGEMENTS, ids=lambda j: f"{j.source}-{j.locator}")
def test_judgement_follows_the_method(j: Judgement) -> None:
    assert j.translation and j.relations and j.second
    assert any(r.startswith("ROOT ") for r in j.relations)
    assert j.certainty in ("clear", "doubtful")
    assert j.evidence in ("translated", "supported", "own")
    assert j.result in ("top", "other", "none")
    if j.evidence == "own":
        assert j.certainty == "doubtful", "an own reading is never called clear"
    else:
        assert j.cites, "the evidence has no citation"
    assert (j.certainty == "doubtful") == bool(j.doubt)
    assert j.also or j.certainty == "clear", "a doubtful sentence lists its possible readings"
    assert (j.result == "top") == (not j.wrong) == bool(j.fstructure)
    if j.wrong:
        assert j.wrong.split(":")[0] in KINDS


@pytest.mark.parametrize("wave", sorted({j.wave for j in JUDGEMENTS}))
def test_right_parses_stay_right(wave: str) -> None:
    """If this fails, compare the new parse with the reading. If it is
    still right, save it with ``tgllfg audit correctness --update``."""
    changed = {}
    for j in JUDGEMENTS:
        if j.wave != wave or j.certainty != "clear" or j.result != "top":
            continue
        got = first_relations(j.text)
        if got != j.fstructure:
            changed[j.text] = (j.fstructure, got)
    assert not changed
