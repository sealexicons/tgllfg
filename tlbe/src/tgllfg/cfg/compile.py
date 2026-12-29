# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/cfg/compile.py

"""Grammar compilation: category-pattern parsing and rule indexing.

Surface notation
----------------

A category pattern in a rule's LHS or RHS is written as either a bare
identifier (``NP``) or an identifier followed by feature constraints
in square brackets (``NP[CASE=NOM]``, ``V[VOICE=PV,ASPECT=PFV]``).

Compilation
-----------

* ``parse_pattern(s)`` parses a surface string into a
  :class:`CategoryPattern` whose features are sorted by key (so that
  equal patterns hash equally).
* ``compile_grammar(g)`` turns a :class:`tgllfg.cfg.Grammar`
  into a :class:`CompiledGrammar` with rules indexed by LHS category
  for fast Earley prediction.

Matching
--------

The parser asks "does pattern A match pattern B?" in three contexts:

* SCAN — does the rule's RHS expectation match a lex token's pattern?
* PREDICT — does a rule's LHS pattern match a pending RHS expectation?
* COMPLETE — does a completing edge's LHS match a waiting parent's
  RHS expectation?

The post-Phase-6.C relation is **graph-constraint**: the categories
must be equal, every feature the expected pattern demands must be
present in the candidate, and shared features must have equal values.
The candidate may carry features the expected doesn't — lex entries
are typically richer than rule expectations, and that asymmetry is
how richer information propagates up the parse — but a rule's
bracketed feat (``NP[CASE=NOM]``) requires the candidate to carry
that feat. K&Z 1989 §3's c-structure-faithfulness argument calls
for this directionality: rules name the features they need, and the
parser admits only candidates that provide them.

Legacy *non-conflict* relation (pre-Phase-6.C): the rule's bracketed
feats were optional on the candidate side — shared keys had to
agree, but unshared keys were silently admitted on either side.
That admitted spurious matches at high RHS-feature arity, producing
chart pollution that pinned several constructions in §18.1.2
(notably L85+ 5+-conjunct flat NP coord). The bug pattern is
recorded internally; Phase 6.C resolves it.

Phase 6.C rollout stages: this commit (C1) updates the module
docstring to describe the post-flip semantics; C2 introduces
``matches_strict`` alongside the legacy ``matches`` (with
accurate per-function docstrings for each); C3a-f audit the
``cfg/`` modules and adjust where rules silently relied on
shared-key absence; C4 flips the parser to ``matches_strict``;
C5 renames ``matches_strict`` to ``matches`` and removes the
legacy. Until C5 lands, the function docstrings (not this
module docstring) remain the source of truth for runtime
behavior.
"""

import functools
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from tgllfg.core.feats import BINARY_FEATS

from .grammar import Grammar, Rule


@dataclass(frozen=True)
class CategoryPattern:
    """A category with optional feature constraints.

    Features are stored as a tuple of ``(key, value)`` pairs sorted by
    key. Two patterns with the same category and same features
    (regardless of construction order) are equal and hash the same.

    Values are typically ``str`` (for enum feats like ``CASE=NOM``)
    or ``bool`` (for binary feats — ``PART[WH=true]``, the
    ``PART[WH]`` shorthand). Phase 5n.C.4 Commit 8 removed the
    legacy ``YES`` / ``NO`` aliases; binary feats now accept only
    ``true`` / ``false`` or the shorthand form.
    """
    category: str
    features: tuple[tuple[str, str | bool], ...] = ()


_PATTERN_RE = re.compile(
    r"^\s*([A-Za-z][A-Za-z0-9_-]*)\s*(?:\[\s*([^\]]*?)\s*\])?\s*$"
)
_FEATURE_PAIR_RE = re.compile(
    r"^\s*([A-Za-z][A-Za-z0-9_-]*)\s*=\s*([A-Za-z0-9_-]+)\s*$"
)
_FEATURE_SHORTHAND_RE = re.compile(
    r"^\s*([A-Za-z][A-Za-z0-9_-]*)\s*$"
)


