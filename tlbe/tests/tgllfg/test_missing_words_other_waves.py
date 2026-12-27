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
    # To become ripe
    ("hinog", "AV", "nahinog nahihinog mahihinog mahinog"),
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
    ("isip", "DV", "pinag-isipan pinag-iisipan pag-iisipan pag-isipan"),
    ("subok", "OV", "sinubok sinusubok susubukin subukin"),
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

# New nouns (commit 2 of #319).
NEW_NOUNS = """
absorpsiyon abogasiya abuloy accounting ahas aktibidad alamat albularyo aleman alipin aliw
alkohol altar anay apidabit arkitektura arnis artikulo bakasyunan bakuna
balkonahe baryo batas bayani bayanihan bentilador bigonya biktima bilding
biyaya blusa boksing boling bubungan bulkan bunggalo burol butil buwaya cast
chess combo dayaan dessert destinasyon direktor disenyo diwa diwata dolyar
donasyon dorm drum dulo ekonomiya elementarya gabay galaw gata gate goto
gubat hakbang hapag hari hawswayp hayskul higante hika hikaw himala iha
inhinyero isipan isla itik itik-itik kabutihan kakuwarto kalagayan kaldero
kalusugan kampana kaninan kanyon kaopisina kapalit kapayapaan kapihan kapit
kasambahay kaserola kasiguraduhan katas kati kilay klab kolehiyo kolesterol komiks
komunidad korona kubiyertos kubo kultura kuryente kusinero kuwadro kuweba
lampara landas langka lawa lilac limonada loro lotto luwalhati magkakapatid
mais malaria mananayaw mang-aawit manggas manghihilot mangkukulam mantika
medisina menu multo musikero napkin numero order pagong pagtatae pahayag
painting pait palaboy palda pamagat pamahalaan pamahid pamamaga pampababa pananakit
pananaw pang-aapi pangarap pangulo pantal pantalon pantry panukala parangal
parol pasasalamat pighati pigsa piraso polo presyo presyon pridyeder proyekto
publikasyon pulseras pusoy raincoat relasyon rosal sale sandalan sandigan
sandok sangkap sapa selebrasyon sinehan sinturon sipit spaghetti spray sugat
sulok suman sungay sustansiya tabo tagalinis tagaulat taglay talampakan talon
talyer tanghalian tanglaw telebisyon timbangan tindera tinik traktora trapiko
trellis tsamporado tseke tsino tsit turon ubas unggoy
""".split()

# Spelling variants, and the word that they stand for.
VARIANTS = [
    ("absorpsyon", "absorpsiyon"),
    ("bertdey", "birthday"),
    ("beysbol", "baseball"),
    ("diyario", "diyaryo"),
    ("dram", "drum"),
    ("keyk", "cake"),
    ("klasrum", "classroom"),
    ("konsyerto", "konsiyerto"),
    ("kwento", "kuwento"),
    ("kwintas", "kuwintas"),
    ("lemonada", "limonada"),
    ("lason", "lason"),
    ("lasun", "lason"),
    ("museyo", "museo"),
    ("polis", "pulis"),
    ("raan", "daan"),
    ("septiyembre", "setyembre"),
    ("sikreto", "sekreto"),
    ("sopdrinks", "sopdrink"),
]

