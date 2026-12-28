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
  about what I want the child to do (#330).

What it says about relative clauses, inflected verbs and owners also holds for
*pumayag*, *umiwas*, *pilitin* and *utusan*, which can have a clause or not
(#330). *Pumayag si Mariang kumain* is not about "Maria, who ate", *Pumayag ang
batang nag-aaral* is about a child who studies, and *Inutusan ako ng doktor*
says who gave the order. And in *Nakakausap ko si Maria* the verb is in object
voice, and *ko* is who talks: a person is not the *ng* object of its actor
voice.

:func:`unlikely_wanting` helps the ranker with the same words.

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


def _action_frames(
    lex_items: LexItems, function: str, *classes: str
) -> set[str]:
    """The PREDs of *gusto* and its kind before an action, which is the
    XCOMP, or the COMP if someone else acts."""
    return {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None
        and ma.feats.get("CTRL_CLASS") in classes
        and function in entry.gf_defaults.values()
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


def _habit_nouns(lex_items: LexItems) -> set[str]:
    """Those of *ugali* and *hilig* that the sentence has."""
    return {
        ma.lemma
        for candidates in lex_items
        for ma, _ in candidates
        if ma.feats.get("CTRL_CLASS") == "HABIT"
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


def _pfv_basic_forms(lex_items: LexItems) -> set[str]:
    """The PREDs of verbs like *kumain*, which is a basic form too."""
    return {
        entry.pred
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None
        and ma.affix_class == "um"
        and ma.feats.get("ASPECT") == "PFV"
    }


def _ordering_frames(lex_items: LexItems) -> dict[str, tuple[str, ...]]:
    """The PREDs of *pumayag*, *umiwas*, *pilitin* and *utusan*, with or
    without a clause, and the functions of the people involved. The subject of
    *iwasan* is what is avoided: *Iniwasan ko ang batang kumain*."""
    return {
        entry.pred: (
            ("OBJ-AGENT",)
            if ma.lemma == "iwas" and ma.feats.get("VOICE") == "DV"
            else ("SUBJ", "OBJ-AGENT")
        )
        for candidates in lex_items
        for ma, entry in candidates
        if entry is not None
        and ma.feats.get("CTRL_CLASS") in ("INTRANS", "TRANS")
        # *Nagpakain ang nanay na kumain* can be about a mother who ate
        # (#283)
        and ma.feats.get("CAUS") not in ("DIRECT", "INDIRECT")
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


def _also_in_object_voice(lex_items: LexItems) -> set[str]:
    """The PREDs of actor-voice verbs whose form is also in object voice, such
    as *nakakausap* and *makasama*."""
    return {
        entry.pred
        for candidates in lex_items
        if any(
            ma.affix_class == "ma_obj" for ma, _ in candidates
        )
        for ma, entry in candidates
        if entry is not None and ma.feats.get("VOICE") == "AV"
    }


def _is_inflected(clause: FStructure, basic: set[str]) -> bool:
    """Whether the verb of `clause` has begun or is going on, and so isn't in
    the basic form that says what somebody should do. `basic` has the verbs
    like *kumain*, whose basic form is the same as the completed one."""
    aspect = clause.feats.get("ASPECT")
    return aspect == "IPFV" or (
        aspect == "PFV" and clause.feats.get("PRED") not in basic
    )


def _is_pronoun(f: FStructure) -> bool:
    return _is_person(f) and "MARKER" not in f.feats and "COORD" not in f.feats


def _counts_people(f: FStructure) -> bool:
    return f.feats.get("WH_LEMMA") == "sino" or "Q_LEMMA" in f.feats


def _described(f: FStructure) -> dict[int, FStructure]:
    """The noun that each relative clause in `f` describes, by the id of the
    clause. After *sino* "who" and *marami* "many" it is that word: *Marami ang
    ayaw ng gulay*."""
    nouns: dict[int, FStructure] = {}
    asked: dict[int, FStructure] = {}
    for node, _ in walk_fstructures(f):
        for clause in _relatives(node):
            nouns[clause.id] = node
        who = node.feats.get("SUBJ")
        if _counts_people(node) and isinstance(who, FStructure):
            asked |= {clause.id: node for clause in _relatives(who)}
    return nouns | asked


def _ang_phrase_can_want(
    clause: FStructure, described: dict[int, FStructure]
) -> bool:
    """Whether the *ang* phrase of `clause` is a person. In a relative
    clause, it is what the clause describes."""
    person = described.get(clause.id, clause.feats.get("SUBJ"))
    return isinstance(person, FStructure) and (
        _counts_people(person)
        or person.feats.get("PRED") != "PRO"
        and (_is_person(person) or _can_want(person, False))
    )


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
    * a noun before the linker is who should act, if a relative clause is
      possible: *Gusto ko ang batang tumakbo*, "the child who ran". Schachter
      & Otanes call the other reading less common (1972 p. 267);
    * the person met is the one who should act: *Gusto kong makasama si
      Maria*, "I want to be with Maria", can also mean "I want Maria to be
      able to come along". In the same way, *Nakakausap ng doktor si Maria*
      is first about whom the doctor talks to.
    """
    wanting = _wanting_words(lex_items)
    words = wanting | _modals(lex_items)
    meeting = _also_in_object_voice(lex_items)
    if not words and not meeting:
        return 0
    described = _described(f)
    count = 0
    for node, _ in walk_fstructures(f):
        count += "OBJ" in node.feats and node.feats.get("PRED") in meeting
        if (
            node.feats.get("ADJ_LEMMA") in words
            or node.feats.get("N_LEMMA") in words
        ):
            count += node.feats.get("PRED") == "ADJ <SUBJ>"
            count += any(
                isinstance(person, FStructure)
                and any(
                    "VOICE" in r.feats and _is_person(person)
                    or gf == "OBJ-AGENT" and "CLAUSE_TYPE" in r.feats
                    for r in _relatives(person)
                )
                for gf in ("SUBJ", "OBJ-AGENT", "POSS")
                for person in [node.feats.get(gf)]
            )
        if node.feats.get("ADJ_LEMMA") == "ayaw":
            wanter = node.feats.get("OBJ-AGENT")
            count += (
                isinstance(wanter, FStructure)
                and not _is_person(wanter)
                and not _can_want(wanter, False)
                and _ang_phrase_can_want(node, described)
            )
        action = node.feats.get("COMP")
        if isinstance(action, FStructure) and "REL-PRO" not in node.feats:
            actor = action.feats.get("REL-PRO")
            count += action.feats.get("PRED") in meeting
            count += (
                action.feats.get("ASPECT") == "PFV"
                and isinstance(actor, FStructure)
                and not _is_person(actor)
            )
            agent = action.feats.get("OBJ-AGENT")
            count += (
                isinstance(agent, FStructure)
                and not _is_person(agent)
                and not _can_want(agent, False)
            )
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
    wants_action = _action_frames(lex_items, "XCOMP", "PSYCH")
    wants_clause = _action_frames(lex_items, "COMP", "PSYCH", "MODAL")
    with_ng_phrase = _verbs_with_ng_phrase(lex_items)
    modals = _modals(lex_items)
    basic = _pfv_basic_forms(lex_items)
    ordering = _ordering_frames(lex_items)
    meeting = _also_in_object_voice(lex_items)
    described = _described(f)
    habits = _habit_nouns(lex_items)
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
            (
                node.feats.get("PRED") in wants_action
                # Ugaling kumain ng isda
                or node.feats.get("N_LEMMA") in habits
            )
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
        if (
            node.feats.get("ADJ_LEMMA") in wanting | modals
            or node.feats.get("N_LEMMA") in modals
        ):
            for gf in ("SUBJ", "OBJ-AGENT", "POSS"):
                # Gusto kong umalis ka, Gusto ko siyang tawagin
                person = node.feats.get(gf)
                if isinstance(person, FStructure) and (
                    _has_bare_relative(person)
                    or _is_pronoun(person) and _relatives(person)
                ):
                    reject("wanted-clause-read-as-relative",
                           "what is wanted is a clause, not a relative on a "
                           "person",
                           (*path, gf, "ADJ"))
            liked = node.feats.get("SUBJ")
            if (
                isinstance(liked, FStructure)
                and _is_pronoun(liked)
                and "POSS" in liked.feats
            ):
                reject("object-read-as-owner",
                       "the ng phrase is who likes or needs the person",
                       (*path, "SUBJ", "POSS"))
        person = node.feats.get("SUBJ")
        if (
            node.feats.get("PRED") in wants_clause
            and isinstance(person, FStructure)
            and _is_person(person)
            and any("VOICE" in r.feats for r in _relatives(person))
        ):
            # Kailangan mong magmumog ng tubig na may asin
            reject("wanted-clause-read-as-relative",
                   "the first clause is what is wanted, not a relative on the "
                   "person",
                   (*path, "SUBJ", "ADJ"))
        action = node.feats.get("COMP")
        if (
            node.feats.get("PRED") in wants_clause
            and "REL-PRO" not in node.feats
            and isinstance(action, FStructure)
            and action.feats.get("VOICE") == "AV"
        ):
            aspect = action.feats.get("ASPECT")
            if (
                aspect == "PFV" and action.feats.get("PRED") not in basic
                or "REL-PRO" in action.feats
                and aspect != "PFV"
                and action.feats.get("MOOD") != "SOC"
            ):
                reject("inflected-verb-read-as-wanted",
                       "what somebody should do has a basic verb form",
                       (*path, "COMP"))
        met = node.feats.get("OBJ")
        if (
            node.feats.get("PRED") in meeting
            and isinstance(met, FStructure)
            and _is_person(met)
        ):
            # Nakakausap ko si Maria
            reject("person-as-ng-object",
                   "a person can't be the ng object",
                   (*path, "OBJ"))
        people = ordering.get(str(node.feats.get("PRED")), ())
        if people:
            person = node.feats.get(people[0])
            for gf in ("SUBJ", "XCOMP"):
                # Pumayag ang batang nag-aaral, but not Pumayag siyang natulog
                action = node.feats.get(gf)
                if (
                    isinstance(action, FStructure)
                    and "REL-PRO" in action.feats
                    and _is_inflected(action, basic)
                    and isinstance(person, FStructure)
                    and not _is_person(person)
                ):
                    reject("inflected-verb-read-as-wanted",
                           "what somebody should do has a basic verb form",
                           (*path, gf))
            whom, agent = node.feats.get("SUBJ"), node.feats.get("OBJ-AGENT")
            if (
                isinstance(whom, FStructure)
                and isinstance(agent, FStructure)
                and "CASE" not in agent.feats
                and isinstance(owner := whom.feats.get("POSS"), FStructure)
                and not can_own(owner, whom)
            ):
                # Inutusan ako ng doktor
                reject("object-read-as-owner",
                       "the ng phrase is who forces, orders or avoids",
                       (*path, "SUBJ", "POSS"))
            for gf in people if "XCOMP" not in node.feats else ():
                # Pumayag si Mariang kumain
                person = node.feats.get(gf)
                if isinstance(person, FStructure) and any(
                    "VOICE" in r.feats
                    and (_is_person(person) or not _is_inflected(r, basic))
                    for r in _relatives(person)
                ):
                    reject("wanted-clause-read-as-relative",
                           "the clause is what somebody should do, not a "
                           "relative on the person",
                           (*path, gf, "ADJ"))
        wanted = None
        if node.feats.get("PRED") in preds:
            person_gf, wanted = "SUBJ", node.feats.get("OBJ")
            wanter = node.feats.get("SUBJ")
            if (
                isinstance(wanted, FStructure)
                and isinstance(wanter, FStructure)
                and wanter.feats.get("CASE") == "NOM"
                # May gusto si Juan ng isda
                and str(node.feats.get("PRED")).startswith("DISLIKE ")
                and (
                    _can_want(wanted, False)
                    or not _ang_phrase_can_want(node, described)
                )
            ):
                # Ayaw ng bata ang isda
                reject("object-read-as-wanter",
                       "the ang phrase is not who doesn't want it",
                       (*path, "SUBJ"))
        elif (
            node.feats.get("STATIVE_PRED") is True and "REL-PRO" in node.feats
        ):
            # ang gusto ni Maria. The same reading of a main clause
            # stays, but isn't ranked first: Gusto ni Maria na uminom ng
            # gamot si Juan.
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
            goal = node.feats.get("OBL-GOAL")
            if isinstance(goal, FStructure) and _has_bare_relative(goal):
                # Gusto ko iyong mag-aral: iyon, and not iyo
                reject("wanted-clause-read-as-relative",
                       "what is wanted is a clause, not a relative",
                       (*path, "OBL-GOAL", "ADJ"))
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


__all__ = ["check_wanting", "unlikely_wanting"]
