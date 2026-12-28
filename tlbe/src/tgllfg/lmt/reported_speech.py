# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/reported_speech.py

"""Reject a clause that isn't what a noun is about (#332).

:mod:`tgllfg.cfg.reported_speech` lets a whole clause follow *balita* "news"
and its kind: *ang balita na umalis si Juan*. In *ang balita na narinig ko*
the news is what I heard. *Narinig ko* can stand alone, but here its *ang*
phrase is missing because it is the news.
"""

from ..core.common import FStructure
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures


def check_reported_speech(f: FStructure) -> list[Diagnostic]:
    """Return a blocking diagnostic for each such clause in `f`."""
    diagnostics = []
    for node, path in walk_fstructures(f):
        clause = node.feats.get("COMP")
        if "CONTENT" not in node.feats or not isinstance(clause, FStructure):
            continue
        subject = clause.feats.get("SUBJ")
        if isinstance(subject, FStructure) and (
            subject.feats.get("CASE") == "GEN"
        ):
            diagnostics.append(Diagnostic(
                kind="not-what-it-is-about",
                message="the noun is the missing ang phrase of the clause",
                path=(*path, "COMP"),
            ))
    return diagnostics
