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
* ``Umiyak si Ana dahil ninakaw ang kotse.`` She didn't steal it.
* ``Bumili siya ng kotse dahil mura.`` The car is cheap. She could also be
  what it is about, as in ``dahil mayaman``. The lexicon only marks what a
  person feels: ``Kumain siya ng isda dahil gutom.``
* ``Ang relos, nakita mo?`` asks whether you saw the watch.
* ``Kung gusto mo, kumain tayo.`` "if you want to", not "if you like us". The
  same goes for *ayaw* and *kailangan*. What is wanted isn't said there, but
  in ``Binili ko ang damit dahil gusto ko.`` it is the dress.
* ``Umalis siya dahil umuulan.`` Nobody rains.
* ``Umalis ka bago mo hugasan.`` *Ka* and *mo* are the same person, and "wash
  yourself" has *sarili*.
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
* ``Nagluto si Ana ng isda at kinain ni Ben.`` He ate the fish, not Ana.
* ``Sinabi ni Ana na umalis si Ben at kumain ng isda.`` Ben ate the fish. A
  clause goes with the nearest one, except after *pero* and *kaya*.
* ``Kumain kayo ng kendi at matatamis.`` "candy and sweets". The verb would be
  "and will be sweet".

A wrong parse is worse than none, so these are rejected.

