# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/lmt/shared_subjects.py

"""Reject a clause whose missing person or thing is the wrong one (#332).

In ``Umalis siya bago kumain.`` the grammar takes the one who eats from the
main clause: :mod:`tgllfg.cfg.shared_subjects`. The *ang* phrase is the first
choice, but it doesn't always fit:

* ``Hinugasan niya ang mga plato bago kumain.`` Plates don't eat. If the clause
  has an object, the parse with the actor of the main clause is right. If it
  doesn't, as here, the verb could also be one for things (*mahinog*
  "ripen"), so there is no parse.
* ``Tumatagaktak ang pawis ni Nestor habang nag-iisip.`` It isn't the sweat
  that thinks.
* ``Ano ang iniinom niya para tumaba?`` What he drinks doesn't get fat.
* ``Hindi ako aalis kung mainit.`` "if it's hot", not "if I'm hot".
* ``Tinawag ako ni Rosa para linisin ang bahay.`` I clean the house, but in
  ``Hinalikan ako ni Rosa para inisin ang asawa ko.`` Rosa annoys my spouse
  (after Kroeger 1991 ch. 4, (26)). The parse that is left doesn't say who.

Joined clauses (:mod:`tgllfg.cfg.joined_verbs`) share a phrase too:

* ``Siya ang kumakain at kumakanta.`` She does both. It isn't "she is the one
  who eats, and that one sings".
* ``Huwag kang kumain at uminom.`` "Don't eat and drink", not "don't eat, and
  drink".
* ``Binigyan si Ben ng pabor at umalis.`` The favor didn't leave.
* ``Nasira ang makinilya kaya natagalan.`` Somebody was late, not the
  typewriter.
* ``Kumain kayo ng kendi at matatamis.`` "candy and sweets". The verb would be
  "and will be sweet".

A wrong parse is worse than none, so these are rejected.
"""

from ..core.common import FStructure
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import PERSON_MARKERS, LexItems, members

# After these words a verb is in its basic form, or says what is over
# (Schachter & Otanes 1972 §6.15 (4), §6.16, §6.18)
_BASIC_OR_DONE = frozenset({"PURP", "TEMP_AFTER", "INSTEAD"})

_ACTORS = ("OBJ-AGENT", "OBJ-CAUSER")

# *Siya ang umalis*, *Si Ana ang umalis*, *Sino ang umalis*
_IDENTITIES = ("BE-PRON", "BE-NP", "WH")


def _node(f: FStructure, feat: str) -> FStructure | None:
    value = f.feats.get(feat)
    return value if isinstance(value, FStructure) else None


def _is_person(f: FStructure) -> bool:
    """Whether `f` is a name, a personal pronoun or a noun for people."""
    if "COORD" in f.feats:
        return any(_is_person(m) for m in members(f, "CONJUNCTS"))
    return (
        f.feats.get("MARKER") in PERSON_MARKERS
        or f.feats.get("HUMAN") is True
        or f.feats.get("SEM_CLASS") == "PERSON"
        or _is_pronoun(f)
    )


def _is_pronoun(f: FStructure) -> bool:
    return f.feats.keys().isdisjoint(
        {"PRED", "DEIXIS", "CARDINAL_VALUE", "COORD"}
    )


def _ng_actor(main: FStructure) -> FStructure | None:
    """The actor of `main`, if it is a *ng* phrase. That of *nakita* "saw" is
    its OBJ."""
    for name in _ACTORS:
        if (actor := _node(main, name)) is not None:
            return actor
    if main.feats.get("MOOD") in ("NVOL", "ABIL") and (
        (obj := _node(main, "OBJ")) is not None and _is_person(obj)
    ):
        return obj
    return None


def _goes_on(clause: FStructure) -> bool:
    """Whether the action of `clause` goes on or is still to come."""
    aspect = clause.feats.get("ASPECT")
    return aspect == "IPFV" or (
        aspect == "CTPL" and clause.feats.get("MOOD") == "IND"
    )


