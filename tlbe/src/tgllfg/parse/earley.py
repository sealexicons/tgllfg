# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/earley.py

"""Earley chart parser with LFG-annotated rules.

Algorithm
---------

Standard Earley over ``n+1`` chart columns (where ``n`` is the input
length after stripping non-content tokens). The parser drives an
agenda of (column, state) pairs through three operations:

* **PREDICT** — when a state's dot is before a non-terminal, add an
  ``(rule, dot=0, start=col)`` state for every grammar rule whose
  LHS matches the expected category. PREDICT also runs a
  retroactive COMPLETE: if some completed state with a compatible
  LHS already lives in the chart starting at this column, advance
  the new state immediately. This keeps the algorithm correct in
  the presence of unary chains and would extend to ε-rules too.
  Rules that could never be completed are left out: those that need a word
  such as *ay* or a comma which doesn't occur from this column on (#332), and
  those with a daughter that no words of the sentence can make (#334).

* **SCAN** — when the dot is before a terminal/preterminal, look up
  the lexical analyses for the current input position; for every
  ``(MorphAnalysis, LexicalEntry?)`` pair whose category pattern
  matches the rule's expectation, advance the state to the next
  column. Lex equations are derived from the analysis and entry by
  :func:`_lex_equations`.

* **COMPLETE** — when a state's dot is at the end of its RHS, find
  every state in the start column waiting for a category compatible
  with this state's LHS, and advance each one. Each advance records
  a backpointer ``(completion, predecessor)`` so the packed forest
  can be enumerated later.

Packed forest
-------------

Each state carries a list of ``(completion, predecessor)`` pairs
recording the *most recent* advance that produced it. Tree
extraction walks the graph backwards: at each state, pick one
advance, recurse into the predecessor for the prefix history,
recurse into the completion for the sub-derivation. Multiple
advances at one state encode local ambiguity; the first advance is
visited first by ``best_k``, giving deterministic output that
matches the order rules were added to the grammar.
"""

import itertools
from collections import deque
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field

from ..cfg import (
    CategoryPattern,
    CompiledGrammar,
    CompiledRule,
    Grammar,
    compile_grammar,
    matches,
)
from ..core.common import CNode, LexicalEntry, MorphAnalysis
from ..fstruct import precheck_defining_subtree


# Treat morph POS tag VERB as the grammar category V; nothing else
# currently differs.
_POS_ALIASES: dict[str, str] = {"VERB": "V"}


@dataclass(frozen=True)
class LeafCompletion:
    """A scanned token at a chart column. ``category`` is the lex
    pattern (full features); the c-tree label uses just
    ``category.category``. Equations are the LFG annotations
    contributed by the morph analysis and the lexical entry. ``gloss``
    is the licensing root's gloss (``MorphAnalysis.gloss``), threaded
    onto the terminal c-node for the inspector (Phase 14.final.post-11);
    empty for glossless word classes."""
    surface: str
    category: CategoryPattern
    equations: tuple[str, ...]
    span: tuple[int, int]
    gloss: str = ""


@dataclass
class StateInfo:
    """An Earley state plus its packed-forest backpointers."""
    rule: CompiledRule
    dot: int
    start: int
    end: int
    # Each advance is (completion that filled rhs[dot-1], predecessor).
    # For predicted states (dot=0) the list is empty.
    advances: list[tuple["Completion", "StateInfo | None"]] = field(default_factory=list)


type Completion = LeafCompletion | StateInfo