:func:`unlikely_sharing` helps the ranker with those that have two readings.
"""

from collections.abc import Mapping
from functools import cached_property

from ..core.common import FStructure
from ..fstruct import Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import (
    PERSON_MARKERS, LexItems, basic_preds, is_inflected, lemmas_where, members,
    preds_where,
)

# After these words a clause with an *ang* phrase of its own has the actor of
# the main clause: ``Umuwi siya pagkatapos basahin ang sulat.`` In ``Umiyak siya
# dahil ninakaw ang kotse.`` nothing says who stole it.
SAME_ACTOR_CLAUSES = frozenset({
    "PURP", "TEMP_BEFORE", "TEMP_AFTER", "INSTEAD",
})

# After these words a verb is in its basic form, or says what is over
# (Schachter & Otanes 1972 §6.15 (4), §6.16, §6.18)
_BASIC_OR_DONE = frozenset({"PURP", "TEMP_AFTER", "INSTEAD"})

_ACTORS = ("OBJ-AGENT", "OBJ-CAUSER")

# *Siya ang umalis*, *Si Ana ang umalis*, *Sino ang umalis*
_IDENTITIES = ("BE-PRON", "BE-NP", "WH")

# The functions of a clause inside another one
_CLAUSES = ("SUBJ", "OBJ", "COMP", "XCOMP")


class _Words:
    """What the lexicon says about the words of a sentence."""

    def __init__(self, lex_items: LexItems) -> None:
        self._lex_items = lex_items

    @cached_property
    def ambient(self) -> set[str]:
        """Adjectives such as *mainit*, which can be about the weather."""
        return lemmas_where(
            self._lex_items, lambda ma: ma.feats.get("SEM_CLASS") == "AMBIENT"
        )

    @cached_property
    def _weather(self) -> set[str]:
        return preds_where(self._lex_items, lambda ma, _: ma.feats.get("IMPERSONAL") is True)

    def is_weather(self, clause: FStructure) -> bool:
        """Whether the verb of `clause` is one like *umulan*. In ``Inulan ang
        Maynila.`` the city is rained on, which is marked NVOL."""
        return (
            (clause.feats.get("VOICE"), clause.feats.get("MOOD"))
            == ("AV", "IND")
            and clause.feats.get("PRED") in self._weather
        )

    @cached_property
    def happens_to_things(self) -> set[str]:
        """Verbs such as *mabasag* "break" without an object, but not
        *matulog* "sleep", which never has one."""
        return preds_where(self._lex_items, lambda ma, entry: (
            (ma.feats.get("VOICE"), ma.feats.get("MOOD"), ma.feats.get("TR"))
            == ("AV", "NVOL", "TR")
            and "OBJ" not in entry.gf_defaults.values()
        ))

    @cached_property
    def feelings(self) -> set[str]:
        """Adjectives such as *gutom* "hungry", which aren't about things."""
        return lemmas_where(
            self._lex_items, lambda ma: ma.feats.get("FEELING") is True
        )

    @cached_property
    def done_to_things(self) -> set[str]:
        """Verbs such as *kainin* "eat", whose *ang* phrase is a thing. That of
        *pakainin* "feed" and *sulatan* "write to" is a person."""
        return preds_where(self._lex_items, lambda ma, _: (
            ma.feats.get("THING_OBJ") is True and ma.feats.get("VOICE") == "OV"
            and ma.feats.get("CAUS") not in ("DIRECT", "INDIRECT")
        ))

    @cached_property
    def done_to_people(self) -> set[str]:
        """Verbs such as *tulungan* "help", *bigyan* "give to", *hulihin*
        "catch" and *patulugin* "put to sleep"."""
        return preds_where(self._lex_items, lambda ma, _: (
            ma.feats.get("CTRL_CLASS") == "TRANS"
            or ma.feats.get("GIVE_CLASS") is True
            # not *itanong* "ask it"
            or ma.feats.get("PERSON_OBJ") is True
            and ma.feats.get("VOICE") in ("OV", "DV")
            or (ma.feats.get("CAUS"), ma.feats.get("TR")) == ("DIRECT", "INTR")
        ))

    @cached_property
    def adjectives(self) -> set[str]:
        """Verbs that are also adjectives."""
        return {
            entry.pred
            for candidates in self._lex_items
            if any(ma.pos == "ADJ" for ma, _ in candidates)
            for ma, entry in candidates
            if entry is not None and ma.feats.get("ASPECT") == "CTPL"
        }

    @cached_property
    def _persons(self) -> dict[tuple[object, ...], set[object]]:
        """First, second or third person, by the features of a pronoun that
        an f-structure has."""
        persons: dict[tuple[object, ...], set[object]] = {}
        for candidates in self._lex_items:
            for ma, _ in candidates:
                if ma.pos == "PRON" and "PERS" in ma.feats:
                    persons.setdefault(_form(ma.feats), set()).add(
                        str(ma.feats["PERS"])
                    )
        return persons

    def person(self, f: FStructure) -> str | None:
        """The person of the pronoun `f`, unless the sentence has two such
        pronouns with different ones, or `f` is something else."""
        if not _is_personal_pronoun(f):
            return None
        if "PERS" in f.feats:  # *kita*
            return str(f.feats["PERS"])
        persons = self._persons.get(_form(f.feats), set())
        return str(*persons) if len(persons) == 1 else None

    @cached_property
    def basic(self) -> set[str]:
        return basic_preds(self._lex_items)


def _form(feats: Mapping[str, object]) -> tuple[object, ...]:
    return tuple(feats.get(name) for name in ("CASE", "NUM", "CLUSV"))


def _node(f: FStructure, feat: str) -> FStructure | None:
    value = f.feats.get(feat)
    return value if isinstance(value, FStructure) else None


def _is_someone(f: FStructure) -> bool:
    """Whether `f` is a name, a personal pronoun or a noun for people."""
    return (
        any(_is_someone(m) for m in members(f, "CONJUNCTS"))
        or f.feats.get("MARKER") in PERSON_MARKERS
        or f.feats.get("HUMAN") is True  # also *nina Ana at Ben*
        or f.feats.get("SEM_CLASS") == "PERSON"
        or _is_personal_pronoun(f)
    )


def _is_personal_pronoun(f: FStructure) -> bool:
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
        (obj := _node(main, "OBJ")) is not None and _is_someone(obj)
    ):
        return obj
    return None


def _goes_on(clause: FStructure) -> bool:
    """Whether the action of `clause` goes on or is still to come."""
    aspect = clause.feats.get("ASPECT")
    return aspect == "IPFV" or (
        aspect == "CTPL" and clause.feats.get("MOOD") == "IND"
    )


