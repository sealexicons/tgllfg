# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Verbs of letting, telling, helping, inviting and expecting, before a second
verb whose actor is somebody else (#332).

References: Schachter & Otanes 1972 pp. 268 and 393-396 ("S&O"); Kroeger 1991
§2.4, chapters 4 and 6 ("K", with the example number).
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, word_at


def described(f: FStructure) -> bool:
    """Whether a relative clause describes the *ang* phrase or the actor."""
    return any(
        "ADJ" in sub(f, gf).feats for gf in ("SUBJ", "OBJ-AGENT") if gf in f.feats
    )


class TestWhoIsToldActs:
    """The *ang* phrase is who is let, told or helped, and acts."""

    @pytest.mark.parametrize(
        ("text", "pred", "teller", "told", "action", "actor"), [
            ("Hayaan mo siyang umalis.",
             "HAYA", "GEN", "NOM", "ALIS", "SUBJ"),
            ("Hinayaan ni Mary si Tom na umalis.",
             "HAYA", "mary", "tom", "ALIS", "SUBJ"),
            ("Hayaan mo akong gawin ito.",
             "HAYA", "GEN", "NOM", "MAKE", "OBJ-AGENT"),
            ("Pabayaan mo siyang umalis.",
             "BAYA", "GEN", "NOM", "ALIS", "SUBJ"),
            ("Tulutan mo siyang umalis.",
             "TULOT", "GEN", "NOM", "ALIS", "SUBJ"),
            ("Pinayagan ko siyang umalis.",
             "PAYAG", "GEN", "NOM", "ALIS", "SUBJ"),
            ("Pinayagan siyang gamitin ang libro.",
             "PAYAG", "PRO", "NOM", "GAMIT", "OBJ-AGENT"),
            ("Pinayuhan niya kaming umalis.",
             "PAYO", "GEN", "NOM", "ALIS", "SUBJ"),
            ("Pinayuhan niya kami na makinig sa aming mga magulang.",
             "PAYO", "GEN", "NOM", "KINIG", "SUBJ"),
            ("Tinulungan ko siyang buhatin ang mesa.",
             "TULONG", "GEN", "NOM", "BUHAT", "OBJ-AGENT"),
            ("Tinulungan ni Jenny si Lino na hanapin ang asawa niya.",
             "TULONG", "jenny", "lino", "HANAP", "OBJ-AGENT"),
            ("Binawalan ko si Mariang kumain.",  # K 4:35a
             "BAWAL", "GEN", "maria", "EAT", "SUBJ"),
            ("Inanyayahan ko ang dalagang tumikim nito.",  # S&O p. 396
             "ANYAYA", "GEN", "dalaga", "TIKIM", "SUBJ"),
            ("Inanyayahan ko ang dalagang tikman ito.",  # S&O p. 396
             "ANYAYA", "GEN", "dalaga", "TIKIM", "OBJ-AGENT"),
            ("Kinumbida ko ang dalagang tikman ito.",  # S&O p. 396
             "KUMBIDA", "GEN", "dalaga", "TIKIM", "OBJ-AGENT"),
            ("Inimbita niya akong kumain.",
             "IMBITA", "GEN", "NOM", "EAT", "SUBJ"),
            ("Niyaya niya akong kumain.",  # S&O p. 396
             "YAYA", "GEN", "NOM", "EAT", "SUBJ"),
            ("Hinimok ni Maria si Juang bilhin ang kotse.",  # K 4:53
             "HIMOK", "maria", "juan", "BUY", "OBJ-AGENT"),
            ("Pinakiusapan ko siyang umalis.",
             "USAP", "GEN", "NOM", "ALIS", "SUBJ"),
            ("Tinuruan niya akong magluto.",
             "TURO", "GEN", "NOM", "LUTO", "SUBJ"),
            ("Bata pa, turuan na siyang magsarili.",
             "TURO", "PRO", "NOM", "SARILI", "SUBJ"),
            ("Sinabihan ko si Pedro na umalis.",
             "SABI", "GEN", "pedro", "ALIS", "SUBJ"),
            ("Sinabihan ako ni Ana na umalis.",
             "SABI", "ana", "NOM", "ALIS", "SUBJ"),
        ]
    )
    def test_the_ang_phrase_acts(
        self, text: str, pred: str, teller: str, told: str, action: str,
        actor: str,
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT, XCOMP>"
        assert word_at(f, "OBJ-AGENT") == teller
        assert word_at(f, "SUBJ") == told
        assert str(sub(f, "XCOMP").feats["PRED"]).startswith(action + " ")
        assert sub(f, "XCOMP", actor).id == sub(f, "SUBJ").id

    @pytest.mark.parametrize(("text", "what"), [
        ("Kailan mo ako tuturuan ng Tagalog?", "tagalog"),
        ("Tinuruan ng guro ang bata ng Tagalog.", "tagalog"),
        ("Hiningan niya ako ng pera.", "pera"),
    ])
    def test_what_is_taught_or_asked_for(self, text: str, what: str) -> None:
        f = best(text)
        assert word_at(f, "OBJ-PATIENT") == what
        assert "POSS" not in sub(f, "SUBJ").feats

    def test_without_a_second_verb(self) -> None:
        for text in ("Hayaan mo siya.", "Pinayagan ko siya.",
                     "Tinulungan ko si Ana.", "Sinabihan ko si Ana."):
            f = best(text)
            assert "XCOMP" not in f.feats, text
            assert str(f.feats["PRED"]).endswith(" <SUBJ, OBJ-AGENT>"), text

    def test_a_clause_that_goes_on_describes_the_person(self) -> None:
        f = best("Tinulungan ko ang batang nag-aaral.")
        assert "XCOMP" not in f.feats
        assert sub(only(sub(f, "SUBJ"), "ADJ"), "SUBJ")

    def test_not_allowed_to_leave(self) -> None:
        f = best("Hindi ako pinayagan ng nanay kong umalis.")
        assert word_at(f, "OBJ-AGENT") == "nanay"
        assert word_at(f, "XCOMP", "SUBJ") == "NOM"

    @pytest.mark.parametrize("text", [
        "Sinabihan kitang lumabas ng kuwarto.", "Inutusan kitang umalis.",
        "Inaasahan kitang umalis.",
    ])
    def test_i_told_you(self, text: str) -> None:
        f = best(text)
        assert sub(f, "OBJ-AGENT").feats["PERS"] == "1"
        assert sub(f, "SUBJ").feats["PERS"] == "2"
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id

    def test_what_is_told_is_not_the_subject(self) -> None:
        """Not "Jackson is Tom, who listens"."""
        f = best("Sinabihan ni Ginoong Jackson si Tom na makinig.")
        assert word_at(f, "SUBJ") == "tom"
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id

    def test_told_not_to_leave(self) -> None:
        f = best("Sinabihan ko siyang huwag umalis.")
        assert sub(f, "XCOMP").feats["POLARITY"] == "NEG"
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id

    def test_somebody_else_leaves(self) -> None:
        f = best("Sinabihan ko si Pedro na umalis si Ana.")
        assert word_at(f, "SUBJ") == "pedro"
        assert word_at(f, "COMP", "SUBJ") == "ana"

    def test_what_was_said_is_no_order_to_somebody(self) -> None:
        """*Sabihin* has no *ang* phrase for who is told."""
        f = best("Sinabi niya na umalis si Ana.")
        assert word_at(f, "SUBJ", "SUBJ") == "ana"


class TestPersonAfterBothVerbs:
    @pytest.mark.parametrize(
        ("text", "teller", "told", "action", "actor"), [
            ("Hayaan mong bumili ng kendi ang bata.",  # S&O p. 394
             "GEN", "bata", "BUY", "SUBJ"),
            ("Hayaan mong gawin ito ni Tom.",
             "GEN", "tom", "MAKE", "OBJ-AGENT"),
            ("Hayaan mong umalis si Ana.", "GEN", "ana", "ALIS", "SUBJ"),
            ("Hintayin mong kumulo ang tubig.",  # S&O p. 394
             "GEN", "tubig", "KULO", "SUBJ"),
            ("Pinilit ng nanay na kumain ang bata.",
             "nanay", "bata", "EAT", "SUBJ"),
            ("Pinilit ng nars na inumin ni Marcela ang pampatulog.",
             "nars", "marcela", "INOM", "OBJ-AGENT"),
            ("Inutusang umalis si Maria.", "PRO", "maria", "ALIS", "SUBJ"),
            ("Inutusang bumili ng bigas ng Nanay si Maria.",  # K 6:62b
             "nanay", "maria", "BUY", "SUBJ"),
            ("Inutusang bumili ng bigas ni Ana si Maria.",
             "ana", "maria", "BUY", "SUBJ"),
        ]
    )
    def test_the_last_person_acts(
        self, text: str, teller: str, told: str, action: str, actor: str
    ) -> None:
        f = best(text)
        assert str(f.feats["PRED"]).endswith("<SUBJ, OBJ-AGENT, XCOMP>")
        assert word_at(f, "OBJ-AGENT") == teller
        assert word_at(f, "SUBJ") == told
        assert str(sub(f, "XCOMP").feats["PRED"]).startswith(action + " ")
        assert sub(f, "XCOMP", actor).id == sub(f, "SUBJ").id
        assert not described(f)

    def test_the_rice_is_not_the_mothers(self) -> None:
        f = best("Inutusang bumili ng bigas ng Nanay si Maria.")
        assert "POSS" not in sub(f, "XCOMP", "OBJ").feats

    def test_who_gave_the_order_or_who_is_called(self) -> None:
        """A doctor isn't eaten, but can be called."""
        f = best("Inutusan siyang kumain ng doktor.")
        assert word_at(f, "OBJ-AGENT") == "doktor"
        assert "OBJ" not in sub(f, "XCOMP").feats
        f = best("Inutusan siyang tumawag ng doktor.")
        assert word_at(f, "OBJ-AGENT") == "PRO"
        assert word_at(f, "XCOMP", "OBJ") == "doktor"

    def test_food_gives_no_orders(self) -> None:
        for f in readings("Inutusan siyang kumain ng isda."):
            assert word_at(f, "OBJ-AGENT") == "PRO"
        f = best("Inutusan siyang kumain ng isda ng doktor.")
        assert word_at(f, "XCOMP", "OBJ") == "isda"
        assert word_at(f, "OBJ-AGENT") == "doktor"


class TestDescriptionBeforeTheSecondVerb:
    @pytest.mark.parametrize("text", [
        "Pinilit ni Maria ang batang nag-aaral na matulog.",
        "Pinilit niya ang batang nag-aaral na matulog.",
        "Tinulungan niya ang batang nag-aaral na magluto.",
    ])
    def test_the_child_who_studies_acts(self, text: str) -> None:
        f = best(text)
        assert word_at(f, "SUBJ") == "bata"
        assert str(only(sub(f, "SUBJ"), "ADJ").feats["PRED"]).startswith("ARAL")
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id

    @pytest.mark.parametrize("text", [
        "Inutusan ko siya na kumain.", "Pinilit ko siya na kumain.",
        "Pinayagan ko siya na umalis.",
    ])
    def test_na_after_two_pronouns(self, text: str) -> None:
        f = best(text)
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id
        assert "ADJ" not in f.feats

    @pytest.mark.parametrize("text", [
        "Pinilit ko na siya.", "Inutusan na siya ng Nanay.",
        "Pinilit na niya ang batang nag-aaral.",
    ])
    def test_na_is_still_already(self, text: str) -> None:
        f = best(text)
        assert only(f, "ADJ").feats["ASPECT_PART"] == "ALREADY"


class TestLetItBe:
    @pytest.mark.parametrize("text", [
        "Hayaan mo.", "Hayaan mo na.", "Pabayaan mo na.",
    ])
    def test_what_is_let_be_is_not_said(self, text: str) -> None:
        f = best(text)
        assert word_at(f, "OBJ-AGENT") == "GEN"
        assert word_at(f, "SUBJ") == "PRO"

    def test_before_another_clause(self) -> None:
        f = best("Hayaan mo, lilipas din 'yon.")
        clauses = f.feats["CONJUNCTS"]
        assert isinstance(clauses, frozenset)
        assert {
            str(c.feats["PRED"]).split()[0]
            for c in clauses if isinstance(c, FStructure)
        } == {"HAYA", "LIPAS"}

    def test_the_child_should_do_it(self) -> None:
        f = best("Hayaan mong ang bata ang magtali ng sapatos niya.")
        assert word_at(f, "OBJ-AGENT") == "GEN"
        assert sub(f, "SUBJ").feats["PRED"] == "BE-NP <SUBJ>"
        assert word_at(f, "SUBJ", "PRED-NP") == "bata"
        assert only(sub(f, "SUBJ", "SUBJ"), "ADJ").feats["PRED"] == (
            "TALI <SUBJ, OBJ>"
        )

    def test_if_that_is_what_they_like(self) -> None:
        f = best("Hayaan na natin kung iyon ang hilig niya.")
        assert word_at(f, "OBJ-AGENT") == "GEN"
        assert word_at(f, "SUBJ") == "PRO"
        assert {
            m.feats.get("SUBORD_TYPE") for m in f.feats["ADJUNCT"]
        } == {"COND"}

    def test_examined_by_the_doctor(self) -> None:
        f = best("Hinimok ni Maria si Juang suriin ng bagong doktor.")  # K 4:49
        assert word_at(f, "XCOMP", "OBJ-AGENT") == "doktor"
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id


class TestDescriptionOrAction:
    """``ang batang bumagsak`` is the child who fell, but *bumagsak* is also
    the basic form. After *anyayahan* and its kind, Schachter & Otanes have a
    noun with what it should do (1972 p. 395, *ang dalagang tumikim nito*).
    After *matakot* and its kind they have none, and with *gusto* it is less
    common than a name or a pronoun (p. 267)."""

    @pytest.mark.parametrize(("text", "verb", "action_first"), [
        ("Tinulungan ko ang batang bumagsak.", "BAGSAK", True),
        ("Hinintay ko ang batang umalis.", "ALIS", True),
        ("Inimbita ko ang babaeng dumating kahapon.", "DATING", True),
        ("Nagtangka ang lalaking tumakas.", "TAKAS", True),
        ("Nagpasya ang babaeng umalis.", "ALIS", True),
        ("Nagsimula ang batang umiyak.", "IYAK", True),
        ("Natakot ang babaeng umiyak kagabi.", "IYAK", False),
        ("Nahiya ang batang umiyak.", "IYAK", False),
    ])
    def test_both(self, text: str, verb: str, action_first: bool) -> None:
        found = readings(text)
        assert ("XCOMP" in found[0].feats) is action_first
        [action] = [f for f in found if "XCOMP" in f.feats]
        assert str(sub(action, "XCOMP").feats["PRED"]).startswith(f"{verb} ")
        # Two with a time, which can also say when she cried
        descriptions = [f for f in found if "XCOMP" not in f.feats]
        assert descriptions
        for description in descriptions:
            assert str(
                only(sub(description, "SUBJ"), "ADJ").feats["PRED"]
            ).startswith(f"{verb} ")

    @pytest.mark.parametrize("text", [
        "Tinulungan ko siyang tumayo.", "Tinulungan ko si Anang tumayo.",
        "Pinilit ko ang batang kumain.", "Inutusan ko ang batang umalis.",
    ])
    def test_only_the_action(self, text: str) -> None:
        for f in readings(text):
            assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id
        assert readings(text)


@pytest.mark.parametrize(("text", "who"), [
    ("May inutusan si Ana na bumili ng tinapay.", "ana"),
    ("May inutusan ang nanay na bumili ng tinapay.", "nanay"),
])
def test_order_of_somebody(text: str, who: str) -> None:
    """The one who gives the order doesn't buy the bread."""
    [f] = readings(text)
    order = only(sub(f, "SUBJ"), "ADJ")
    assert word_at(order, "OBJ-AGENT") == who
    assert sub(order, "XCOMP", "SUBJ").id == sub(order, "SUBJ").id


def test_told_not_to_eat() -> None:
    [f] = readings("Sinabihan ko si Pedro na huwag kumain ng isda.")
    assert word_at(f, "SUBJ") == "pedro"
    assert sub(f, "XCOMP").feats["POLARITY"] == "NEG"
    assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id


class TestExpectedOrSaidOfSomebody:
    """Raising: the *ang* phrase belongs to the clause (K §2.4)."""

    @pytest.mark.parametrize(("text", "verb", "who", "whom", "action"), [
        ("Pinag-usapan si Marcos na malapit nang mamatay.",  # K 2:10
         "USAP", "PRO", "marcos", "PATAY"),
        ("Pinag-aakalaan si Fidel na makakagawa ng bahay.",  # like K 2:11
         "AKALA", "PRO", "fidel", "MAKE"),
        ("Pinag-iisipan si Ana na aalis.", "ISIP", "PRO", "ana", "ALIS"),
        ("Napagbintangan ang pangulong sinuhulan ng sindikato.",  # K 2:14
         "BINTANG", "PRO", "pangulo", "SUHOL"),
        ("Hindi ako inasahan ng Nanay na dumating ngayon.",  # K 2:15b
         "ASA", "nanay", "NOM", "DATING"),
        ("Inasahan siya ni Mariang mahalikan ng pangulo.",  # K 2:16b
         "ASA", "maria", "NOM", "HALIK"),
        ("Inasahan ko ang pambansang awit na awitin ni Linda.",  # K 2:17b
         "ASA", "GEN", "awit", "AWIT"),
        ("Inaasahan ko siyang umalis.", "ASA", "GEN", "NOM", "ALIS"),
    ])
    def test_the_ang_phrase_of_the_clause(
        self, text: str, verb: str, who: str, whom: str, action: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{verb} <OBJ-AGENT, XCOMP> SUBJ"
        assert word_at(f, "OBJ-AGENT") == who
        assert word_at(f, "SUBJ") == whom
        assert str(sub(f, "XCOMP").feats["PRED"]).startswith(action + " ")
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id
        assert not described(f)

    @pytest.mark.parametrize(("text", "actor"), [
        ("Inaasahan kong bumalik sa Oktubre.", "SUBJ"),
        ("Inaasahan ni Tom na makita ang libro.", "OBJ-AGENT"),
    ])
    def test_what_somebody_expects_to_do(self, text: str, actor: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "ASA <SUBJ, OBJ-AGENT>"
        assert sub(f, "SUBJ", actor).id == sub(f, "OBJ-AGENT").id

    def test_trouble_is_nobodys_act(self) -> None:
        """"I expected trouble", and not "I expected to get into trouble"."""
        assert readings("Inasahan kong magkakagulo.") == []

    def test_a_noun_or_adjective(self) -> None:
        f = best("Pinag-iisipan si Ana na mabuting guro.")  # K 2:12
        assert f.feats["PRED"] == "ISIP <OBJ-AGENT, XCOMP> SUBJ"
        assert sub(f, "XCOMP").feats["N_LEMMA"] == "guro"
        assert only(sub(f, "XCOMP"), "ADJ-MOD").feats["LEMMA"] == "buti"
        assert "ADJ-MOD" not in sub(f, "SUBJ").feats
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id
        f = best("Pinag-uusapan si Ana na maganda.")
        assert sub(f, "XCOMP").feats["ADJ_LEMMA"] == "ganda"
        assert sub(f, "XCOMP", "SUBJ").id == sub(f, "SUBJ").id

    def test_the_whole_clause(self) -> None:
        """Without raising, the clause is the subject (K 2:16c, 17a)."""
        for text, person, actor in (
            ("Inasahan ko na awitin ni Linda ang pambansang awit.",
             "GEN", "linda"),
            ("Inasahan ni Lindang mahalikan siya ng pangulo.",
             "linda", "pangulo"),
        ):
            f = best(text)
            assert f.feats["PRED"] == "ASA <SUBJ, OBJ-AGENT>"
            assert word_at(f, "OBJ-AGENT") == person
            assert word_at(f, "SUBJ", "OBJ-AGENT") == actor

    def test_what_is_only_talked_about(self) -> None:
        for text in ("Pinag-usapan nila si Marcos.",
                     "Pinag-usapan nila ang batang umalis."):
            f = best(text)
            assert f.feats["PRED"] == "USAP <SUBJ, OBJ-AGENT>", text


class TestMayInutusan:
    def test_somebody_was_told(self) -> None:
        f = best("May inutusan akong bumili ng tinapay.")
        assert f.feats["CLAUSE_TYPE"] == "EXISTENTIAL"
        assert f.feats["HAVE"] is True
        assert word_at(f, "SUBJ", "POSSESSOR") == "NOM"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert word_at(clause, "OBJ-AGENT") == "NOM"
        assert str(sub(clause, "XCOMP").feats["PRED"]).startswith("BUY")
        assert sub(clause, "XCOMP", "SUBJ").id == sub(clause, "SUBJ").id

    @pytest.mark.parametrize("text", [
        "May inutusan ako.", "May hinihintay ka ba?",
    ])
    def test_without_a_second_verb(self, text: str) -> None:
        [f] = readings(text)
        assert "XCOMP" not in str(sub(f, "SUBJ").feats["V_PRED"])

    @pytest.mark.parametrize("text", [
        "May sinubukan akong gawin.", "Mayroon akong sinubukang gawin.",
        "Wala akong sinubukang gawin.",
    ])
    def test_something_was_tried(self, text: str) -> None:
        f = best(text)
        assert word_at(f, "SUBJ", "POSSESSOR") == "NOM"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "SUBOK <SUBJ, OBJ-AGENT>"
        assert sub(clause, "SUBJ", "OBJ-AGENT").id == sub(clause, "OBJ-AGENT").id
        assert sub(clause, "SUBJ", "SUBJ").id == sub(clause, "REL-PRO").id

    def test_nobody_was_told(self) -> None:
        f = best("Wala akong inutusang bumili ng tinapay.")
        assert f.feats["POLARITY"] == "NEG"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert word_at(clause, "OBJ-AGENT") == "NOM"
        assert sub(clause, "XCOMP", "SUBJ").id == sub(clause, "SUBJ").id