class PackedForest:
    """A view over completed start-symbol states. ``best_k(k)`` walks
    the forest deterministically, optionally truncated by the size
    cap configured at parse time.

    Phase 4 §7.9 also exposes the underlying chart (``chart``) so the
    pipeline can extract fragments — the largest non-root completed
    states — when full-sentence parsing fails.
    """

    def __init__(
        self,
        roots: list[StateInfo],
        *,
        size_cap: int | None = None,
        chart: list[dict[tuple[int, int, int], StateInfo]] | None = None,
        sentence_length: int = 0,
        precheck_defining: bool = False,
        reorder_roots: bool = False,
    ) -> None:
        self.roots: list[StateInfo] = list(roots)
        self.size_cap: int | None = size_cap
        self.chart: tuple[dict[tuple[int, int, int], StateInfo], ...] = (
            tuple(chart) if chart is not None else ()
        )
        self.sentence_length: int = sentence_length
        # Phase 10.J: opt-in monotone defining-clash subtree prune in
        # :func:`_iter_cnodes`. Default ``False`` preserves byte-identical
        # behavior; ``True`` skips c-trees whose subtree contains a
        # blocking monotone defining-equation clash (parse-set
        # preserving — see :func:`tgllfg.fstruct.precheck_defining_subtree`).
        self.precheck_defining: bool = precheck_defining
        # Phase 10.K: opt-in root-priority sort in :meth:`iter_trees`.
        # When ``True``, ``self.roots`` is sorted by ``_root_priority``
        # before iter_trees walks them — clitic-absorption rules
        # (``S → S PART[CLITIC_CLASS=2P]``) come first so their c-trees
        # are reached within the cap when both they and a non-absorption
        # root (``S → ADJ NP``) span the same surface. Default ``False``
        # preserves byte-identical behavior; the pipeline turns it on
        # by default. Reordering is stable when priorities tie, so a
        # single-root forest is unaffected.
        self.reorder_roots: bool = reorder_roots

    def best_k(self, k: int) -> list[CNode]:
        out: list[CNode] = []
        for cn in self.iter_trees():
            if len(out) >= k:
                break
            out.append(cn)
        return out

    def iter_trees(self) -> Iterator[CNode]:
        emitted = 0
        roots = (
            sorted(self.roots, key=_root_priority)
            if self.reorder_roots
            else self.roots
        )
        for root in roots:
            for cnode in _iter_cnodes(
                root, precheck_defining=self.precheck_defining,
            ):
                if self.size_cap is not None and emitted >= self.size_cap:
                    return
                yield cnode
                emitted += 1

    def __len__(self) -> int:
        # Counts trees, not states. Use sparingly on large forests.
        # Phase 10.I: reflects *budgeted* trees — per-rule budgets
        # (``CompiledRule.budget``) truncate ``_iter_cnodes`` emission,
        # so this is the post-budget forest size, not the raw count.
        return sum(1 for _ in self.iter_trees())

    @property
    def trees(self) -> list[CNode]:
        return list(self.iter_trees())

    def iter_fragments(self) -> Iterator[tuple[tuple[int, int], CNode]]:
        """Yield ``(span, cnode)`` for every non-root completed state
        in the chart, ranked by decreasing span size. Phase 4 §7.9
        fragment extraction: when no full-sentence parse exists, the
        pipeline emits the largest sub-spans the parser was able to
        complete, with their partial f-structures, for diagnostic
        debugging."""
        n = self.sentence_length
        seen: set[tuple[str, int, int]] = set()
        # Collect completed states across all columns. A "completed"
        # state has dot at end-of-RHS. We rank by span size.
        candidates: list[StateInfo] = []
        for col_chart in self.chart:
            for state in col_chart.values():
                if state.dot != len(state.rule.rhs):
                    continue
                span_len = state.end - state.start
                # Skip states that span the whole sentence (those
                # would be roots; they're already in ``roots`` if
                # they passed the start-symbol filter, otherwise
                # they're not interesting fragments).
                if state.start == 0 and state.end == n:
                    continue
                if span_len <= 0:
                    continue
                candidates.append(state)
        # Sort: largest span first; break ties on start column.
        candidates.sort(
            key=lambda s: (-(s.end - s.start), s.start, s.rule.lhs.category),
        )
        for state in candidates:
            key = (state.rule.lhs.category, state.start, state.end)
            if key in seen:
                continue
            seen.add(key)
            for cnode in _iter_cnodes(
                state, precheck_defining=self.precheck_defining,
            ):
                yield (state.start, state.end), cnode
                # One CNode per (label, span) is enough for fragment
                # debugging; more would dilute the signal.
                break