def _normalize_value(
    feat: str, value: str, pattern_src: str
) -> str | bool:
    """Translate ``true`` / ``false`` literals on binary feats to
    Python ``bool``. Enum feats keep their literal string value
    (including the legacy ``"YES"`` enum tag on ``INDEF`` / ``PRED``).
    Reject ``=true`` / ``=false`` on enum feats and reject any other
    value on binary feats — Phase 5n.C.4 Commit 8 removed the legacy
    ``YES`` / ``NO`` aliases."""
    if feat in BINARY_FEATS:
        if value == "true":
            return True
        if value == "false":
            return False
        raise ValueError(
            f"`{feat}={value}` in pattern {pattern_src!r}: binary "
            f"feats accept only `true`, `false`, or the `[{feat}]` "
            f"shorthand (see docs/feats-binary-audit.md)"
        )
    if value in {"true", "false"}:
        raise ValueError(
            f"`{feat}={value}` in pattern {pattern_src!r}: bool "
            f"literal not allowed on non-binary feat (see "
            f"docs/feats-binary-audit.md for the binary-feat list)"
        )
    return value


def parse_pattern(s: str) -> CategoryPattern:
    """Parse a category pattern from surface notation.

    Accepts ``NP``, ``NP[CASE=NOM]``, ``V[VOICE=PV,ASPECT=PFV]`` and
    Phase 5n.C.4 syntactic forms:

    * ``PART[WH=true]`` / ``PART[WH=false]`` — Python bool literals
      on binary feats; produces ``("WH", True)`` / ``("WH", False)``.
    * ``PART[WH]`` — shorthand for ``PART[WH=true]``. Permitted only
      when the feat is in ``tgllfg.core.feats.BINARY_FEATS``;
      rejected on enum feats because ``[CASE]`` for ``CASE=NOM`` /
      ``CASE=GEN`` / ... would be ambiguous.

    Whitespace around brackets, equals signs, and commas is
    tolerated. Empty bracket bodies (``NP[]``) and empty input are
    rejected.
    """
    m = _PATTERN_RE.match(s)
    if m is None:
        raise ValueError(f"malformed category pattern: {s!r}")
    category = m.group(1)
    feature_body = m.group(2)
    if feature_body is None:
        return CategoryPattern(category, ())
    if not feature_body.strip():
        raise ValueError(f"empty feature body in pattern: {s!r}")
    feats: list[tuple[str, str | bool]] = []
    for pair_src in feature_body.split(","):
        pm = _FEATURE_PAIR_RE.match(pair_src)
        if pm is not None:
            feat, value = pm.group(1), pm.group(2)
            feats.append((feat, _normalize_value(feat, value, s)))
            continue
        sm = _FEATURE_SHORTHAND_RE.match(pair_src)
        if sm is not None:
            feat = sm.group(1)
            if feat not in BINARY_FEATS:
                raise ValueError(
                    f"shorthand `{feat}` in pattern {s!r}: only "
                    f"permitted on binary feats (see "
                    f"docs/feats-binary-audit.md)"
                )
            feats.append((feat, True))
            continue
        raise ValueError(
            f"malformed feature constraint {pair_src!r} in pattern {s!r}"
        )
    feats.sort(key=lambda kv: kv[0])
    return CategoryPattern(category, tuple(feats))


def matches(expected: CategoryPattern, candidate: CategoryPattern) -> bool:
    """Graph-constraint matching: same category, **every feature the
    expected pattern demands must be present in the candidate**, and
    shared features must have equal values. The candidate may carry
    features the expected doesn't — lex entries are typically richer
    than rule expectations, and that asymmetry is how richer
    information propagates up the parse — but a rule's bracketed feat
    (``NP[CASE=NOM]``) requires the candidate to carry it.

    K&Z 1989 §3's c-structure-faithfulness argument calls for this
    directionality: rules name the features they need; the parser
    admits only candidates that provide them.
    """
    if expected.category != candidate.category:
        return False
    e = dict(expected.features)
    c = dict(candidate.features)
    if not e.keys() <= c.keys():
        return False
    return all(e[k] == c[k] for k in e)


def merge_features(
    a: CategoryPattern, b: CategoryPattern
) -> CategoryPattern:
    """Combine two compatible patterns into a single pattern with the
    union of their feature constraints. Caller must have verified
    compatibility via :func:`matches`."""
    assert a.category == b.category
    merged: dict[str, str | bool] = dict(a.features)
    for k, v in b.features:
        merged[k] = v
    return CategoryPattern(
        a.category,
        tuple(sorted(merged.items(), key=lambda kv: kv[0])),
    )


@dataclass(frozen=True)
class CompiledRule:
    """A rule with parsed LHS / RHS patterns and equation strings.

    Equations are kept as raw strings; the unifier parses them
    lazily via :func:`tgllfg.equations.parse_equation` so that
    parse errors surface only on rules that actually appear on
    a successful derivation.
    """
    lhs: CategoryPattern
    rhs: tuple[CategoryPattern, ...]
    equations: tuple[str, ...]
    # Phase 10.I: per-span emission cap forwarded from ``Rule.budget``;
    # read at tree-extraction time in ``parse/earley.py:_iter_cnodes``.
    budget: int | None = None


