# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Phase 4 §7.3: Wackernagel 2P clitic placement.

Tagalog clitics (pronominal `ko`, `mo`, `niya`, ... and adverbial
`na`, `pa`, `ba`, `daw`/`raw`, `din`/`rin`, `lang`, `nga`, `pala`,
`kasi`, ...) attach in second position — immediately after the
first prosodic word of the clause. Within the cluster they follow
a fixed order (Schachter & Otanes 1972 §6.7).

This package provides a pre-parse reordering pass: it identifies
clitics in the morph-analyzed token sequence, pulls them to a
canonical post-verbal position, and sorts the cluster by priority.
The Earley parser then sees a normalized token order it can match
with V-initial clausal rules. The pass also decides which reading
some ambiguous clitics have, such as the ``-ng`` of *sinong*. It is
invisible to the morphology and to the grammar itself — only the
pipeline glue calls it. :mod:`tgllfg.text.clitics` uses
:func:`ends_with_question_word`.
"""

from tgllfg.clitics.placement import (
    CliticOrder,
    disambiguate_homophone_clitics,
    ends_with_question_word,
    load_clitic_order,
    reorder_clitics,
)

__all__ = [
    "CliticOrder",
    "disambiguate_homophone_clitics",
    "ends_with_question_word",
    "load_clitic_order",
    "reorder_clitics",
]