def parse_with_annotations(
    sentence_lex: list[list[tuple[MorphAnalysis, LexicalEntry | None]]],
    grammar: Grammar | CompiledGrammar,
    *,
    forest_size_cap: int | None = None,
    chart_state_cap: int | None = None,
    precheck_defining: bool = False,
    reorder_roots: bool = False,
    start_symbol: str | None = None,
    all_rules: bool = False,
) -> PackedForest:
    """Parse the input lexical lattice against the grammar, returning a
    packed forest of c-tree derivations.

    ``forest_size_cap`` caps tree enumeration in
    :meth:`PackedForest.iter_trees`. ``chart_state_cap`` (Phase 9.X.c35)
    caps Earley chart-state construction — stops processing the agenda
    once that many distinct states have been added. The two caps are
    independent: tree iteration may be bounded without a chart cap
    (legacy behavior) or vice versa.

    ``precheck_defining`` (Phase 10.J, default ``False``) opts into the
    parse-set-preserving monotone defining-clash prune in
    :func:`_iter_cnodes`: candidate c-trees whose subtree contains a
    blocking monotone defining-equation clash are pruned before they
    enter the cartesian product. The default is off → byte-identical
    behavior. See :func:`tgllfg.fstruct.precheck_defining_subtree`.

    ``reorder_roots`` (Phase 10.K, default ``False``) opts into the
    root-priority sort in :meth:`PackedForest.iter_trees`. When ``True``,
    roots whose RHS ends with ``PART[CLITIC_CLASS=2P]`` (clitic
    absorption) come first so their c-trees are reached within the
    iteration cap when a sibling root produces many doomed c-trees.
    Default off preserves byte-identical behavior. See
    :func:`_root_priority`.

    ``start_symbol`` (Phase 10.J.post-1, default ``None``) overrides
    the grammar's default start symbol (``grammar.start``, typically
    ``S``) for chart seeding and root filtering. The pipeline-level
    colon-split fallback uses this to parse post-colon segments as
    ``NP[CASE=NOM]`` constituents directly. When ``None``, behavior
    is unchanged from prior releases.

    ``all_rules`` also tries the rules that the words of the sentence can't
    fill (#334). They are in no whole parse, but their beginnings are among
    the fragments of a sentence that has none.
    """
    cg = grammar if isinstance(grammar, CompiledGrammar) else compile_grammar(grammar)
    content = _strip_non_content(sentence_lex)
    return _Earley(
        content, cg,
        forest_size_cap=forest_size_cap,
        chart_state_cap=chart_state_cap,
        precheck_defining=precheck_defining,
        reorder_roots=reorder_roots,
        start_symbol=start_symbol,
        all_rules=all_rules,
    ).run()


# === Internal: Earley state machine =======================================

