# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Words that audit waves 1, 4, 5 and 6 use and the lexicon lacked (#319)."""

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import merge_hyphen_compounds, split_linker_ng, tokenize

ASPECTS = ("PFV", "IPFV", "CTPL", "CTPL")

# Root, voice, then the completed, incompleted, contemplated and bare form.
PARADIGMS = [
    # What is used, when someone is made to use it (Zamar 2023 §7.7.6)
    ("bili", "IV", "ipinapambili ipinapapambili ipapapambili ipapambili"),
    ("linis", "IV", "ipinapanlinis ipinapapanlinis ipapapanlinis ipapanlinis"),
    ("hugas", "IV",
     "ipinapanghugas ipinapapanghugas ipapapanghugas ipapanghugas"),
    # The place, when someone is made to use it (Zamar 2023 §7.7.5)
    ("langoy", "DV",
     "pinapaglanguyan pinapapaglanguyan papapaglanguyan papaglanguyan"),
    ("luto", "DV",
     "pinapaglutuan pinapaglulutuan papaglulutuan papaglutuan"),
    # Made to do it, with pag-...-in
    ("sulat", "OV", "pinagsulat pinagsusulat pagsusulatin pagsulatin"),
    ("tayo", "OV", "pinagtayo pinagtatayo pagtatayuin pagtayuin"),
    ("luto", "OV", "pinagluto pinagluluto paglulutuin paglutuin"),
    # The one it is done for
    ("luto", "IV", "ipinagluto ipinagluluto ipagluluto ipagluto"),
    # On purpose or to excess
    ("lasing", "AV", "nagpakalasing nagpapakalasing magpapakalasing magpakalasing"),
    ("saya", "AV", "nagpakasaya nagpapakasaya magpapakasaya magpakasaya"),
    # With one another
    ("kuwento", "AV",
     "nakipagkuwentuhan nakikipagkuwentuhan makikipagkuwentuhan "
     "makipagkuwentuhan"),
    # Several people fishing
    ("isda", "AV",
     "nagsipangisda nagsisipangisda magsisipangisda magsipangisda"),
    # Able to be heard
    ("kinig", "DV",
     "napakinggan napapakinggan mapapakinggan mapakinggan"),
    # Classes that the root lacked
    ("tulog", "DV", "napagtulugan napagtutulugan mapagtutulugan mapagtulugan"),
    ("takip", "DV", "tinakpan tinatakpan tatakpan takpan"),
    ("takip", "DV", "natakpan natatakpan matatakpan matakpan"),
    ("suot", "DV", "sinuotan sinusuotan susuotan suotan"),
    ("suot", "DV", "sinuutan sinusuutan susuutan suutan"),
    ("benta", "IV", "ibinenta ibinibenta ibibenta ibenta"),
    ("hilo", "AV", "nahilo nahihilo mahihilo mahilo"),
    ("daan", "AV", "napadaan napapadaan mapapadaan mapadaan"),
    ("daan", "DV", "pinagdaanan pinagdadaanan pagdadaanan pagdaanan"),
    ("tuyo", "OV", "tinuyo tinutuyo tutuyuin tuyuin"),
    ("buo", "AV", "nagbuo nagbubuo magbubuo magbuo"),
    ("payo", "DV", "pinayuhan pinapayuhan papayuhan payuhan"),
    ("patawad", "OV", "pinatawad pinapatawad papatawarin patawarin"),
    ("bahala", "IV", "ikinabahala ikinababahala ikababahala ikabahala"),
    ("akala", "DV", "pinag-akalaan pinag-aakalaan pag-aakalaan pag-akalaan"),
]

# Just done: the short form in kaka-, and ka- on a verb with pag-.
JUST_DONE = [
    ("kakaalis", "alis"),
    ("kakaayos", "ayos"),
    ("kakagising", "gising"),
    ("kaaalis", "alis"),
    ("kapapagbili", "magbili"),
    ("kapapaglinis", "linis"),
]

