# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/wanting.py

"""Tell the person from what is wanted (#287).

*Gusto*, *ayaw* and *kailangan* mark both the person and an indefinite
object with *ng*, and can also be followed by a clause. The grammar
rules alone would allow readings that :func:`check_wanting` rejects:

* *ng isda* as the owner of *ko* in *Gusto ko ng isda ng bata*;
* a person as the *ng* object: *Gusto ng kapatid ni Maria ng isda* is
  not about wanting Maria. A person is definite, so takes *ang*, *si*
  or *sa* (Schachter & Otanes 1972 §4.21);
* a clause that is wanted as a relative clause: *Gusto kong kumain ng
  isda* is not "I, who ate, want fish", and *ang maaaring kumain* is not
  "the possibility that ate" (#330).

These conditions depend on what kind of phrase fills a role, and on two
of its features together, which the equation language can't negate.
"""

from ..core.common import FStructure
from ..fstruct import DiagKind, Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import PERSON_MARKERS, LexItems, can_own, members


def _object_frames(lex_items: LexItems) -> set[str]:
    """The PREDs of *gusto*, *ayaw* and *kailangan* with a *ng* object."""
    return {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None
        and ma.feats.get("CTRL_CLASS") in ("PSYCH", "MODAL")
        and "OBJ" in entry.gf_defaults.values()
    }


def _modals(lex_items: LexItems) -> set[str]:
    """The lemmas in the sentence that can mean "can" or "need", such as
    *maaari* and *kailangan*. Both are also nouns."""
    return {
        ma.lemma
        for candidates in lex_items
        for ma, _ in candidates
        if ma.feats.get("CTRL_CLASS") == "MODAL"
    }


def _is_person(f: FStructure) -> bool:
    """Whether a *ng* phrase is a personal pronoun or a person's name."""
    if "COORD" in f.feats:
        return any(_is_person(m) for m in members(f, "CONJUNCTS"))
    return f.feats.get("MARKER") in PERSON_MARKERS or (
        "PRED" not in f.feats and "CARDINAL_VALUE" not in f.feats
    )


def _relatives(f: FStructure) -> list[FStructure]:
    """The relative clauses on `f`. One before the noun can lack a REL-PRO
    (*kaining isda*)."""
    return [
        m for m in members(f, "ADJ") if "REL-PRO" in m.feats or "VOICE" in m.feats
    ]


def _has_bare_relative(f: FStructure) -> bool:
    """Whether a relative clause on `f` has a bare verb form (*manood*,
    *gawin*), which is marked CTPL and SOC. Such a form belongs to the
    clause that is wanted."""
    return any(
        r.feats.get("ASPECT") == "CTPL" and r.feats.get("MOOD") == "SOC"
        for r in _relatives(f)
    )


def check_wanting(f: FStructure, lex_items: LexItems) -> list[Diagnostic]:
    """Return a blocking diagnostic for each misread clause in `f`."""
    diagnostics: list[Diagnostic] = []

    def reject(
        kind: DiagKind, message: str, path: tuple[str, ...]
    ) -> None:
        diagnostics.append(Diagnostic(kind=kind, message=message, path=path))

    preds = _object_frames(lex_items)
    modals = _modals(lex_items)
    for node, path in walk_fstructures(f):
        if node.feats.get("LEMMA") in modals:
            # ang kailangang gawin, ang kailangan mong gawin
            owner = node.feats.get("POSS")
            relatives = _relatives(node)
            if isinstance(owner, FStructure) and _is_person(owner):
                relatives += _relatives(owner)
            if any("VOICE" in r.feats for r in relatives):
                reject("wanted-clause-read-as-relative",
                       "a clause after maaari or kailangan is not a relative",
                       (*path, "ADJ"))
        if (
            any(r.feats.get("STATIVE_PRED") is True for r in _relatives(node))
            and (
                _has_bare_relative(node)
                # ang gusto kong mangyari
                or node.feats.get("PRED") == "PRO"
                and any(
                    r.feats.get("ASPECT") == "CTPL" for r in _relatives(node)
                )
            )
        ):
            reject("wanted-clause-read-as-relative",
                   "what is wanted is a clause, not a second relative",
                   (*path, "ADJ"))
        wanted = None
        if node.feats.get("PRED") in preds:
            person_gf, wanted = "SUBJ", node.feats.get("OBJ")
        elif (
            node.feats.get("STATIVE_PRED") is True and "REL-PRO" in node.feats
        ):
            # ang gusto ni Maria. The same reading of a main clause
            # stays: Gusto ni Maria na uminom ng gamot si Juan has no
            # other parse yet.
            person_gf = "OBJ-AGENT"
        else:
            continue
        person = node.feats.get(person_gf)
        if isinstance(person, FStructure):
            owner = person.feats.get("POSS")
            if isinstance(owner, FStructure) and not can_own(owner, person):
                reject("object-read-as-owner",
                       "a ng phrase owns the person who wants something",
                       (*path, person_gf, "POSS"))
            if _has_bare_relative(person) or (
                _is_person(person) and _relatives(person)
            ):
                reject("wanted-clause-read-as-relative",
                       "what is wanted is a clause, not a relative on the "
                       "person who wants it",
                       (*path, person_gf, "ADJ"))
        if isinstance(wanted, FStructure):
            if _is_person(wanted):
                reject("person-as-ng-object",
                       "a person can't be the ng object",
                       (*path, "OBJ"))
            if _has_bare_relative(wanted):
                reject("wanted-clause-read-as-relative",
                       "what is wanted is a clause, not a relative",
                       (*path, "OBJ", "ADJ"))
    return diagnostics


__all__ = ["check_wanting"]