class _Earley:
    def __init__(
        self,
        tokens: list[list[tuple[MorphAnalysis, LexicalEntry | None]]],
        grammar: CompiledGrammar,
        *,
        forest_size_cap: int | None,
        chart_state_cap: int | None = None,
        precheck_defining: bool = False,
        reorder_roots: bool = False,
        start_symbol: str | None = None,
        all_rules: bool = False,
    ) -> None:
        self.tokens = tokens
        self.grammar = grammar
        self.cap = forest_size_cap
        self.precheck_defining = precheck_defining
        self.reorder_roots = reorder_roots
        # Phase 10.J.post-1: optional override of the start symbol.
        # When ``None`` we fall back to ``grammar.start`` (the canonical
        # ``S``); the colon-split pipeline fallback passes
        # ``"NP[CASE=NOM]"`` here to parse a bare post-colon segment.
        # The string is parsed into a CategoryPattern once.
        if start_symbol is None:
            self.start_symbol = grammar.start
        else:
            from ..cfg.compile import parse_pattern
            self.start_symbol = parse_pattern(start_symbol)
        # Phase 9.X.c35: separate chart-construction cap (distinct
        # from the existing ``forest_size_cap`` which restricts tree
        # enumeration in ``PackedForest.iter_trees``). When set,
        # ``run()`` stops processing the agenda once ``chart_state_cap``
        # distinct chart states have been added. Protects against
        # pathological multi-rule × ambiguity combinatorial chart
        # explosions (e.g., the OV-INTR extension on sent-9 + colon
        # list, or the combined-essay test).
        self.chart_cap = chart_state_cap
        self._state_count: int = 0
        self._capped: bool = False
        n = len(tokens)
        self._chart: list[dict[tuple[int, int, int], StateInfo]] = [
            {} for _ in range(n + 1)
        ]
        self._agenda: deque[tuple[int, StateInfo]] = deque()
        # Index completed states for retroactive COMPLETE during PREDICT.
        self._completed_by_start: dict[tuple[str, int], list[StateInfo]] = {}
        # What has been predicted at each column. Predicting it again
        # would only find states that are already in the chart.
        self._predicted: list[set[CategoryPattern]] = [
            set() for _ in range(n + 1)
        ]
        # The unfinished states of each column, by the category they
        # need next.
        self._waiting: list[dict[str, list[StateInfo]]] = [
            {} for _ in range(n + 1)
        ]
        # The words that can fill each column, by category. They are
        # made once, because nearly every state asks for them.
        self._leaves = [
            _leaves_by_category(col, cands) for col, cands in enumerate(tokens)
        ]
        # Answers of ``_last_column``
        self._last_columns: dict[CategoryPattern, int] = {}
        # The rules for each category that this sentence can use, with
        # ``_last_start``
        self._is_usable: Callable[[CompiledRule], bool] = (
            lambda _: True
        ) if all_rules else grammar.usable_rules(
            lambda daughter: self._last_column(daughter) >= 0
        )
        self._candidates: dict[
            CategoryPattern, list[tuple[int, CompiledRule]]
        ] = {}

    def run(self) -> PackedForest:
        # Seed: every rule with an LHS compatible with the start symbol.
        # Phase 10.J.post-1: ``self.start_symbol`` may override
        # ``self.grammar.start`` (e.g., parse a bare post-colon segment
        # as ``NP[CASE=NOM]``).
        self._predict(0, self.start_symbol)
        while self._agenda:
            # Phase 9.X.c35: bail out of chart construction when the
            # chart-state cap is exhausted. Whatever roots have been
            # built so far remain; further predict / complete cycles
            # are skipped. For most input the cap is never reached
            # (well-formed parses fit in ~1K-10K states); the cap
            # protects against pathological multi-rule × ambiguity
            # interactions. Distinct from ``forest_size_cap`` which
            # caps tree enumeration.
            if self.chart_cap is not None and self._state_count >= self.chart_cap:
                self._capped = True
                break
            col, state = self._agenda.popleft()
            self._step(col, state)
        n = len(self.tokens)
        roots: list[StateInfo] = []
        for state in self._chart[n].values():
            if (
                state.start == 0
                and state.dot == len(state.rule.rhs)
                and matches(self.start_symbol, state.rule.lhs)
            ):
                roots.append(state)
        return PackedForest(
            roots,
            size_cap=self.cap,
            chart=self._chart,
            sentence_length=n,
            precheck_defining=self.precheck_defining,
            reorder_roots=self.reorder_roots,
        )

    def _step(self, col: int, state: StateInfo) -> None:
        if state.dot < len(state.rule.rhs):
            expected = state.rule.rhs[state.dot]
            if self.grammar.is_nonterminal(expected):
                self._predict(col, expected)
                # Retroactive complete: a fitting completion may already exist.
                for done in self._completed_by_start.get(
                    (expected.category, col), []
                ):
                    if matches(expected, done.rule.lhs):
                        self._advance(state, done, done.end)
            # Phase 5f Commit 6: ALWAYS also scan, even when the expected
            # category is a non-terminal. A category can legitimately be
            # both — e.g., ``NUM`` is a preterminal (lex tokens like
            # ``dos`` / ``isa`` have ``pos: NUM``) AND a non-terminal
            # (the decimal rule has ``NUM[CARDINAL=YES]`` as LHS). Without
            # this, lex tokens with the same POS as a rule's LHS would
            # never be scanned. For purely non-terminal categories (S, NP,
            # PP, AdvP, ...) there are no matching lex tokens so the scan
            # call is a no-op.
            self._scan(col, state, expected)
        else:
            self._complete(state)

    def _predict(self, col: int, expected: CategoryPattern) -> None:
        if expected in self._predicted[col]:
            return
        self._predicted[col].add(expected)
        candidates = self._candidates.get(expected)
        if candidates is None:
            candidates = self._candidates[expected] = [
                (self._last_start(r), r)
                for r in self.grammar.rules_for(expected)
                if self._is_usable(r)
            ]
        for last_start, r in candidates:
            if col > last_start:
                continue
            self._add(
                col,
                StateInfo(rule=r, dot=0, start=col, end=col, advances=[]),
            )

    def _last_start(self, rule: CompiledRule) -> int:
        """The last column from which on there are still all the words that
        `rule` needs. -1 if there is none."""
        return min(
            map(self._last_column, self.grammar.words_of(rule)),
            default=len(self.tokens),
        )

    def _last_column(self, word: CategoryPattern) -> int:
        """The last column with a word that fits. -1 if there is none."""
        column = self._last_columns.get(word)
        if column is None:
            column = self._last_columns[word] = next((
                col for col in range(len(self.tokens) - 1, -1, -1)
                if any(
                    matches(word, leaf.category)
                    for leaf in self._leaves[col].get(word.category, ())
                )
            ), -1)
        return column

    def _scan(
        self,
        col: int,
        state: StateInfo,
        expected: CategoryPattern,
    ) -> None:
        if col >= len(self.tokens):
            return
        for leaf in self._leaves[col].get(expected.category, ()):
            if matches(expected, leaf.category):
                self._advance(state, leaf, col + 1)

    def _complete(self, state: StateInfo) -> None:
        # Index for retroactive completion
        key = (state.rule.lhs.category, state.start)
        self._completed_by_start.setdefault(key, []).append(state)
        # Find waiting parents
        waiting = self._waiting[state.start].get(key[0], ())
        for waiter in list(waiting):
            if matches(waiter.rule.rhs[waiter.dot], state.rule.lhs):
                self._advance(waiter, state, state.end)

    def _advance(
        self,
        src: StateInfo,
        completion: Completion,
        new_col: int,
    ) -> None:
        new_state = StateInfo(
            rule=src.rule,
            dot=src.dot + 1,
            start=src.start,
            end=new_col,
            advances=[(completion, src)],
        )
        existing = self._add(new_col, new_state)
        if existing is not new_state:
            # Merge advances; deduplicate by (completion, predecessor identity).
            for adv in new_state.advances:
                if not any(
                    a[0] == adv[0] and a[1] is adv[1] for a in existing.advances
                ):
                    existing.advances.append(adv)

    def _add(self, col: int, state: StateInfo) -> StateInfo:
        key = (id(state.rule), state.dot, state.start)
        chart_col = self._chart[col]
        if key in chart_col:
            return chart_col[key]
        chart_col[key] = state
        self._state_count += 1
        self._agenda.append((col, state))
        if state.dot < len(state.rule.rhs):
            needed = state.rule.rhs[state.dot].category
            self._waiting[col].setdefault(needed, []).append(state)
        return state


