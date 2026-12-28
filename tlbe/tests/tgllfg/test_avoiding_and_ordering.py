# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""*Iwas* before a verb, *pilit*, *utos* and *payag* without a second verb, and
the voice of *makausap*, *makilala* and *makasama* (#330).

References: Schachter & Otanes 1972 p. 272 ("S&O"); Ramos & Bautista 1986
("R&B"); Kroeger 1991 ("K"), whose example numbers follow the chapter.
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.morph import analyze_tokens
from tgllfg.text import tokenize

from .fstructures import best, only, readings, sub, word_at


class TestAvoiding:
    """The one who avoids it is the one who would act, in every voice of both
    verbs (K 2:35)."""

    @pytest.mark.parametrize(("text", "person", "actor"), [
        ("Umiwas akong tumingin kay Lorna.", "NOM", "SUBJ"),  # K 2:35a
        ("Umiwas akong tingnan si Lorna.", "NOM", "OBJ-AGENT"),  # K 2:35b
        ("Umiwas akong kumain.", "NOM", "SUBJ"),
        ("Umiwas si Mariang kumain ng isda.", "maria", "SUBJ"),
        ("Umiiwas ang doktor na kumain ng karne.", "doktor", "SUBJ"),
    ])
    def test_actor_voice(self, text: str, person: str, actor: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "AVOID <SUBJ, XCOMP>"
        assert word_at(f, "SUBJ") == person
        assert sub(f, "SUBJ").id == sub(f, "XCOMP", actor).id

    @pytest.mark.parametrize(("text", "person", "actor"), [
        ("Iniwasan kong tumingin kay Lorna.", "GEN", "SUBJ"),  # K 2:35c
        ("Iniwasan kong tingnan si Lorna.", "GEN", "OBJ-AGENT"),  # K 2:35d
        ("Iniwasan kong kumain.", "GEN", "SUBJ"),
        ("Iniwasan ni Mariang kumain ng isda.", "maria", "SUBJ"),
        ("Iniiwasan ng doktor na kumain ng karne.", "doktor", "SUBJ"),
        ("Iwasan mong buksan ang bintana.", "GEN", "OBJ-AGENT"),
    ])
    def test_what_is_avoided_is_the_subject(
        self, text: str, person: str, actor: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == "AVOID <SUBJ, OBJ-AGENT>"
        assert word_at(f, "OBJ-AGENT") == person
        assert sub(f, "OBJ-AGENT").id == sub(f, "SUBJ", actor).id

    @pytest.mark.parametrize("text", [
        "Umiwas akong kumain.", "Umiwas si Mariang kumain.",
        "Iniwasan kong kumain.", "Iniwasan ni Mariang kumain.",
    ])
    def test_the_second_verb_does_not_describe_the_person(
        self, text: str
    ) -> None:
        for f in readings(text):
            for gf in ("SUBJ", "OBJ-AGENT"):
                if gf in f.feats:
                    assert "ADJ" not in sub(f, gf).feats

    def test_after_another_such_word(self) -> None:
        f = best("Gusto kong umiwas na kumain ng karne.")
        assert f.feats["PRED"] == "WANT <SUBJ, XCOMP>"
        assert f.feats["SUBJ"] == sub(f, "XCOMP", "XCOMP").feats["SUBJ"]
        f = best("Dapat kong iwasang kumain ng karne.")
        assert sub(f, "SUBJ").id == sub(f, "XCOMP", "OBJ-AGENT").id
        assert sub(f, "SUBJ").id == sub(f, "XCOMP", "SUBJ", "SUBJ").id

    @pytest.mark.parametrize(("text", "pred"), [
        ("Umiwas si Maria.", "AVOID <SUBJ>"),
        ("Umiiwas siya sa alak.", "AVOID <SUBJ>"),
        ("Bakit tayo iniiwasan ni Alex?", "AVOID <SUBJ, OBJ-AGENT>"),
        ("Iniwasan ni Maria ang bata.", "AVOID <SUBJ, OBJ-AGENT>"),
        ("Iwasan ang paninigaw.", "AVOID <SUBJ, OBJ-AGENT>"),
    ])
    def test_without_a_second_verb(self, text: str, pred: str) -> None:
        assert best(text).feats["PRED"] == pred


class TestWithoutASecondVerb:
    @pytest.mark.parametrize(("text", "pred", "who", "whom"), [
        ("Pinilit ni Maria ang bata.", "FORCE", "maria", "bata"),
        ("Pinilit niya ako.", "FORCE", "GEN", "NOM"),
        ("Napilit ba siya ni B?", "FORCE", "b", "NOM"),
        ("Inutusan ni Mario si Dindo.", "ORDER", "mario", "dindo"),
        ("Inutusan ng tiya niya ang pamangking babae.",
         "ORDER", "tita", "pamangkin"),
        ("Inuutusan ka na.", "ORDER", "PRO", "NOM"),
        ("Napilitan si Tom.", "FORCE", "PRO", "tom"),
    ])
    def test_forcing_and_ordering(
        self, text: str, pred: str, who: str, whom: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT>"
        assert word_at(f, "OBJ-AGENT") == who
        assert word_at(f, "SUBJ") == whom

    @pytest.mark.parametrize(("text", "person"), [
        ("Pumayag ba si Ed?", "ed"),
        ("Pumayag si Ed sa plano.", "ed"),
        ("Pumapayag ka ba?", "NOM"),
        ("Hindi ako papayag.", "NOM"),
    ])
    def test_agreeing(self, text: str, person: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "AGREE <SUBJ>"
        assert word_at(f, "SUBJ") == person

    @pytest.mark.parametrize("text", [
        "Inutusan ako ng doktor.", "Napilit ba siya ni B?",
        "Inutusan ako ng doktor na manatili sa bahay.",
        "Inutusan ako ng doktor na uminom ng gamot.",
        "Pinilit siya ni Maria na kumain ng isda.",
    ])
    def test_nobody_owns_the_person(self, text: str) -> None:
        # not "the doctor's me was ordered"
        for f in readings(text):
            assert "POSS" not in sub(f, "SUBJ").feats
            assert word_at(f, "OBJ-AGENT") != "PRO"

    @pytest.mark.parametrize(("text", "pred"), [
        ("Sino ang inutusan ni Maria?", "ORDER <SUBJ, OBJ-AGENT>"),
        ("Sino ang pumayag?", "AGREE <SUBJ>"),
        ("Umalis ang batang pinilit ni Maria.", "FORCE <SUBJ, OBJ-AGENT>"),
    ])
    def test_as_a_description(self, text: str, pred: str) -> None:
        clause = only(sub(best(text), "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == pred
        assert sub(clause, "SUBJ").id == sub(clause, "REL-PRO").id

    @pytest.mark.parametrize(("text", "agent"), [
        ("Hindi siya kayang utusan ni Pedro.", "pedro"),  # K 6:32a
        ("Hindi kaya ni Pedrong utusan siya.", "pedro"),  # K 6:32c
        ("Hindi siya dapat utusan ni Pedro.", "pedro"),  # K 6:49
        ("Maaari mo siyang utusan.", "GEN"),  # K 6:51a
        ("Dapat mo siyang utusan.", "GEN"),
        ("Hindi mo ako puwedeng utusan.", "GEN"),
    ])
    def test_after_a_modal(self, text: str, agent: str) -> None:
        f = best(text)
        action = sub(f, "XCOMP")
        assert action.feats["PRED"] == "ORDER <SUBJ, OBJ-AGENT>"
        assert word_at(action, "OBJ-AGENT") == agent
        assert word_at(action, "SUBJ") == "NOM"


class TestAlready:
    """*Na* is "already" if no clause follows, and otherwise can be the
    linker."""

    @pytest.mark.parametrize(("text", "pred"), [
        ("Inuutusan ka na.", "ORDER <SUBJ, OBJ-AGENT>"),
        ("Pumayag na si Ed.", "AGREE <SUBJ>"),
        ("Inutusan na ni Maria ang bata.", "ORDER <SUBJ, OBJ-AGENT>"),
        ("Inutusan ko na ang bata.", "ORDER <SUBJ, OBJ-AGENT>"),
        ("Iniwasan ko na si Maria.", "AVOID <SUBJ, OBJ-AGENT>"),
        ("Pumayag na siyang kumain.", "AGREE <SUBJ, XCOMP>"),
        ("Gusto na ni Maria ng isda.", "WANT <SUBJ, OBJ>"),
        ("Gusto mo na bang kumain?", "WANT <SUBJ, XCOMP>"),
        ("Gusto mo na ba ng kape?", "WANT <SUBJ, OBJ>"),
        ("Gusto ko na rin ng kape.", "WANT <SUBJ, OBJ>"),
        ("Pumayag ka na ba?", "AGREE <SUBJ>"),
        ("Inutusan ka na ba niya?", "ORDER <SUBJ, OBJ-AGENT>"),
        ("Dapat mo na siya tawagin.", "DAPAT <SUBJ, XCOMP>"),
    ])
    def test_already(self, text: str, pred: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == pred
        particles = f.feats["ADJ"]
        assert isinstance(particles, frozenset)
        assert "ALREADY" in {
            p.feats.get("ASPECT_PART")
            for p in particles if isinstance(p, FStructure)
        }

    @pytest.mark.parametrize("text", [
        "Kailangan mo na raw umuwi.", "Gusto ko na rin umuwi.",
        "Puwede mo na siya tawagin.",
    ])
    def test_no_other_linker(self, text: str) -> None:
        assert str(best(text).feats["PRED"]).endswith("<SUBJ, XCOMP>")

    def test_linker(self) -> None:
        f = best("Pumayag siya na kumain.")
        assert f.feats["PRED"] == "AGREE <SUBJ, XCOMP>"
        assert "ADJ" not in f.feats

    def test_nang_does_not_describe_the_person(self) -> None:
        # "when I sent him", and not "he, whom I sent"
        assert readings("Umirap siya nang utusan ko.") == []


class TestWithASecondVerb:
    """The clause after these verbs is what somebody should do, and doesn't
    describe the person."""

    @pytest.mark.parametrize(("text", "pred"), [
        ("Pinilit ni Maria ang batang kumain.",
         "FORCE <SUBJ, OBJ-AGENT, XCOMP>"),
        ("Inutusan ni Maria ang batang kumain.",
         "ORDER <SUBJ, OBJ-AGENT, XCOMP>"),
        ("Inutusan niya akong kumain.", "ORDER <SUBJ, OBJ-AGENT, XCOMP>"),
        ("Pumayag si Mariang kumain.", "AGREE <SUBJ, XCOMP>"),
        ("Pumayag ang batang kumain.", "AGREE <SUBJ, XCOMP>"),
        ("Pumayag ang batang maglinis ng bahay.", "AGREE <SUBJ, XCOMP>"),
        ("Papayag ba si Litang sumama sa iyo?", "AGREE <SUBJ, XCOMP>"),
    ])
    def test_no_second_reading(self, text: str, pred: str) -> None:
        assert {str(f.feats["PRED"]) for f in readings(text)} == {pred}

    @pytest.mark.parametrize(("text", "pred", "person", "actor"), [
        ("Napilitan si Mariang hiramin ang pera sa bangko.",
         "FORCE", "maria", "OBJ-AGENT"),  # K 4:36a
        ("Napilitan akong manghiram ng pera sa bangko.",
         "FORCE", "NOM", "SUBJ"),
        ("Napilitan si Manuel na umalis.", "FORCE", "manuel", "SUBJ"),
        ("Inutusan tayong mag-aral.", "ORDER", "NOM", "SUBJ"),
    ])
    def test_nobody_said_to_force_or_order(
        self, text: str, pred: str, person: str, actor: str
    ) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT, XCOMP>"
        assert word_at(f, "SUBJ") == person
        assert word_at(f, "OBJ-AGENT") == "PRO"
        assert sub(f, "SUBJ").id == sub(f, "XCOMP", actor).id

    def test_an_inflected_verb_describes_the_person(self) -> None:
        # The verb for what somebody should do has its basic form (K p. 89)
        for f in readings("Pumayag ang batang nagbabasa ng libro."):
            assert f.feats["PRED"] == "AGREE <SUBJ>"
            assert "ADJ" in sub(f, "SUBJ").feats
        assert readings("Pumayag ang batang nagbabasa ng libro.")

    @pytest.mark.parametrize(("text", "who"), [
        ("Pinilit akong kumain ni Maria.", "maria"),
        ("Inutusan siyang bumili ni Juan.", "juan"),
    ])
    def test_nobody_eats_maria(self, text: str, who: str) -> None:
        # Maria gives the order (K 6:62b)
        assert [word_at(f, "OBJ-AGENT") for f in readings(text)] == [who]

    @pytest.mark.parametrize(("text", "pred", "who"), [
        ("Sino ang inutusan mong bumili ng tinapay?", "ORDER", "GEN"),
        ("Sino ang pinilit ni Mariang kumain?", "FORCE", "maria"),
        ("Si Juan ang pinilit ni Mariang kumain.", "FORCE", "maria"),
        ("Umalis ang inutusan kong bumili ng tinapay.", "ORDER", "GEN"),
        ("Umalis ang batang inutusan kong bumili ng tinapay.", "ORDER", "GEN"),
        ("Sino ang napilitang umalis?", "FORCE", "PRO"),
        ("Umalis ang batang inutusang kumain.", "ORDER", "PRO"),
    ])
    def test_as_a_description(self, text: str, pred: str, who: str) -> None:
        for f in readings(text):
            clause = only(sub(f, "SUBJ"), "ADJ")
            assert clause.feats["PRED"] == f"{pred} <SUBJ, OBJ-AGENT, XCOMP>"
            assert word_at(clause, "OBJ-AGENT") == who
            assert sub(clause, "SUBJ").id == sub(clause, "XCOMP", "SUBJ").id
        assert readings(text)

    @pytest.mark.parametrize("text", [
        "Sino ang pumayag na umalis?", "Umalis ang batang pumayag na kumain.",
        "Sino ang umiwas na kumain ng karne?",
    ])
    def test_the_one_who_agreed(self, text: str) -> None:
        for f in readings(text):
            clause = only(sub(f, "SUBJ"), "ADJ")
            assert str(clause.feats["PRED"]).endswith(" <SUBJ, XCOMP>")
            assert sub(clause, "SUBJ").id == sub(clause, "XCOMP", "SUBJ").id
        assert readings(text)

    def test_the_one_who_ordered_is_not_described(self) -> None:
        # "There is somebody whom I ordered to buy bread"
        for f in readings("May inutusan akong bumili ng tinapay."):
            assert "ADJ" not in sub(f, "SUBJ", "POSSESSOR").feats

    @pytest.mark.parametrize("text", [
        "Walang pumayag na umalis.", "May pumayag na umalis.",
    ])
    def test_nobody_agreed(self, text: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == "EXIST <SUBJ>"
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "AGREE <SUBJ, XCOMP>"


class TestPersonTalkedTo:
    """The *ang* phrase of *makausap*, *makilala* and *makasama* is the person
    talked to, met or accompanied (S&O p. 272; R&B: ``kausap``, ``kilala``)."""

    @pytest.mark.parametrize(("form", "lemma", "aspect"), [
        ("nakausap", "kausap", "PFV"), ("nakakausap", "kausap", "IPFV"),
        ("makakausap", "kausap", "CTPL"), ("makausap", "kausap", "CTPL"),
        ("nakilala", "kilala", "PFV"), ("nakikilala", "kilala", "IPFV"),
        ("makikilala", "kilala", "CTPL"), ("makilala", "kilala", "CTPL"),
        ("nakasama", "kasama", "PFV"), ("nakakasama", "kasama", "IPFV"),
        ("makakasama", "kasama", "CTPL"), ("makasama", "kasama", "CTPL"),
    ])
    def test_object_voice(self, form: str, lemma: str, aspect: str) -> None:
        [found] = analyze_tokens(tokenize(form))
        assert (lemma, "OV", aspect) in {
            (m.lemma, m.feats.get("VOICE"), m.feats.get("ASPECT"))
            for m in found
        }

    @pytest.mark.parametrize(("text", "who", "whom"), [
        ("Nakausap ko si Juan.", "GEN", "juan"),
        ("Nakausap mo na ba siya?", "GEN", "NOM"),
        ("Hindi ko pa nakakausap si Tom.", "GEN", "tom"),
        ("Nakilala namin ang mga turista doon.", "GEN", "turista"),
        ("Nakilala ko siya.", "GEN", "NOM"),
        ("Nakikilala ko siya.", "GEN", "NOM"),
        ("Nakasama ni Juan si Pedro.", "juan", "pedro"),
    ])
    def test_who_meets_whom(self, text: str, who: str, whom: str) -> None:
        for f in readings(text):
            assert f.feats["VOICE"] == "OV"
        f = best(text)
        assert word_at(f, "OBJ-AGENT") == who
        assert word_at(f, "SUBJ") == whom

    @pytest.mark.parametrize(("text", "pred", "whom"), [
        ("Gusto kong makausap si Maria.", "WANT", "maria"),
        ("Gusto kong makilala si Maria.", "WANT", "maria"),
        ("Gusto kong makasama si Maria.", "WANT", "maria"),
        ("Nais ko siyang makausap.", "WISH", "NOM"),
        ("Maaari ko bang makausap si Tom?", "MAAARI", "tom"),
        ("Dapat makausap ko siya.", "DAPAT", "NOM"),  # S&O p. 272
        ("Dapat ko siyang makausap.", "DAPAT", "NOM"),  # S&O p. 272
    ])
    def test_wanting_to_meet(self, text: str, pred: str, whom: str) -> None:
        f = best(text)
        assert f.feats["PRED"] == f"{pred} <SUBJ, XCOMP>"
        assert word_at(f, "XCOMP", "SUBJ") == whom
        assert word_at(f, "XCOMP", "OBJ-AGENT") == "GEN"

    def test_the_person_is_not_the_object(self) -> None:
        # *Nakakausap* is also in actor voice: "was able to talk to someone"
        [f] = readings("Nakakausap ko si Maria.")
        assert f.feats["VOICE"] == "OV"
        f = best("Nakakausap ng doktor si Maria.")
        assert word_at(f, "OBJ-AGENT") == "doktor"

    def test_wanting_others_to_meet(self) -> None:
        f = best("Gusto kong makilala mo si Bert.")
        assert f.feats["PRED"] == "WANT <SUBJ, COMP>"
        assert word_at(f, "COMP", "SUBJ") == "bert"
        assert word_at(f, "COMP", "OBJ-AGENT") == "GEN"

    @pytest.mark.parametrize("text", [
        "Hindi makakasama si Tom sa atin.",
        "Bakit hindi raw makakasama si B?",
    ])
    def test_going_along(self, text: str) -> None:
        # *Makasama* is also an actor-voice verb
        f = best(text)
        assert f.feats["VOICE"] == "AV"
        assert f.feats["PRED"] == "SAMA <SUBJ>"

    @pytest.mark.parametrize("text", [
        "Nag-usap sina Juan at Maria.", "Makakapag-usap sina Juan at Maria.",
    ])
    def test_talking_together(self, text: str) -> None:
        assert best(text).feats["VOICE"] == "AV"

    def test_recognizing_people(self) -> None:
        f = best("Hindi siya nakakakilala ng tao.")
        assert f.feats["VOICE"] == "AV"
        assert word_at(f, "OBJ") == "tao"
