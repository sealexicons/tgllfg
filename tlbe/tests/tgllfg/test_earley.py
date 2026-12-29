# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

from collections import Counter

import pytest

from tgllfg.core.common import LexicalEntry, MorphAnalysis
from tgllfg.parse import (
    PackedForest,
    earley,
    parse_with_annotations,
)
from tgllfg.cfg import CategoryPattern, Grammar, Rule
from tgllfg.cfg.compile import matches
from tgllfg.parse.earley import StateInfo, _Earley


# === Helpers ===============================================================

def _tok(
    pos: str,
    lemma: str = "x",
    le: LexicalEntry | None = None,
    **feats: str,
) -> list[tuple[MorphAnalysis, LexicalEntry | None]]:
    """Build a single-analysis token with the given POS and features."""
    return [(MorphAnalysis(lemma=lemma, pos=pos, feats=dict(feats)), le)]


def _grammar(*rules: Rule) -> Grammar:
    return Grammar(list(rules))


def _labels(node) -> list[str]:
    """Flatten a c-tree to its labels, depth-first."""
    out = [node.label]
    for ch in node.children:
        out.extend(_labels(ch))
    return out


# === Trivial grammars =====================================================

class TestSingleRule:
    def test_one_token(self) -> None:
        g = _grammar(Rule("S", ["V"], []))
        forest = parse_with_annotations([_tok("V")], g)
        trees = forest.trees
        assert len(trees) == 1
        s = trees[0]
        assert s.label == "S"
        assert len(s.children) == 1
        assert s.children[0].label == "V"


class TestRulesWithoutTheirWords:
    """Rules that need a word which doesn't occur aren't tried (#332)."""

    GRAMMAR = _grammar(
        *(Rule("S", ["V", f"W{i}"], []) for i in range(50)),
        Rule("S", ["V", "Z"], []),
        Rule("S", ["V"], []),
        Rule("Z", ["X", "V"], []),
    )

    def test_they_make_no_states(self) -> None:
        forest = parse_with_annotations(
            [_tok("V")], self.GRAMMAR, chart_state_cap=5,
        )
        assert [_labels(t) for t in forest.trees] == [["S", "V"]]

    def test_the_word_may_come_later(self) -> None:
        forest = parse_with_annotations(
            [_tok("V"), _tok("X"), _tok("V")], self.GRAMMAR,
        )
        assert [_labels(t) for t in forest.trees] == [["S", "V", "Z", "X", "V"]]


class TestMultiTokenChain:
    def test_two_tokens_two_levels(self) -> None:
        g = _grammar(
            Rule("S", ["A", "B"], []),
            Rule("A", ["X"], []),
            Rule("B", ["Y"], []),
        )
        forest = parse_with_annotations([_tok("X"), _tok("Y")], g)
        trees = forest.trees
        assert len(trees) == 1
        assert _labels(trees[0]) == ["S", "A", "X", "B", "Y"]


class TestAmbiguous:
    def test_two_derivations(self) -> None:
        # Two different routes to S over the same input.
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("S", ["B"], []),
            Rule("A", ["X"], []),
            Rule("B", ["X"], []),
        )
        forest = parse_with_annotations([_tok("X")], g)
        trees = forest.trees
        assert len(trees) == 2
        roots = sorted(_labels(t)[1] for t in trees)
        assert roots == ["A", "B"]


class TestEmptyProduction:
    def test_epsilon_rule(self) -> None:
        # Grammar: S → A, A → ε. Input is empty; one parse expected.
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("A", [], []),
        )
        forest = parse_with_annotations([], g)
        trees = forest.trees
        assert len(trees) == 1
        assert _labels(trees[0]) == ["S", "A"]
        # The ε-derived A has no children.
        assert trees[0].children[0].children == []