# === Root priority (Phase 10.K) ============================================

def _root_priority(root: StateInfo) -> int:
    """Stable sort key for ``PackedForest.roots`` — lower wins.

    Phase 10.K: when the chart produces multiple root-S states for one
    surface (clitic absorption vs. clitic-internal mis-attachment), the
    canonical reading wraps the matrix with a clitic-absorption rule
    (``S → S PART[CLITIC_CLASS=2P]``). Without root reordering,
    ``iter_trees`` walks ``self.roots`` in chart-arrival order; if a
    sibling root (e.g., ``S → ADJ NP``) emits many doomed c-trees first,
    the canonical never reaches the iteration cap. The trigger case is
    PAMILYA/sent-16 (``Kapisan din ang wala pang asawang kapatid ng
    ama o ina.``): both ``S → ADJ NP[CASE=NOM]`` (the chart's "din
    inside the NP" mis-analysis path) and ``S → S PART`` (the canonical
    din absorption) span ``(0, 11)``, but the former produces 20000+
    failing c-trees before iter_trees reaches the latter.

    Heuristic: a root whose RHS ends in ``PART[CLITIC_CLASS=2P]`` wraps
    a clitic onto an inner S — give it priority 0. Other roots get
    priority 1. Sort is stable, so single-root forests and forests
    where all roots have the same priority are unaffected (equal keys
    keep chart-arrival order)."""
    rhs = root.rule.rhs
    if not rhs:
        return 1
    last = rhs[-1]
    if last.category != "PART":
        return 1
    for k, v in last.features:
        if k == "CLITIC_CLASS" and v == "2P":
            return 0
    return 1


