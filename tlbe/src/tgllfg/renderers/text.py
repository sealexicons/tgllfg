# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/renderers/text.py

"""Pretty-printers for c-, f-, and a-structures (text / JSON output).

The f-structure renderer walks the graph projection produced by
:mod:`tgllfg.fstruct`. Sub-f-structures appear as nested ``FStructure``
objects and set values appear as ``frozenset``s of projected values.
Reentrancy (the same node reachable by two paths) is detected by object
identity, not ``FStructure.id``: a parse glued from separately solved
halves can hold distinct nodes with equal ids. A shared node is printed
once with an ``id``; its other occurrences are ``<reentrant id=N>``.

Future renderer formats (GraphViz dot, HTML, …) live in sibling
modules under :mod:`tgllfg.renderers`; this module owns the
text / JSON output flavour.
"""

import json
from typing import Any

from ..core.common import AStructure, CNode, FStructure


def render_c(node: CNode, indent: int = 0) -> str:
    s = "  " * indent + f"({node.label}\n"
    for ch in node.children:
        s += render_c(ch, indent + 1)
    if not node.children:
        s += "  " * (indent + 1) + "•\n"
    s += "  " * indent + ")\n"
    return s


def render_f(fstruct: FStructure) -> str:
    labels = _shared_node_labels(fstruct)
    return json.dumps(_to_json(fstruct, labels, set()), ensure_ascii=False, indent=2)


def render_a(astr: AStructure) -> str:
    return json.dumps(
        {
            "PRED": astr.pred,
            "roles": astr.roles,
            "role_to_GF": astr.mapping,
        },
        ensure_ascii=False,
        indent=2,
    )


def _member_sort_key(member: Any) -> tuple[int, str, int]:
    """Order set members by their own atomic features, so the output does
    not shift with node ids or string hashing. The id only breaks ties."""
    if isinstance(member, FStructure):
        atoms = {
            k: v for k, v in member.feats.items()
            if not isinstance(v, (FStructure, frozenset))
        }
        return 0, json.dumps(atoms, ensure_ascii=False, sort_keys=True), member.id
    return 1, repr(member), 0


def _shared_node_labels(root: FStructure) -> dict[int, int]:
    """Number the nodes reachable by more than one path, in print order.
    Keyed by ``id(node)``. Must walk in the same order as :func:`_to_json`."""
    visits: dict[int, int] = {}

    def visit(value: Any) -> None:
        if isinstance(value, FStructure):
            key = id(value)
            visits[key] = visits.get(key, 0) + 1
            if visits[key] == 1:
                for v in value.feats.values():
                    visit(v)
        elif isinstance(value, frozenset):
            for m in sorted(value, key=_member_sort_key):
                visit(m)

    visit(root)
    shared = (key for key, n in visits.items() if n > 1)
    return {key: label for label, key in enumerate(shared, 1)}


def _to_json(value: Any, labels: dict[int, int], seen: set[int]) -> Any:
    if isinstance(value, FStructure):
        key = id(value)
        if key in seen:
            return f"<reentrant id={labels[key]}>"
        seen.add(key)
        head = {"id": labels[key]} if key in labels else {}
        return head | {k: _to_json(v, labels, seen) for k, v in value.feats.items()}
    if isinstance(value, frozenset):
        # JSON has no set type; emit as a list in a stable order.
        return [_to_json(m, labels, seen) for m in sorted(value, key=_member_sort_key)]
    return value