class TestNoParse:
    def test_category_mismatch(self) -> None:
        g = _grammar(Rule("S", ["V"], []))
        forest = parse_with_annotations([_tok("N")], g)
        assert forest.trees == []

    def test_extra_tokens(self) -> None:
        g = _grammar(Rule("S", ["V"], []))
        forest = parse_with_annotations([_tok("V"), _tok("V")], g)
        assert forest.trees == []

    def test_missing_tokens(self) -> None:
        g = _grammar(
            Rule("S", ["A", "B"], []),
            Rule("A", ["X"], []),
            Rule("B", ["Y"], []),
        )
        forest = parse_with_annotations([_tok("X")], g)
        assert forest.trees == []


# === Feature handling =====================================================

class TestFeatureMatching:
    def test_feature_constraint_satisfied(self) -> None:
        g = _grammar(Rule("S", ["V[VOICE=PV]"], []))
        forest = parse_with_annotations([_tok("V", VOICE="PV", ASPECT="PFV")], g)
        assert len(forest.trees) == 1

    def test_feature_constraint_violated(self) -> None:
        g = _grammar(Rule("S", ["V[VOICE=PV]"], []))
        forest = parse_with_annotations([_tok("V", VOICE="AV")], g)
        assert forest.trees == []

    def test_pos_alias_verb_to_v(self) -> None:
        # Morph emits pos='VERB'; the grammar speaks 'V'. Verify the
        # alias.
        g = _grammar(Rule("S", ["V"], []))
        forest = parse_with_annotations([_tok("VERB")], g)
        assert len(forest.trees) == 1


# === Equation propagation onto c-tree ====================================

class TestEquationPropagation:
    def test_rule_equations_attached_to_internal_node(self) -> None:
        g = _grammar(Rule("S", ["V"], ["(↑) = ↓1"]))
        forest = parse_with_annotations([_tok("V")], g)
        s = forest.trees[0]
        assert "(↑) = ↓1" in s.equations

    def test_lex_equations_from_morph_features(self) -> None:
        g = _grammar(Rule("S", ["V"], []))
        forest = parse_with_annotations(
            [_tok("V", VOICE="PV", ASPECT="PFV", MOOD="IND")], g
        )
        v = forest.trees[0].children[0]
        eqs = set(v.equations)
        assert "(↑ VOICE) = 'PV'" in eqs
        assert "(↑ ASPECT) = 'PFV'" in eqs
        assert "(↑ MOOD) = 'IND'" in eqs

    def test_lex_equations_from_lexical_entry(self) -> None:
        g = _grammar(Rule("S", ["V"], []))
        le = LexicalEntry(
            lemma="kain",
            pred="EAT <SUBJ, OBJ>",
            a_structure=["AGENT", "PATIENT"],
            morph_constraints={"VOICE": "PV"},
            gf_defaults={},
        )
        forest = parse_with_annotations(
            [[(MorphAnalysis(lemma="kain", pos="V", feats={"VOICE": "PV"}), le)]],
            g,
        )
        v = forest.trees[0].children[0]
        assert "(↑ PRED) = 'EAT <SUBJ, OBJ>'" in v.equations
        assert "(↑ LEX-ASTRUCT) = 'AGENT,PATIENT'" in v.equations


# === Work per parse =======================================================

