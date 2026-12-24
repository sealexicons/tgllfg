# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Helpers for tests that look through a whole f-structure."""

from collections.abc import Iterator

from tgllfg.core.common import FStructure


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