# Word and root of the new adjectives.
NEW_ADJECTIVES = [
    ("acidic", "acidic"),
    ("baligtad", "baligtad"),
    ("bastos", "bastos"),
    ("bulok", "bulok"),
    ("direkta", "direkta"),
    ("hinog", "hinog"),
    ("kalbo", "kalbo"),
    ("lila", "lila"),
    ("lokal", "lokal"),
    ("maaksaya", "aksaya"),
    ("madumi", "dumi"),
    ("marumi", "dumi"),
    ("maga", "maga"),
    ("maiksi", "iksi"),
    ("makaluma", "makaluma"),
    ("makati", "kati"),
    ("malala", "lala"),
    ("malansa", "lansa"),
    ("malawak", "lawak"),
    ("maligamgam", "ligamgam"),
    ("malilimutin", "malilimutin"),
    ("malinaw", "linaw"),
    ("malutong", "lutong"),
    ("maluwang", "luwang"),
    ("mapagmahal", "mapagmahal"),
    ("mapait", "pait"),
    ("mapanganib", "panganib"),
    ("masikip", "sikip"),
    ("masustansya", "sustansiya"),
    ("matalik", "talik"),
    ("matao", "tao"),
    ("matatag", "tatag"),
    ("munti", "munti"),
    ("nakapolo", "polo"),
    ("nakayapak", "yapak"),
    ("pabilog", "pabilog"),
    ("pambansa", "pambansa"),
    ("payag", "payag"),
    ("pinakamakaluma", "makaluma"),
    ("pink", "pink"),
    ("pogi", "pogi"),
    ("ramdam", "ramdam"),
    ("regular", "regular"),
    ("relihiyoso", "relihiyoso"),
    ("salat", "salat"),
    ("tipikal", "tipikal"),
    ("tradisyunal", "tradisyonal"),
    ("umido", "umido"),
    ("magkasinlinaw", "linaw"),
    ("magkasinsikip", "sikip"),
]

# Word, part of speech and lemma of the new closed-class words.
NEW_PLAIN_WORDS = [
    ("ah", "PART", "ah"),
    ("datapwat", "PART", "datapwat"),
    ("mahigit", "PART", "mahigit"),
    ("nako", "PART", "naku"),
    ("pang-ilan", "Q", "pang-ilan"),
    ("samakalawa", "ADV", "samakalawa"),
    ("tara", "PART", "tara"),
    ("wow", "PART", "wow"),
]

# Word and value of the new numbers. The Spanish ones are for clock times,
# dates and prices.
NEW_NUMBERS = [
    ("diyes", "CARDINAL_VALUE", "10"),
    ("trese", "CARDINAL_VALUE", "13"),
    ("katorse", "CARDINAL_VALUE", "14"),
    ("kinse", "CARDINAL_VALUE", "15"),
    ("disisais", "CARDINAL_VALUE", "16"),
    ("disisiyete", "CARDINAL_VALUE", "17"),
    ("disiotso", "CARDINAL_VALUE", "18"),
    ("disinuwebe", "CARDINAL_VALUE", "19"),
    ("beynte", "CARDINAL_VALUE", "20"),
    ("bente", "CARDINAL_VALUE", "20"),
    ("treynta", "CARDINAL_VALUE", "30"),
    ("trenta", "CARDINAL_VALUE", "30"),
    ("kuwarenta", "CARDINAL_VALUE", "40"),
    ("singkuwenta", "CARDINAL_VALUE", "50"),
    ("isanlibo", "CARDINAL_VALUE", "1000"),
    ("ikalabing-isa", "ORDINAL_VALUE", "11"),
    ("ikalabindalawa", "ORDINAL_VALUE", "12"),
    ("ikalabintatlo", "ORDINAL_VALUE", "13"),
    ("ikalabing-apat", "ORDINAL_VALUE", "14"),
    ("ikalabinlima", "ORDINAL_VALUE", "15"),
    ("ikalabing-anim", "ORDINAL_VALUE", "16"),
    ("ikalabimpito", "ORDINAL_VALUE", "17"),
    ("ikalabingwalo", "ORDINAL_VALUE", "18"),
    ("ikalabinsiyam", "ORDINAL_VALUE", "19"),
    ("ikadalawampu", "ORDINAL_VALUE", "20"),
    ("ikatatlumpu", "ORDINAL_VALUE", "30"),
]

