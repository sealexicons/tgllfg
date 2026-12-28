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
  "the possibility that ate" (#330);
* an object after the action as the one who wants: *Ayaw kumain ng isda*
  is not about a fish that doesn't want to eat, and *Ayaw kumain ni Juan*
  is not about eating Juan (#330);
* the person who is liked as a place: *May gusto si Juan kay Maria*
  (#330).

:func:`wanters_left_out` helps the ranker with the same words.

These conditions depend on what kind of phrase fills a role, and on two
of its features together, which the equation language can't negate.
"""

from ..core.common import FStructure
from ..fstruct import DiagKind, Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import PERSON_MARKERS, LexItems, can_own, members


def _phrase_frames(lex_items: LexItems) -> set[str]:
    """The PREDs of *gusto* and its kind with a *ng* object or a *sa*
    phrase, and no clause."""
    return {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None
        and ma.feats.get("CTRL_CLASS") in ("PSYCH", "MODAL")
        and not {"OBJ", "OBL-GOAL"}.isdisjoint(entry.gf_defaults.values())
    }


def _action_frames(lex_items: LexItems) -> set[str]:
    """The PREDs of *gusto* and its kind before an action."""
    return {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None
        and ma.feats.get("CTRL_CLASS") == "PSYCH"
        and "XCOMP" in entry.gf_defaults.values()
    }


def _verbs_with_ng_phrase(lex_items: LexItems) -> set[str]:
    """The PREDs of actor-voice verbs that can have a *ng* phrase: an object
    (*kumain ng isda*), or the place left (*lumabas ng bahay*)."""
    return {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None
        and ma.feats.get("VOICE") == "AV"
        and (ma.feats.get("TR") == "TR" or ma.feats.get("LEAVE_CLASS") is True)
    }


def _can_want(f: FStructure, has_object: bool) -> bool:
    """Whether a *ng* phrase after the action can be the one who wants it: a
    person, or *ng mga nanonood* if the object is there too."""
    if "COORD" in f.feats and any(
        _can_want(m, has_object) for m in members(f, "CONJUNCTS")
    ):
        return True
    return (
        f.feats.get("HUMAN") is True
        or f.feats.get("SEM_CLASS") == "PERSON"
        or (
            has_object
            and f.feats.get("PRED") == "PRO"
            and "DEIXIS" not in f.feats
        )
    )


def _wanting_words(lex_items: LexItems) -> set[str]:
    """Those of *gusto*, *ayaw*, *nais* and *ibig* that the sentence has."""
    return {
        ma.lemma
        for candidates in lex_items
        for ma, _ in candidates
        if ma.feats.get("CTRL_CLASS") == "PSYCH"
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


def wanters_left_out(f: FStructure, lex_items: LexItems) -> int:
    """How many clauses in `f` don't say who wants the action, so that the
    ranker can put them last: *Ayaw kumain ng bata* is about a child who
    doesn't want to eat, more likely than about eating a child."""
    wanting = _wanting_words(lex_items)
    if not wanting:
        return 0
    count = 0
    for node, _ in walk_fstructures(f):
        action = node.feats.get("SUBJ")
        if (
            node.feats.get("PRED") == "ADJ <SUBJ>"
            and node.feats.get("ADJ_LEMMA") in wanting
            and isinstance(action, FStructure)
            and "VOICE" in action.feats
        ):
            count += 1
    return count


def check_wanting(f: FStructure, lex_items: LexItems) -> list[Diagnostic]:
    """Return a blocking diagnostic for each misread clause in `f`."""
    diagnostics: list[Diagnostic] = []

    def reject(
        kind: DiagKind, message: str, path: tuple[str, ...]
    ) -> None:
        diagnostics.append(Diagnostic(kind=kind, message=message, path=path))

    preds = _phrase_frames(lex_items)
    wanting = _wanting_words(lex_items)
    wants_action = _action_frames(lex_items)
    with_ng_phrase = _verbs_with_ng_phrase(lex_items)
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
        action = node.feats.get("XCOMP")
        if (
            node.feats.get("PRED") in wants_action
            and isinstance(action, FStructure)
            # Gusto ng aso na kumain has a REL-PRO
            and "REL-PRO" not in action.feats
            and action.feats.get("PRED") in with_ng_phrase
        ):
            # Ayaw kumain ng isda
            wanter, eaten = action.feats.get("SUBJ"), action.feats.get("OBJ")
            if (
                isinstance(wanter, FStructure)
                and wanter.feats.get("CASE") == "GEN"
                and not _can_want(wanter, "OBJ" in action.feats)
            ):
                reject("object-read-as-wanter",
                       "the ng phrase after the action is not who wants it",
                       (*path, "XCOMP", "SUBJ"))
            if isinstance(eaten, FStructure) and _is_person(eaten):
                reject("person-as-ng-object",
                       "a person can't be the ng object",
                       (*path, "XCOMP", "OBJ"))
        if node.feats.get("ADJ_LEMMA") in wanting:
            # Ayaw kumain ni Juan
            action = node.feats.get("SUBJ")
            if isinstance(action, FStructure) and "VOICE" in action.feats:
                eaten = action.feats.get("OBJ")
                if isinstance(eaten, FStructure) and _is_person(eaten):
                    reject("person-as-ng-object",
                           "a person can't be the ng object",
                           (*path, "SUBJ", "OBJ"))
        if node.feats.get("CLAUSE_TYPE") == "EXISTENTIAL":
            liked = node.feats.get("SUBJ")
            if isinstance(liked, FStructure) and any(
                r.feats.get("ADJ_LEMMA") in wanting for r in _relatives(liked)
            ):
                # May gusto si Juan kay Maria
                owner = liked.feats.get("POSSESSOR")
                places = members(node, "ADJUNCT")
                if isinstance(owner, FStructure):
                    places += members(owner, "ADJUNCT")
                if any(
                    p.feats.get("CASE") == "DAT" and _is_person(p)
                    for p in places
                ):
                    reject("person-as-place",
                           "the person after sa or kay is the one liked",
                           (*path, "ADJUNCT"))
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
            if _has_bare_relative(person) or any(
                _is_person(p) and _relatives(p)
                # Ayaw ng nanay kong sumakay sa eroplano
                for p in (person, owner)
                if isinstance(p, FStructure)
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


__all__ = ["check_wanting", "wanters_left_out"]