def _is_same_person(
    clause: FStructure, words: _Words, *persons: str
) -> bool:
    """Whether somebody does something to himself in `clause`: *hugasan mo ka*,
    with one of these grammatical persons."""
    done_to = _node(clause, "SUBJ")
    actor = _ng_actor(clause)
    if done_to is None or actor is None:
        return False
    return words.person(done_to) in persons and (
        words.person(done_to), done_to.feats.get("NUM")
    ) == (words.person(actor), actor.feats.get("NUM"))


def _may_be_the_object(
    main: FStructure, clause: FStructure, words: _Words
) -> bool:
    """Whether `clause` may be about the object of `main`, and not about the
    person who acts there: the fish that is cooked is eaten."""
    subject = _node(main, "SUBJ")
    if subject is None or _ng_actor(main) is not None:
        return False
    # ``Nagluto ang nanay ng isda``, also if the fish is read as her owner
    thing = _node(main, "OBJ") or _node(subject, "POSS")
    if thing is None or "CASE" not in thing.feats or _is_someone(thing) or (
        not _is_someone(subject)
    ):
        return False
    if "ADJ_LEMMA" in clause.feats:
        return clause.feats["ADJ_LEMMA"] not in words.feelings
    pred = clause.feats.get("PRED")
    return pred in words.happens_to_things or (
        clause.feats.get("VOICE") not in (None, "AV")
        and pred not in words.done_to_people
    )


def _wanted_misreading(main: FStructure, clause: FStructure) -> str | None:
    """Why `clause`, with *gusto*, *ayaw* or *kailangan*, can't be about the
    *ang* phrase of `main`, or can't be about its action, if so."""
    subject, wanted = _node(main, "SUBJ"), _node(clause, "SUBJ")
    if subject is None or wanted is None:
        return None
    is_action = clause.feats.get("SUBORD_TYPE") == "COND" or (
        _is_someone(subject) or _is_what(subject)
    )
    if (wanted.feats.get("PRED") == "PRO") == is_action:
        return None
    return (
        "it is about the action" if is_action else "it is about the ang phrase"
    )


def _misreading(
    main: FStructure, clause: FStructure, words: _Words
) -> str | None:
    """Why `clause` can't share its missing phrase with `main`, if it can't."""
    subject, shared = _node(main, "SUBJ"), _node(clause, "SUBJ")
    gap = _node(clause, "REL-PRO")
    if gap is not None and clause.feats.get("STATIVE_PRED") is True:
        return _wanted_misreading(main, clause)
    if subject is None or shared is None:
        return None
    if gap is None:
        if shared.feats.get("CASE") == "GEN" and "COORD" in shared.feats and (
            not _is_someone(shared)
        ):
            return "things don't act"  # *pagkatapos kumain ng isda at kanin*
        return _main_misreading(main, clause) if (
            "REL-PRO" in main.feats and subject.id == shared.id
        ) else None
    actor = _ng_actor(main)
    if gap.id not in (subject.id, actor.id if actor else None):
        return None
    if words.is_weather(clause):
        return "nobody rains"
    if _is_same_person(clause, words, "1", "2"):
        return "nobody does it to himself"
    if clause.feats.get("PRED") in words.done_to_things and _is_someone(shared):
        return "nobody eats people"
    if _passes_inner_clause(main, clause, words, same_actor=False):
        return "it goes with the nearer clause"
    kind = clause.feats.get("SUBORD_TYPE")
    if kind in _BASIC_OR_DONE and _goes_on(clause):
        return "the action isn't over"
    if kind == "TEMP_EVERY" and clause.feats.get("ASPECT") == "PFV":
        return "tuwing takes no completed action"
    if clause.feats.get("VOICE") == "AV" and (
        (obj := _node(clause, "OBJ")) is not None and any(
            one.feats.get("MARKER") in PERSON_MARKERS
            or _is_personal_pronoun(one)
            for one in (obj, *members(obj, "CONJUNCTS"))
        )
    ):
        return "the ng phrase acts"  # *pagkatapos kumain ni Ana at ni Ben*
    if clause.feats.get("OBJ-AGENT") is shared:
        return "nobody does it to himself"  # that is *sarili*
    if _may_be_the_inner_ang_phrase(main, clause, words):
        return "it may be about the ang phrase of the nearer clause"
    if gap.id != shared.id:
        return _actor_misreading(main, clause, words)
    if gap.id != subject.id:
        if _is_someone(subject):
            return "the ang phrase may act as well"
        # ``Sinubukan niyang umalis para kumain.``: an action does nothing
        is_action = any(subject is c for c in _inner_clauses(main))
        return None if "OBJ" in clause.feats or is_action else (
            "things may do this too"
        )
    if "ADJ_LEMMA" in clause.feats:
        if clause.feats["ADJ_LEMMA"] in words.feelings:
            # ``Kinain niya ang isda dahil gutom.``
            return "a thing feels nothing" if actor is not None and (
                not _is_someone(subject)
            ) else None
        if kind == "CONC" and main.feats.get("CLAUSE-MOOD") == "IMP":
            return "it may be about the way"  # *Kahit malayo, huwag kang ...*
        if clause.feats["ADJ_LEMMA"] in words.ambient and (
            _is_someone(subject) or _is_what(subject)
        ):
            return "it is the weather, not the person"
    if _is_what(subject):
        return "it is about somebody in the question"
    if _may_be_the_object(main, clause, words):
        return "it may be about the object"
    if actor is not None and "PRO" in (
        own.feats.get("PRED") for name in _ACTORS
        if (own := _node(clause, name)) is not None
    ):
        return "the same person acts in both"  # *bago itinapon*
    if clause.feats.get("VOICE") == "AV" and not _is_someone(subject) and (
        actor is not None or "POSS" in subject.feats
    ):
        return "a thing may not do this"
    return None


