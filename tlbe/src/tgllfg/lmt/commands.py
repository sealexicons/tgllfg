# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/commands.py

"""Reject two misreadings of commands.

The verbs of a joined command are alike (#288).

*Huwag* takes a bare form (*kumain*, *matulog*) or a future form
(*matatakot*), and joined verbs use the same one. So in *Huwag kayong
kumain ng kendi at matatamis* "don't eat candy and sweets", *matatamis*
isn't the verb "will be sweet".

The coordination rules apply to every clause, and don't know that the
result will be a command.

*Bili na ho kayo ng mangga* "do buy some mangoes" and *Uwi na tayo* "let's go
home" have the root alone as the verb. No rule reads them as commands yet, but
*bili* and *uwi* are nouns too, and nobody is a purchase (#332).
"""

from ..core.common import FStructure
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import members


#: Nouns for what somebody does, which are also used alone as commands
_ACTIONS = frozenset((
    "alis", "awit", "baba", "bayad", "bili", "dalaw", "kain", "kanta",
    "kuwento", "labas", "lakad", "laro", "linis", "lipad", "lipat", "luto",
    "pahinga", "pasok", "pasyal", "sagot", "sayaw", "sigaw", "simula",
    "sulat", "takbo", "talon", "tanong", "tawa", "tawag", "tingin",
    "trabaho", "tulong", "usap", "uwi",
))


def _is_person_as_action(f: FStructure) -> bool:
    """``Uwi na tayo.`` as "we are a homecoming"."""
    subject = f.feats.get("SUBJ")
    return (
        f.feats.get("PRED") == "BE-N <SUBJ>"
        and f.feats.get("N_LEMMA") in _ACTIONS
        and isinstance(subject, FStructure)
        and subject.feats.get("is_clitic") is True
    )


def _is_future(f: FStructure) -> bool:
    """Whether the verb is a future form. A bare form is marked CTPL and
    SOC, or, with *-um-*, looks like a past form."""
    return f.feats.get("ASPECT") == "CTPL" and f.feats.get("MOOD") != "SOC"


def check_commands(f: FStructure) -> list[Diagnostic]:
    """Return a blocking diagnostic for each command in `f` that joins a
    bare form with a future form, and for each person who is said to be an
    action."""
    return [
        Diagnostic(
            kind="person-as-action",
            message="a person isn't an action: the noun is a command",
            path=path,
        )
        for node, path in walk_fstructures(f) if _is_person_as_action(node)
    ] + [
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
