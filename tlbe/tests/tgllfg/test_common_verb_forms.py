# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Common verb forms from audit wave 6 (#285)."""

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import merge_hyphen_compounds, split_linker_ng, tokenize

# Lemma, voice, then the forms: completed, incompleted, contemplated, basic.
PARADIGMS = [
    # magka- with a noun: have, get
    ("sipon", "AV", "nagkasipon nagkakasipon magkakasipon magkasipon"),
    ("trangkaso", "AV", "nagkatrangkaso nagkakatrangkaso magkakatrangkaso magkatrangkaso"),
    (
        "bulutong-tubig",
        "AV",
        "nagkabulutong-tubig nagkakabulutong-tubig magkakabulutong-tubig magkabulutong-tubig",
    ),
    ("sakit", "AV", "nagkasakit nagkakasakit magkakasakit magkasakit"),
    ("magkaroon", "AV", "nagkaroon nagkakaroon magkakaroon magkaroon"),
    ("lagnat", "AV", "nagkalagnat nagkakalagnat magkakalagnat magkalagnat"),
    ("tigdas", "AV", "nagkatigdas nagkakatigdas magkakatigdas magkatigdas"),
    ("anak", "AV", "nagkaanak nagkakaanak magkakaanak magkaanak"),
    ("pera", "AV", "nagkapera nagkakapera magkakapera magkapera"),
    # mag- on a noun or loan
    ("bakasyon", "AV", "nagbakasyon nagbabakasyon magbabakasyon magbakasyon"),
    ("karaoke", "AV", "nagkaraoke nagkakaraoke magkakaraoke magkaraoke"),
    ("hapunan", "AV", "naghapunan naghahapunan maghahapunan maghapunan"),
    ("tanghalian", "AV", "nagtanghalian nagtatanghalian magtatanghalian magtanghalian"),
    ("bus", "AV", "nagbus nagbubus magbubus magbus"),
    ("kompyuter", "AV", "nagkompyuter nagkokompyuter magkokompyuter magkompyuter"),
    ("bisikleta", "AV", "nagbisikleta nagbibisikleta magbibisikleta magbisikleta"),
    ("motorsiklo", "AV", "nagmotorsiklo nagmomotorsiklo magmomotorsiklo magmotorsiklo"),
    ("praktis", "AV", "nagpraktis nagpapraktis magpapraktis magpraktis"),
    ("benta", "AV", "nagbenta nagbebenta magbebenta magbenta"),
    ("benta", "IV", "ibinenta ibinebenta ibebenta ibenta"),
    # mag- on an English verb
    ("hiking", "AV", "nag-hiking nagha-hiking magha-hiking mag-hiking"),
    ("swimming", "AV", "nag-swimming nagsu-swimming magsu-swimming mag-swimming"),
    ("jogging", "AV", "nag-jogging nagdya-jogging magdya-jogging mag-jogging"),
    ("jogging", "AV", "nag-jogging nagjo-jogging magjo-jogging mag-jogging"),
    ("pa-cute", "AV", "nagpa-cute nagpapa-cute magpapa-cute magpa-cute"),
    # Passives and irregular forms
    ("diwang", "AV", "nagdiwang nagdiriwang magdiriwang magdiwang"),
    ("diwang", "IV", "ipinagdiwang ipinagdiriwang ipagdiriwang ipagdiwang"),
    ("anak", "AV", "nanganak nanganganak manganganak manganak"),
    ("anak", "IV", "ipinanganak ipinanganganak ipanganganak ipanganak"),
    ("larawan", "AV", "naglarawan naglalarawan maglalarawan maglarawan"),
    ("larawan", "IV", "inilarawan inilalarawan ilalarawan ilarawan"),
    ("punta", "DV", "pinuntahan pinupuntahan pupuntahan puntahan"),
    ("punta", "DV", "napuntahan napupuntahan mapupuntahan mapuntahan"),
    ("prito", "AV", "nagprito nagpiprito magpiprito magprito"),
    ("prito", "IV", "ipinirito ipiniprito ipiprito iprito"),
    ("kagat", "OV", "nakagat nakakagat makakagat makagat"),
    ("bili", "OV", "binili binibili bibilhin bilhin"),
    ("bili", "DV", "binilhan binibilhan bibilhan bilhan"),
    ("dala", "OV", "dinala dinadala dadalhin dalhin"),
    ("dala", "DV", "dinalhan dinadalhan dadalhan dalhan"),
    # Other
    ("nood", "AV", "nanood nanonood manonood manood"),
    ("nood", "OV", "pinanood pinapanood papanoorin panoorin"),
]

