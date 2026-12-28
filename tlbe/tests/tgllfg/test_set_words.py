# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Words with a rule of their own: *muntik na*, *manawari*, *dili* and
*kadinig-dinig ko* (#332).

References: Schachter & Otanes 1972 §7.6, §7.16 and §7.19 ("S&O"); Ramos &
Cena 1990 pp. 142-143 ("R&C"). Sentences marked "Tatoeba" are from its Tagalog
collection. Kroeger 1991 and Zamar 2023 don't have these words.
"""

import pytest

from tgllfg.core.common import FStructure

from .fstructures import best, only, readings, sub, word_at


def opener(f: FStructure) -> FStructure:
    return only(f, "ADJUNCT")


class TestAlmost:
    """*Muntik na*: what almost happened didn't, so it isn't the main clause."""

    @pytest.mark.parametrize(("text", "action", "subject", "actor"), [
        ("Muntik na akong kapusin.", "KAPOS", "NOM", None),
        ("Muntik nang malunod ang bata.", "LUNOD", "bata", None),
        ("Muntik na siyang malunod.", "LUNOD", "NOM", None),
        ("Muntik na ngumiti si Tom.", "NGITI", "tom", None),
        ("Muntik na akong manalo.", "TALO", "NOM", None),
        ("Muntik ka nang mamatay.", "PATAY", "NOM", None),
        ("Muntikan ka nang mamatay.", "PATAY", "NOM", None),
        ("Kamuntik ko nang nalimutan ang aklat.", "LIMOT", "aklat", "GEN"),
        ("Muntik ko nang mahuli ang isda.", "HULI", "isda", "GEN"),
        ("Muntik na akong masagasaan ng trak.", "SAGASA", "NOM", "trak"),
        ("Muntik ko na siyang makalimutan.", "LIMOT", "NOM", "GEN"),
        ("Muntik nang makalimutan ni Tom ang pera niya.",
         "LIMOT", "pera", "tom"),
    ])
    def test_whose_action_it_is(
        self, text: str, action: str, subject: str, actor: str | None
    ) -> None:
        [f] = readings(text)[:1]
        assert f.feats["PRED"] == "ALMOST <XCOMP> SUBJ"
        clause = sub(f, "XCOMP")
        assert str(clause.feats["PRED"]).startswith(action)
        assert sub(f, "SUBJ").id == sub(clause, "SUBJ").id
        assert word_at(clause, "SUBJ") == subject
        if actor is None:
            assert "OBJ-AGENT" not in clause.feats
        else:
            assert word_at(clause, "OBJ-AGENT") == actor
        assert "ADJ" not in sub(f, "SUBJ").feats

    @pytest.mark.parametrize("text", [
        "Muntik na po akong malunod.", "Muntik po na akong malunod.",
        "Muntik na pong malunod ang bata.",
    ])
    def test_polite(self, text: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "ALMOST <XCOMP> SUBJ"
        assert "ADJ" in f.feats
        assert "ADJ" not in sub(f, "XCOMP").feats

    def test_not(self) -> None:
        f = best("Muntik nang hindi manalo si Tom.")
        assert "POLARITY" not in f.feats
        assert sub(f, "XCOMP").feats["POLARITY"] == "NEG"

    def test_describing_somebody(self) -> None:
        f = best("Umiyak ang batang muntik nang malunod.")
        clause = only(sub(f, "SUBJ"), "ADJ")
        assert clause.feats["PRED"] == "ALMOST <XCOMP> SUBJ"
        assert sub(clause, "XCOMP", "SUBJ").id == sub(clause, "REL-PRO").id

    @pytest.mark.parametrize("text", [
        "Sinabi niya na muntik na siyang malunod.",
        "Sinabi ni Ana na muntik nang malunod ang bata.",
    ])
    def test_reported(self, text: str) -> None:
        clause = sub(best(text), "SUBJ")
        assert clause.feats["PRED"] == "ALMOST <XCOMP> SUBJ"
        assert sub(clause, "XCOMP").feats["PRED"] == "LUNOD <SUBJ>"

    def test_this(self) -> None:
        f = best("Muntik ko itong makalimutan.")
        assert word_at(f, "XCOMP", "OBJ-AGENT") == "GEN"
        assert sub(f, "XCOMP", "SUBJ").feats["DEIXIS"] == "PROX"

    @pytest.mark.parametrize("text", [
        "Muntik ang bata.", "Muntik na maganda siya.", "Muntik na malunod na.",
    ])
    def test_needs_an_action(self, text: str) -> None:
        assert not [
            f for f in readings(text)
            if f.feats["PRED"] == "ALMOST <XCOMP> SUBJ"
            and "ASPECT" not in sub(f, "XCOMP").feats
        ]


class TestMayItBe:
    @pytest.mark.parametrize("text", [
        "Kahit manawari'y manalo ka sana.", "Kahit manawari, manalo ka.",
        "Manawari'y manalo ka.", "Kahimanawari, manalo ka.", "Nawa'y manalo ka.", "Nawa ay manalo ka.",
    ])
    def test_before_a_wish(self, text: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "TALO <SUBJ>"
        assert word_at(f, "SUBJ") == "NOM"
        assert opener(f).feats["LEMMA"] in ("manawari", "nawa")

    def test_what_you_look_for(self) -> None:
        f = best("Kahit manawari, makita mo ang hinahanap mo.")
        assert f.feats["PRED"] == "KITA <SUBJ, OBJ-AGENT>"
        assert opener(f).feats["DISCOURSE"] == "HOPE"

    def test_sana_before_ay(self) -> None:
        for text in ("Sana'y manalo ka.", "Sana ay manalo ka."):
            [f] = readings(text)
            assert f.feats["PRED"] == "TALO <SUBJ>"
            assert f.feats["COUNTERFACTUAL"] is True


class TestDili:
    @pytest.mark.parametrize("text", [
        "Dili nga ba't titser siya?", "Dili ba't titser siya?",
        "Diyata't titser siya?", "Diyata, titser siya?",
    ])
    def test_surely(self, text: str) -> None:
        """S&O §7.6: like *hindi ba't*. What is asked isn't negative."""
        [f] = readings(text)
        assert f.feats["PRED"] == "BE-N <SUBJ>"
        assert f.feats["N_LEMMA"] == "titser"
        assert f.feats["Q_TYPE"] == "TAG"
        assert "POLARITY" not in f.feats
        assert word_at(f, "SUBJ") == "NOM"

    @pytest.mark.parametrize("text", [
        "Paparito kami sa Linggo, o dili kaya sa Lunes.",
        "Paparito kami sa Linggo, o kaya sa Lunes.",
        "Paparito kami sa Linggo o dili kaya sa Lunes.",
    ])
    def test_or_else(self, text: str) -> None:
        [f] = readings(text)
        days = only(f, "ADJUNCT")
        assert days.feats["COORD"] == "OR"
        members = days.feats["CONJUNCTS"]
        assert isinstance(members, frozenset)
        assert {
            m.feats["LEMMA"] for m in members if isinstance(m, FStructure)
        } == {"linggo", "lunes"}

    def test_or_else_another_president(self) -> None:
        """Angelo goes with Fabian, not with who is made president."""
        assert not readings(
            "Si Fabian ang gawin nating presidente, o kaya si Angelo."
        )

    @pytest.mark.parametrize(("text", "action"), [
        ("Kumain-dili ka ng pagkain mo.", "EAT"),
        ("Magsalita-dili ang bata.", "SALITA"),
        ("Pumasok-dili siya sa eskwela.", "PASOK"),
    ])
    def test_hardly(self, text: str, action: str) -> None:
        """S&O §7.16: after the basic form of an actor-voice verb."""
        f = best(text)
        assert str(f.feats["PRED"]).startswith(action)
        assert f.feats["VOICE"] == "AV"
        members = f.feats["ADJUNCT"]
        assert isinstance(members, frozenset)
        assert [
            m for m in members if isinstance(m, FStructure)
            and m.feats.get("LEMMA") == "dili"
            and m.feats.get("ADV_TYPE") == "FREQUENCY"
        ]

    def test_whose_food(self) -> None:
        f = best("Kumain-dili ka ng pagkain mo.")
        assert word_at(f, "SUBJ") == "NOM"
        assert word_at(f, "OBJ") == "pagkain"
        assert word_at(f, "OBJ", "POSS") == "GEN"


class TestJustHappenedTo:
    """R&C p. 143: *ka-* with a doubled root before a main clause."""

    @pytest.mark.parametrize(("text", "word", "sense", "pred"), [
        ("Kadinig-dinig ko, nasa Amerika na pala si Ernesto.",
         "kadinig-dinig", "HEAR", "LOC <SUBJ>"),
        ("Kamukat-mukat ko, nakatakbo na siya.",
         "kamukat-mukat", "SUDDENLY", "TAKBO <SUBJ>"),
        ("Kakita-kita ko, umalis na siya.",
         "kakita-kita", "SEE", "ALIS <SUBJ>"),
        ("Kabali-balita ko, umalis na siya.",
         "kabali-balita", "HEAR_NEWS", "ALIS <SUBJ>"),
        ("Kalabas-labas nito, umalis siya.",
         "kalabas-labas", "RESULT", "ALIS <SUBJ>"),
    ])
    def test_who_happened_to(
        self, text: str, word: str, sense: str, pred: str
    ) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == pred
        first = opener(f)
        assert first.feats["LEMMA"] == word
        assert first.feats["DISCOURSE"] == sense
        assert word_at(first, "POSS") == "GEN"
        assert "OBJ-AGENT" not in f.feats

    @pytest.mark.parametrize("text", [
        "Kasabi-sabi ba nama'y hindi ka raw tumutulong sa bahay.",
        "Kasabi-sabi ba naman, hindi ka raw tumutulong sa bahay.",
        "Kasabi-sabi, hindi ka raw tumutulong sa bahay.",
    ])
    def test_carelessly_said(self, text: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "TULONG <SUBJ>"
        assert f.feats["POLARITY"] == "NEG"
        assert "Q_TYPE" not in f.feats
        first = [
            m for m in f.feats["ADJUNCT"]  # type: ignore[union-attr]
            if isinstance(m, FStructure) and "DISCOURSE" in m.feats
        ]
        assert first[0].feats["DISCOURSE"] == "SAY"

    def test_carelessly_asked(self) -> None:
        f = best("Katanung-tanong ba naman, umalis ka raw ba?")
        assert opener(f).feats["LEMMA"] == "katanong-tanong"
        assert opener(f).feats["DISCOURSE"] == "ASK"

    @pytest.mark.parametrize("text", [
        "Kasabi-sabi ba naman niya, umalis daw ako.",
        "Kasabi-sabi niya, umalis daw ako.",
    ])
    def test_who_said_it(self, text: str) -> None:
        f = best(text)
        assert word_at(opener(f), "POSS") == "GEN"
        assert "TOPIC" not in f.feats

    def test_who_is_needed(self) -> None:
        assert not readings("Kadinig-dinig, umalis na siya.")


class TestAlreadyThere:
    @pytest.mark.parametrize("text", [
        "Nasa bahay na si Rosa.", "Nasa bahay na pala siya.",
        "Nasa bahay na ang bata.",
    ])
    def test_na_is_already(self, text: str) -> None:
        [f] = readings(text)
        assert f.feats["PRED"] == "LOC <SUBJ>"
        assert word_at(f, "LOCATION") == "bahay"
        assert "ALREADY" in str([
            m.feats for m in f.feats["ADJ"]  # type: ignore[union-attr]
            if isinstance(m, FStructure)
        ])

    @pytest.mark.parametrize("text", [
        "Doktor na ba kayo?", "May anak na ba kayo?", "Tao na ho ako noon.",
    ])
    def test_before_another_particle(self, text: str) -> None:
        [f] = readings(text)
        assert "ALREADY" in str([
            m.feats for m in f.feats["ADJ"]  # type: ignore[union-attr]
            if isinstance(m, FStructure)
        ])

    @pytest.mark.parametrize("text", [
        "Bili na ho kayo ng mangga.", "Uwi na tayo.", "Kain na po kayo.",
    ])
    def test_nobody_is_an_action(self, text: str) -> None:
        """These are commands, which have no rule yet."""
        assert not readings(text)

    def test_na_is_the_linker(self) -> None:
        f = best("Nasa bahay na malaki si Rosa.")
        assert "ADJ" not in f.feats
