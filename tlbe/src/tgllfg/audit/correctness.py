# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""How often the parses are right: the judged sample of audit sentences.

The method is in ``docs/measuring-correctness.md``. This module draws the
sample, reads and writes the judgements, counts them, and lists the main
relations of an f-structure, which show whether a parse that was right
has changed.
"""

import hashlib
import json
import math
import os
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from pathlib import Path

from tgllfg.audit.common import (
    is_success,
    load_baseline,
    load_curating,
    load_tasks,
    text_fingerprint,
)
from tgllfg.core.common import FStructure

NOT_CHECKED_YET = (
    "Judged mostly by a language model; no fluent speaker has checked the readings yet."
)

DEFAULT_SIZE = 200
DEFAULT_SEED = "336"

# Written by the project to show a construction, so made to parse.
_OWN_SENTENCES = "unattributed-constructions"


def default_judgements_path() -> Path:
    """The tracked judgements of the audit sample."""
    return Path(__file__).resolve().parents[3] / "data" / "tgl" / "correctness" / "audit-sample.jsonl"


# --- drawing the sample ----------------------------------------------------


@dataclass(frozen=True)
class Sentence:
    """An audited sentence and where it is from."""

    wave: str
    source: str
    locator: str
    text: str


def population(exemplars_dir: Path, baseline_path: Path) -> list[Sentence]:
    """The different sentences that parse according to the baseline,
    without doubtful texts and the sentences that the project wrote."""
    buckets = load_baseline(baseline_path)
    doubtful = {c.text for c in load_curating(exemplars_dir)}
    out: dict[str, Sentence] = {}
    for wave, source, locator, text in load_tasks(exemplars_dir):
        if wave == _OWN_SENTENCES or text in doubtful or text in out:
            continue
        if is_success(buckets.get((source, locator, text_fingerprint(text)), "")):
            out[text] = Sentence(wave, source, locator, text)
    return list(out.values())


def draw_sample(people: Iterable[Sentence], size: int, seed: str) -> list[Sentence]:
    """``size`` sentences, each wave with its share of the population.

    Shares are rounded by largest remainder. Within a wave, the
    sentences with the lowest hash of seed and text are taken, so the
    order of the population makes no difference.
    """
    waves: dict[str, list[Sentence]] = {}
    for s in people:
        waves.setdefault(s.wave, []).append(s)
    total = sum(map(len, waves.values()))
    if size > total:
        raise ValueError(f"cannot draw {size} sentences from {total}")
    share = {w: size * len(members) / total for w, members in waves.items()}
    take = {w: math.floor(x) for w, x in share.items()}
    by_remainder = sorted(share, key=lambda w: (take[w] - share[w], w))
    for w in by_remainder[: size - sum(take.values())]:
        take[w] += 1

    def rank(s: Sentence) -> str:
        return hashlib.sha256(f"{seed}\n{s.text}".encode()).hexdigest()

    return [s for w in sorted(waves) for s in sorted(waves[w], key=rank)[: take[w]]]


# --- judgements ------------------------------------------------------------


@dataclass
class Judgement:
    """One judged sentence. ``docs/measuring-correctness.md`` explains
    the fields."""

    wave: str
    source: str
    locator: str
    text: str
    translation: str
    relations: list[str]
    certainty: str
    evidence: str
    result: str
    also: list[dict] = field(default_factory=list)
    cites: list[str] = field(default_factory=list)
    doubt: str | None = None
    second: str = ""
    wrong: str | None = None
    left_out: list[str] = field(default_factory=list)
    changed: str | None = None
    fstructure: list[str] = field(default_factory=list)


def load_judgements(path: Path) -> list[Judgement]:
    with Path(path).open(encoding="utf-8") as f:
        return [Judgement(**json.loads(line)) for line in f if line.strip()]


def write_judgements(judgements: Iterable[Judgement], path: Path) -> None:
    """Write one record a line, without the empty fields."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for j in judgements:
            row = {k: v for k, v in asdict(j).items() if v not in (None, [], "")}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


# --- figures ---------------------------------------------------------------