# Kroeger 1991 has *u* where *o* is usual now: form, root, voice and aspect.
OLD_SPELLINGS = [
    ("linutu", "luto", "OV", "PFV"),
    ("pinutul", "putol", "OV", "PFV"),
    ("sinubuk", "subok", "OV", "PFV"),
    ("nakainum", "inom", "AV", "PFV"),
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


def _pos_and_lemma(word: str) -> set[tuple[str, object]]:
    return {(a.pos, a.feats.get("LEMMA", a.lemma)) for a in _analyses(word)}


@pytest.mark.parametrize(
    ("word", "lemma"), [(word, word) for word in NEW_NOUNS] + VARIANTS
)
def test_new_noun(word: str, lemma: str) -> None:
    assert ("NOUN", lemma) in _pos_and_lemma(word)


@pytest.mark.parametrize(("word", "lemma"), NEW_ADJECTIVES)
def test_new_adjective(word: str, lemma: str) -> None:
    assert ("ADJ", lemma) in _pos_and_lemma(word)


@pytest.mark.parametrize(("word", "pos", "lemma"), NEW_PLAIN_WORDS)
def test_new_plain_word(word: str, pos: str, lemma: str) -> None:
    assert (pos, lemma) in _pos_and_lemma(word)


@pytest.mark.parametrize(("word", "feat", "value"), NEW_NUMBERS)
def test_new_number(word: str, feat: str, value: str) -> None:
    assert ("NUM", value) in {
        (a.pos, a.feats.get(feat)) for a in _analyses(word)
    }


@pytest.mark.parametrize(("word", "lemma", "voice", "aspect"), OLD_SPELLINGS)
def test_old_spelling(word: str, lemma: str, voice: str, aspect: str) -> None:
    assert (lemma, voice, aspect) in {
        (a.feats.get("LEMMA", a.lemma), a.feats["VOICE"], a.feats["ASPECT"])
        for a in _analyses(word) if a.pos == "VERB"
    }


def test_old_spelling_of_mabuti() -> None:
    [good] = [a for a in _analyses("mabuti") if a.pos == "ADJ"]
    assert ("ADJ", good.lemma) in _pos_and_lemma("mabute")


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


@pytest.mark.parametrize(
    ("text", "pred", "subject"),
    [
        ("Nasa taas ng telebisyon ang relo.", None, "relos"),
        ("Binisita ni Juan ang hari.", "BISITA <SUBJ, OBJ-AGENT>", "hari"),
        ("Malinaw ang tubig.", "ADJ <SUBJ>", "tubig"),
        ("Matao ang palengke.", "ADJ <SUBJ>", "palengke"),
        ("Marumi ang damit.", "ADJ <SUBJ>", "damit"),
        ("Payag ang mga magulang.", "ADJ <SUBJ>", "magulang"),
        ("Pinakamakaluma ang bahay.", "ADJ <SUBJ>", "bahay"),
        ("Ang bastos ng lalake!", "ADJ <SUBJ>", "lalaki"),
        ("Ang pait ng ampalaya!", "ADJ <SUBJ>", "ampalaya"),
    ],
)
def test_new_word_in_a_clause(text: str, pred: str | None, subject: str) -> None:
    [top, *_] = _parses(text)
    assert _lemma(top, "SUBJ") == subject
    if pred is not None:
        assert top.feats["PRED"] == pred


@pytest.mark.parametrize("text", [
    "Awitin natin ang pambansang awit.",
    "Magkakaraoke sila samakalawa.",
    "Hindi sila magkakaraoke samakalawa.",
    "Magkasinsikip ang Maynila at Caloocan.",
    "Sumang-ayon si Ana.",  # not *suman* and a linker
    "Maglalaro kami ng pusoy dos.",
    "Medyo bulok na po ang mga prutas.",
    "Mataas ang alta presyon ng lolo.",
    "Kumain siya ng ice cream.",
    "Wow, ang laki ng bahay!",
])
def test_sentence_with_a_new_word_parses(text: str) -> None:
    assert _parses(text)


def _times(f: FStructure) -> list[FStructure]:
    """The clock time and the day among the adjuncts, or the object of
    *noong* and *tuwing*."""
    adjuncts = f.feats.get("ADJUNCT", ())
    assert isinstance(adjuncts, (set, frozenset, tuple, list))
    found = [a for a in adjuncts if isinstance(a, FStructure)]
    objects = [a.feats.get("OBJ") for a in found]
    return found + [o for o in objects if isinstance(o, FStructure)]


@pytest.mark.parametrize(
    ("text", "hour", "minutes"),
    [
        ("Natulog si Ben nang alas nuwebe kinse.", "9", "15"),
        ("Alas nuwebe kinse natulog si Ben.", "9", "15"),
        ("Natulog si Ben nang alas-dose singko.", "12", "5"),
        ("Natulog si Ben nang alas dose beynte singko.", "12", "25"),
        ("Natulog si Ben nang alas dose treynta y singko.", "12", "35"),
        ("Natulog si Ben nang alas diyes kuwarenta'y singko.", "10", "45"),
        ("Natulog si Ben nang alas diyes kuwarenta'y singko ng gabi.",
         "10", "45"),
        ("Natulog si Ben nang alas diyes y singko.", "10", "5"),
        ("Natulog si Ben nang alasotso kinse.", "8", "15"),
    ],
)
def test_minutes(text: str, hour: str, minutes: str) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == "TULOG <SUBJ>"
    assert (hour, minutes) in {
        (t.feats.get("TIME_VALUE"), t.feats.get("MINUTE_VALUE"))
        for t in _times(top)
    }


def test_half_past_after_nang() -> None:
    [top, *_] = _parses("Natulog si Ben nang alas diyes y medya.")
    assert ("10", "medya") in {
        (t.feats.get("TIME_VALUE"), t.feats.get("MINUTE_FRACTION"))
        for t in _times(top)
    }


def test_tagalog_number_is_not_minutes() -> None:
    assert not any(
        "MINUTE_VALUE" in t.feats
        for f in _parses("Natulog si Ben nang alas otso lima.")
        for t in _times(f)
    )


@pytest.mark.parametrize(
    ("text", "month", "day"),
    [
        ("Dumating siya noong ikalima ng Oktubre.", "oktubre", "5"),
        ("Dumating siya noong ikalabindalawa ng Hunyo.", "hunyo", "12"),
        ("Dumating siya noong ikadalawampu't lima ng Marso.", "marso", "25"),
        ("Dumating siya noong ikatatlumpu't isa ng Marso.", "marso", "31"),
        ("Dumating siya sa ikalima ng Hunyo.", "hunyo", "5"),
    ],
)
def test_day_of_the_month(text: str, month: str, day: str) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == "DATING <SUBJ>"
    assert (month, day) in {
        (t.feats.get("LEMMA"), t.feats.get("DAY_OF_MONTH"))
        for t in _times(top)
    }


@pytest.mark.parametrize("text", [
    "Mahigit na sampung bata ang dumating.",
    "Mahigit sampung bata ang dumating.",
])
def test_mahigit_is_more_than(text: str) -> None:
    [top, *_] = _parses(text)
    assert (top.feats["N_LEMMA"], top.feats["CARDINAL_VALUE"]) == ("bata", "10")
    assert top.feats["NUM_COMP"] == "GT"
    assert "ADJ" not in top.feats  # *na* isn't "already"


def test_mahigit_sa() -> None:
    [top, *_] = _parses("Bumili ako ng mahigit sa sampung aklat.")
    assert _lemma(top, "OBJ") == "aklat"
    obj = top.feats["OBJ"]
    assert isinstance(obj, FStructure)
    assert (obj.feats["CARDINAL_VALUE"], obj.feats["NUM_COMP"]) == ("10", "GT")


@pytest.mark.parametrize("text", [
    "Pang-ilan ka sa apat na magkakapatid?",
    "Pang-ilan si Ana?",
])
def test_pang_ilan(text: str) -> None:
    [top, *_] = _parses(text)
    assert (top.feats["Q_TYPE"], top.feats["WH_LEMMA"]) == ("WH", "pang-ilan")


@pytest.mark.parametrize(
    ("text", "pred", "lemmas"),
    [
        ("Nakainum siya ng lasun.", "INOM <SUBJ, OBJ>", {"OBJ": "lason"}),
        ("Si Juan, linutu niya ang pansit.", "LUTO <SUBJ, OBJ-AGENT>",
         {"SUBJ": "pansit"}),
        ("Pinutul ng magsasaka ang sungay.", "PUTOL <SUBJ, OBJ-AGENT>",
         {"SUBJ": "sungay", "OBJ-AGENT": "magsasaka"}),
    ],
)
def test_old_spelling_in_a_clause(
    text: str, pred: str, lemmas: dict[str, str]
) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == pred
    assert {name: _lemma(top, name) for name in lemmas} == lemmas
