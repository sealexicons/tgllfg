# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/commands.py

"""Keep the verbs of a joined command alike (#288).

*Huwag* takes a bare form (*kumain*, *matulog*) or a future form
(*matatakot*), and joined verbs use the same one. So in *Huwag kayong
kumain ng kendi at matatamis* "don't eat candy and sweets", *matatamis*
isn't the verb "will be sweet".

The coordination rules apply to every clause, and don't know that the
result will be a command.
"""

from ..core.common import FStructure
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import members


def _is_future(f: FStructure) -> bool:
    """Whether the verb is a future form. A bare form is marked CTPL and
    SOC, or, with *-um-*, looks like a past form."""
    return f.feats.get("ASPECT") == "CTPL" and f.feats.get("MOOD") != "SOC"


def check_commands(f: FStructure) -> list[Diagnostic]:
    """Return a blocking diagnostic for each command in `f` that joins a
    bare form with a future form."""
    return [
        Diagnostic(
            kind="mixed-command",
            message="a command joins a bare verb form with a future form",
            path=(*path, "CONJUNCTS"),
        )
        for node, path in walk_fstructures(f)
        if node.feats.get("CLAUSE-MOOD") == "IMP"
        and len({
            _is_future(c) for c in members(node, "CONJUNCTS")
            if "VOICE" in c.feats
        }) > 1
    ]


__all__ = ["check_commands"]