# === Tree extraction ======================================================

def _iter_histories(state: StateInfo) -> Iterator[tuple[Completion, ...]]:
    """Yield every tuple of completions of length ``state.dot``
    consistent with the recorded advances."""
    if state.dot == 0:
        yield ()
        return
    for completion, pred in state.advances:
        assert pred is not None
        for prefix in _iter_histories(pred):
            yield prefix + (completion,)


def _iter_cnodes(
    state: StateInfo,
    *,
    precheck_defining: bool = False,
    _precheck_cache: dict[int, bool] | None = None,
) -> Iterator[CNode]:
    """Yield every CNode for ``state``, expanding sub-history
    alternatives at every nonterminal slot. This propagates lex
    ambiguity (e.g. AV-intransitive vs AV-transitive entries for
    ``kumain``) outwards through nested rule completions, where the
    earlier first-sub-history shortcut would have collapsed it.

    Phase 10.I: if ``state.rule.budget`` is set, at most ``budget``
    c-trees are emitted for this span (counted across all histories
    and combos). Because each nonterminal child sub-forest is
    materialized eagerly below (``list(_iter_cnodes(c))``), a budgeted
    child contributes ≤ ``budget`` alternatives to every parent's
    ``itertools.product`` — so per-span budgets compose multiplicatively
    up the tree and shrink the total forest reaching the pipeline's
    solve loop. ``None`` (the default) is uncapped and preserves
    byte-identical behavior.

    Phase 10.J: when ``precheck_defining=True``, each candidate CNode
    is run through :func:`tgllfg.fstruct.precheck_defining_subtree`
    (the parse-set-preserving monotone defining-clash predicate)
    before being yielded; combos whose subtree already contains a
    blocking monotone clash are skipped. The flag is also forwarded
    on the recursive call, so pruning composes multiplicatively up
    the tree.

    Phase 10.J commit 3: when precheck is enabled and no
    ``_precheck_cache`` is passed, a fresh per-parse dict is created
    and forwarded to every recursive call and every
    ``precheck_defining_subtree`` invocation. The cache scope is one
    top-level ``_iter_cnodes`` call (one root), so ``id(cnode)``
    keys can't collide with freed objects from prior parses.
    ``False`` (the default) preserves byte-identical behavior."""
    budget = state.rule.budget
    emitted = 0
    if precheck_defining and _precheck_cache is None:
        _precheck_cache = {}
    for hist in _iter_histories(state):
        if budget is not None and emitted >= budget:
            return
        slot_options: list[list[CNode]] = []
        for c in hist:
            if isinstance(c, LeafCompletion):
                slot_options.append([
                    CNode(
                        label=c.category.category,
                        children=[],
                        equations=list(c.equations),
                        # The terminal's gloss rides through for the
                        # inspector; "" → None keeps the wire clean for
                        # glossless word classes (Phase 14.final.post-11).
                        gloss=c.gloss or None,
                    )
                ])
            else:
                slot_options.append(list(_iter_cnodes(
                    c,
                    precheck_defining=precheck_defining,
                    _precheck_cache=_precheck_cache,
                )))
        if not slot_options:
            cnode = CNode(
                label=_format_pattern(state.rule.lhs),
                children=[],
                equations=list(state.rule.equations),
            )
            if precheck_defining and precheck_defining_subtree(
                cnode, cache=_precheck_cache,
            ):
                continue
            yield cnode
            emitted += 1
            continue
        for combo in itertools.product(*slot_options):
            if budget is not None and emitted >= budget:
                return
            cnode = CNode(
                label=_format_pattern(state.rule.lhs),
                children=list(combo),
                equations=list(state.rule.equations),
            )
            if precheck_defining and precheck_defining_subtree(
                cnode, cache=_precheck_cache,
            ):
                continue
            yield cnode
            emitted += 1


