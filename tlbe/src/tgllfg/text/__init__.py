# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/text/__init__.py

from .clitics import (
    join_contractions,
    split_apostrophe_ng,
    split_apostrophe_t,
    split_apostrophe_y,
    split_enclitics,
    split_linker_ng,
)
from .multiword import (
    merge_hyphen_compounds,
    merge_multiword_compounds,
    merge_names,
    split_clock_prefix,
    split_taga_prefix,
)
from .quotes import normalize_quoted_spans
from .tokenizer import normalize_parens, tokenize

__all__ = [
    "join_contractions",
    "merge_hyphen_compounds",
    "merge_multiword_compounds",
    "merge_names",
    "normalize_parens",
    "normalize_quoted_spans",
    "split_apostrophe_ng",
    "split_apostrophe_t",
    "split_apostrophe_y",
    "split_enclitics",
    "split_linker_ng",
    "split_clock_prefix",
    "split_taga_prefix",
    "tokenize",
]
