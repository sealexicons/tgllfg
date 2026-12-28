# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Verbs of trying, planning, fearing and being glad, before a second verb
whose actor is the same person (#332).

References: Schachter & Otanes 1972 pp. 157-159 and 391-392 ("S&O"); Kroeger
1991 chapters 4 and 6 ("K", with the example number); Tatoeba ("T").
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.fstruct.checks import walk_fstructures

from .fstructures import (
    best, only, readings, sub, subordinate_clause, word_at,
)


def shares_actor(f: FStructure, person: str, clause: str, actor: str) -> bool:
    """Whether `person` of `f` is also `actor` in its `clause`."""
    return sub(f, person).id == sub(f, clause, actor).id


def described_people(f: FStructure) -> list[str]:
    """The people that a relative clause describes."""
    return [
        ".".join(path) for node, path in walk_fstructures(f)
        if path and path[-1] in ("SUBJ", "OBJ-AGENT") and "ADJ" in node.feats
    ]


class TestWhatIsTriedIsTheSubject:
    """Outside the actor voice, the clause is the subject, as in *Binalak ko
    ang gawain*, and the *ng* phrase acts in both clauses."""

    @pytest.mark.parametrize(("text", "pred", "person", "action", "actor"), [
        ("Naisip ni Ana na umuwi.", "ISIP", "ana", "UWI", "SUBJ"),
        ("Inisip ni Raffy na pumunta sa Dubai.", "ISIP", "raffy", "PUNTA", "SUBJ"),
        ("Naisip niyang bumili ng tinapay.", "ISIP", "GEN", "BUY", "SUBJ"),
        ("Sinubukan niyang umalis.", "SUBOK", "GEN", "ALIS", "SUBJ"),
        ("Sinubukan ni Juan na basahin ang libro.",
         "SUBOK", "juan", "READ", "OBJ-AGENT"),
        ("Binalak niyang umalis.", "BALAK", "GEN", "ALIS", "SUBJ"),
        ("Binalak ni Mariang bisitahin ang kapatid niya.",  # K 6:57a
         "BALAK", "maria", "BISITA", "OBJ-AGENT"),
        ("Tinangka niyang tumakas.", "TANGKA", "GEN", "TAKAS", "SUBJ"),  # T
        ("Sinikap niyang suntukin ang amo.",  # K 4:37a
         "SIKAP", "GEN", "SUNTOK", "OBJ-AGENT"),
        ("Nakalimutan kong kumain.", "LIMOT", "GEN", "EAT", "SUBJ"),
        ("Nakalimutan niyang isara ang pinto.",
         "LIMOT", "GEN", "SARA", "OBJ-AGENT"),
        ("Ikinagagalak kong makilala ka.",  # T
         "GALAK", "GEN", "KILALA", "OBJ-AGENT"),
        ("Ikinalulungkot kong umalis.", "LUNGKOT", "GEN", "ALIS", "SUBJ"),
        ("Sinimulan niyang basahin ang libro.",
         "SIMULA", "GEN", "READ", "OBJ-AGENT"),
    ])
    def test_the_clause_is_the_subject(
        self, text: str, pred: str, person: str, action: str, actor: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT>"
        assert word_at(f, "OBJ-AGENT") == person
        assert str(sub(f, "SUBJ").feats["PRED"]).startswith(f"{action} <")
        assert shares_actor(f, "OBJ-AGENT", "SUBJ", actor)
        assert described_people(f) == []

    @pytest.mark.parametrize(("text", "actor"), [
        ("Binalak bisitahin ni Maria ang kapatid niya.",  # K 6:57b
         "OBJ-AGENT"),
        ("Sinubukang umalis si Tomas.", "SUBJ"),
        ("Sinubukang basahin ng bata ang libro.", "OBJ-AGENT"),
    ])
    def test_the_person_after_the_second_verb(
        self, text: str, actor: str
    ) -> None:
        f = best(text)
        assert "CASE" in sub(f, "OBJ-AGENT").feats
        assert shares_actor(f, "OBJ-AGENT", "SUBJ", actor)

    @pytest.mark.parametrize(("text", "whom"), [
        ("Sinubukan niya akong hulihin.", "NOM"),
        ("Binalak ko siyang bisitahin.", "NOM"),  # K 6:57c
        ("Sinubukan ka niyang hulihin.", "NOM"),
        ("Tinangka nila akong bigyan ng pera.", "NOM"),
    ])
    def test_the_pronoun_of_the_second_verb_comes_first(
        self, text: str, whom: str
    ) -> None:
        f = best(text)
        assert word_at(f, "OBJ-AGENT") == "GEN"
        assert word_at(f, "SUBJ", "SUBJ") == whom
        assert shares_actor(f, "OBJ-AGENT", "SUBJ", "OBJ-AGENT")

    def test_kita_is_both(self) -> None:
        f = best("Ikinagagalak kitang makilala.")  # T
        assert sub(f, "OBJ-AGENT").feats["PERS"] == "1"
        assert sub(f, "SUBJ", "SUBJ").feats["PERS"] == "2"
        assert shares_actor(f, "OBJ-AGENT", "SUBJ", "OBJ-AGENT")

    def test_somebody_else_acts(self) -> None:
        f = best("Naisip ni Ana na umuwi si Ben.")
        assert word_at(f, "OBJ-AGENT") == "ana"
        assert word_at(f, "SUBJ", "SUBJ") == "ben"
        f = best("Binalak niyang bigyan ni Ben ng pera ang nanay.")  # K 4:40b
        assert word_at(f, "OBJ-AGENT") == "GEN"
        assert word_at(f, "SUBJ", "OBJ-AGENT") == "ben"
        assert word_at(f, "SUBJ", "SUBJ") == "nanay"

    @pytest.mark.parametrize("text", [
        "Sinikap niyang suntukin ni Linda ang amo.",  # K 4:37b
    ])
    def test_nobody_else_can_act_after_some_verbs(self, text: str) -> None:
        for f in readings(text):
            assert "CASE" not in sub(f, "SUBJ").feats.get("OBJ-AGENT", f).feats


class TestWhoTriesIsTheSubject:
    """In actor voice the *ang* phrase acts in both clauses."""

    @pytest.mark.parametrize(("text", "pred", "person", "action", "actor"), [
        ("Nagbalak akong umalis.", "BALAK", "NOM", "ALIS", "SUBJ"),  # S&O 158
        ("Nagbalak si Mariang bisitahin ang kapatid niya.",  # K 6:60a
         "BALAK", "maria", "BISITA", "OBJ-AGENT"),
        ("Nagsikap si Luz na hiramin ang pera.",  # K 6:59a
         "SIKAP", "luz", "HIRAM", "OBJ-AGENT"),
        ("Nag-atubili si Mariang hiramin ang pera.",  # K 4:39a
         "ATUBILI", "maria", "HIRAM", "OBJ-AGENT"),
        ("Nagtangka siyang tumakas.", "TANGKA", "NOM", "TAKAS", "SUBJ"),  # T
        ("Sumubok siyang umalis.", "SUBOK", "NOM", "ALIS", "SUBJ"),
        ("Nag-isip siyang umalis.", "ISIP", "NOM", "ALIS", "SUBJ"),
        ("Nagpasya akong sabihin sa kanya ang balita.",
         "PASYA", "NOM", "SABI", "OBJ-AGENT"),
        ("Natutuwa akong makilala ka.",  # T
         "TUWA", "NOM", "KILALA", "OBJ-AGENT"),
        ("Natatakot akong umalis.", "TAKOT", "NOM", "ALIS", "SUBJ"),
        ("Nangingimi silang hingan ng tulong si G. Perez.",  # S&O 392
         "KIMI", "NOM", "HINGI", "OBJ-AGENT"),
        ("Nahihiya siyang magsalita.", "HIYA", "NOM", "SALITA", "SUBJ"),
        ("Natukso si Mariang bilhin ang libro.",  # S&O 391
         "TUKSO", "maria", "BUY", "OBJ-AGENT"),
        ("Nagsimula siyang kumain.", "SIMULA", "NOM", "EAT", "SUBJ"),
        ("Tumigil siyang kumain.", "TIGIL", "NOM", "EAT", "SUBJ"),
    ])
    def test_the_clause_is_the_xcomp(
        self, text: str, pred: str, person: str, action: str, actor: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, XCOMP>"
        assert word_at(f, "SUBJ") == person
        assert str(sub(f, "XCOMP").feats["PRED"]).startswith(f"{action} <")
        assert shares_actor(f, "SUBJ", "XCOMP", actor)
        assert described_people(f) == []

    @pytest.mark.parametrize(("text", "actor"), [
        ("Natuksong bumili ng kotse si Manuel.", "SUBJ"),  # S&O 391
        ("Pumayag bang sumama si Lisa sa sayawan?", "SUBJ"),
        # S&O 391 don't have this order with such a verb
        ("Nagbalak bisitahin ni Maria ang kapatid niya.",  # K 6:60b
         "OBJ-AGENT"),
        ("Nahihiyang kumain ang asawa ni Juan.", "SUBJ"),
        ("Nagsimula nang umiyak ang bata.", "SUBJ"),
    ])
    def test_the_person_after_the_second_verb(
        self, text: str, actor: str
    ) -> None:
        f = best(text)
        assert "CASE" in sub(f, "SUBJ").feats
        assert shares_actor(f, "SUBJ", "XCOMP", actor)

    @pytest.mark.parametrize(("text", "agent"), [
        ("Natatakot si Pedrong tanungin ng pulis.", "pulis"),  # K 4:51
        ("Pumayag siyang tulungan ni Ana.", "ana"),
    ])
    def test_what_would_happen_to_the_person(
        self, text: str, agent: str
    ) -> None:
        f = best(text)
        assert shares_actor(f, "SUBJ", "XCOMP", "SUBJ")
        assert word_at(f, "XCOMP", "OBJ-AGENT") == agent

    @pytest.mark.parametrize(("text", "pred", "actor"), [
        ("Pumayag siyang umalis si Juan.", "AGREE", "juan"),  # K 4.5.1
        ("Natutuwa akong umalis si Ana.", "TUWA", "ana"),
        ("Natutuwa akong nandoon si Tom.", "TUWA", "tom"),  # T
        ("Nag-atubili si Mariang hiramin ni Ben ang pera.",  # K 4:39b
         "ATUBILI", "ben"),
    ])
    def test_somebody_else_acts(self, text: str, pred: str, actor: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, COMP>"
        gf = "OBJ-AGENT" if "OBJ-AGENT" in sub(f, "COMP").feats else "SUBJ"
        assert word_at(f, "COMP", gf) == actor

    @pytest.mark.parametrize("text", [
        "Nagsikap siyang umalis si Juan.", "Umiwas siyang umalis si Juan.",
    ])
    def test_nobody_else_can_act_after_some_verbs(self, text: str) -> None:
        assert readings(text) == []


class TestAfterAnotherSuchWord:
    @pytest.mark.parametrize(("text", "gf"), [
        ("Gusto kong subukang umalis.", "OBJ-AGENT"),
        ("Dapat mong subukang magtrabaho.", "OBJ-AGENT"),
        ("Gusto kong magsimulang magtrabaho.", "SUBJ"),
    ])
    def test_the_same_person_acts(self, text: str, gf: str) -> None:
        f = best(text)
        assert shares_actor(f, "SUBJ", "XCOMP", gf)
        clause = "SUBJ" if gf == "OBJ-AGENT" else "XCOMP"
        assert shares_actor(f, "SUBJ", "XCOMP", clause) is False
        assert sub(f, "SUBJ").id == sub(f, "XCOMP", clause, "SUBJ").id


class TestQuestions:
    """What is asked about belongs to the second verb. This is possible if the
    clause is the subject (K ch. 7)."""

    @pytest.mark.parametrize(("text", "pred", "person", "action"), [
        ("Ano ang aabangang panoorin ni Ana?", "ABANG", "ana", "NOOD"),
        ("Ano ang binabalak mong gawin?", "BALAK", "GEN", "MAKE"),
        ("Ano ang sinubukan ni Ben na gawin?", "SUBOK", "ben", "MAKE"),
        ("Ano ang iniiwasan mong gawin?", "AVOID", "GEN", "MAKE"),
        ("Ano ang nakalimutan mong bilhin?", "LIMOT", "GEN", "BUY"),
    ])
    def test_after_a_verb(
        self, text: str, pred: str, person: str, action: str
    ) -> None:
        clause = only(sub(best(text), "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT>"
        assert word_at(clause, "OBJ-AGENT") == person
        assert str(sub(clause, "SUBJ").feats["PRED"]).startswith(f"{action} <")
        assert sub(clause, "REL-PRO").id == sub(clause, "SUBJ", "SUBJ").id
        assert shares_actor(clause, "OBJ-AGENT", "SUBJ", "OBJ-AGENT")

    @pytest.mark.parametrize(("text", "person"), [
        ("Ano ang balak gawin ni Belen?", "belen"),
        ("Ano ang balak mong gawin?", "GEN"),  # T
        ("Ano ang balak ni Belen na gawin?", "belen"),
    ])
    def test_after_balak(self, text: str, person: str) -> None:
        clause = only(sub(best(text), "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "BE-N <SUBJ, XCOMP>"
        assert clause.feats["N_LEMMA"] == "balak"
        assert word_at(clause, "SUBJ") == person
        assert sub(clause, "REL-PRO").id == sub(clause, "XCOMP", "SUBJ").id
        assert shares_actor(clause, "SUBJ", "XCOMP", "OBJ-AGENT")

    @pytest.mark.parametrize("text", [
        "Balak ni Ana na umalis si Ben.",
        "Balak ni Ana na bumili si Ben ng kotse.",
    ])
    def test_nobody_is_a_plan(self, text: str) -> None:
        assert readings(text) == []

    def test_with_a_noun(self) -> None:
        f = best("Maganda ang librong sinubukan kong basahin.")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert sub(clause, "REL-PRO").id == sub(clause, "SUBJ", "SUBJ").id
        f = best("Sino ang nagtangkang tumakas?")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert sub(clause, "REL-PRO").id == sub(clause, "XCOMP", "SUBJ").id


class TestPlans:
    """The one who has the plan carries it out."""

    @pytest.mark.parametrize(("text", "noun", "person"), [
        ("Wala akong balak na umalis.", "SUBJ", "POSSESSOR"),  # T
        ("May balak akong umalis.", "SUBJ", "POSSESSOR"),  # T
        ("May plano si Ana na umalis.", "SUBJ", "POSSESSOR"),
        ("Wala akong planong umalis.", "SUBJ", "POSSESSOR"),
        ("Maganda ang balak niyang umalis.", "SUBJ", "POSS"),
    ])
    def test_a_noun_and_its_clause(
        self, text: str, noun: str, person: str
    ) -> None:
        plan = sub(best(text), noun)
        assert plan.feats["LEMMA"] in ("balak", "plano")
        assert shares_actor(plan, person, "XCOMP", "SUBJ")
        assert sub(plan, "XCOMP").feats["PRED"] == "ALIS <SUBJ>"
        assert "ADJ" not in plan.feats
        assert "ADJ" not in sub(plan, person).feats


class TestOtherUses:
    @pytest.mark.parametrize(("text", "pred"), [
        ("Sinubukan ko ang kotse.", "SUBOK <SUBJ, OBJ-AGENT>"),
        ("Binalak niya ang gawain.", "BALAK <SUBJ, OBJ-AGENT>"),
        ("Nagbalak ako ng gawain.", "BALAK <SUBJ, OBJ>"),  # S&O 158
        ("Natatakot siya sa tubig.", "TAKOT <SUBJ>"),
        ("Natutuwa na siya.", "TUWA <SUBJ>"),
        ("Tumigil ang ulan.", "TIGIL <SUBJ>"),
        ("Naisip ko si Tom.", "ISIP <SUBJ, OBJ-AGENT>"),  # T
    ])
    def test_without_a_second_verb(self, text: str, pred: str) -> None:
        assert best(text).feats["PRED"] == pred

    def test_an_inflected_verb_describes_the_noun(self) -> None:
        f = best("Natatakot ang batang umiiyak.")
        assert f.feats["PRED"] == "TAKOT <SUBJ>"
        assert only(sub(f, "SUBJ"), "ADJ").feats["PRED"] == "IYAK <SUBJ>"

    def test_without_a_linker_after_dahil(self) -> None:
        f = best("Umalis si Ana dahil natatakot magkamali.")
        fear = only(f, "ADJUNCT")
        assert fear.feats["PRED"] == "TAKOT <SUBJ, XCOMP>"
        assert sub(f, "SUBJ").id == sub(fear, "XCOMP", "SUBJ").id

    def test_what_is_made_for_whom(self) -> None:
        f = best("Nag-atubili siyang ipagpagawa kay Rosa ng damit ang bata.")
        action = sub(f, "XCOMP")  # S&O 392
        assert word_at(action, "OBJ-PATIENT") == "damit"
        assert word_at(action, "SUBJ") == "bata"
        assert word_at(only(action, "ADJUNCT")) == "rosa"

    def test_nang_joins_the_same_verb_only(self) -> None:
        f = best("Kumain nang kumain ang bata.")
        assert f.feats["INTENSIFIER"] is True
        assert readings("Kumain nang umiyak ang bata.") == []

    def test_a_state_is_not_an_ability(self) -> None:
        assert best("Maisip na siya.").feats["PRED"] == "ADJ <SUBJ>"


@pytest.mark.parametrize(("text", "kind"), [
    ("Sinubukan ni Ana na umalis para kumain.", "PURP"),
    ("Naisip ni Ana na umalis bago kumain.", "TEMP_BEFORE"),
    ("Binalak ni Ana na umalis pagkatapos kumain.", "TEMP_AFTER"),
    ("Sinubukan ni Ana na umalis para bumili ng isda.", "PURP"),
])
def test_the_same_person_acts_three_times(text: str, kind: str) -> None:
    """What is tried is an action, so only Ana can eat."""
    f = best(text)
    clause = subordinate_clause(f)
    assert clause.feats["SUBORD_TYPE"] == kind
    ana = sub(f, "OBJ-AGENT")
    assert ana.feats["LEMMA"] == "ana"
    assert sub(clause, "SUBJ").id == sub(f, "SUBJ", "SUBJ").id == ana.id


def test_the_car_may_have_left() -> None:
    assert readings("Hinugasan niya ang kotse bago umalis.") == []
