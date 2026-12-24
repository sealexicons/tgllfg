# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

import pytest

from tgllfg.core.common import CNode, FStructure
from tgllfg.core.pipeline import parse_text, parse_text_with_fragments
from tgllfg.fstruct import (
    PredTemplate,
    is_governable_gf,
    lfg_well_formed,
    parse_pred_template,
)


# === PRED template parsing ================================================

class TestParsePredTemplate:
    def test_zero_arg(self) -> None:
        assert parse_pred_template("WALK") == PredTemplate("WALK", (), (), ())

    def test_one_arg(self) -> None:
        assert parse_pred_template("WALK <SUBJ>") == PredTemplate(
            "WALK", ("SUBJ",), ("SUBJ",), ()
        )

    def test_two_args(self) -> None:
        assert parse_pred_template("EAT <SUBJ, OBJ>") == PredTemplate(
            "EAT", ("SUBJ", "OBJ"), ("SUBJ", "OBJ"), ()
        )

    def test_typed_obl_args(self) -> None:
        # Real grammars name OBL-AG, OBL-LOC, OBJ-GOAL etc.
        assert parse_pred_template(
            "GIVE <SUBJ, OBJ, OBL-GOAL>"
        ) == PredTemplate(
            "GIVE",
            ("SUBJ", "OBJ", "OBL-GOAL"),
            ("SUBJ", "OBJ", "OBL-GOAL"),
            (),
        )

    def test_whitespace_tolerated(self) -> None:
        assert parse_pred_template("  EAT   <  SUBJ ,  OBJ  >  ") == (
            PredTemplate("EAT", ("SUBJ", "OBJ"), ("SUBJ", "OBJ"), ())
        )

    def test_toy_noun_template(self) -> None:
        # The N → NOUN rule emits this placeholder; we accept it as a
        # 0-ary predicate so well-formedness skips it cleanly.
        assert parse_pred_template("NOUN(↑ FORM)") == PredTemplate(
            "NOUN(↑ FORM)", (), (), ()
        )

    def test_empty_arg_list(self) -> None:
        assert parse_pred_template("HELP <>") == PredTemplate(
            "HELP", (), (), ()
        )

    def test_non_thematic_subj(self) -> None:
        # Phase 5c §7.6 follow-on Commit 5: raising verbs declare a
        # non-thematic SUBJ outside the angle brackets.
        # ``governables`` is the union; ``thematic`` and
        # ``non_thematic`` separate the two flavors.
        assert parse_pred_template("SEEM <XCOMP> SUBJ") == PredTemplate(
            "SEEM", ("XCOMP", "SUBJ"), ("XCOMP",), ("SUBJ",)
        )

    def test_multiple_non_thematic(self) -> None:
        assert parse_pred_template(
            "WEATHER <> SUBJ, EXPL"
        ) == PredTemplate(
            "WEATHER", ("SUBJ", "EXPL"), (), ("SUBJ", "EXPL")
        )

    def test_missing_close_bracket_rejected(self) -> None:
        with pytest.raises(ValueError):
            parse_pred_template("EAT <SUBJ, OBJ")

    def test_empty_arg_in_list_rejected(self) -> None:
        with pytest.raises(ValueError):
            parse_pred_template("EAT <SUBJ, , OBJ>")


# === Governable GF predicate ==============================================

class TestIsGovernable:
    def test_bare_governable(self) -> None:
        for gf in ("SUBJ", "OBJ", "COMP", "XCOMP"):
            assert is_governable_gf(gf)

    def test_typed_obj(self) -> None:
        assert is_governable_gf("OBJ-GOAL")
        assert is_governable_gf("OBJ-θ")  # Greek-θ name

    def test_typed_obl(self) -> None:
        assert is_governable_gf("OBL-AG")
        assert is_governable_gf("OBL-LOC")
        assert is_governable_gf("OBL-BEN")

    def test_adjuncts_and_discourse_exempt(self) -> None:
        for gf in ("ADJ", "TOPIC", "FOCUS"):
            assert not is_governable_gf(gf)

    def test_features_not_governable(self) -> None:
        for f in ("CASE", "VOICE", "ASPECT", "MOOD", "TR", "PRED",
                  "LEX-ASTRUCT", "FORM", "NUM", "PER"):
            assert not is_governable_gf(f)