ASPECTS = ("PFV", "IPFV", "CTPL", "CTPL")

# Request, root, voice
REQUESTS = [
    ("pakikuha", "kuha", "OV"),
    ("pakitawag", "tawag", "OV"),
    ("pakilinis", "linis", "OV"),
    ("pakidala", "dala", "OV"),
    ("pakisagot", "sagot", "OV"),
    ("pakiubos", "ubos", "OV"),
    ("pakiimbita", "imbita", "OV"),
    ("pakibili", "bili", "OV"),
    ("pakiulit", "ulit", "OV"),
    ("pakibigay", "bigay", "IV"),
    ("pakilagay", "lagay", "IV"),
    ("pakiabot", "abot", "IV"),
    ("pakisara", "sara", "IV"),
]


def _verbs(word: str) -> list[MorphAnalysis]:
    [analyses] = analyze_tokens(merge_hyphen_compounds(split_linker_ng(tokenize(word))))
    return [a for a in analyses if a.pos == "VERB"]


def _parses(text: str) -> list[FStructure]:
    return [parse[1] for parse in parse_text(text, n_best=10)]


def _lemma(f: FStructure, name: str) -> object:
    value = f.feats.get(name)
    return value.feats.get("LEMMA") if isinstance(value, FStructure) else None


@pytest.mark.parametrize(
    ("lemma", "voice", "aspect", "form"),
    [
        (lemma, voice, aspect, form)
        for lemma, voice, forms in PARADIGMS
        for aspect, form in zip(ASPECTS, forms.split(), strict=True)
    ],
)
def test_voice_and_aspect(lemma: str, voice: str, aspect: str, form: str) -> None:
    assert (lemma, voice, aspect) in {
        (a.lemma, a.feats["VOICE"], a.feats["ASPECT"]) for a in _verbs(form)
    }


@pytest.mark.parametrize(
    ("lemma", "form", "aspect"),
    [
        (root, form, aspect)
        for root in ("kanan", "kaliwa")
        for form, aspect in (
            (f"kum{root[1:]}", "PFV"),
            (f"kumak{root[1:]}", "IPFV"),
            (f"kak{root[1:]}", "CTPL"),
        )
    ]
    + [("gastos", "gumastos", "PFV"), ("gastos", "gumagastos", "IPFV"), ("gastos", "gagastos", "CTPL")],
)
def test_um_verbs(lemma: str, form: str, aspect: str) -> None:
    assert [(a.lemma, a.feats["VOICE"], a.feats["ASPECT"]) for a in _verbs(form)] == [
        (lemma, "AV", aspect)
    ]


@pytest.mark.parametrize(("form", "root", "voice"), REQUESTS)
def test_requests(form: str, root: str, voice: str) -> None:
    [verb] = _verbs(form)
    assert (verb.lemma, verb.feats["VOICE"]) == (root, voice)
    assert verb.feats["MOOD"] == "SOC"
    assert verb.feats["POLITE_MARKER"] is True


def test_every_form_has_a_gloss() -> None:
    forms = [form for _, _, group in PARADIGMS for form in group.split()]
    assert [form for form in forms if not all(a.gloss for a in _verbs(form))] == []