# === Lexical interface ====================================================

def _is_unknown(cands: Sequence[tuple[MorphAnalysis, LexicalEntry | None]]) -> bool:
    return all(ma.pos == "_UNK" for ma, _ in cands)


def left_out_words(
    sentence_lex: Sequence[Sequence[tuple[MorphAnalysis, LexicalEntry | None]]],
) -> list[str]:
    """The unknown words that :func:`parse_with_annotations` ignores,
    without punctuation (#336)."""
    return [
        cands[0][0].lemma
        for cands in sentence_lex
        if cands and _is_unknown(cands) and any(c.isalnum() for c in cands[0][0].lemma)
    ]


def _strip_non_content(
    sentence_lex: list[list[tuple[MorphAnalysis, LexicalEntry | None]]],
) -> list[list[tuple[MorphAnalysis, LexicalEntry | None]]]:
    """Remove tokens whose only analysis is the fallback POS ``'_UNK'``,
    plus orthographic-terminator PARTs (``.`` / ``?`` / ``!`` carrying
    ``ORTHOGRAPHIC_TERMINATOR=YES``) that aren't sandwiched between
    two NUM tokens (i.e. aren't serving as a decimal separator).

    Punctuation, unknown words, and other orthographic noise pass
    through morphology as ``_UNK``; the parser ignores them. Tokens
    with at least one non-_UNK analysis stay (with all analyses kept,
    including any _UNK) so ambiguity is preserved.

    The orthographic-terminator carve-out (Phase 5f closing deferral,
    2026-05-04) is needed because the digit tokenization work added
    ``.`` as a PART with ``DECIMAL_SEP=YES`` so it can serve as a
    decimal separator mid-sentence (``5.3``). The same surface at
    sentence end is purely orthographic — it shouldn't reach the
    chart. The strip is **position-aware**: a ``.`` flanked by two
    NUM tokens survives (decimal context); ``.`` / ``?`` / ``!``
    elsewhere are stripped, including post-``reorder_clitics``
    positions where the terminator may have been pushed past a 2P
    enclitic. The strip happens here (rather than in the tokenizer)
    so upstream stages that inspect the token list —
    :func:`reorder_clitics`, test fixtures asserting on intermediate
    token shapes — still see the terminator in its original
    position."""
    keep: list[list[tuple[MorphAnalysis, LexicalEntry | None]]] = []
    for cands in sentence_lex:
        if not _is_unknown(cands):
            keep.append(cands)

    def is_terminator(cands: list[tuple[MorphAnalysis, LexicalEntry | None]]) -> bool:
        return all(
            ma.pos == "PART" and ma.feats.get("ORTHOGRAPHIC_TERMINATOR") is True
            for ma, _ in cands
        )

    def is_num(cands: list[tuple[MorphAnalysis, LexicalEntry | None]] | None) -> bool:
        if cands is None:
            return False
        return any(ma.pos == "NUM" for ma, _ in cands)

    final: list[list[tuple[MorphAnalysis, LexicalEntry | None]]] = []
    for i, cands in enumerate(keep):
        if is_terminator(cands):
            prev = keep[i - 1] if i > 0 else None
            nxt = keep[i + 1] if i + 1 < len(keep) else None
            if is_num(prev) and is_num(nxt):
                final.append(cands)  # decimal separator — keep
            # else: orthographic terminator — strip
            continue
        final.append(cands)
    return final