class CompiledGrammar:
    """Indexed view of a grammar suitable for Earley prediction."""

    def __init__(
        self,
        rules: Iterable[CompiledRule],
        start: CategoryPattern = CategoryPattern("S", ()),
    ) -> None:
        self.rules: tuple[CompiledRule, ...] = tuple(rules)
        self.start: CategoryPattern = start
        # Index by LHS category. Feature-level filtering happens in
        # `rules_for` via `matches`, once per expectation; the category
        # bucket is the cheap discriminator.
        by_cat: dict[str, list[CompiledRule]] = {}
        for r in self.rules:
            by_cat.setdefault(r.lhs.category, []).append(r)
        self._by_lhs_cat: dict[str, tuple[CompiledRule, ...]] = {
            cat: tuple(rs) for cat, rs in by_cat.items()
        }
        # Categories that ever appear as a rule LHS are non-terminals;
        # everything else (V, NOUN, DET, ADP, PART, ...) is treated as
        # a lex preterminal during SCAN.
        self._nonterminal_cats: frozenset[str] = frozenset(self._by_lhs_cat)
        # Answers of `rules_for`. The rules never change, and the
        # expectations are their RHS patterns and the start symbols, so
        # this stays small.
        self._rules_for: dict[CategoryPattern, tuple[CompiledRule, ...]] = {}
        # Answers of `words_of`, by the id of the rule
        self._words_of: dict[int, frozenset[CategoryPattern]] = {}
        # For `usable_rules`: every daughter with the rules that need it, and
        # with those that make it. Each set of rules is an integer with a bit
        # for each rule.
        self._bits = {id(r): 1 << i for i, r in enumerate(self.rules)}
        needed_by: dict[CategoryPattern, int] = {}
        for r in self.rules:
            for d in r.rhs:
                needed_by[d] = needed_by.get(d, 0) | self._bits[id(r)]
        self._daughters = [
            (d, bits, sum(self._bits[id(r)] for r in self.rules_for(d)))
            for d, bits in needed_by.items()
        ]

    def rules_for(self, expected: CategoryPattern) -> tuple[CompiledRule, ...]:
        """Return the rules whose LHS :func:`matches` the given
        expectation. The empty tuple is returned for unknown
        categories. The answer is computed once per expectation."""
        rules = self._rules_for.get(expected)
        if rules is None:
            bucket = self._by_lhs_cat.get(expected.category, ())
            rules = tuple(r for r in bucket if matches(expected, r.lhs))
            self._rules_for[expected] = rules
        return rules

    def words_of(self, rule: CompiledRule) -> frozenset[CategoryPattern]:
        """The daughters of `rule`, one of `rules`, that only a word can fill,
        because no rule makes them."""
        words = self._words_of.get(id(rule))
        if words is None:
            words = frozenset(
                d for d in rule.rhs if not any(
                    matches(d, r.lhs)
                    for r in self._by_lhs_cat.get(d.category, ())
                )
            )
            self._words_of[id(rule)] = words
        return words

    def usable_rules(
        self, is_word: Callable[[CategoryPattern], bool]
    ) -> Callable[[CompiledRule], bool]:
        """Return a function that says whether a rule can be used in a
        sentence: whether the words there can fill all its daughters, directly
        or through other rules. `is_word` says whether one word fills a
        daughter.

        Few rules can: without a word like *kahapon* or *tuwing*, no rule with
        a time can (#334). The order of the words doesn't count here.
        """
        missing = [d for d in self._daughters if not is_word(d[0])]
        while True:
            blocked = 0
            for _, needed_by, _ in missing:
                blocked |= needed_by
            still_missing = [d for d in missing if not d[2] & ~blocked]
            if len(still_missing) == len(missing):
                return lambda rule: not self._bits[id(rule)] & blocked
            missing = still_missing

    def is_nonterminal(self, pattern: CategoryPattern) -> bool:
        """True iff `pattern.category` is the LHS of some rule."""
        return pattern.category in self._nonterminal_cats