def test_celebrate_is_not_celebrate_for_someone() -> None:
    """*Ipag-* and *ipang-* mark a plain object here, not a beneficiary
    or an instrument."""
    for form in ("ipinagdiriwang", "ipinanganak"):
        assert {a.feats["APPL"] for a in _verbs(form)} == {"CONVEY"}


@pytest.mark.parametrize("form", ["naghi-hiking", "nagsi-swimming"])
def test_loan_repeats_its_sound_not_its_spelling(form: str) -> None:
    tokens = merge_hyphen_compounds(split_linker_ng(tokenize(form)))
    assert len(tokens) == 3


@pytest.mark.parametrize("form", ["magubos", "nagalmusal"])
def test_mag_before_a_vowel_still_needs_its_hyphen(form: str) -> None:
    assert _verbs(form) == []


# Sentence, predicate, subject lemma
SENTENCES = [
    ("Nagkakasipon ang bata tuwing taglamig.", "SIPON <SUBJ>", "bata"),
    ("Ipinagdiriwang nila ang piyesta.", "DIWANG <SUBJ, OBJ-AGENT>", "piyesta"),
    ("Pakikuha mo ang asin.", "KUHA <SUBJ, OBJ-AGENT>", "asin"),
    ("Pakitawag ang weyter.", "CALL <SUBJ, OBJ-AGENT>", "weyter"),
    ("Pakibigay mo ang libro sa akin.", None, "libro"),
    ("Dalhin mo ang libro.", None, "libro"),
    ("Iprito ninyo ang manok.", "PRITO <SUBJ, OBJ-AGENT>", "manok"),
    ("Ilarawan ang kuwarto.", "LARAWAN <SUBJ, OBJ-AGENT>", "kuwarto"),
    ("Nakagat ng aso ang bata.", "KAGAT <SUBJ, OBJ-AGENT>", "bata"),
]


@pytest.mark.parametrize(("text", "pred", "subject"), SENTENCES)
def test_sentences(text: str, pred: str | None, subject: str) -> None:
    best = _parses(text)[0]
    assert _lemma(best, "SUBJ") == subject
    if pred:
        assert best.feats["PRED"] == pred


@pytest.mark.parametrize(
    "text",
    [
        "Nagha-hiking sila.",
        "Nagdya-jogging siya lagi.",
        "Magsu-swimming ako.",
        "Kumanan ka.",
        "Manood tayo ng sine.",
        "Nagkokompyuter siya araw-araw.",
        "Hindi ako nagmomotorsiklo.",
        "Ipinanganak siya noong Lunes.",
    ],
)
def test_more_sentences(text: str) -> None:
    assert _parses(text)


@pytest.mark.parametrize(
    "text",
    ["Nagkaroon siya ng bahay.", "Magkakaroon siya ng pera.", "Nagkaroon ng pera si Ana."],
)
def test_what_one_comes_to_have_is_the_object(text: str) -> None:
    """The noun was read as the subject's possessor: "he of a house"."""
    best = _parses(text)[0]
    assert best.feats["PRED"] == "MAGKAROON <SUBJ, OBJ>"
    assert _lemma(best, "OBJ") in {"bahay", "pera"}


def test_the_one_bitten_is_the_subject() -> None:
    best = _parses("Nakagat ako ng aso.")[0]
    assert best.feats["PRED"] == "KAGAT <SUBJ, OBJ-AGENT>"
    assert _lemma(best, "OBJ-AGENT") == "aso"


@pytest.mark.parametrize(
    "text", ["Nagkasakit ang anak ni Maria.", "Nagkaanak ang kapatid ni Maria."]
)
def test_magka_verb_takes_no_object(text: str) -> None:
    parses = _parses(text)
    assert parses
    assert all("OBJ" not in f.feats for f in parses)


def test_mahuli_is_not_catch() -> None:
    """*Mahuli* is "be late" or "be caught". "Catch" is *manghuli*."""
    assert {(a.feats["VOICE"], a.feats["TR"]) for a in _verbs("mahuli")} == {
        ("AV", "INTR"), ("OV", "TR"),
    }