def _ma_to_pattern(ma: MorphAnalysis) -> CategoryPattern:
    cat = _POS_ALIASES.get(ma.pos, ma.pos)
    feats: list[tuple[str, str | bool]] = []
    for k, v in ma.feats.items():
        if isinstance(v, (str, bool)):
            # Note ``bool`` first in isinstance: a Python ``bool`` is
            # also a ``str`` substring instance? No — bool is a
            # subclass of int, not str — so order is fine. Pattern
            # values flow through as either type; the matcher in
            # :mod:`tgllfg.cfg.compile` aliases bool ↔ "YES"/"NO"
            # during the migration window.
            feats.append((k, v))
    feats.sort(key=lambda kv: kv[0])
    return CategoryPattern(cat, tuple(feats))


def _leaves_by_category(
    col: int, cands: list[tuple[MorphAnalysis, LexicalEntry | None]]
) -> dict[str, list[LeafCompletion]]:
    """The leaves a token at ``col`` can be, in the order of ``cands``."""
    leaves: dict[str, list[LeafCompletion]] = {}
    for ma, le in cands:
        pattern = _ma_to_pattern(ma)
        leaves.setdefault(pattern.category, []).append(
            LeafCompletion(
                surface=ma.lemma,
                category=pattern,
                equations=_lex_equations(ma, le),
                span=(col, col + 1),
                gloss=ma.gloss,
            )
        )
    return leaves


def _lex_equations(
    ma: MorphAnalysis, le: LexicalEntry | None
) -> tuple[str, ...]:
    """Derive the LFG equations contributed by a lex token."""
    eqs: list[str] = []
    for k, v in ma.feats.items():
        if isinstance(v, bool):
            # Phase 5n.C.4: emit a bare ``true`` / ``false`` keyword;
            # the equation parser produces ``Atom(value=bool)``.
            eqs.append(f"(↑ {k}) = {'true' if v else 'false'}")
        elif isinstance(v, str):
            eqs.append(f"(↑ {k}) = '{v}'")
    if le is not None:
        eqs.append(f"(↑ PRED) = '{le.pred}'")
        if le.a_structure:
            eqs.append(
                f"(↑ LEX-ASTRUCT) = '{','.join(le.a_structure)}'"
            )
    return tuple(eqs)


def _format_pattern(p: CategoryPattern) -> str:
    if not p.features:
        return p.category
    body = ",".join(f"{k}={v}" for k, v in p.features)
    return f"{p.category}[{body}]"


__all__ = [
    "PackedForest",
    "LeafCompletion",
    "StateInfo",
    "left_out_words",
    "parse_with_annotations",
]
