# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Adverbs that say how often, how long or how suddenly (#334): *Palagi kang
nasa bahay*, *Biglang umalis ang bisita*, *Madalas kumain si Ben*, *Magdamag
kumanta ang mga bata* and *Umalis nang bigla ang bisita*.

* With a linker they describe the clause (Schachter & Otanes 1972 §7.2 (4);
  Kroeger 1991 ch. 5 (66)-(69); Zamar 2023 §9.2.2).
* *Madalas* and its kind, *agad*, *magdamag* and *maghapon* can do without one
  (Schachter & Otanes 1972 §6.8; Ramos & Cena 1990 p. 71), and are then the
  focus, like a time. *Palagi* and *bigla* can't.
"""

import pytest

from tgllfg.core.common import FStructure
from tgllfg.core.pipeline import parse_text

from .fstructures import best, readings, sub

_KUMAIN, _UMALIS = "EAT <SUBJ>", "ALIS <SUBJ>"


def _members(f: FStructure, name: str) -> list[FStructure]:
    """The members of a set such as ``ADJ``."""
    members = f.feats.get(name, frozenset())
    assert isinstance(members, frozenset)
    return [m for m in members if isinstance(m, FStructure)]


def _adverbs(clause: FStructure, *names: str) -> dict[str, FStructure]:
    """The adverbs that belong to `clause`, by their lemmas."""
    return {
        str(member.feats["LEMMA"]): member
        for name in names or ("ADJ", "ADJUNCT")
        for member in _members(clause, name) if "LEMMA" in member.feats
    }


def _name(phrase: FStructure) -> str:
    return str(phrase.feats.get("LEMMA") or phrase.feats.get("CASE"))


# === With a linker =========================================================


@pytest.mark.parametrize(("text", "adverb", "pred", "subject"), [
    # Schachter & Otanes 1972 §6.7, §6.10 and §7.2
    ("Biglang umalis ang bisita.", "bigla", _UMALIS, "bisita"),
    ("Biglang binuksan ni Fred ang pintuan.", "bigla",
     "BUKAS <SUBJ, OBJ-AGENT>", "pintuan"),
    ("Bigla nilang pinasok ang silid.", "bigla",
     "PASOK <SUBJ, OBJ-AGENT>", "silid"),
    ("Biglang pinasok nila ang silid.", "bigla",
     "PASOK <SUBJ, OBJ-AGENT>", "silid"),
    ("Palagi akong nagdadala ng regalo.", "palagi", "DALA <SUBJ, OBJ>", "NOM"),
    ("Minsang umalis si Pedro.", "minsan", _UMALIS, "pedro"),
    ("Bigla niyang binuksan ang pinto.", "bigla",
     "BUKAS <SUBJ, OBJ-AGENT>", "pinto"),
    ("Bigla siyang umalis.", "bigla", _UMALIS, "NOM"),
    ("Madalas kong kinakain ang isda.", "madalas",
     "EAT <SUBJ, OBJ-AGENT>", "isda"),
    ("Madalas na kumakain si Ben.", "madalas", _KUMAIN, "ben"),
    ("Madalas akong kumain.", "madalas", _KUMAIN, "NOM"),
    ("Bihirang kumain si Ben.", "bihira", _KUMAIN, "ben"),
    ("Madalang siyang kumain.", "madalang", _KUMAIN, "NOM"),
    ("Agad na umalis ang bisita.", "agad", _UMALIS, "bisita"),
    ("Agad niyang binuksan ang pinto.", "agad",
     "BUKAS <SUBJ, OBJ-AGENT>", "pinto"),
    ("Magdamag silang kumanta.", "magdamag", "KANTA <SUBJ>", "NOM"),
    ("Maghapong kumanta si Ana.", "maghapon", "KANTA <SUBJ>", "ana"),
    ("Maghapon ka na namang natulog.", "maghapon", "TULOG <SUBJ>", "NOM"),
    ("Mag-isa siyang kumain.", "mag-isa", _KUMAIN, "NOM"),
    ("Parati siyang umaalis.", "parati", _UMALIS, "NOM"),
])
def test_linked_adverb_describes_the_clause(
    text: str, adverb: str, pred: str, subject: str
) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert _name(sub(clause, "SUBJ")) == subject
    assert adverb in _adverbs(clause, "ADJ")
    assert "FOCUS" not in clause.feats


@pytest.mark.parametrize(("text", "adverb"), [
    ("Palagi kang nasa bahay.", "palagi"),
    ("Palagi kang wala sa bahay.", "palagi"),
    ("Madalas siyang wala sa opisina.", "madalas"),
    ("Lagi siyang masaya.", "lagi"),
    ("Lagi siyang pagod.", "lagi"),
    ("Bakit palagi kang nasa bahay?", "palagi"),
    ("Hindi siya laging nasa bahay.", "lagi"),
    ("Hindi ka palaging wala sa bahay.", "palagi"),
    ("Palagi ko siyang kasama.", "palagi"),
    ("Dapat palagi kang nasa bahay.", "palagi"),
])
def test_linked_adverb_before_another_predicate(text: str, adverb: str) -> None:
    """Not "you, who are at home, are always"."""
    for clause in readings(text):
        if text.startswith("Dapat"):
            clause = sub(clause, "XCOMP")
        assert clause.feats["PRED"] != "ADV <SUBJ>"
        assert adverb in _adverbs(clause, "ADJ")
        assert _name(sub(clause, "SUBJ")) == "NOM"
        assert "ADJ" not in sub(clause, "SUBJ").feats


@pytest.mark.parametrize("text", [
    "Palagi siyang may pera.", "Lagi siyang walang pera.",
])
def test_linked_adverb_before_what_somebody_has(text: str) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "EXIST <SUBJ>"
    assert sub(clause, "SUBJ").feats["LEMMA"] == "pera"
    assert sub(clause, "SUBJ", "POSSESSOR").feats["CASE"] == "NOM"
    assert _adverbs(clause, "ADJ")


def test_two_pronouns_go_to_the_verb() -> None:
    clause = best("Palagi niya akong tinatawagan.")
    assert clause.feats["PRED"] == "TAWAG <SUBJ, OBJ-AGENT>"
    assert "palagi" in _adverbs(clause, "ADJ")


@pytest.mark.parametrize("text", [
    "Ang bisita ay biglang umalis.",
    "Sino ang biglang umalis?",
    "Ang batang biglang umalis ay si Ben.",
    "Dumating si Ana at bigla siyang umalis.",
    "Kung palagi kang kumakain, tataba ka.",
    "Dapat lagi kang mag-aral.",
    "Gusto kong laging kumain.",
    "Dapat lagi mong gawin iyan.",
    "Si Maria ay laging masaya.",
    "Dumating ang batang laging masaya.",
    "Nakita ko ang laging masayang bata.",
])
def test_linked_adverb_inside_a_sentence(text: str) -> None:
    assert parse_text(text)


@pytest.mark.parametrize(("text", "adverb"), [
    ("Bigla na lang tumawag ang kaibigan ko.", "bigla"),
    ("Bigla na lang siyang umalis.", "bigla"),
    ("Palagi ka na lang nagtatrabaho.", "palagi"),
    ("Palagi niya na lang sinasabi iyan.", "palagi"),
    ("Lagi na lang ikaw ang nagbabayad.", "lagi"),
])
def test_no_linker_is_heard_after_particles(text: str, adverb: str) -> None:
    assert adverb in _adverbs(best(text), "ADJ")


@pytest.mark.parametrize("text", [
    "Bigla umalis ang bisita.",
    "Palagi nagluluto si Ana.",
    "Lagi kumakain si Ana.",
])
def test_palagi_and_bigla_need_the_linker(text: str) -> None:
    """Schachter & Otanes 1972 §7.2: "obligatory in all other cases"."""
    assert not parse_text(text)


# === Denied ================================================================


@pytest.mark.parametrize(("text", "adverb"), [
    ("Hindi palaging nagluluto si Juan.", "palagi"),
    ("Hindi siya palaging nagluluto.", "palagi"),
    ("Hindi biglang umalis ang bisita.", "bigla"),
])
def test_hindi_before_the_adverb_denies_the_adverb(
    text: str, adverb: str
) -> None:
    """"Juan doesn't always cook": Schachter & Otanes 1972 §7.2."""
    for clause in readings(text):
        assert "POLARITY" not in clause.feats
        assert _adverbs(clause)[adverb].feats["POLARITY"] == "NEG"


def test_hindi_after_the_adverb_denies_the_clause() -> None:
    """"Juan always doesn't cook": Schachter & Otanes 1972 §7.2."""
    clause = best("Palaging hindi nagluluto si Juan.")
    assert clause.feats["POLARITY"] == "NEG"
    assert "POLARITY" not in _adverbs(clause)["palagi"].feats


# === Without a linker ======================================================


@pytest.mark.parametrize(("text", "adverb", "pred", "subject"), [
    # Ramos & Cena 1990 p. 71
    ("Madalas magsimba si Lolita.", "madalas", "SIMBA <SUBJ>", "lolita"),
    ("Malimit linisin ang bahay ni Martha.", "malimit",
     "LINIS <SUBJ, OBJ-AGENT>", "bahay"),
    ("Madalang kumanta si Ramon.", "madalang", "KANTA <SUBJ>", "ramon"),
    ("Malimit bumili ng sili si Igmidio.", "malimit",
     "BUY <SUBJ, OBJ>", "igmidio"),
    ("Madalas kumain si Ben.", "madalas", _KUMAIN, "ben"),
    ("Bihira siya kumain.", "bihira", _KUMAIN, "NOM"),
    ("Minsan umiyak siya.", "minsan", "IYAK <SUBJ>", "NOM"),
    ("Magdamag kumanta ang mga bata.", "magdamag", "KANTA <SUBJ>", "bata"),
    ("Maghapon kumanta si Ana.", "maghapon", "KANTA <SUBJ>", "ana"),
    ("Agad umalis ang bisita.", "agad", _UMALIS, "bisita"),
])
def test_adverb_without_a_linker_is_the_focus(
    text: str, adverb: str, pred: str, subject: str
) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == pred
    assert _name(sub(clause, "SUBJ")) == subject
    focus = sub(clause, "FOCUS")
    assert focus.feats["LEMMA"] == adverb
    assert _adverbs(clause, "ADJUNCT")[adverb] == focus


def test_hindi_before_madalas_denies_madalas() -> None:
    for clause in readings("Hindi madalas kumain si Ben."):
        assert "POLARITY" not in clause.feats
        assert sub(clause, "FOCUS").feats["POLARITY"] == "NEG"


# === After the verb ========================================================


@pytest.mark.parametrize(("text", "adverb", "subject"), [
    # Schachter & Otanes 1972 §6.7, §6.8 and §6.10
    ("Umalis na bigla ang bisita.", "bigla", "bisita"),
    ("Inantok na bigla si Ester.", "bigla", "ester"),
    ("Umalis nang bigla ang bisita.", "bigla", "bisita"),
    ("Binuksan ni Fred ang pintuan nang bigla.", "bigla", "pintuan"),
    ("Nagbabakasyon si Manuel na madalas.", "madalas", "manuel"),
    ("Nagbabakasyon si Manuel na madalas sa Baguio.", "madalas", "manuel"),
    ("Dumalaw siya sa kanila nang madalas.", "madalas", "NOM"),
    ("Kumakain siyang palagi.", "palagi", "NOM"),
    ("Kumakain nang madalas si Ana.", "madalas", "ana"),
    ("Natulog sila nang magdamag.", "magdamag", "NOM"),
    ("Natulog sila maghapon.", "maghapon", "NOM"),
])
def test_adverb_after_the_verb(text: str, adverb: str, subject: str) -> None:
    clause = best(text)
    assert _name(sub(clause, "SUBJ")) == subject
    assert adverb in _adverbs(clause, "ADJUNCT")
    assert not _adverbs(clause, "ADJ")


# === An adjective and the basic form of a verb =============================


@pytest.mark.parametrize(("text", "adjective", "pred", "subject"), [
    # Ramos & Cena 1990 p. 71; Schachter & Otanes 1972 §4.17
    ("Matagal ibili si Mario ng sapatos.", "tagal", "BUY-FOR", "mario"),
    ("Mabilis puntahan ni Ben ang opisina.", "bilis", "PUNTA", "opisina"),
    ("Mabilis linisin ang bahay.", "bilis", "LINIS", "bahay"),
])
def test_adjective_before_the_basic_form(
    text: str, adjective: str, pred: str, subject: str
) -> None:
    clause = best(text)
    assert clause.feats["PRED"] == "ADJ <SUBJ, XCOMP>"
    assert clause.feats["ADJ_LEMMA"] == adjective
    assert _name(sub(clause, "SUBJ")) == subject
    action = sub(clause, "XCOMP")
    assert str(action.feats["PRED"]).startswith(f"{pred} <")
    assert sub(action, "SUBJ") == sub(clause, "SUBJ")


@pytest.mark.parametrize(("text", "thing"), [
    ("Matagal ibili si Mario ng sapatos.", "sapatos"),
    ("Magugol ibili ng bigas sa groseri ang pamilya.", "bigas"),
])
def test_what_is_bought_for_somebody(text: str, thing: str) -> None:
    """Schachter & Otanes 1972 §3.25: "To buy rice for the family"."""
    action = sub(best(text), "XCOMP")
    assert sub(action, "OBJ-PATIENT").feats["LEMMA"] == thing
    assert sub(action, "OBJ-AGENT").feats["PRED"] == "PRO"


def test_ibili_is_to_buy_for_somebody() -> None:
    """Zamar 2023 §2.2.1.2: "I bought shoes for him/her"."""
    clause = best("Ibinili ko siya ng sapatos.")
    assert clause.feats["PRED"] == "BUY-FOR <SUBJ, OBJ-AGENT, OBJ-PATIENT>"
    assert sub(clause, "OBJ-PATIENT").feats["LEMMA"] == "sapatos"


def test_who_something_is_bought_for() -> None:
    clause = best("Sino ang ibinili mo ng laruan?")
    [action] = _members(sub(clause, "SUBJ"), "ADJ")
    assert sub(action, "OBJ-PATIENT").feats["LEMMA"] == "laruan"


def test_ayaw_and_tapos_are_no_such_adjectives() -> None:
    assert best("Ayaw bilhin ni Maria ang kotse.").feats["PRED"] == (
        "DISLIKE <SUBJ, XCOMP>"
    )
    assert best("Tapos ihalo mo ang baboy.").feats["PRED"] == (
        "HALO <SUBJ, OBJ-AGENT>"
    )


def test_an_inflected_verb_needs_the_linker() -> None:
    """Kroeger 1991 ch. 5 (64)-(65)"""
    assert parse_text("Mabilis na nilinis ni Ana ang bahay.")
    assert not parse_text("Mabilis nilinis ni Ana ang bahay.")