# === Helper to build minimal f-structures =================================

def _fs(feats: dict[str, object], id_: int = 1) -> FStructure:
    return FStructure(feats=dict(feats), id=id_)


# === Completeness =========================================================

class TestCompleteness:
    def test_passes_when_all_args_present(self) -> None:
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "OBJ": _fs({"CASE": "GEN"}, id_=3),
        })
        ok, diags = lfg_well_formed(f)
        assert ok
        assert diags == []

    def test_missing_required_subj(self) -> None:
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "OBJ": _fs({"CASE": "GEN"}, id_=2),
        })
        ok, diags = lfg_well_formed(f)
        assert not ok
        kinds = [d.kind for d in diags]
        assert "completeness-failed" in kinds
        miss = next(d for d in diags if d.kind == "completeness-failed")
        assert miss.detail.get("missing") == "SUBJ"

    def test_missing_obj_reports_obj(self) -> None:
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
        })
        ok, diags = lfg_well_formed(f)
        assert not ok
        miss = [d for d in diags if d.kind == "completeness-failed"]
        assert len(miss) == 1
        assert miss[0].detail.get("missing") == "OBJ"

    @pytest.mark.parametrize("gf", ["SUBJ", "OBJ"])
    def test_empty_required_function_rejected(self, gf: str) -> None:
        # Present, but with no features: nothing identifies the
        # argument, so the PRED isn't satisfied.
        args = {
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "OBJ": _fs({"CASE": "GEN"}, id_=3),
        }
        f = _fs({"PRED": "EAT <SUBJ, OBJ>", **args, gf: _fs({}, id_=4)})
        ok, diags = lfg_well_formed(f)
        assert not ok
        assert [(d.kind, d.detail.get("missing")) for d in diags] == [
            ("completeness-failed", gf)
        ]
        assert diags[0].is_blocking()

    @pytest.mark.parametrize("label, gf, ok", [
        ("S_GAP", "SUBJ", True),
        ("S_GAP_OBJ", "OBJ", True),
        ("S", "SUBJ", False),
    ])
    def test_unfilled_gap_accepted_in_bare_gapped_clause(
        self, label: str, gf: str, ok: bool
    ) -> None:
        # Nothing outside the clause has filled its gap yet.
        gap = _fs({}, id_=4)
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "OBJ": _fs({"CASE": "GEN"}, id_=3),
            "REL-PRO": gap,
            gf: gap,
        })
        assert lfg_well_formed(f, CNode(label=label))[0] is ok

    def test_empty_function_other_than_the_gap_rejected(self) -> None:
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "SUBJ": _fs({}, id_=2),
            "OBJ": _fs({}, id_=3),
        })
        f.feats["REL-PRO"] = f.feats["SUBJ"]
        _, diags = lfg_well_formed(f, CNode(label="S_GAP"))
        assert [d.detail.get("missing") for d in diags] == ["OBJ"]

    def test_gapped_fragment_not_reported_incomplete(self) -> None:
        result = parse_text_with_fragments("Ang kumain ng isda ang.")
        assert result.parses == []
        gapped = [
            fr for fr in result.fragments if fr.ctree.label == "S_GAP"
        ]
        assert gapped
        assert not any(
            "has no features" in d.message
            for fr in gapped for d in fr.diagnostics
        )

    def test_coordinated_ay_clause_shares_topic(self) -> None:
        (parse,) = parse_text("Ang bata ay kumain at uminom.")
        topic = parse[1].feats["TOPIC"]
        assert topic.feats["LEMMA"] == "bata"
        assert parse[1].feats["SUBJ"] is topic
        # The matrix is *kumain*; CONJUNCTS holds *uminom*.
        (conjunct,) = parse[1].feats["CONJUNCTS"]
        assert conjunct.feats["SUBJ"] is topic

    def test_pronoun_without_pred_accepted(self) -> None:
        # Pronouns such as *siya* have features but no PRED.
        (parse,) = parse_text("Tumakbo siya.")
        subj = parse[1].feats["SUBJ"]
        assert isinstance(subj, FStructure)
        assert "PRED" not in subj.feats
        ok, diags = lfg_well_formed(parse[1])
        assert ok
        assert diags == []


