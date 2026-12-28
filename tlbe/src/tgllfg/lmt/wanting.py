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
  is not about eating Juan. The same goes for *Ugaling kumain ng isda*
  (#330);
* the person who is liked as a place: *May gusto si Juan kay Maria*
  (#330);
* the *ang* phrase as the one who doesn't want: *Ayaw ng bata ang isda* is
  not about a fish that dislikes children, though *Ayaw ng isda ang bata* is
  about a child who dislikes fish (#330);
* an inflected verb as what somebody should do: *Gusto ko ang batang
  nag-aaral* is about a child who studies, and *Gusto ko ang batang mag-aral*
  about what I want the child to do (#330);
* a clause that lacks a word or a person: the unknown verb that the parser
  skipped in *Gusto kong ibalik sa kanya ang libro*, or somebody else who
  calls her in *Gusto kong tawagin si Maria* (#330).

What it says about relative clauses, inflected verbs and owners also holds for
*pumayag*, *umiwas*, *pilitin* and *utusan*, which can have a clause or not
(#330). *Pumayag si Mariang kumain* is not about "Maria, who ate", *Pumayag ang
batang nag-aaral* is about a child who studies, and *Inutusan ako ng doktor*
says who gave the order. In an action after any of these words, a *ng* phrase
isn't the owner of a pronoun either: in *Gusto kong tulungan ako ni Maria*, it
is Maria who should help. And in *Nakakausap ko si Maria* the verb is in object
voice, and *ko* is who talks: a person is not the *ng* object of its actor
voice.

:func:`unlikely_wanting` helps the ranker with the same words.

These conditions depend on what kind of phrase fills a role, and on two
of its features together, which the equation language can't negate.
"""

from collections.abc import Callable, Iterator
from functools import cached_property
from itertools import pairwise
from typing import NamedTuple

from ..core.common import FStructure, LexicalEntry, MorphAnalysis
from ..fstruct import DiagKind, Diagnostic
from ..fstruct.checks import walk_fstructures
from .unclaimed_object import (
    PERSON_MARKERS, LexItems, basic_preds, can_own, is_inflected, lemmas_where,
    members, preds_where,
)


# *Pag-usapan* "talk about" and *pag-isipan* "think about" can be about a thing
# or a person. *Asahan* and *pag-akalaan* are about what happens.
_ABOUT = ("USAP ", "ISIP ")


class _Sentence:
    """An f-structure, and what the lexicon says about its words. The PREDs
    and lemmas below are those that the sentence has."""

    def __init__(self, f: FStructure, lex_items: LexItems) -> None:
        self.f = f
        self._lex_items = lex_items

    def _lemmas(self, test: Callable[[MorphAnalysis], bool]) -> set[str]:
        return lemmas_where(self._lex_items, test)

    def _lemmas_of(self, ctrl_class: str) -> set[str]:
        return self._lemmas(
            lambda ma: ma.feats.get("CTRL_CLASS") == ctrl_class
        )

    def _preds(
        self, test: Callable[[MorphAnalysis, LexicalEntry], bool]
    ) -> set[str]:
        return preds_where(self._lex_items, test)

    def _preds_of(self, functions: set[str], *classes: str) -> set[str]:
        """The PREDs of words in these control classes that have one of these
        functions."""
        return self._preds(lambda ma, entry: (
            ma.feats.get("CTRL_CLASS") in classes
            and not functions.isdisjoint(entry.gf_defaults.values())
        ))

    @cached_property
    def wanting(self) -> set[str]:
        """Those of *gusto*, *ayaw*, *nais*, *ibig* and *kaya*."""
        return self._lemmas_of("PSYCH")

    @cached_property
    def modals(self) -> set[str]:
        """The lemmas that can mean "can" or "need", such as *maaari* and
        *kailangan*. Both are also nouns."""
        return self._lemmas_of("MODAL")

    @cached_property
    def habits(self) -> set[str]:
        """Those of *ugali* and *hilig*."""
        return self._lemmas_of("HABIT")

    @cached_property
    def persons(self) -> set[str]:
        """The nouns for people. In *dalawang babae* the f-structure lacks the
        noun's SEM_CLASS."""
        return self._lemmas(lambda ma: (
            ma.feats.get("HUMAN") is True
            or ma.feats.get("SEM_CLASS") == "PERSON"
        ))

    @cached_property
    def wants_phrase(self) -> set[str]:
        """*Gusto* and its kind with a *ng* object or a *sa* phrase, and no
        clause."""
        return self._preds_of({"OBJ", "OBL-GOAL"}, "PSYCH", "MODAL")

    @cached_property
    def wants_action(self) -> set[str]:
        """*Gusto* and its kind before an action of the one who wants."""
        return self._preds_of({"XCOMP"}, "PSYCH")

    @cached_property
    def before_action(self) -> set[str]:
        """Both of these."""
        return self.wants_action | self.modal_action

    @cached_property
    def modal_action(self) -> set[str]:
        """*Dapat* and its kind before an action."""
        return self._preds_of({"XCOMP"}, "MODAL")

    @cached_property
    def wants_clause(self) -> set[str]:
        """*Gusto* and its kind, and *kailangan*, if someone else acts."""
        return self._preds_of({"COMP"}, "PSYCH", "MODAL")

    @cached_property
    def with_ng_phrase(self) -> set[str]:
        """Actor-voice verbs that can have a *ng* phrase: an object (*kumain
        ng isda*), or the place left (*lumabas ng bahay*)."""
        return self._preds(lambda ma, _: (
            ma.feats.get("VOICE") == "AV"
            and (
                ma.feats.get("TR") == "TR"
                or ma.feats.get("LEAVE_CLASS") is True
            )
        ))

    @cached_property
    def without_given(self) -> set[str]:
        """Verbs like *bigyan* and *pakainin* without what is given or fed,
        which they could have."""
        return {
            entry.pred
            for candidates in self._lex_items
            if any(
                entry is not None and "OBJ-PATIENT" in entry.gf_defaults.values()
                for _, entry in candidates
            )
            for _, entry in candidates
            if entry is not None
            and "OBJ-PATIENT" not in entry.gf_defaults.values()
        }

    @cached_property
    def has_unknown_action(self) -> bool:
        """Whether an unknown word follows a linker: *Gusto kong ibalik sa kanya
        ang libro*. The parser skips such a word."""
        return any(
            any("LINK" in ma.feats for ma, _ in linker)
            and all(ma.pos == "_UNK" for ma, _ in word)
            for linker, word in pairwise(self._lex_items)
        )

    @cached_property
    def raising(self) -> set[str]:
        """*Asahan* "expect" and its kind, with and without a clause about the
        *ang* phrase."""
        return self._preds(lambda ma, entry: (
            ma.feats.get("RAISES") is True and ma.feats.get("VOICE") == "DV"
            and "COMP" not in entry.gf_defaults.values()
        ))

    @cached_property
    def takes_things(self) -> set[str]:
        """*Eat*, *read* and the like: nobody eats a doctor."""
        return self._preds(lambda ma, _: ma.feats.get("THING_OBJ") is True)

    @cached_property
    def basic(self) -> set[str]:
        """Verbs like *kumain*, whose completed form is a basic form too."""
        return basic_preds(self._lex_items)

    @cached_property
    def meeting(self) -> set[str]:
        """Actor-voice verbs whose form is also in object voice, such as
        *nakakausap* and *makasama*."""
        return {
            entry.pred
            for candidates in self._lex_items
            if any(ma.affix_class == "ma_obj" for ma, _ in candidates)
            for ma, entry in candidates
            if entry is not None and ma.feats.get("VOICE") == "AV"
        }

    @cached_property
    def ordering(self) -> dict[str, tuple[str, ...]]:
        """*Pumayag*, *umiwas*, *subukan*, *pilitin* and *utusan*, with or
        without a clause, and the functions of the people involved. The
        subject of *iwasan* and *subukan* is what is avoided or tried:
        *Iniwasan ko ang batang kumain*."""
        return {
            entry.pred: (
                ("OBJ-AGENT",)
                if ma.feats["CTRL_CLASS"] == "INTRANS"
                and ma.feats.get("VOICE") != "AV"
                else ("SUBJ", "OBJ-AGENT")
            )
            for candidates in self._lex_items
            for ma, entry in candidates
            if entry is not None
            and ma.feats.get("CTRL_CLASS") in ("INTRANS", "TRANS")
            # *Nagpakain ang nanay na kumain* can be about a mother who ate
            # (#283)
            and ma.feats.get("CAUS") not in ("DIRECT", "INDIRECT")
        }

    @cached_property
    def needs_action(self) -> set[str]:
        """*Pumayag*, *umiwas*, *pilitin* and *utusan*, whose frames are in
        ``lexicon/control.yaml``. *Tulungan*, *matakot* and the like are as
        often used without an action (#332)."""
        return self._preds(lambda ma, entry: (
            ma.feats.get("CTRL_CLASS") in ("INTRANS", "TRANS")
            and bool(entry.morph_constraints)
        ))

    @cached_property
    def also_without_action(self) -> set[str]:
        """Actor-voice verbs that are as good without an action: *matakot* and
        *mahiya*, which say what somebody feels, and *tumulong* and
        *maghintay*, whose action is somebody else's. *Magtangka* "attempt"
        isn't one."""
        return self._preds(lambda ma, entry: (
            ma.feats.get("VOICE") == "AV"
            and not entry.morph_constraints
            and (
                ma.feats.get("CTRL_CLASS") == "TRANS"
                or ma.feats.get("CTRL_CLASS") == "INTRANS"
                and ma.feats.get("FEELING") is True
            )
        ))

    @cached_property
    def described(self) -> dict[int, FStructure]:
        """The noun that each relative clause describes, by the id of the
        clause. After *sino* "who" and *marami* "many" it is that word:
        *Marami ang ayaw ng gulay*."""
        nouns: dict[int, FStructure] = {}
        asked: dict[int, FStructure] = {}
        for node, _ in walk_fstructures(self.f):
            for clause in _relatives(node):
                nouns[clause.id] = node
            who = node.feats.get("SUBJ")
            if _counts_people(node) and isinstance(who, FStructure):
                asked |= {clause.id: node for clause in _relatives(who)}
        return nouns | asked

    def can_want(self, f: FStructure, has_object: bool = False) -> bool:
        """Whether a common noun can be the one who wants something: a person,
        or *ng mga nanonood* if the object is there too."""
        if "COORD" in f.feats and any(
            self.can_want(m, has_object) for m in members(f, "CONJUNCTS")
        ):
            return True
        return (
            f.feats.get("LEMMA") in self.persons
            or f.feats.get("HUMAN") is True
            or f.feats.get("SEM_CLASS") == "PERSON"
            or (
                has_object
                and f.feats.get("PRED") == "PRO"
                and "DEIXIS" not in f.feats
            )
        )

    def ang_phrase_can_want(self, clause: FStructure) -> bool:
        """Whether the *ang* phrase of `clause` is a person. In a relative
        clause, it is what the clause describes."""
        person = self.described.get(clause.id, clause.feats.get("SUBJ"))
        return isinstance(person, FStructure) and (
            _counts_people(person)
            or person.feats.get("PRED") != "PRO"
            and (_is_person(person) or self.can_want(person))
        )

    def is_inflected(self, clause: FStructure) -> bool:
        """Whether the verb of `clause` isn't in the basic form that says what
        somebody should do."""
        return is_inflected(clause, self.basic)


def _is_person(f: FStructure) -> bool:
    """Whether a *ng* phrase is a personal pronoun or a person's name."""
    if "COORD" in f.feats:
        return any(_is_person(m) for m in members(f, "CONJUNCTS"))
    return f.feats.get("MARKER") in PERSON_MARKERS or (
        "PRED" not in f.feats and "CARDINAL_VALUE" not in f.feats
    )


def _is_pronoun(f: FStructure) -> bool:
    return _is_person(f) and "MARKER" not in f.feats and "COORD" not in f.feats


def _counts_people(f: FStructure) -> bool:
    return f.feats.get("WH_LEMMA") == "sino" or "Q_LEMMA" in f.feats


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


def _lacks_action(clause: FStructure, s: _Sentence) -> bool:
    """Whether `clause` is about ordering or agreeing, without saying what
    should be done: *utusan*, and *gusto mong utusan*."""
    actions = [action for _, action in _at(clause, "XCOMP", "COMP")]
    if actions:
        return _lacks_action(actions[0], s)
    return clause.feats.get("PRED") in s.ordering


def _has_two_descriptions(
    f: FStructure, s: _Sentence, first: set[int]
) -> bool:
    """Whether `f` is described by one of the clauses `first`, and by another
    one that could be what somebody should do, and so belong to the first."""
    return bool(first) and any(
        "VOICE" in r.feats and not s.is_inflected(r)
        for r in _relatives(f) if r.id not in first
    )


def _nobody_acts(clause: FStructure) -> bool:
    """Whether `clause` doesn't say who acts: *tawagin si Maria*."""
    return clause.feats.get("VOICE") not in (None, "AV") and all(
        "CASE" not in agent.feats and "COORD" not in agent.feats
        for _, agent in _at(clause, "OBJ-AGENT", "OBJ-CAUSER")
    )


def _at(f: FStructure, *names: str) -> Iterator[tuple[str, FStructure]]:
    """Those of these functions that `f` has, with what fills them."""
    for name in names:
        value = f.feats.get(name)
        if isinstance(value, FStructure):
            yield name, value


def unlikely_wanting(f: FStructure, lex_items: LexItems) -> int:
    """How many clauses in `f` say something unlikely about who wants what,
    so that the ranker can put them last:

    * nobody wants it, or likes it. *Ayaw kumain ng bata* is about a child who
      doesn't want to eat, more likely than about eating a child;
    * a name has a relative clause. *Gusto ni Marco na uminom ng gamot si
      Susan* is about what Susan should do, and not about Marco, who took
      medicine. The same goes for a noun before *narito* and its kind:
      *Gusto ng Nanay na narito siya*;
    * a thing is the one who doesn't want: *Ayaw ng mansanas si Juan*. The
      lexicon doesn't say what is a thing, so *Ayaw ng gobyerno si Juan* has
      this order too;
    * a thing is who should act: *Gusto kong bigyan ng pera si Linda*. Again,
      the lexicon doesn't say what is a thing;
    * a person is what is given or fed: *Gusto kong pakainin ng nanay ang
      bata*. Also if a thing gives the person, whatever the sentence is about:
      *Sino ang binigyan ng libro ng guro?*;
    * the *ng* phrase after a pronoun belongs to it: *Gusto kong kausapin kami
      ni Maria* is not about Maria and me, but about who should talk to us;
    * someone else agrees or tries, but is a *ng* phrase: *Gusto kong pumayag
      na pakakainin ang bata ng kanin* isn't about rice that agrees (#332);
    * the one asked about is needed, and does something: *Sino ang kailangan
      mong kumanta?* asks who should sing;
    * a noun before the linker is who should act, if a relative clause is
      possible: *Gusto ko ang batang tumakbo*, "the child who ran". Schachter
      & Otanes find a noun less common there than a name or a pronoun (1972
      p. 267);
    * the person met is the one who should act: *Gusto kong makasama si
      Maria*, "I want to be with Maria", can also mean "I want Maria to be
      able to come along". In the same way, *Nakakausap ng doktor si Maria*
      is first about whom the doctor talks to;
    * a pronoun after a noun acts instead of whoever plans it: in *Binalak ni
      Mariang bisitahin ang kapatid niya*, it is her own sister (#332);
    * who gives an order, and who is expected to do something:
      :func:`_unlikely_order` and :func:`_unlikely_expectation`;
    * a noun before the linker acts, if the clause could describe it: *Natakot
      ang babaeng umiyak*, "the woman who cried", as with *gusto*. After
      *anyayahan* and its kind it acts: *Inanyayahan ko ang dalagang tumikim
      nito* (Schachter & Otanes 1972 p. 395; #332).
    """
    s = _Sentence(f, lex_items)
    words = s.wanting | s.modals
    if not (
        words or s.meeting or s.without_given or s.ordering or s.raising
    ):
        return 0
    count = 0
    for node, _ in walk_fstructures(f):
        count += _unlikely_order(node, s) + _unlikely_expectation(node, s)
        # Twice, as the ranker prefers *matakot* with an action
        count += 2 * _is_likelier_a_description(node, s)
        if node.feats.get("PRED") in s.ordering:
            count += any(
                _is_pronoun(actor) and not s.is_inflected(action)
                for _, action in _at(node, "SUBJ", "OBJ", "COMP")
                if "VOICE" in action.feats and "REL-PRO" not in action.feats
                for _, actor in _at(action, "OBJ-AGENT", "OBJ-CAUSER")
            )
        if node.feats.get("PRED") in s.wants_clause:
            count += any(
                action.feats.get("VOICE") == "AV"
                and who.feats.get("CASE") == "GEN"
                for _, action in _at(node, "COMP")
                for _, who in _at(action, "SUBJ")
            )
        count += "OBJ" in node.feats and node.feats.get("PRED") in s.meeting
        count += any(s.can_want(p) for _, p in _at(node, "OBJ-PATIENT")) and any(
            not _is_person(giver) and not s.can_want(giver)
            for _, giver in _at(node, "OBJ-AGENT", "OBJ-CAUSER")
        )
        if (
            node.feats.get("ADJ_LEMMA") in words
            or node.feats.get("N_LEMMA") in words
        ):
            count += node.feats.get("PRED") == "ADJ <SUBJ>"
            count += any(
                "VOICE" in r.feats and _is_person(person)
                or gf == "OBJ-AGENT" and "CLAUSE_TYPE" in r.feats
                for gf, person in _at(node, "SUBJ", "OBJ-AGENT", "POSS")
                for r in _relatives(person)
            )
        if node.feats.get("ADJ_LEMMA") == "ayaw":
            count += any(
                not _is_person(wanter)
                and not s.can_want(wanter)
                and s.ang_phrase_can_want(node)
                for _, wanter in _at(node, "OBJ-AGENT")
            )
        for _, asked in _at(node, "SUBJ"):
            if "WH_LEMMA" in node.feats:
                count += _unlikely_question(node.feats["WH_LEMMA"], asked, s)
        count += _has_two_descriptions(node, s, {
            r.id for r in _relatives(node)
            if r.feats.get("STATIVE_PRED") is True
            and r.feats.get("ADJ_LEMMA") in words
        })
        for _, action in _at(node, "XCOMP"):
            count += any(
                s.can_want(given) for _, given in _at(action, "OBJ-PATIENT")
            )
            count += any(
                _is_pronoun(whom) and "POSS" in whom.feats
                for _, whom in _at(action, "SUBJ")
            )
        for _, action in _at(node, "COMP"):
            count += any(
                not _is_person(agent) and not s.can_want(agent)
                for _, agent in _at(action, "OBJ-AGENT", "OBJ-CAUSER")
            )
            if "REL-PRO" in node.feats:
                continue
            count += action.feats.get("PRED") in s.meeting
            count += action.feats.get("ASPECT") == "PFV" and any(
                not _is_person(actor) for _, actor in _at(action, "REL-PRO")
            )
    return count


def _unlikely_order(node: FStructure, s: _Sentence) -> bool:
    """In *Inutusan siyang kumain ng doktor* the doctor gives the order, and in
    *Inutusan siyang tumawag ng doktor* a doctor is called (#332).

    *Hindi ako pinayagan ng nanay kong umalis* isn't about "me, who left", and
    *Sinabihan ko siyang huwag umalis* says who shouldn't leave."""
    if s.ordering.get(str(node.feats.get("PRED"))) != ("SUBJ", "OBJ-AGENT"):
        return False
    if "XCOMP" not in node.feats:
        tellers = [teller for _, teller in _at(node, "OBJ-AGENT")]
        tellers += [o for teller in tellers for _, o in _at(teller, "POSS")]
        return any(
            "VOICE" in r.feats and not s.is_inflected(r)
            for teller in tellers for r in _relatives(teller)
        ) or any(
            "CASE" not in nobody.feats and nobody.feats.get("PRED") == "PRO"
            for _, clause in _at(node, "COMP")
            for _, nobody in _at(clause, "SUBJ")
        )
    return any(
        action.feats.get("PRED") in s.takes_things
        and any(s.can_want(eaten) for _, eaten in _at(action, "OBJ"))
        or action.feats.get("PRED") in s.with_ng_phrase
        and action.feats.get("PRED") not in s.takes_things
        and "OBJ" not in action.feats
        and any(
            not _is_person(teller) and s.can_want(teller)
            for _, teller in _at(node, "OBJ-AGENT")
        )
        for _, action in _at(node, "XCOMP")
    )


def _is_likelier_a_description(node: FStructure, s: _Sentence) -> bool:
    """*Natakot ang babaeng umiyak* as "the woman was afraid to cry"."""
    return (
        node.feats.get("VOICE") == "AV"
        and node.feats.get("PRED") in s.also_without_action - s.raising
        and any(
            "REL-PRO" in action.feats and action.feats.get("PRED") in s.basic
            and action.feats.get("ASPECT") == "PFV"
            for _, action in _at(node, "XCOMP")
        )
        and any(not _is_person(whom) for _, whom in _at(node, "SUBJ"))
    )


def _unlikely_expectation(node: FStructure, s: _Sentence) -> bool:
    """*Inasahan ko siyang umalis* isn't about "her, who left", and *Hindi ako
    inasahan ng Nanay na dumating* isn't about "Mother, who came" (#332). But
    *Pinag-usapan ang batang umalis* is about a child who left."""
    if node.feats.get("PRED") not in s.raising:
        return False
    if any(_relatives(who) for _, who in _at(node, "OBJ-AGENT")):
        return True
    pred = str(node.feats["PRED"])
    for _, whom in _at(node, "SUBJ"):
        is_raised = pred.endswith("> SUBJ")
        if _is_person(whom):
            # Also *si Ana na mabuti* in ``Pinag-iisipan si Ana na mabuting
            # guro.``
            return not {"ADJ", "ADJ-MOD", "N-MOD"}.isdisjoint(whom.feats)
        if pred.startswith(_ABOUT):
            return is_raised
        return not is_raised and bool(_relatives(whom))
    return False


def _unlikely_question(wh: object, asked: FStructure, s: _Sentence) -> int:
    """The same for what follows *ang* in a question with `wh`.

    * *Ano* "what" doesn't ask who should act: *Ano ang gusto ng batang
      umiyak?* is about a child who cried.
    * After *kailangan*, a clause that could be what is needed seldom describes
      the person: *Sino ang kailangan ng doktor na uminom ng gamot?*
    """
    relatives = _relatives(asked)
    count = wh == "ano" and any(
        action.feats.get("VOICE") == "AV"
        for r in relatives for _, action in _at(r, "COMP")
    )
    needs = [r for r in relatives if r.feats.get("ADJ_LEMMA") in s.modals]
    if asked.feats.get("LEMMA") in s.modals:
        needs.append(asked)
    return count + any(
        "VOICE" in r.feats
        and not s.is_inflected(r)
        and (wh != "ano" or r.feats["VOICE"] != "AV")
        for need in needs
        for _, person in _at(need, "OBJ-AGENT", "POSS")
        for r in _relatives(person)
    )


class _Misreading(NamedTuple):
    kind: DiagKind
    message: str
    where: tuple[str, ...]


def _as_relative(*where: str) -> _Misreading:
    return _Misreading(
        "wanted-clause-read-as-relative",
        "the clause is what somebody wants or should do, and doesn't describe "
        "a noun or a person",
        (*where, "ADJ"),
    )


def _as_owner(*where: str) -> _Misreading:
    return _Misreading(
        "object-read-as-owner",
        "the ng phrase owns something that can't have an owner, instead of "
        "having its own role",
        (*where, "POSS"),
    )


def _person_as_object(*where: str) -> _Misreading:
    return _Misreading(
        "person-as-ng-object", "a person can't be the ng object", where
    )


def _inflected(*where: str) -> _Misreading:
    return _Misreading(
        "inflected-verb-read-as-wanted",
        "what somebody should do has a basic verb form",
        where,
    )


def _nouns_and_clauses(
    node: FStructure, s: _Sentence
) -> Iterator[_Misreading]:
    """A clause that belongs to a word before it describes a noun."""
    relatives = _relatives(node)
    if node.feats.get("N_LEMMA") in s.habits:
        # Balak ni Ana na umalis si Ben: not a plan of "Ana, who left"
        for gf, planner in _at(node, "POSS"):
            if _is_person(planner) and any(
                "VOICE" in r.feats for r in _relatives(planner)
            ):
                yield _as_relative(gf)
    if node.feats.get("LEMMA") in s.modals:
        # ang kailangang gawin, ang kailangan mong gawin
        owners = [owner for _, owner in _at(node, "POSS")]
        of_owner = [
            r for owner in owners if _is_person(owner)
            for r in _relatives(owner)
        ]
        if any("VOICE" in r.feats for r in relatives + of_owner) or any(
            # ang kailangan ng guro na gawin
            _has_bare_relative(owner) for owner in owners
        ):
            yield _as_relative()
    if any(r.feats.get("STATIVE_PRED") is True for r in relatives) and (
        _has_bare_relative(node)
        # ang gusto kong mangyari
        or node.feats.get("PRED") == "PRO"
        and any(r.feats.get("ASPECT") == "CTPL" for r in relatives)
    ):
        yield _as_relative()
    # ang inutusan kong bumili, ang batang pumayag na kumain
    if _has_two_descriptions(node, s, {
        r.id for r in relatives if _lacks_action(r, s)
    }):
        yield _as_relative()


def _actions(node: FStructure, s: _Sentence) -> Iterator[_Misreading]:
    """The people in an action that somebody wants, or should do."""
    pred = node.feats.get("PRED")
    if pred in s.before_action:
        for gf, person in _at(node, "SUBJ"):
            if _is_pronoun(person) and any(
                "VOICE" in r.feats for r in _relatives(person)
            ):
                # Gusto kong mapilitang umalis
                yield _as_relative(gf)
    for gf, action in _at(node, "XCOMP", "COMP"):
        for _, whom in _at(action, "SUBJ"):
            for _, owner in _at(whom, "POSS"):
                if _is_pronoun(whom) and not can_own(owner, whom):
                    # Gusto kong tulungan ako ni Maria
                    yield _as_owner(gf, "SUBJ")
        for _, given in _at(action, "OBJ-PATIENT"):
            if _is_person(given):
                yield _person_as_object(gf, "OBJ-PATIENT")
    for _, action in _at(node, "XCOMP"):
        for _, eaten in _at(action, "OBJ"):
            if _is_person(eaten) and pred in s.ordering:
                # Pinilit akong kumain ni Maria
                yield _person_as_object("XCOMP", "OBJ")
        if (
            pred not in s.before_action
            # Ugaling kumain ng isda
            and node.feats.get("N_LEMMA") not in s.habits
        ):
            continue
        before_linker = [person.id for _, person in _at(action, "REL-PRO")]
        for _, person in _at(node, "SUBJ"):
            # Gustong kumain siya, but Ayaw na kumain siya is right
            if (
                not before_linker
                and pred not in s.modal_action
                and _is_pronoun(person)
                and not (
                    str(pred).startswith("DISLIKE ")
                    and person.feats.get("CASE") == "NOM"
                )
            ):
                yield _Misreading(
                    "wanted-clause-misread",
                    "a pronoun that wants something comes before the action",
                    ("SUBJ",),
                )
        things = [thing for _, thing in _at(action, "OBJ-PATIENT")]
        roles: tuple[str, ...] = ()
        if action.feats.get("PRED") in s.with_ng_phrase:
            # Ayaw kumain ng isda
            roles = ("SUBJ",)
        elif action.feats.get("PRED") in s.without_given or any(
            s.can_want(thing) for thing in things
        ):
            # Gustong bigyan ng pera ang bata, and *ng libro* in Gustong
            # bigyan ng libro ng guro ang bata
            roles = ("OBJ-AGENT", "OBJ-CAUSER")
        for gf, wanter in _at(action, *roles):
            if (
                wanter.feats.get("CASE") == "GEN"
                # Not in Gusto ng aso na kumain
                and wanter.id not in before_linker
                and not _is_person(wanter)
                and not s.can_want(wanter, "OBJ" in action.feats)
            ):
                yield _Misreading(
                    "object-read-as-wanter",
                    "the ng phrase after the action is not who wants it",
                    ("XCOMP", gf),
                )
        if action.feats.get("PRED") in s.with_ng_phrase:
            for _, eaten in _at(action, "OBJ"):
                if _is_person(eaten):
                    yield _person_as_object("XCOMP", "OBJ")
    if node.feats.get("ADJ_LEMMA") in s.wanting:
        # Ayaw kumain ni Juan
        for _, action in _at(node, "SUBJ"):
            for _, eaten in _at(action, "OBJ"):
                if "VOICE" in action.feats and _is_person(eaten):
                    yield _person_as_object("SUBJ", "OBJ")


def _may(node: FStructure, s: _Sentence) -> Iterator[_Misreading]:
    """*May gusto si Juan kay Maria*: Maria is not a place. *May inutusan akong
    bumili ng tinapay*: I didn't buy it."""
    if node.feats.get("CLAUSE_TYPE") != "EXISTENTIAL":
        return
    for _, liked in _at(node, "SUBJ"):
        if (
            liked.feats.get("V_PRED") in s.ordering
            and "XCOMP" in str(liked.feats["V_PRED"])
        ):
            yield _Misreading(
                "wanted-clause-misread",
                "May hinihintay ka has no second verb", ("SUBJ",),
            )
        for gf, owner in _at(liked, "POSSESSOR"):
            if (
                liked.feats.get("V_PRED") in s.ordering
                and any(
                    _is_person(owner) or not s.is_inflected(r)
                    for r in _relatives(owner)
                )
            ):
                yield _as_relative("SUBJ", gf)
        if not any(
            r.feats.get("ADJ_LEMMA") in s.wanting for r in _relatives(liked)
        ):
            continue
        places = members(node, "ADJUNCT")
        for _, owner in _at(liked, "POSSESSOR"):
            places += members(owner, "ADJUNCT")
        if any(
            p.feats.get("CASE") == "DAT" and _is_person(p) for p in places
        ):
            yield _Misreading(
                "person-as-place",
                "the person after sa or kay is the one liked",
                ("ADJUNCT",),
            )


def _liking(node: FStructure, s: _Sentence) -> Iterator[_Misreading]:
    """Clauses like *Gusto ko siya* and *Kailangan ko siya*."""
    if (
        node.feats.get("ADJ_LEMMA") not in s.wanting | s.modals
        and node.feats.get("N_LEMMA") not in s.modals
    ):
        return
    for gf, person in _at(node, "SUBJ", "OBJ-AGENT", "POSS"):
        # Gusto kong umalis ka, Gusto ko siyang tawagin
        if _has_bare_relative(person) or (
            _is_pronoun(person) and _relatives(person)
        ):
            yield _as_relative(gf)
    for _, liked in _at(node, "SUBJ"):
        if _is_pronoun(liked) and "POSS" in liked.feats:
            yield _as_owner("SUBJ")


def _someone_else_acts(
    node: FStructure, s: _Sentence
) -> Iterator[_Misreading]:
    """Clauses like *Gusto kong umalis ka*."""
    if node.feats.get("PRED") not in s.wants_clause:
        return
    for _, person in _at(node, "SUBJ"):
        if _is_person(person) and any(
            "VOICE" in r.feats for r in _relatives(person)
        ):
            # Kailangan mong magmumog ng tubig na may asin
            yield _as_relative("SUBJ")
    for _, person in _at(node, "SUBJ"):
        for _, action in _at(node, "COMP"):
            # *Dalawa* counts *bata* in Gusto ng dalawang bata ang libro
            counts_noun = "N_LEMMA" in action.feats and (
                "CARDINAL_VALUE" in person.feats
                and "LEMMA" not in person.feats
                or "QUANT" in person.feats
                and person.feats.get("PRED") == "PRO"
            )
            # Gusto kong tawagin si Maria: nobody else calls her
            if _nobody_acts(action) or "VOICE" not in action.feats and (
                counts_noun or s.has_unknown_action
            ):
                yield _Misreading(
                    "wanted-clause-misread",
                    "the clause that is wanted lacks a word, or doesn't say "
                    "who acts",
                    ("COMP",),
                )
    if "REL-PRO" in node.feats:
        return
    for _, action in _at(node, "COMP"):
        aspect = action.feats.get("ASPECT")
        if action.feats.get("VOICE") == "AV" and (
            aspect == "PFV" and action.feats.get("PRED") not in s.basic
            or "REL-PRO" in action.feats
            and aspect != "PFV"
            and action.feats.get("MOOD") != "SOC"
        ):
            yield _inflected("COMP")


def _meeting(node: FStructure, s: _Sentence) -> Iterator[_Misreading]:
    """*Nakakausap ko si Maria*: I am not the one talked to."""
    if node.feats.get("PRED") in s.meeting:
        for _, met in _at(node, "OBJ"):
            if _is_person(met):
                yield _person_as_object("OBJ")


def _ordering(node: FStructure, s: _Sentence) -> Iterator[_Misreading]:
    """Clauses with *pumayag*, *umiwas*, *subukan*, *pilitin* and *utusan*."""
    people = s.ordering.get(str(node.feats.get("PRED")))
    if people is None:
        return
    for _, person in _at(node, people[0]):
        for gf, action in _at(node, "SUBJ", "XCOMP"):
            # Pumayag ang batang nag-aaral, but not Pumayag siyang natulog
            if (
                "REL-PRO" in action.feats
                and s.is_inflected(action)
                and not _is_person(person)
            ):
                yield _inflected(gf)
    if node.feats.get("PRED") in s.raising and any(
        "REL-PRO" in event.feats
        and (event.feats.get("VOICE"), event.feats.get("MOOD")) == ("AV", "NVOL")
        for _, event in _at(node, "SUBJ")
    ):
        yield _Misreading(
            "wanted-clause-misread", "what is expected just happens",
            ("SUBJ",),
        )
    if any("CASE" in person.feats for _, person in _at(node, *people)):
        for gf, action in _at(node, "SUBJ", "OBJ", "COMP"):
            # Sinubukan niyang isara ang pinto: nobody else closes it
            if _nobody_acts(action) and not s.is_inflected(action):
                yield _Misreading(
                    "wanted-clause-misread",
                    "the person of the first verb also acts in the clause",
                    (gf,),
                )
    for _, order in _at(node, "COMP"):
        # Sinabihan ko si Pedro na huwag umalis: he shouldn't leave
        if order.feats.get("CLAUSE-MOOD") == "IMP" and any(
            whom.feats.keys().isdisjoint({"CASE", "COORD"})
            for _, whom in _at(order, "SUBJ")
        ) and "SUBJ" in node.feats:
            yield _Misreading(
                "wanted-clause-misread",
                "the one who is told also acts in the clause", ("COMP",),
            )
    for _, action in _at(node, "SUBJ"):
        for _, whom in _at(action, "SUBJ"):
            for _, owner in _at(whom, "POSS"):
                if _is_pronoun(whom) and not can_own(owner, whom):
                    # Inasahan ni Lindang mahalikan siya ng pangulo
                    yield _as_owner("SUBJ", "SUBJ")
    for gf, whom in _at(node, "SUBJ", "OBJ-AGENT"):
        if _is_pronoun(whom) and any(
            "VOICE" in r.feats and not s.is_inflected(r)
            for r in _relatives(whom)
        ):
            # Sinubukan ko siyang tawagin, Hintayin mong kumulo ang tubig
            yield _as_relative(gf)
        for _, owner in _at(whom, "POSS"):
            # Inutusan ako ng doktor, Inutusan ako ng doktor na uminom ng
            # gamot. Nobody said to give the order has no CASE.
            if not can_own(owner, whom) and (
                _is_pronoun(whom)
                or any(
                    "CASE" not in agent.feats
                    for _, agent in _at(node, "OBJ-AGENT")
                )
            ):
                yield _as_owner("SUBJ")
    if "XCOMP" not in node.feats:
        for gf, person in _at(node, *people):
            # Pumayag si Mariang kumain, but Tinulungan ko ang batang bumagsak
            if any(
                "VOICE" in r.feats
                and (_is_person(person) or not s.is_inflected(r) and (
                    node.feats["PRED"] in s.needs_action
                    or r.feats.get("ASPECT") != "PFV"
                ))
                for r in _relatives(person)
            ):
                yield _as_relative(gf)


def _who_wants_what(node: FStructure, s: _Sentence) -> Iterator[_Misreading]:
    """Clauses like *Gusto ko ng isda*, and relative clauses like *ang gusto ni
    Maria*. The same reading of a main clause stays, but isn't ranked first:
    *Gusto ni Maria na uminom ng gamot si Juan*."""
    pred = node.feats.get("PRED")
    if pred in s.wants_phrase:
        person_gf = "SUBJ"
    elif node.feats.get("STATIVE_PRED") is True and "REL-PRO" in node.feats:
        person_gf = "OBJ-AGENT"
    else:
        if pred in s.wants_action | s.wants_clause:
            # Gustong bigyan ni Maria ng pera ang bata
            for _, person in _at(node, "SUBJ"):
                for _, owner in _at(person, "POSS"):
                    if not can_own(owner, person):
                        yield _as_owner("SUBJ")
        return
    for _, person in _at(node, person_gf):
        owners = [owner for _, owner in _at(person, "POSS")]
        if any(not can_own(owner, person) for owner in owners):
            yield _as_owner(person_gf)
        if _has_bare_relative(person) or any(
            # Ayaw ng nanay kong sumakay sa eroplano
            _is_person(p) and _relatives(p) for p in (person, *owners)
        ):
            yield _as_relative(person_gf)
        for _, goal in _at(node, "OBL-GOAL"):
            if _has_bare_relative(goal):
                # Gusto ko iyong mag-aral: iyon, and not iyo
                yield _as_relative("OBL-GOAL")
        if person_gf != "SUBJ":
            continue
        for _, wanted in _at(node, "OBJ"):
            if (
                person.feats.get("CASE") == "NOM"
                # May gusto si Juan ng isda
                and str(pred).startswith("DISLIKE ")
                and (s.can_want(wanted) or not s.ang_phrase_can_want(node))
            ):
                # Ayaw ng bata ang isda
                yield _Misreading(
                    "object-read-as-wanter",
                    "the ang phrase is not who doesn't want it",
                    ("SUBJ",),
                )
            if _is_person(wanted):
                yield _person_as_object("OBJ")
            if _has_bare_relative(wanted):
                yield _as_relative("OBJ")


def _questions(node: FStructure, s: _Sentence) -> Iterator[_Misreading]:
    """*Ano ang gusto mong binili?* In a question about what somebody wants,
    the verb must have a basic form, or one for the future. If someone else
    acts, it can also be going on (Schachter & Otanes 1972 pp. 266-269)."""
    if "REL-PRO" not in node.feats:
        return
    if node.feats.get("PRED") in s.wants_action:
        for _, action in _at(node, "XCOMP"):
            if s.is_inflected(action):
                yield _inflected("XCOMP")
    if node.feats.get("PRED") in s.wants_clause:
        for _, action in _at(node, "COMP"):
            if (
                action.feats.get("ASPECT") == "PFV" and s.is_inflected(action)
            ):
                yield _inflected("COMP")


_CHECKS = (
    _nouns_and_clauses,
    _actions,
    _may,
    _liking,
    _someone_else_acts,
    _meeting,
    _ordering,
    _who_wants_what,
    _questions,
)


def check_wanting(f: FStructure, lex_items: LexItems) -> list[Diagnostic]:
    """Return a blocking diagnostic for each misread clause in `f`."""
    s = _Sentence(f, lex_items)
    return [
        Diagnostic(
            kind=found.kind, message=found.message, path=(*path, *found.where)
        )
        for node, path in walk_fstructures(f)
        for check in _CHECKS
        for found in check(node, s)
    ]


__all__ = ["check_wanting", "unlikely_wanting"]