# Word, part of speech, root, a feature with its value.
WORDS = [
    ("pagmamahal", "NOUN", "mahal", "NOMINALIZED", True),
    ("pagsabog", "NOUN", "sabog", "NOMINALIZED", True),
    ("pagkasira", "NOUN", "sira", "NOMINALIZED", True),
    ("pagkakamali", "NOUN", "mali", "NOMINALIZED", True),
    ("pagkaluto", "NOUN", "luto", "NOMINALIZED", True),
    ("pagdiriwang", "NOUN", "diwang", "NOMINALIZED", True),
    ("magkasinlaki", "ADJ", "laki", "COMP_DEGREE", "EQUATIVE"),
    ("magkasimputi", "ADJ", "puti", "COMP_DEGREE", "EQUATIVE"),
    ("magkasinsariwa", "ADJ", "sariwa", "COMP_DEGREE", "EQUATIVE"),
    ("magkakasinlaki", "ADJ", "laki", "COMP_DEGREE", "EQUATIVE"),
    ("kasimputi", "ADJ", "puti", "COMP_DEGREE", "EQUATIVE"),
    ("singganda", "ADJ", "ganda", "COMP_DEGREE", "EQUATIVE"),
    ("pinakasikat", "ADJ", "sikat", "COMP_DEGREE", "SUPERLATIVE"),
    ("pinakapaborito", "ADJ", "paborito", "COMP_DEGREE", "SUPERLATIVE"),
    ("papaalis", "ADJ", "alis", "INCIPIENT", True),
    ("papatulog", "ADJ", "tulog", "INCIPIENT", True),
    ("patapos", "ADJ", "tapos", "INCIPIENT", True),
    ("nakaasul", "ADJ", "asul", "RESULTATIVE", True),
    ("nakasumbrero", "ADJ", "sumbrero", "RESULTATIVE", True),
    ("nakatali", "ADJ", "tali", "RESULTATIVE", True),
    ("nakakahilo", "ADJ", "hilo", "PREDICATIVE", True),
    ("nakakatuwa", "ADJ", "tuwa", "PREDICATIVE", True),
    ("karami", "ADJ", "dami", "INTENSIFIER", True),
    ("kaanghang", "ADJ", "anghang", "INTENSIFIER", True),
]

# Other forms of roots that the lexicon has.
KNOWN = """
    basain bilisan bumubuhay gumagabi gustuhin idagdag ihalo ikinagalak
    ikinalungkot ikinatakot ikinuwento ikukuwento ibaon ibinaon ipagpabili
    ipagpapaluto ipakain ipanghugas ipantakip ipapaayos ipikit ipinabibigay
    ipinagamot ipinagpatayo ipinaluto ipinangbalot ipinapaalala isasabit
    ititinda balatan binalutan didiretso hiniraman humahaba maibibili maihain
    makakapaglakbay makakapagtinda makapag-uuwi makapagnakaw makikinood
    magbabasketbol magkakatrabaho mag-eeroplano magpakuha magpakulo
    magpapagupit magpapakuha magpapalaba magpapasama magpapasundo
    magpapatapon magpapatayo magpapatiklop magpasuri magpipiyano magsisine
    mapagod matatanaw nababaon nabahala nag-iisa naganap nagbangka nagbunga
    nagliparan nagpapinta nagpasundo nagsisine nagsuntukan nakakapaglaro
    nakapaglinis nakapagsulat nakipagsagutan naospital napagbintangan napanood
    natawagan pagbangon paghinga pagkadating pagkagaling pagkagising pagkakain
    pagkaligo pagkalinis pagkanood pagkasayaw pagkilala pagsubok pagtunaw
    pakibigyan pakilagyan palagyan papalabas papasyal pinabili pinatawagan
    masuri mauupuan uupuan mamasyal namasyal bibilog
    sisikat sumaklolo tumama tumangkad tumutulo kaalat kalamig katamis
""".split()

# Nouns and adjectives whose root was known as another part of speech.
PLAIN_WORDS = [
    ("baba", "NOUN"), ("bili", "NOUN"), ("buti", "NOUN"), ("gamit", "NOUN"),
    ("gising", "NOUN"), ("hatid", "NOUN"), ("hininga", "NOUN"),
    ("kanta", "NOUN"), ("languyan", "NOUN"), ("limot", "NOUN"),
    ("lipad", "NOUN"), ("pahinga", "NOUN"), ("pagkakaisa", "NOUN"),
    ("tanaw", "NOUN"),
    ("maalat", "ADJ"), ("maalikabok", "ADJ"), ("maalon", "ADJ"),
    ("maayos", "ADJ"), ("malaya", "ADJ"), ("matiisin", "ADJ"),
    ("mayabang", "ADJ"), ("patuloy", "ADJ"),
]