# === Coherence ============================================================

class TestCoherence:
    def test_extra_governable_flagged(self) -> None:
        # PRED selects only SUBJ, but the f-structure also has an OBJ.
        f = _fs({
            "PRED": "WALK <SUBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "OBJ": _fs({"CASE": "GEN"}, id_=3),
        })
        ok, diags = lfg_well_formed(f)
        assert not ok
        coh = [d for d in diags if d.kind == "coherence-failed"]
        assert len(coh) == 1
        assert coh[0].detail.get("extra") == "OBJ"

    def test_adj_exempt(self) -> None:
        f = _fs({
            "PRED": "WALK <SUBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "ADJ": frozenset(),
        })
        ok, _ = lfg_well_formed(f)
        assert ok

    def test_topic_focus_exempt(self) -> None:
        topic = _fs({"CASE": "NOM"}, id_=3)
        f = _fs({
            "PRED": "WALK <SUBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "TOPIC": topic,
            "FOCUS": _fs({"CASE": "NOM"}, id_=4),
        })
        ok, _ = lfg_well_formed(f)
        assert ok

    def test_attributes_exempt(self) -> None:
        # CASE / VOICE / ASPECT / MOOD aren't governable.
        f = _fs({
            "PRED": "WALK <SUBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "VOICE": "AV",
            "ASPECT": "PFV",
            "MOOD": "IND",
            "CASE": "NOM",
            "LEX-ASTRUCT": "ACTOR",
        })
        ok, _ = lfg_well_formed(f)
        assert ok

    def test_obl_typed_governable(self) -> None:
        # If the PRED doesn't name OBL-AG, having one is incoherent.
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "OBJ": _fs({"CASE": "GEN"}, id_=3),
            "OBL-AG": _fs({"CASE": "GEN"}, id_=4),
        })
        ok, diags = lfg_well_formed(f)
        assert not ok
        coh = [d for d in diags if d.kind == "coherence-failed"]
        assert any(d.detail.get("extra") == "OBL-AG" for d in coh)


# === Subject condition ====================================================

class TestSubjectCondition:
    def test_missing_subj_with_args(self) -> None:
        # Conjure an f-structure where PRED wants SUBJ but has only OBJ.
        # Completeness will also fire; subject-condition is independent
        # and should fire too whenever a non-0-ary PRED lacks SUBJ.
        f = _fs({
            "PRED": "EAT <OBJ>",
            "OBJ": _fs({"CASE": "GEN"}, id_=2),
        })
        ok, diags = lfg_well_formed(f)
        assert not ok
        kinds = [d.kind for d in diags]
        assert "subject-condition-failed" in kinds

    def test_zero_ary_pred_exempt(self) -> None:
        # 0-ary PREDs (the noun placeholder, weather verbs, ...) are
        # exempt from the subject condition.
        f = _fs({"PRED": "RAIN"})
        ok, diags = lfg_well_formed(f)
        assert ok
        assert diags == []

    def test_subj_present_passes(self) -> None:
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=2),
            "OBJ": _fs({"CASE": "GEN"}, id_=3),
        })
        ok, _ = lfg_well_formed(f)
        assert ok


# === Reentrancy dedup =====================================================

class TestReentrancy:
    def test_shared_subtree_visited_once(self) -> None:
        # The same FStructure object reachable via two paths.
        shared = _fs({"PRED": "WALK <SUBJ>"}, id_=2)
        # PRED is set but no SUBJ — should fail the subject condition,
        # but only once.
        f = _fs({"X": shared, "Y": shared})
        ok, diags = lfg_well_formed(f)
        assert not ok
        sc = [d for d in diags if d.kind == "subject-condition-failed"]
        assert len(sc) == 1