class TestWorkPerParse:
    """Rules that ask for something else add no work per word."""

    @staticmethod
    def _rules(others: int) -> Grammar:
        # None of the others fits: they want a V with a feature it
        # lacks, or a category that isn't in the sentence.
        return _grammar(
            Rule("S", ["A", "B"], []),
            Rule("A", ["V"], []),
            Rule("B", ["N"], []),
            *(Rule("S", [f"V[F{i}=X]", "B"], []) for i in range(others)),
            *(Rule("S", [f"C{i}", "B"], []) for i in range(others)),
        )

    def _parse(self, others: int) -> None:
        forest = parse_with_annotations(
            [_tok("V"), _tok("N")], self._rules(others)
        )
        assert len(forest.trees) == 1

    def test_a_words_category_is_worked_out_once(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        words: list[str] = []
        to_pattern = earley._ma_to_pattern

        def counted(ma: MorphAnalysis) -> CategoryPattern:
            words.append(ma.pos)
            return to_pattern(ma)

        monkeypatch.setattr(earley, "_ma_to_pattern", counted)
        self._parse(50)
        assert words == ["V", "N"]

    def _comparisons(
        self, others: int, monkeypatch: pytest.MonkeyPatch
    ) -> int:
        """How often a finished phrase is compared with what a rule needs."""
        compared = 0

        def counted(
            expected: CategoryPattern, candidate: CategoryPattern
        ) -> bool:
            nonlocal compared
            compared += candidate.category in ("A", "B")
            return matches(expected, candidate)

        monkeypatch.setattr(earley, "matches", counted)
        self._parse(others)
        return compared

    def test_a_finished_phrase_only_meets_rules_that_need_its_kind(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert self._comparisons(50, monkeypatch) == self._comparisons(
            0, monkeypatch
        )


# === Forest size cap ======================================================

class TestForestCap:
    def test_cap_truncates(self) -> None:
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("S", ["B"], []),
            Rule("A", ["X"], []),
            Rule("B", ["X"], []),
        )
        forest = parse_with_annotations(
            [_tok("X")], g, forest_size_cap=1
        )
        assert len(forest.trees) == 1

    def test_no_cap_yields_all(self) -> None:
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("S", ["B"], []),
            Rule("A", ["X"], []),
            Rule("B", ["X"], []),
        )
        forest = parse_with_annotations([_tok("X")], g)
        assert len(forest.trees) == 2

    def test_best_k(self) -> None:
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("S", ["B"], []),
            Rule("S", ["C"], []),
            Rule("A", ["X"], []),
            Rule("B", ["X"], []),
            Rule("C", ["X"], []),
        )
        forest = parse_with_annotations([_tok("X")], g)
        assert len(forest.best_k(2)) == 2
        assert len(forest.best_k(10)) == 3


# === Per-rule budget (Phase 10.I) =========================================

class TestRuleBudget:
    """``Rule.budget`` caps the c-trees a rule emits per span it labels.
    The cap lives in ``_iter_cnodes`` so it composes multiplicatively: a
    budgeted child bounds every parent's ``itertools.product``."""

    def test_budget_truncates_own_span(self) -> None:
        # S → A is ambiguous over [0,1] (A→B→X and A→C→X), so the S
        # state emits two c-trees; budget=1 truncates that span to one.
        g = _grammar(
            Rule("S", ["A"], [], budget=1),
            Rule("A", ["B"], []),
            Rule("A", ["C"], []),
            Rule("B", ["X"], []),
            Rule("C", ["X"], []),
        )
        forest = parse_with_annotations([_tok("X")], g)
        assert len(forest.trees) == 1

    def test_no_budget_yields_all(self) -> None:
        # Same grammar, default budget=None → both derivations survive.
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("A", ["B"], []),
            Rule("A", ["C"], []),
            Rule("B", ["X"], []),
            Rule("C", ["X"], []),
        )
        forest = parse_with_annotations([_tok("X")], g)
        assert len(forest.trees) == 2

    def test_child_budget_bounds_parent_product(self) -> None:
        # The ambiguity is one level down: A → B is ambiguous (B→C→X,
        # B→D→X). Budgeting the *child* rule A→B to 1 shrinks parent S's
        # product from 2 to 1 — the multiplicative-composition property
        # that lets a culprit rule be capped without budgeting its
        # parents.
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("A", ["B"], [], budget=1),
            Rule("B", ["C"], []),
            Rule("B", ["D"], []),
            Rule("C", ["X"], []),
            Rule("D", ["X"], []),
        )
        assert len(parse_with_annotations([_tok("X")], g).trees) == 1
        # Control: without the child budget, the product is 2.
        g2 = _grammar(
            Rule("S", ["A"], []),
            Rule("A", ["B"], []),
            Rule("B", ["C"], []),
            Rule("B", ["D"], []),
            Rule("C", ["X"], []),
            Rule("D", ["X"], []),
        )
        assert len(parse_with_annotations([_tok("X")], g2).trees) == 2


# === Non-content stripping ================================================