@dataclass
class Figures:
    """Counts of a group of judgements."""

    n: int = 0
    top: int = 0
    other: int = 0
    none: int = 0
    left_out: int = 0


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """The 95% interval of ``k`` out of ``n`` (Wilson 1927)."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    scale = 1 + z * z / n
    middle = (p + z * z / (2 * n)) / scale
    half = z / scale * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, middle - half), min(1.0, middle + half)


def share(k: int, n: int) -> str:
    """``k`` out of ``n`` in percent, with its 95% interval."""
    if n == 0:
        return "no sentences"
    low, high = wilson(k, n)
    return f"{k / n:.1%} ({low:.0%} to {high:.0%})"


def _count(judgements: list[Judgement]) -> Figures:
    results = Counter(j.result for j in judgements)
    return Figures(
        n=len(judgements),
        top=results["top"],
        other=results["other"],
        none=results["none"],
        left_out=sum(j.result == "top" and bool(j.left_out) for j in judgements),
    )


def figures(judgements: list[Judgement]) -> dict[str, Figures]:
    """Counts of the clear sentences, of the doubtful ones, and of the
    clear ones by kind of evidence and by source."""
    clear = [j for j in judgements if j.certainty == "clear"]
    groups = {
        "clear": clear,
        "doubtful": [j for j in judgements if j.certainty != "clear"],
        "translated": [j for j in clear if j.evidence == "translated"],
        "supported": [j for j in clear if j.evidence == "supported"],
    }
    for j in clear:
        groups.setdefault(j.wave, []).append(j)
    return {name: _count(members) for name, members in groups.items()}


def format_figures(groups: dict[str, Figures]) -> str:
    """The figures as text, with their 95% intervals."""
    lines = []
    for name, g in groups.items():
        lines.append(
            f"{name:26} first parse right {g.top:3} of {g.n}, {share(g.top, g.n)};"
            f" another right {g.other}, none right {g.none}"
        )
    lines.append(f"right, but a function word left out: {groups['clear'].left_out}")
    lines.append(NOT_CHECKED_YET)
    return "\n".join(lines)


# --- the main relations of an f-structure -----------------------------------

_LEMMAS = ("LEMMA", "N_LEMMA", "ADJ_LEMMA", "ADV_LEMMA")
_PREDS = ("PRED", "V_PRED")
# Predicates that say what kind of word it is, not which one.
_GENERAL_PREDS = {"", "NOUN", "PRO", "ADJ", "ADV", "WH"}
_MODIFIERS = {"ADJ", "ADJUNCT", "ADJ-MOD", "N-MOD"}
# Second mentions of a phrase that also has a function in the clause.
_SECOND_MENTIONS = {"TOPIC", "FOCUS", "REL-PRO"}
_VALUES = {
    "ASPECT",
    "CLAUSE-MOOD",
    "COMP_DEGREE",
    "COMP_TYPE",
    "COORD",
    "OPERAND_1",
    "OPERAND_2",
    "POLARITY",
    "PREP_TYPE",
    "QUANT",
    "Q_TYPE",
    "ROLE",
    "SUBORD_TYPE",
    "TIME_FRAME",
    "VOICE",
    "WH_LEMMA",
}


def _members(value: object) -> list[FStructure]:
    """The f-structures in a feature value: itself, or those in a set."""
    if isinstance(value, FStructure):
        return [value]
    if isinstance(value, (list, tuple, set, frozenset)):
        return [m for m in value if isinstance(m, FStructure)]
    return []


def _name(f: FStructure) -> str | None:
    """A word for the f-structure: its lemma, its predicate, its question
    word, or for a pronoun its case and number. ``None`` for a particle."""
    for feat in _LEMMAS:
        if feat in f.feats:
            return str(f.feats[feat])
    for feat in _PREDS:
        pred = str(f.feats.get(feat, "")).split("(")[0].split("<")[0].strip()
        if pred not in _GENERAL_PREDS:
            return pred.lower()
    for feat in ("WH_LEMMA", "Q_LEMMA"):
        if feat in f.feats:
            return str(f.feats[feat])
    if "CASE" in f.feats:
        parts = [f.feats.get(k) for k in ("CASE", "NUM", "DEIXIS")]
        return "-".join(["pro", *(str(p).lower() for p in parts if p)])
    if "CONJUNCTS" in f.feats:
        return "group"
    if "PRED" in f.feats or any(_members(v) for v in f.feats.values()):
        return "unnamed"
    return None


def main_relations(f: FStructure) -> list[str]:
    """Who does what to whom in ``f``, one relation a line, sorted.

    Leaves out what may change without making a parse worse: second
    mentions, lexical markers, and which modifier function is used.
    """
    seen: set[int] = set()
    found: set[str] = set()

    def walk(node: FStructure, name: str) -> None:
        if id(node) in seen:
            return
        seen.add(id(node))
        for feat, value in node.feats.items():
            if feat in _SECOND_MENTIONS:
                continue
            if feat in _VALUES or feat.endswith("_VALUE"):
                if value != name:
                    found.add(f"{name} {feat} {value}")
                continue
            relation = "MOD" if feat in _MODIFIERS else feat
            for member in _members(value):
                child = _name(member)
                if child is not None:
                    found.add(f"{name} {relation} {child}")
                    walk(member, child)

    root = _name(f) or "unnamed"
    walk(f, root)
    return [f"ROOT {root}", *sorted(found)]


def first_relations(text: str) -> list[str]:
    """The main relations of the first parse, or none without a parse."""
    from tgllfg.core.pipeline import parse_text

    parses = parse_text(text, n_best=1)
    return main_relations(parses[0][1]) if parses else []


def update_relations(judgements: list[Judgement]) -> list[str]:
    """Save the main relations of the present first parse for each
    judgement whose first parse is right. Returns the texts that changed."""
    changed = []
    for j in judgements:
        if j.result != "top":
            continue
        now = first_relations(j.text)
        if now != j.fstructure:
            j.fstructure = now
            changed.append(j.text)
    return changed