# === Demo end-to-end ======================================================

class TestDemoWellFormed:
    def test_demo_passes(self) -> None:
        from tgllfg.core.pipeline import parse_text
        results = parse_text("Kinain ng aso ang isda.")
        assert len(results) >= 1
        ctree, f, a, diags = results[0]
        # No blocking diagnostics — they would have suppressed the parse.
        assert all(not d.is_blocking() for d in diags)


# === Pipeline integration: blocking diagnostic suppresses parse ===========

class TestPipelineFiltering:
    def test_synthesised_coherence_violation_suppressed(self) -> None:
        # Build a c-tree by hand whose equations introduce a governable
        # GF (OBL-AG) that the PRED template doesn't name. The pipeline
        # should suppress this parse.
        from tgllfg.core.common import CNode
        from tgllfg.fstruct import lfg_well_formed
        from tgllfg.fstruct import solve

        node = CNode(
            label="S",
            equations=[
                "(↑ PRED) = 'EAT <SUBJ, OBJ>'",
                "(↑ SUBJ) = ↓1",
                "(↑ OBL-AG) = ↓2",  # not in PRED's args — incoherent
            ],
            children=[
                CNode(label="X1", equations=["(↑ CASE) = 'NOM'"]),
                CNode(label="X2", equations=["(↑ CASE) = 'GEN'"]),
            ],
        )
        result = solve(node)
        ok, diags = lfg_well_formed(result.fstructure)
        assert not ok
        kinds = [d.kind for d in diags]
        assert "coherence-failed" in kinds
        assert any(d.is_blocking() for d in diags)
        # Plus completeness should *not* fire — both SUBJ and OBJ
        # named by PRED must be present. SUBJ is. OBJ isn't, so
        # completeness fires too.
        assert any(d.kind == "completeness-failed" for d in diags)


# === Diagnostic shape =====================================================

class TestDiagnosticShape:
    def test_path_records_location(self) -> None:
        # Nested PRED-bearing f-structure with a coherence violation.
        nested = _fs({
            "PRED": "WALK <SUBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=3),
            "OBJ": _fs({"CASE": "GEN"}, id_=4),
        }, id_=2)
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "SUBJ": _fs({"CASE": "NOM"}, id_=5),
            "OBJ": _fs({"CASE": "GEN"}, id_=6),
            "XCOMP": nested,
        })
        ok, diags = lfg_well_formed(f)
        assert not ok
        # Top-level f also names XCOMP via no PRED arg → coherence
        # failure on root. The nested f has extra OBJ → coherence at
        # XCOMP path.
        coh = [d for d in diags if d.kind == "coherence-failed"]
        # The XCOMP-path violation should record path == ("XCOMP",).
        nested_violations = [d for d in coh if d.path == ("XCOMP",)]
        assert nested_violations
        assert nested_violations[0].detail["extra"] == "OBJ"

    def test_pred_recorded_in_detail(self) -> None:
        f = _fs({
            "PRED": "EAT <SUBJ, OBJ>",
            "OBJ": _fs({"CASE": "GEN"}, id_=2),
        })
        ok, diags = lfg_well_formed(f)
        assert not ok
        for d in diags:
            assert d.detail.get("pred") == "EAT"


# === is_blocking on Diagnostic ============================================

class TestIsBlocking:
    def test_well_formedness_kinds_block(self) -> None:
        from tgllfg.fstruct import Diagnostic
        for kind in (
            "completeness-failed",
            "coherence-failed",
            "subject-condition-failed",
        ):
            d = Diagnostic(kind=kind, message="x")  # type: ignore[arg-type]
            assert d.is_blocking()

    def test_deferred_does_not_block(self) -> None:
        from tgllfg.fstruct import Diagnostic
        d = Diagnostic(kind="deferred", message="x")
        assert not d.is_blocking()

    def test_unsupported_does_not_block(self) -> None:
        from tgllfg.fstruct import Diagnostic
        d = Diagnostic(kind="unsupported", message="x")
        assert not d.is_blocking()
