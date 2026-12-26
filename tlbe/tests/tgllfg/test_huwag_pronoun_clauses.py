# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Negative commands with a pronoun: *Huwag kang kumain ng isda*,
*Huwag mo itong kainin* (#288)."""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text


def _all(text: str) -> list[FStructure]:
    return [p[1] for p in parse_text(text, n_best=10)]


def _command(text: str) -> FStructure:
    """The first analysis of `text`. All must be negative commands."""
    found = _all(text)
    assert found, text
    for f in found:
        assert f.feats["POLARITY"] == "NEG"
        assert f.feats["CLAUSE-MOOD"] == "IMP"
    return found[0]


def _sub(f: FStructure, name: str) -> FStructure:
    value = f.feats[name]
    assert isinstance(value, FStructure)
    return value


def _members(f: FStructure, name: str) -> list[FStructure]:
    members = f.feats.get(name, frozenset())
    assert isinstance(members, frozenset)
    return [m for m in members if isinstance(m, FStructure)]


def _pronoun(f: FStructure, name: str) -> tuple[object, object]:
    """Case and number of the pronoun that is `name` in `f`."""
    pronoun = _sub(f, name)
    assert "LEMMA" not in pronoun.feats
    assert "POSS" not in pronoun.feats
    return pronoun.feats["CASE"], pronoun.feats["NUM"]


def _shape(value: object) -> object:
    """`value` without node ids, for comparing two analyses."""
    if isinstance(value, FStructure):
        return {k: _shape(v) for k, v in value.feats.items()}
    if isinstance(value, frozenset):
        return sorted((_shape(v) for v in value), key=repr)
    return value


class TestActorVoice:
    @pytest.mark.parametrize(("text", "number", "eaten"), [
        ("Huwag kang kumain ng isda.", "SG", "isda"),
        ("Huwag kayong kumain ng isda.", "PL", "isda"),
        ("Huwag po kayong uminom ng malamig na tubig.", "PL", "tubig"),
        ("Huwag kayong kumain ng balat ng lechon.", "PL", "balat"),
    ])
    def test_object(self, text: str, number: str, eaten: str) -> None:
        f = _command(text)
        assert _pronoun(f, "SUBJ") == ("NOM", number)
        assert _sub(f, "OBJ").feats["LEMMA"] == eaten

    def test_the_adjective_describes_the_object(self) -> None:
        f = _command("Huwag po kayong uminom ng malamig na tubig.")
        [cold] = _members(_sub(f, "OBJ"), "ADJ-MOD")
        assert cold.feats["LEMMA"] == "lamig"

    def test_owner_of_the_object(self) -> None:
        f = _command("Huwag kayong kumain ng balat ng lechon.")
        assert _sub(_sub(f, "OBJ"), "POSS").feats["LEMMA"] == "litson"

    def test_place(self) -> None:
        f = _command("Huwag kang kumain sa bahay.")
        assert _pronoun(f, "SUBJ") == ("NOM", "SG")
        assert "OBJ" not in f.feats
        [place] = _members(f, "ADJUNCT")
        assert (place.feats["CASE"], place.feats["LEMMA"]) == ("DAT", "bahay")

    def test_demonstrative_place(self) -> None:
        f = _command("Huwag kang kumain dito.")
        assert _pronoun(f, "SUBJ") == ("NOM", "SG")
        [place] = _members(f, "ADJUNCT")
        assert (place.feats["CASE"], place.feats["DEIXIS"]) == ("DAT", "PROX")

    def test_object_and_place(self) -> None:
        f = _command("Huwag kang kumain ng isda sa bahay.")
        assert _sub(f, "OBJ").feats["LEMMA"] == "isda"
        [place] = _members(f, "ADJUNCT")
        assert place.feats["LEMMA"] == "bahay"

    def test_inclusive_pronoun_with_particle(self) -> None:
        f = _command("Huwag na tayong lumakad sa parke.")
        assert _pronoun(f, "SUBJ") == ("NOM", "PL")
        assert [a.feats["ASPECT_PART"] for a in _members(f, "ADJ")] == [
            "ALREADY"
        ]

    def test_linker_on_a_particle(self) -> None:
        f = _command("Huwag ka ring kumain ng isda.")
        assert _pronoun(f, "SUBJ") == ("NOM", "SG")
        assert _sub(f, "OBJ").feats["LEMMA"] == "isda"


class TestObjectVoice:
    @pytest.mark.parametrize("text", [
        "Huwag mo itong kainin.",
        "Huwag mong kainin ito.",
        "Huwag mo na itong kainin.",
    ])
    def test_demonstrative(self, text: str) -> None:
        f = _command(text)
        assert f.feats["PRED"] == "EAT <SUBJ, OBJ-AGENT>"
        assert _pronoun(f, "OBJ-AGENT") == ("GEN", "SG")
        assert _sub(f, "SUBJ").feats["DEIXIS"] == "PROX"

    @pytest.mark.parametrize(("text", "actor", "helped"), [
        ("Huwag mo siyang tulungan.", "SG", "SG"),
        ("Huwag mo silang tulungan.", "SG", "PL"),
        ("Huwag ninyo akong tulungan.", "PL", "SG"),
    ])
    def test_two_pronouns(self, text: str, actor: str, helped: str) -> None:
        f = _command(text)
        assert _pronoun(f, "OBJ-AGENT") == ("GEN", actor)
        assert _pronoun(f, "SUBJ") == ("NOM", helped)

    def test_noun_and_place(self) -> None:
        f = _command("Huwag mong itapon ang basura sa ilog.")
        assert _pronoun(f, "OBJ-AGENT") == ("GEN", "SG")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "basura"
        [place] = _members(f, "ADJUNCT")
        assert place.feats["LEMMA"] == "ilog"


class TestStructure:
    @pytest.mark.parametrize("rest", [
        "kang kumain ng isda.",
        "kang kumain sa bahay.",
        "mong kainin ang isda.",
    ])
    def test_same_as_bawal(self, rest: str) -> None:
        """Only the word of forbidding differs: *huwag* is a negation,
        *bawal* a modifier."""
        command = _command(f"Huwag {rest}").feats
        [forbidden] = _all(f"Bawal {rest}")
        own = {"POLARITY", "CLAUSE-MOOD"}
        assert {k: _shape(v) for k, v in command.items() if k not in own} == {
            k: _shape(v) for k, v in forbidden.feats.items() if k != "ADJ"
        }

    def test_adjective(self) -> None:
        f = _command("Huwag kang malungkot.")
        assert f.feats["PRED"] == "ADJ <SUBJ>"
        assert f.feats["ADJ_LEMMA"] == "lungkot"
        assert _pronoun(f, "SUBJ") == ("NOM", "SG")

    @pytest.mark.parametrize(("text", "modifier"), [
        ("Huwag kang mabilis na tumakbo.", "bilis"),
        ("Huwag kang laging tumakbo.", "lagi"),
    ])
    def test_modifier_before_the_verb(self, text: str, modifier: str) -> None:
        f = _command(text)
        assert str(f.feats["PRED"]).startswith("TAKBO")
        assert _pronoun(f, "SUBJ") == ("NOM", "SG")
        assert "ADJ" not in _sub(f, "SUBJ").feats
        assert [m.feats["LEMMA"] for m in _members(f, "ADJ")] == [modifier]

    @pytest.mark.parametrize("text", [
        "Huwag kang masyadong maingay.",
        "Huwag kang malungkot at masama.",
        "Huwag kang malungkot at magalit.",
    ])
    def test_adjective_phrase(self, text: str) -> None:
        f = _command(text)
        assert f.feats["PRED"] == "ADJ <SUBJ>"
        assert _pronoun(f, "SUBJ") == ("NOM", "SG")

    def test_noun_predicate_is_not_split(self) -> None:
        assert _all("Huwag kang mabait na bata.") == []

    def test_second_clause_keeps_its_pronouns(self) -> None:
        [f] = _all("Dapat kang kumain at huwag mo siyang tulungan.")
        [command] = [
            c for c in _members(f, "CONJUNCTS")
            if c.feats.get("POLARITY") == "NEG"
        ]
        assert _pronoun(command, "OBJ-AGENT") == ("GEN", "SG")
        assert _pronoun(command, "SUBJ") == ("NOM", "SG")

    def test_actor_voice_takes_no_genitive_actor(self) -> None:
        assert _all("Huwag mong kumain.") == []


class TestJoinedCommands:
    @pytest.mark.parametrize(("text", "preds"), [
        ("Huwag kang kumain at matulog.", {"EAT <SUBJ>", "TULOG <SUBJ>"}),
        ("Huwag kang kumain ng isda at uminom ng alak.",
         {"EAT <SUBJ, OBJ>", "INOM <SUBJ, OBJ>"}),
        ("Huwag kang matatakot at iiyak.", {"TAKOT <SUBJ>", "IYAK <SUBJ>"}),
    ])
    def test_like_forms(self, text: str, preds: set[str]) -> None:
        f = _command(text)
        conjuncts = _members(f, "CONJUNCTS")
        assert {c.feats["PRED"] for c in conjuncts} == preds
        for c in conjuncts:
            assert _pronoun(c, "SUBJ") == ("NOM", "SG")

    def test_only_the_first_clause_is_forbidden(self) -> None:
        [f] = _all("Huwag kang kumain pero uminom ka ng tubig.")
        assert "POLARITY" not in f.feats
        assert {
            c.feats["PRED"]: c.feats.get("POLARITY")
            for c in _members(f, "CONJUNCTS")
        } == {"EAT <SUBJ>": "NEG", "INOM <SUBJ, OBJ>": None}

    def test_adjective_is_not_a_second_verb(self) -> None:
        """*Matatamis* "sweet things" isn't "will be sweet". The right
        reading, as a second object, has no rule yet."""
        assert _all("Huwag kayong kumain ng kendi at matatamis.") == []


class TestUnlikelyOwner:
    @pytest.mark.parametrize("text", [
        "Kumain ka ng balat ng lechon.",
        "Kumain si Maria ng balat ng lechon.",
    ])
    def test_nobody_belongs_to_the_skin(self, text: str) -> None:
        f = _all(text)[0]
        assert "POSS" not in _sub(f, "SUBJ").feats
        assert _sub(_sub(f, "OBJ"), "POSS").feats["LEMMA"] == "litson"

    @pytest.mark.parametrize(("text", "with_whom", "thing"), [
        ("Nagluto kami ng nanay ko ng isda.", "nanay", "isda"),
        ("Bumili kami ng asawa ko ng bahay.", "asawa", "bahay"),
    ])
    def test_my_mother_and_i(
        self, text: str, with_whom: str, thing: str
    ) -> None:
        f = _all(text)[0]
        assert _sub(_sub(f, "SUBJ"), "POSS").feats["LEMMA"] == with_whom
        assert _sub(f, "OBJ").feats["LEMMA"] == thing

    def test_the_parents_expect(self) -> None:
        f = _all("Inaasahan kayo ng mga magulang ko.")[0]
        assert "POSS" not in _sub(f, "SUBJ").feats
        assert _sub(f, "OBJ-AGENT").feats["LEMMA"] == "magulang"

    def test_title_before_a_name(self) -> None:
        """A noun for a person can still be part of a name."""
        [f] = _all("Kilala mo ba si Kuya Felix?")
        assert _sub(f, "SUBJ").feats["LEMMA"] == "kuya felix"