def _analyses(word: str) -> list[MorphAnalysis]:
    tokens = merge_hyphen_compounds(split_linker_ng(tokenize(word)))
    assert [token.surface for token in tokens[1:]] in ([], ["-ng"]), word
    return analyze_tokens(tokens)[0]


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
        (a.lemma, a.feats["VOICE"], a.feats["ASPECT"])
        for a in _analyses(form) if a.pos == "VERB"
    }


@pytest.mark.parametrize(("word", "lemma"), JUST_DONE)
def test_just_done(word: str, lemma: str) -> None:
    assert (lemma, "RECPFV") in {
        (a.lemma, a.feats.get("ASPECT")) for a in _analyses(word)
    }


@pytest.mark.parametrize(("word", "pos", "lemma", "feat", "value"), WORDS)
def test_derived_word(
    word: str, pos: str, lemma: str, feat: str, value: object
) -> None:
    assert (pos, lemma, value) in {
        (a.pos, a.lemma, a.feats.get(feat)) for a in _analyses(word)
    }


@pytest.mark.parametrize("word", KNOWN)
def test_word_is_known(word: str) -> None:
    assert all(a.pos != "_UNK" for a in _analyses(word))


@pytest.mark.parametrize(("word", "pos"), PLAIN_WORDS)
def test_other_part_of_speech(word: str, pos: str) -> None:
    assert pos in {a.pos for a in _analyses(word)}


@pytest.mark.parametrize("word", ["takipan", "tuyuhin", "patawadin"])
def test_wrong_form_is_unknown(word: str) -> None:
    assert [a.pos for a in _analyses(word)] == ["_UNK"]


@pytest.mark.parametrize(
    ("text", "pred", "roles"),
    [
        ("Nagluluto ang lola nang nahilo siya.", "LUTO <SUBJ>", {"SUBJ": "lola"}),
        ("Balatan mo ang saging.", "BALAT <SUBJ, OBJ-AGENT>", {"SUBJ": "saging"}),
        ("Hiniraman niya si Myrna ng mga libro kahapon.",
         "BORROW-FROM <SUBJ, OBJ-AGENT, OBJ-PATIENT>",
         {"SUBJ": "myrna", "OBJ-PATIENT": "libro"}),
        ("Natawagan ng estudyante ang guro.", "TAWAG <SUBJ, OBJ-AGENT>",
         {"SUBJ": "guro", "OBJ-AGENT": "estudyante"}),
        ("Tinatakpan ng babae ang bata.", "TAKIP <SUBJ, OBJ-AGENT>",
         {"SUBJ": "bata", "OBJ-AGENT": "babae"}),
        ("Nagbunga ang halaman ng isang prutas.", "BUNGA <SUBJ, OBJ>",
         {"SUBJ": "halaman", "OBJ": "prutas"}),
        ("Malaki ang balutang dala ng bata.", "ADJ <SUBJ>", {"SUBJ": "balutan"}),
        ("Dumating si Dr. Magpayo.", "DATING <SUBJ>", {"SUBJ": "magpayo"}),
        ("Basain mo ang damit.", "BASAIN <SUBJ, OBJ-AGENT>", {"SUBJ": "damit"}),
        ("Patawarin mo ako.", "PATAWAD <SUBJ, OBJ-AGENT>", {}),
        ("Tumama ang aking tuhod sa mesa.", "TAMA <SUBJ>", {"SUBJ": "tuhod"}),
        ("Pinabili ng Nanay si Maria ng bigas.",
         "CAUSE-BILI <SUBJ, OBJ-CAUSER, OBJ-PATIENT>",
         {"SUBJ": "maria", "OBJ-PATIENT": "bigas"}),
        ("Pinagluto ni Maria ng pagkain si Juan.",
         "CAUSE-LUTO <SUBJ, OBJ-CAUSER, OBJ-PATIENT>",
         {"SUBJ": "juan", "OBJ-PATIENT": "pagkain"}),
    ],
)
def test_verb_in_a_clause(text: str, pred: str, roles: dict[str, str]) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == pred
    assert {name: _lemma(top, name) for name in roles} == roles


@pytest.mark.parametrize("text", [
    "Umuwi na kayo dahil gumagabi na.",
    "Papaalis na ako ngayon.",
    "Nagsuntukan ang mga bata.",
    "Medyo nakakahilo ito.",
    "Maalat na maalat ang isda.",
    "Gaano kaanghang ang pagkain?",
    "Magkasimputi ang buhangin sa Phuket at Boracay.",
    "Mataas ang bili ko sa damit na ito.",
    "Nakasumbrero ako.",
])
def test_sentence_parses(text: str) -> None:
    assert _parses(text)