def _actor_misreading(
    main: FStructure, clause: FStructure, words: _Words
) -> str | None:
    """The same for a clause that has its *ang* phrase, but not the one who
    acts: ``Umuwi siya pagkatapos basahin ang sulat.``"""
    subject, shared = main.feats["SUBJ"], clause.feats["SUBJ"]
    gap = clause.feats["REL-PRO"]
    assert isinstance(subject, FStructure)
    assert isinstance(shared, FStructure)
    assert isinstance(gap, FStructure)
    if gap.id == subject.id and _is_what(subject):
        return "it is about somebody in the question"
    if clause.feats.get("OBJ-AGENT") is gap and shared.id != subject.id and (
        clause.feats["SUBORD_TYPE"] not in SAME_ACTOR_CLAUSES
        or is_inflected(clause, words.basic)
    ):
        return "somebody else may act"
    if "POSS" in shared.feats and _is_someone(shared) and (
        shared.feats.keys().isdisjoint({"SEM_CLASS", "DEIXIS"})
    ):
        return "the ng phrase acts"  # *para payagan siya ng Tatay*
    if gap.id == subject.id:
        return None if _ng_actor(main) is None else (
            "somebody else acts in the main clause"
        )
    if _is_someone(subject) and shared.id != subject.id:
        return "the ang phrase may act as well"
    return None


def _main_misreading(main: FStructure, clause: FStructure) -> str | None:
    """The same for a main clause that has its *ang* phrase from `clause`:
    ``Kung mahal ang damit, hindi ko bibilhin.``"""
    if main.feats.get("CLAUSE-MOOD") == "IMP":
        return "it is a command"
    subject = _node(clause, "SUBJ")
    if main.feats.get("VOICE") != "AV":
        # ``Kung nakita mo, sabihin mo sa akin.``
        return "a ng phrase acts" if subject is not None and (
            subject.feats.get("CASE") == "GEN"
        ) else None
    if main.feats.get("ASPECT") == "CTPL" and main.feats.get("MOOD") != "IND":
        return "it is a command"
    if subject is None or not _is_someone(subject):
        return "somebody else may act"
    return None