class TestStripNonContent:
    def test_unk_only_token_dropped(self) -> None:
        # Period-like junk gets pos='_UNK' from morphology fallback.
        # Parser should still succeed by skipping it.
        g = _grammar(Rule("S", ["V"], []))
        forest = parse_with_annotations(
            [_tok("V"), _tok("_UNK", lemma=".")], g
        )
        assert len(forest.trees) == 1


# === Demo grammar end-to-end ==============================================

class TestDemoGrammar:
    def test_kinain_sentence_via_pipeline(self) -> None:
        # Black-box: the full pipeline parses the demo sentence and
        # produces the c-/f-/a- structures the percolation test expects.
        # Phase 4: grammar is flat (S → V NP NP), no VP intermediate.
        from tgllfg.core.pipeline import parse_text
        results = parse_text("Kinain ng aso ang isda.")
        assert len(results) >= 1
        ctree, _, _, _ = results[0]
        assert ctree.label == "S"
        assert [c.label for c in ctree.children] == [
            "V", "NP[CASE=GEN]", "NP[CASE=NOM]",
        ]

    def test_demo_c_tree_has_lex_equations(self) -> None:
        from tgllfg.core.pipeline import parse_text
        results = parse_text("Kinain ng aso ang isda.")
        ctree, _, _, _ = results[0]
        v = ctree.children[0]  # Phase 4 flat S: V is the first child of S.
        assert v.label == "V"
        assert "(↑ VOICE) = 'OV'" in v.equations
        assert "(↑ ASPECT) = 'PFV'" in v.equations
        # PRED carries typed OBJ-AGENT after the Phase 5b
        # OBJ-θ-in-grammar alignment.
        assert "(↑ PRED) = 'EAT <SUBJ, OBJ-AGENT>'" in v.equations


# === LeafCompletion accessibility =========================================

class TestForestStructure:
    def test_forest_exposes_roots(self) -> None:
        g = _grammar(Rule("S", ["V"], []))
        forest = parse_with_annotations([_tok("V")], g)
        assert isinstance(forest, PackedForest)
        assert len(forest.roots) == 1
        # Root state is complete and starts at column 0.
        root = forest.roots[0]
        assert root.dot == len(root.rule.rhs)
        assert root.start == 0
        assert root.end == 1


# === Work per prediction ==================================================

class TestPredictionWork:
    """This counts work instead of measuring time, so it doesn't
    depend on the machine."""

    @pytest.fixture
    def started(self, monkeypatch: pytest.MonkeyPatch) -> Counter[tuple[str, int]]:
        """How often a state without any daughter yet was added, by the
        category it is for and the column."""
        started: Counter[tuple[str, int]] = Counter()
        real = _Earley._add

        def counting(self: _Earley, col: int, state: StateInfo) -> StateInfo:
            if state.dot == 0:
                started[state.rule.lhs.category, col] += 1
            return real(self, col, state)

        monkeypatch.setattr(_Earley, "_add", counting)
        return started

    def test_a_category_is_predicted_once_per_position(
        self, started: Counter[tuple[str, int]]
    ) -> None:
        # Three rules expect A at position 0, and two expect B at 1.
        g = _grammar(
            Rule("S", ["A"], []),
            Rule("S", ["A", "B"], []),
            Rule("S", ["A", "B", "B"], []),
            Rule("A", ["X"], []),
            Rule("B", ["X"], []),
        )
        forest = parse_with_annotations([_tok("X")] * 3, g)
        assert [_labels(t) for t in forest.trees] == [
            ["S", "A", "X", "B", "X", "B", "X"]
        ]
        assert started == {
            ("S", 0): 3, ("A", 0): 1, ("B", 1): 1, ("B", 2): 1,
        }

    def test_the_start_symbol_counts_as_predicted(
        self, started: Counter[tuple[str, int]]
    ) -> None:
        # S expects S at position 0, where the parse starts with S.
        g = _grammar(Rule("S", ["S", "Y"], []), Rule("S", ["X"], []))
        forest = parse_with_annotations([_tok("X"), _tok("Y"), _tok("Y")], g)
        assert [_labels(t) for t in forest.trees] == [
            ["S", "S", "S", "X", "Y", "Y"]
        ]
        assert started == {("S", 0): 2}