def find_unsatisfiable_brackets(
    rules: Iterable[CompiledRule],
    lexical_categories: frozenset[str],
) -> list[tuple[CompiledRule, CategoryPattern]]:
    """Return ``(rule, daughter)`` pairs whose bracketed RHS daughter
    ``Cat[feat=val]`` can never match any constituent — a silently
    dead rule (Phase 10.F).

    A daughter with a non-empty feature bracket is satisfiable iff:

    * **scan path** — ``Cat`` is a lexical preterminal category (in
      ``lexical_categories`` — the POS tags after ``_POS_ALIASES``); a
      lexical entry may supply the feat (it flows in via the morph
      analysis), or
    * **complete path** — some rule with LHS category ``Cat`` has an
      LHS pattern that :func:`matches` the daughter (a rule sets the
      feat on the ``Cat`` category pattern).

    When neither holds the bracket is statically unsatisfiable: the
    matcher requires category equality plus the bracketed feats present
    on the candidate's *category pattern*, but a derived non-terminal
    (e.g. ``N`` reached via ``N → NOUN``) carries no lexical feats on
    its pattern — feats like ``SEM_CLASS`` / ``Q_TYPE`` live only in the
    f-structure and must be checked with a constraining equation
    (``(↓i feat) =c 'val'``) on a bare-category daughter, or via a
    wrapper non-terminal (cf. ``TimeAdv`` / ``QualityN``). See
    ``docs/analysis-choices.md`` § "Phase 10.E.1 ... c-structure gating
    gotcha".
    """
    rule_list = list(rules)
    lhs_by_cat: dict[str, list[CategoryPattern]] = {}
    for r in rule_list:
        lhs_by_cat.setdefault(r.lhs.category, []).append(r.lhs)
    dead: list[tuple[CompiledRule, CategoryPattern]] = []
    for r in rule_list:
        for d in r.rhs:
            if not d.features:
                continue
            if d.category in lexical_categories:
                continue
            if any(matches(d, lhs) for lhs in lhs_by_cat.get(d.category, [])):
                continue
            dead.append((r, d))
    return dead


def compile_grammar(
    grammar: Grammar,
    start: CategoryPattern = CategoryPattern("S", ()),
    lexical_categories: frozenset[str] | None = None,
) -> CompiledGrammar:
    """Compile a :class:`tgllfg.grammar.Grammar` to a
    :class:`CompiledGrammar`, parsing every LHS and RHS string and
    indexing rules by LHS category.

    Phase 10.F: when ``lexical_categories`` is supplied (the set of POS
    tags after ``_POS_ALIASES``), the compiled grammar is linted for
    statically-unsatisfiable category brackets via
    :func:`find_unsatisfiable_brackets`, raising ``ValueError`` listing
    any found (silently dead rule daughters). The production default
    (``None``) skips the lint — the build-time guard is
    ``tests/tgllfg/test_phase10_f_bracket_lint.py``, which derives the
    lexical-category set from the loaded lexicon and runs the check."""
    compiled: list[CompiledRule] = []
    for r in grammar.rules:
        lhs = parse_pattern(r.lhs)
        rhs = tuple(parse_pattern(s) for s in r.rhs)
        compiled.append(CompiledRule(
            lhs=lhs, rhs=rhs, equations=tuple(r.equations), budget=r.budget,
        ))
    cg = CompiledGrammar(compiled, start=start)
    if lexical_categories is not None:
        dead = find_unsatisfiable_brackets(cg.rules, lexical_categories)
        if dead:
            listing = "; ".join(
                f"{d.category}{list(d.features)} (in a rule for {r.lhs.category})"
                for r, d in dead
            )
            raise ValueError(
                "statically-unsatisfiable category bracket(s) — silently "
                f"dead rule daughters (Phase 10.F): {listing}. Gate the feat "
                "with a constraining equation on a bare-category daughter, or "
                "a wrapper non-terminal (cf. TimeAdv / QualityN)."
            )
    return cg


@functools.cache
def default_grammar() -> CompiledGrammar:
    """The default grammar, compiled once per process. Sharing it is safe
    because a compiled grammar never changes, and it lets every parse use
    the answers that ``rules_for`` has already worked out."""
    return compile_grammar(Grammar.load_default())


def compile_rule(rule: Rule) -> CompiledRule:
    """Compile a single rule. Useful for tests."""
    return CompiledRule(
        lhs=parse_pattern(rule.lhs),
        rhs=tuple(parse_pattern(s) for s in rule.rhs),
        equations=tuple(rule.equations),
        budget=rule.budget,
    )


__all__ = [
    "CategoryPattern",
    "CompiledRule",
    "CompiledGrammar",
    "compile_grammar",
    "default_grammar",
    "compile_rule",
    "find_unsatisfiable_brackets",
    "matches",
    "merge_features",
    "parse_pattern",
]