def _topic_misreading(f: FStructure, words: _Words) -> str | None:
    """Why the phrase before the comma can't go with the clause `f` as it does,
    if it can't."""
    topic, subject = _node(f, "TOPIC"), _node(f, "SUBJ")
    if topic is None or subject is None:
        return None
    if topic is subject:
        # ``Ikaw, gusto mo?``
        return "nobody does it to himself" if (
            _is_same_person(f, words, "1", "2")
        ) else None
    if (topic.feats.get("CASE"), subject.feats.get("CASE")) == (
        "NOM", "GEN",
    ) and f.feats.get("MOOD") == "NVOL":
        # ``Ang relos, nakita mo?``, but in ``Ikaw, nakita mo?`` they are the
        # same person
        person = words.person(topic)
        if person is None or person != words.person(subject):
            return "the ang phrase is what was seen"
    return None


def _is_what(subject: FStructure) -> bool:
    """Whether `subject` is what somebody does or wants to do: *ang iniinom
    niya*, *ang gusto niyang inumin*."""
    return subject.feats.get("PRED") == "PRO" and any(
        any(name in member.feats for name in (*_ACTORS, "XCOMP"))
        for member in members(subject, "ADJ")
    )


def _joined_misreading(
    whole: FStructure, clause: FStructure, words: _Words
) -> str | None:
    """Why `clause`, one of those that `whole` joins, can't share its missing
    phrase, if it can't."""
    gap = _node(clause, "REL-PRO")
    if gap is None:
        return None
    if clause.feats.get("PRED") in words.adjectives:
        return "it is an adjective"
    if words.is_weather(clause):
        return "nobody rains"
    if _is_same_person(clause, words, "1", "2", "3"):
        return "nobody does it to himself"
    if clause.feats.get("PRED") in words.done_to_things and _is_someone(gap):
        return "nobody eats people"
    for other in members(whole, "CONJUNCTS"):
        if other is clause:
            continue
        if whole.feats["COORD"] in ("AND", "OR") and (
            _passes_inner_clause(other, clause, words, same_actor=False)
        ):
            return "it goes with the nearer clause"
        subject = _node(other, "SUBJ")
        if subject is not None and subject.id == gap.id:
            if _may_be_the_object(other, clause, words):
                return "it may be about the object"
            if str(other.feats.get("PRED")).startswith(_IDENTITIES):
                return "the one who is meant does both"
            if other.feats.get("CLAUSE-MOOD") == "IMP" and (
                whole.feats["COORD"] in ("AND", "OR")
                and "POLARITY" in other.feats
            ):
                return "huwag forbids both"
        elif (actor := _ng_actor(other)) is not None and actor.id == gap.id:
            if not _is_someone(actor):
                return "a thing doesn't act"
    if whole.feats["COORD"] == "SO" and "VOICE" in clause.feats and (
        not _is_someone(gap)
    ):
        return "somebody else may act"
    return None


def check_shared_subjects(
    f: FStructure, lex_items: LexItems
) -> list[Diagnostic]:
    """Return a blocking diagnostic for each clause in `f` that takes the wrong
    phrase from its main clause, from a clause joined to it, or from before a
    comma."""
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
    topics = [
        (node, path) for node, path in walk_fstructures(f)
        if "TOPIC" in node.feats
    ]
    if not pairs and not joined and not topics:
        return []
    words = _Words(lex_items)
    reasons = [
        *((_misreading(main, clause, words), path)
          for main, clause, path in pairs),
        *((_joined_misreading(whole, clause, words), path)
          for whole, clause, path in joined),
        *((_topic_misreading(node, words), path) for node, path in topics),
    ]
    return [
        Diagnostic(kind="wrong-shared-subject", message=reason, path=path)
        for reason, path in reasons if reason is not None
    ]


def _inner_clauses(f: FStructure) -> list[FStructure]:
    """The clauses that are what somebody says, wants or tries in `f`."""
    return [
        inner for name in _CLAUSES
        if (inner := _node(f, name)) is not None and "SUBJ" in inner.feats
        and ("VOICE" in inner.feats or "CONJUNCTS" in inner.feats)
    ]