def _misreading(
    main: FStructure, clause: FStructure, ambient: set[object]
) -> str | None:
    """Why `clause` can't share its missing phrase with `main`, if it can't."""
    subject, shared = _node(main, "SUBJ"), _node(clause, "SUBJ")
    gap = _node(clause, "REL-PRO")
    if subject is None or shared is None:
        return None
    if gap is None:
        return _main_misreading(main, clause) if (
            "REL-PRO" in main.feats and subject.id == shared.id
        ) else None
    actor = _ng_actor(main)
    if gap.id not in (subject.id, actor.id if actor else None):
        return None
    kind = clause.feats.get("SUBORD_TYPE")
    if kind in _BASIC_OR_DONE and _goes_on(clause):
        return "the action isn't over"
    if kind == "TEMP_EVERY" and clause.feats.get("ASPECT") == "PFV":
        return "tuwing takes no completed action"
    if clause.feats.get("VOICE") == "AV" and (
        (obj := _node(clause, "OBJ")) is not None
        and (obj.feats.get("MARKER") in PERSON_MARKERS or _is_pronoun(obj))
    ):
        return "the ng phrase acts"  # *pagkatapos kumain ni Ana*
    if clause.feats.get("OBJ-AGENT") is shared:
        return "nobody does it to himself"  # that is *sarili*
    if gap.id != shared.id:
        if "POSS" in shared.feats and shared.feats.keys().isdisjoint(
            {"SEM_CLASS", "DEIXIS"}
        ) and (_is_person(shared)):
            return "the ng phrase acts"  # *kung papayagan siya ng Tatay*
        # ``Umuwi siya pagkatapos basahin ang sulat.``
        if gap.id == subject.id and actor is not None:
            return "somebody else acts in the main clause"
        if gap.id != subject.id and _is_person(subject) and (
            shared.id != subject.id
        ):
            return "the ang phrase may act as well"
        return None
    if gap.id != subject.id:
        if _is_person(subject):
            return "the ang phrase may act as well"
        return None if "OBJ" in clause.feats else "things may do this too"
    if "ADJ_LEMMA" in clause.feats:
        if clause.feats["ADJ_LEMMA"] in ambient and (
            _is_person(subject) or _is_what(subject)
        ):
            return "it is the weather, not the person"
    if _is_what(subject):
        return "it is about somebody in the question"
    if actor is not None and "PRO" in (
        own.feats.get("PRED") for name in _ACTORS
        if (own := _node(clause, name)) is not None
    ):
        return "the same person acts in both"  # *bago itinapon*
    if clause.feats.get("VOICE") == "AV" and not _is_person(subject) and (
        actor is not None or "POSS" in subject.feats
    ):
        return "a thing may not do this"
    return None


def _main_misreading(main: FStructure, clause: FStructure) -> str | None:
    """The same for a main clause that has its *ang* phrase from `clause`:
    ``Kung mahal ang damit, hindi ko bibilhin.``"""
    if main.feats.get("CLAUSE-MOOD") == "IMP":
        return "it is a command"
    if main.feats.get("VOICE") != "AV":
        return None
    if main.feats.get("ASPECT") == "CTPL" and main.feats.get("MOOD") != "IND":
        return "it is a command"
    subject = _node(clause, "SUBJ")
    if subject is None or not _is_person(subject):
        return "somebody else may act"
    return None


def _is_what(subject: FStructure) -> bool:
    """Whether `subject` is what somebody does: *ang iniinom niya*."""
    return subject.feats.get("PRED") == "PRO" and any(
        any(name in member.feats for name in _ACTORS)
        for member in members(subject, "ADJ")
    )


def _joined_misreading(
    whole: FStructure, clause: FStructure, adjectives: set[str]
) -> str | None:
    """Why `clause`, one of those that `whole` joins, can't share its missing
    phrase, if it can't. `adjectives` are verbs that are also adjectives."""
    gap = _node(clause, "REL-PRO")
    if gap is None:
        return None
    if clause.feats.get("PRED") in adjectives:
        return "it is an adjective"
    for other in members(whole, "CONJUNCTS"):
        if other is clause:
            continue
        subject = _node(other, "SUBJ")
        if subject is not None and subject.id == gap.id:
            if str(other.feats.get("PRED")).startswith(_IDENTITIES):
                return "the one who is meant does both"
            if other.feats.get("CLAUSE-MOOD") == "IMP" and (
                whole.feats["COORD"] in ("AND", "OR")
                and "POLARITY" in other.feats
            ):
                return "huwag forbids both"
        elif (actor := _ng_actor(other)) is not None and actor.id == gap.id:
            if not _is_person(actor):
                return "a thing doesn't act"
    if whole.feats["COORD"] == "SO" and "VOICE" in clause.feats and (
        not _is_person(gap)
    ):
        return "somebody else may act"
    return None


def check_shared_subjects(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each clause of time, reason and the
    like in `f` that takes the wrong phrase from its main clause."""
    pairs = [
        (node, clause, path)
        for node, path in walk_fstructures(f)
        for clause in members(node, "ADJUNCT")
        if "SUBORD_TYPE" in clause.feats
    ]
    joined = [
        (node, clause, path)
        for node, path in walk_fstructures(f)
        if "COORD" in node.feats
        for clause in members(node, "CONJUNCTS")
        if "REL-PRO" in clause.feats
    ]
    if not pairs and not joined:
        return []
    ambient: set[object] = {
        ma.feats.get("LEMMA")
        for candidates in lex_items
        for ma, _ in candidates
        if ma.feats.get("SEM_CLASS") == "AMBIENT"
    }
    adjectives = {
        entry.pred
        for candidates in lex_items
        if any(ma.pos == "ADJ" for ma, _ in candidates)
        for ma, entry in candidates
        if entry is not None and ma.feats.get("ASPECT") == "CTPL"
    }
    reasons = [
        *((_misreading(main, clause, ambient), path)
          for main, clause, path in pairs),
        *((_joined_misreading(whole, clause, adjectives), path)
          for whole, clause, path in joined),
    ]
    return [
        Diagnostic(kind="wrong-shared-subject", message=reason, path=path)
        for reason, path in reasons if reason is not None
    ]


__all__ = ["check_shared_subjects"]
