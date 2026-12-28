# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Helpers for tests that look into f-structures."""

from collections.abc import Iterator

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def nodes(
    f: FStructure, seen: set[int] | None = None
) -> Iterator[FStructure]:
    """Every distinct f-structure reachable from ``f``."""
    seen = set() if seen is None else seen
    if id(f) in seen:
        return
    seen.add(id(f))
    yield f
    for value in f.feats.values():
        for member in value if isinstance(value, frozenset) else [value]:
            if isinstance(member, FStructure):
                yield from nodes(member, seen)


def empty_features(f: FStructure) -> set[str]:
    """Features anywhere in ``f`` whose value has no features."""
    return {
        feat
        for node in nodes(f)
        for feat, value in node.feats.items()
        if isinstance(value, FStructure) and not value.feats
    }


def readings(text: str) -> list[FStructure]:
    """The f-structures of `text`, the best one first."""
    return [p[1] for p in parse_text(text, n_best=10)]


def best(text: str) -> FStructure:
    found = readings(text)
    assert found, text
    return found[0]


def sub(f: FStructure, *names: str) -> FStructure:
    """The f-structure at the end of the path `names`."""
    for name in names:
        value = f.feats[name]
        assert isinstance(value, FStructure), name
        f = value
    return f


def only(f: FStructure, name: str) -> FStructure:
    """The one member of a set such as ``ADJ``."""
    members = f.feats[name]
    assert isinstance(members, frozenset)
    [member] = members
    assert isinstance(member, FStructure)
    return member


def subordinate_clauses(f: FStructure) -> list[FStructure]:
    members = f.feats.get("ADJUNCT", frozenset())
    assert isinstance(members, frozenset)
    return [
        m for m in members
        if isinstance(m, FStructure) and "SUBORD_TYPE" in m.feats
    ]


def subordinate_clause(f: FStructure) -> FStructure:
    """The one subordinate clause of `f`."""
    [clause] = subordinate_clauses(f)
    return clause


def joined_clauses(f: FStructure) -> dict[str, FStructure]:
    """The clauses that `f` joins, by their verb, adjective or noun."""
    members = f.feats["CONJUNCTS"]
    assert isinstance(members, frozenset)
    return {
        str(
            m.feats.get("ADJ_LEMMA") or m.feats.get("N_LEMMA")
            or m.feats["PRED"]
        ).split()[0]: m
        for m in members if isinstance(m, FStructure)
    }


def word_at(f: FStructure, *path: str) -> str:
    """The lemma of a noun or name, or the case of a pronoun. "PRO" is somebody
    who isn't mentioned."""
    f = sub(f, *path)
    for name in ("LEMMA", "CASE", "PRED"):
        if name in f.feats:
            return str(f.feats[name])
    raise AssertionError(f.feats)