def _may_be_the_inner_ang_phrase(
    main: FStructure, clause: FStructure, words: _Words
) -> bool:
    """Whether `clause` may be about the *ang* phrase of the clause inside
    `main`, and not about the person who acts there: the fish in ``Sinubukan
    niyang kainin ang isda bago lumamig.``

    If the person is the subject of `main`, as after *gusto*, only a clause
    that has to be about a thing is: ``Gusto kong bilhin ang kotse dahil
    mura.``"""
    gap, subject = _node(clause, "REL-PRO"), _node(main, "SUBJ")
    if gap is None or subject is None:
        return False
    for inner in _inner_clauses(main):
        phrase = _node(inner, "SUBJ")
        if phrase is None or phrase.id == gap.id or not _acts(inner, gap):
            continue
        if gap.id != subject.id:
            return _is_someone(phrase) or (
                gap is clause.feats["SUBJ"] and "OBJ" not in clause.feats
            )
        return not _is_someone(phrase) and (
            clause.feats.get("PRED") in words.happens_to_things
            or "ADJ_LEMMA" in clause.feats
            and clause.feats["ADJ_LEMMA"] not in words.feelings
        )
    return False


def _acts(clause: FStructure, person: FStructure) -> bool:
    """Whether `person` acts in `clause`, or in one of those that it joins."""
    return any(
        actor is not None and actor.id == person.id
        for c in (clause, *members(clause, "CONJUNCTS"))
        for actor in (
            _ng_actor(c), _node(c, "SUBJ")
            if c.feats.get("VOICE") in (None, "AV") else None,
        )
    )


def _passes_inner_clause(
    main: FStructure, clause: FStructure, words: _Words, *, same_actor: bool
) -> bool:
    """Whether `clause` shares a phrase with `main`, though the clause inside
    `main` is nearer, and has the same actor or another one: ``Pinilit niya
    akong umalis at matulog.``"""
    gap = _node(clause, "REL-PRO")
    if gap is None or gap.id not in {
        node.id for node in (_node(main, "SUBJ"), _ng_actor(main))
        if node is not None
    }:
        return False
    return any(
        _acts(inner, gap) == same_actor and (
            "SUBORD_TYPE" in clause.feats
            # ``Pinilit niya akong umalis at nagluto ng isda.``
            or "REL-PRO" not in inner.feats
            or not is_inflected(clause, words.basic)
        )
        for inner in _inner_clauses(main)
    )


def _has_weather_inside(
    main: FStructure, clause: FStructure, words: _Words
) -> bool:
    """``Umuwi siya dahil umulan at bumaha.``, if only *umulan* is the
    reason."""
    return words.is_weather(clause) and not words.is_weather(main) and any(
        "SUBORD_TYPE" in m.feats
        and (words.is_weather(m) or _has_weather_inside(m, clause, words))
        for m in members(main, "ADJUNCT")
    )


def unlikely_sharing(f: FStructure, lex_items: LexItems) -> int:
    """How many clauses in `f` are read in an unlikely way, so that the ranker
    can put these readings last:

    * ``Umuwi siya dahil umulan at bumaha.`` Both are the reason;
    * ``Naisip ni Ana na umuwi at matulog.`` She thought of both;
    * ``Kahit pagod, nagluto si Ana.`` The adjective is about her, if the
      parse says so.
    """
    words = _Words(lex_items)
    count = 0
    for node, _ in walk_fstructures(f):
        count += sum(
            "SUBORD_TYPE" in clause.feats and "PREDICATIVE" in clause.feats
            and "PRED" not in clause.feats
            for clause in members(node, "ADJUNCT")
        )
        if node.feats.get("COORD") not in ("AND", "OR"):
            continue
        clauses = members(node, "CONJUNCTS")
        count += any(
            _has_weather_inside(main, clause, words)
            or _passes_inner_clause(main, clause, words, same_actor=True)
            for main in clauses for clause in clauses if main is not clause
        )
    return count


__all__ = ["SAME_ACTOR_CLAUSES", "check_shared_subjects", "unlikely_sharing"]
