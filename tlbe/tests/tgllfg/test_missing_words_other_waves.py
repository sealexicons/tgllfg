# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Words that audit waves 1, 4, 5 and 6 use and the lexicon lacked (#319)."""

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import (
    join_contractions,
    merge_hyphen_compounds,
    split_linker_ng,
    tokenize,
)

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

# Roots that the lexicon lacked as verbs (commit 5 of #319). A verb with -um-
# has no bare form of its own: *umorder* is both.
NEW_VERBS = [
    ("selos", "AV", "nagselos nagseselos magseselos magselos"),
    ("kolehiyo", "AV", "nagkolehiyo nagkokolehiyo magkokolehiyo magkolehiyo"),
    ("drum", "AV", "nagdram nagdadram magdadram magdram"),
    ("halik", "AV", "humalik humahalik hahalik"),
    ("halik", "DV", "hinalikan hinahalikan hahalikan halikan"),
    ("halik", "DV", "nahalikan nahahalikan mahahalikan mahalikan"),
    ("halik", "DV", "hinagkan hinahagkan hahagkan hagkan"),
    ("halik", "DV", "nahagkan nahahagkan mahahagkan mahagkan"),
    ("tanghal", "AV", "nagtanghal nagtatanghal magtatanghal magtanghal"),
    ("tanghal", "IV", "itinanghal itinatanghal itatanghal itanghal"),
    ("luhod", "AV", "lumuhod lumuluhod luluhod"),
    ("tapak", "AV", "tumapak tumatapak tatapak"),
    ("tapak", "DV", "tinapakan tinatapakan tatapakan tapakan"),
    ("tapak", "DV", "natapakan natatapakan matatapakan matapakan"),
    ("atras", "AV", "umatras umaatras aatras"),
    ("ambon", "AV", "umambon umaambon aambon"),
    ("order", "AV", "umorder umoorder oorder"),
    ("order", "OV", "inorder inoorder oorderin orderin"),
    ("reseta", "AV", "nagreseta nagrereseta magrereseta magreseta"),
    ("reseta", "IV", "inireseta inirereseta irereseta ireseta"),
    ("rekomenda", "AV",
     "nagrekomenda nagrerekomenda magrerekomenda magrekomenda"),
    ("rekomenda", "IV", "inirekomenda inirerekomenda irerekomenda irekomenda"),
    ("ahit", "AV", "nag-ahit nag-aahit mag-aahit mag-ahit"),
    ("ahit", "OV", "inahit inaahit aahitin ahitin"),
    ("aplay", "AV", "nag-aplay nag-aaplay mag-aaplay mag-aplay"),
    ("labo", "AV", "lumabo lumalabo lalabo"),
    ("tusok", "OV", "tinusok tinutusok tutusukin tusukin"),
    ("tusok", "OV", "natusok natutusok matutusok matusok"),
    ("tirahan", "AV", "nanirahan naninirahan maninirahan manirahan"),
    ("kislap", "AV", "kumislap kumikislap kikislap"),
    ("kislap", "AV", "nagkislapan nagkikislapan magkikislapan magkislapan"),
    ("anay", "AV", "inanay inaanay aanayin anayin"),
    ("gadgad", "OV", "ginadgad ginagadgad gagadgarin gadgarin"),
    ("ganti", "AV", "gumanti gumaganti gaganti"),
    ("ganti", "DV", "ginantihan ginagantihan gagantihan gantihan"),
    ("hawa", "AV", "nahawa nahahawa mahahawa mahawa"),
    ("tunog", "AV", "tumunog tumutunog tutunog"),
    ("huni", "AV", "humuni humuhuni huhuni"),
    ("tanglaw", "AV", "tumanglaw tumatanglaw tatanglaw"),
    ("alab", "AV", "nag-alab nag-aalab mag-aalab mag-alab"),
    ("siklab", "AV", "sumiklab sumisiklab sisiklab"),
    ("litaw", "AV", "lumitaw lumilitaw lilitaw"),
    ("litaw", "IV", "inilitaw inililitaw ililitaw ilitaw"),
    ("tugon", "IV", "itinugon itinutugon itutugon itugon"),
    ("gawad", "IV", "iginawad iginagawad igagawad igawad"),
    ("gawad", "DV", "ginawaran ginagawaran gagawaran gawaran"),
    ("lantad", "IV", "inilantad inilalantad ilalantad ilantad"),
    ("kait", "IV", "ipinagkait ipinagkakait ipagkakait ipagkait"),
    ("kait", "DV", "pinagkaitan pinagkakaitan pagkakaitan pagkaitan"),
    ("ampon", "AV", "nag-ampon nag-aampon mag-aampon mag-ampon"),
    ("ampon", "OV", "inampon inaampon aampunin ampunin"),
    ("botas", "AV", "nagbotas nagbobotas magbobotas magbotas"),
    ("meryenda", "AV", "nagmiryenda nagmimiryenda magmimiryenda magmiryenda"),
    ("bakuna", "AV", "nagpabakuna nagpapabakuna magpapabakuna magpabakuna"),
    ("bakuna", "DV", "binakunahan binabakunahan babakunahan bakunahan"),
    ("hanger", "AV", "nagpahanger nagpapahanger magpapahanger magpahanger"),
    ("party", "AV", "nagpaparti nagpapaparti magpapaparti magpaparti"),
    ("vacuum", "AV", "nagpavacuum nagpapavacuum magpapavacuum magpavacuum"),
    ("sugat", "DV", "nasugatan nasusugatan masusugatan masugatan"),
    ("bake", "AV", "nagbeyk nagbebeyk magbebeyk magbeyk"),
    ("bungkal", "AV", "nagbungkal nagbubungkal magbubungkal magbungkal"),
    ("bungkal", "OV", "binungkal binubungkal bubungkalin bungkalin"),
    ("lumbay", "AV", "nalumbay nalulumbay malulumbay malumbay"),
    ("pangarap", "AV", "nangarap nangangarap mangangarap mangarap"),
    ("pulot", "AV", "pumulot pumupulot pupulot"),
    ("pulot", "OV", "pinulot pinupulot pupulutin pulutin"),
    ("pulot", "OV", "napulot napupulot mapupulot mapulot"),
    ("dilat", "AV", "dumilat dumidilat didilat"),
    ("dilat", "IV", "idinilat idinidilat ididilat idilat"),
    ("parada", "AV", "pumarada pumaparada paparada"),
    ("retiro", "AV", "nagretiro nagreretiro magreretiro magretiro"),
    ("sang-ayon", "DV",
     "sinang-ayunan sinasang-ayunan sasang-ayunan sang-ayunan"),
    ("suhol", "AV", "nagsuhol nagsusuhol magsusuhol magsuhol"),
    ("suhol", "IV", "isinuhol isinusuhol isusuhol isuhol"),
    ("suhol", "DV", "sinuhulan sinusuhulan susuhulan suhulan"),
    ("suway", "AV", "sumuway sumusuway susuway"),
    ("suway", "OV", "sinuway sinusuway susuwayin suwayin"),
    ("tahak", "OV", "tinahak tinatahak tatahakin tahakin"),
    ("yapos", "AV", "yumapos yumayapos yayapos"),
    ("yapos", "OV", "yinapos yinayapos yayapusin yapusin"),
    ("kapit", "AV", "kumapit kumakapit kakapit"),
    ("may-ari", "AV", "nagmay-ari nagmamay-ari magmamay-ari magmay-ari"),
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


@pytest.mark.parametrize(
    ("lemma", "voice", "aspect", "form"),
    [
        (lemma, voice, aspect, form)
        for lemma, voice, forms in NEW_VERBS
        for aspect, form in zip(ASPECTS, forms.split(), strict=False)
    ],
)
def test_new_verb(lemma: str, voice: str, aspect: str, form: str) -> None:
    assert (lemma, voice, aspect) in {
        (a.feats.get("LEMMA", a.lemma), a.feats["VOICE"], a.feats["ASPECT"])
        for a in _analyses(form) if a.pos == "VERB"
    }


@pytest.mark.parametrize(
    ("word", "pos", "lemma"),
    [
        ("pagtatanghal", "NOUN", "tanghal"),
        ("pagdilat", "NOUN", "dilat"),
        ("pagkagradweyt", "NOUN", "gradweyt"),
        ("ampon", "NOUN", "ampon"),
        ("botas", "NOUN", "botas"),
        ("huni", "NOUN", "huni"),
        ("magnobyo", "NOUN", "magnobyo"),
        ("miryenda", "NOUN", "meryenda"),
        ("reseta", "NOUN", "reseta"),
        ("tunog", "NOUN", "tunog"),
        ("lantad", "ADJ", "lantad"),
        ("malabo", "ADJ", "labo"),
        ("paluhod", "ADJ", "paluhod"),
    ],
)
def test_word_of_a_new_verb_root(word: str, pos: str, lemma: str) -> None:
    assert (pos, lemma) in _pos_and_lemma(word)


@pytest.mark.parametrize("word", ["gadgadin", "ampunan", "tugunin"])
def test_verb_form_without_a_source_is_unknown(word: str) -> None:
    assert "VERB" not in {a.pos for a in _analyses(word)}


@pytest.mark.parametrize(
    ("text", "pred", "roles"),
    [
        ("Hinalikan ni David si Linda.", "HALIK <SUBJ, OBJ-AGENT>",
         {"SUBJ": "linda", "OBJ-AGENT": "david"}),
        ("Hinagkan ako ng nanay.", "HALIK <SUBJ, OBJ-AGENT>",
         {"OBJ-AGENT": "nanay"}),
        ("Tinapakan ng lalaki ang pusa.", "TAPAK <SUBJ, OBJ-AGENT>",
         {"SUBJ": "pusa", "OBJ-AGENT": "lalaki"}),
        ("Natapakan ng lalaki ang pusa.", "TAPAK <SUBJ, OBJ-AGENT>",
         {"SUBJ": "pusa", "OBJ-AGENT": "lalaki"}),
        ("Tumunog ang kampana.", "TUNOG <SUBJ>", {"SUBJ": "kampana"}),
        ("Umorder ako ng keyk.", "ORDER <SUBJ, OBJ>", {"OBJ": "cake"}),
        ("Nahawa ang bata ng sipon.", "HAWA <SUBJ, OBJ>",
         {"SUBJ": "bata", "OBJ": "sipon"}),
        ("Nahawa ang bata.", "HAWA <SUBJ>", {"SUBJ": "bata"}),
        ("Inanay ang mesa.", "ANAY <SUBJ>", {"SUBJ": "mesa"}),
        ("Nasugatan ang bata.", "SUGAT <SUBJ, OBJ-AGENT>", {"SUBJ": "bata"}),
        ("Gadgarin mo ang keso.", "GADGAD <SUBJ, OBJ-AGENT>",
         {"SUBJ": "keso"}),
        ("Napulot ko ang libro.", "PULOT <SUBJ, OBJ-AGENT>",
         {"SUBJ": "libro"}),
        ("Sinuway ng anak ang payo ng mga magulang.",
         "SUWAY <SUBJ, OBJ-AGENT>", {"SUBJ": "payo", "OBJ-AGENT": "anak"}),
        ("Nagbubungkal ng lupa ang aking tiyo.", "BUNGKAL <SUBJ, OBJ>",
         {"SUBJ": "tito", "OBJ": "lupa"}),
        ("Sinasang-ayunan ng mga tao ang batas.",
         "SANG-AYON <SUBJ, OBJ-AGENT>",
         {"SUBJ": "batas", "OBJ-AGENT": "tao"}),
        ("Ipinagkait ng hari ang lupa.", "KAIT <SUBJ, OBJ-AGENT>",
         {"SUBJ": "lupa", "OBJ-AGENT": "hari"}),
    ],
)
def test_new_verb_in_a_clause(
    text: str, pred: str, roles: dict[str, str]
) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == pred
    assert {name: _lemma(top, name) for name in roles} == roles


@pytest.mark.parametrize("text", [
    "Aambon daw mamayang hapon.",
    "Umambon kahapon.",
    "Nagselos si Raffy kay Andrew.",
    "Naninirahan ang diwata sa bundok.",
    "Lumakad nang paluhod si Mario.",
    "Paluhod na lumakad sa simbahan si Mario.",
    "Pumarada kayo sa harap ng gusali.",
])
def test_sentence_with_a_new_verb_parses(text: str) -> None:
    assert _parses(text)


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


def test_old_spelling_of_mabuti() -> None:
    [good] = [a for a in _analyses("mabuti") if a.pos == "ADJ"]
    assert ("ADJ", good.lemma) in _pos_and_lemma("mabute")


@pytest.mark.parametrize("word", ["tuyuhin", "patawadin"])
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
        ("Dumating si Dr. Magpayo.", "DATING <SUBJ>", {"SUBJ": "dr. magpayo"}),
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
        ("Nakainom siya ng lason.", "INOM <SUBJ, OBJ>", {"OBJ": "lason"}),
        ("Si Juan, linuto niya ang pansit.", "LUTO <SUBJ, OBJ-AGENT>",
         {"SUBJ": "pansit"}),
        ("Pinutol ng magsasaka ang sungay.", "PUTOL <SUBJ, OBJ-AGENT>",
         {"SUBJ": "sungay", "OBJ-AGENT": "magsasaka"}),
    ],
)
def test_modern_spelling_in_a_clause(
    text: str, pred: str, lemmas: dict[str, str]
) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == pred
    assert {name: _lemma(top, name) for name in lemmas} == lemmas


def _norms(text: str) -> list[str]:
    tokens = split_linker_ng(join_contractions(tokenize(text)))
    return [t.norm for t in merge_hyphen_compounds(tokens)]


@pytest.mark.parametrize(
    ("text", "lemma"),
    [
        ("Palakad-lakad si Ben sa labas.", "palakad-lakad"),
        ("Palaboy-laboy sa kalye ang mga estudyante kahapon.", "palaboy-laboy"),
        ("Patingin-tingin ang bata sa mga bisita.", "patingin-tingin"),
        ("Paupo-upo na lang ang mga tagalinis.", "paupo-upo"),
        ("Pasayaw-sayaw si Ana ngayon.", "pasayaw-sayaw"),
        ("Patayu-tayo ang mga bata.", "patayu-tayo"),
        ("Patayo-tayo ang mga bata.", "patayu-tayo"),
    ],
)
def test_done_off_and_on(text: str, lemma: str) -> None:
    """*Pa-* and the doubled root (Zamar 2023 §5.3.2)."""
    [top, *_] = _parses(text)
    assert (top.feats["ADJ_LEMMA"], top.feats["REDUP_SEM"]) == (lemma, "CASUAL")


@pytest.mark.parametrize("word", ["gustong-gusto", "gustung-gusto"])
def test_doubled_gusto(word: str) -> None:
    """It takes the same objects and clauses as *gusto*."""
    [top, *_] = _parses(f"{word.capitalize()} niyang maglaro sa kalsada.")
    assert top.feats["PRED"] == "WANT <SUBJ, XCOMP>"
    [top, *_] = _parses(f"{word.capitalize()} ko ang sarsa.")
    [plain, *_] = _parses("Gusto ko ang sarsa.")
    assert top.feats["PRED"] == plain.feats["PRED"]
    assert _lemma(top, "SUBJ") == "sarsa"


@pytest.mark.parametrize("text", [
    "Sabay-sabay silang kumain.",
    "Sabay-sabay ang mga bata.",
    "Maya-maya, narinig ko si Juan na sumigaw.",
    "Dumating siya maya-maya.",
])
def test_sentence_with_a_doubled_word_parses(text: str) -> None:
    assert _parses(text)


def test_maya_maya_is_a_time() -> None:
    assert _pos_and_lemma("maya-maya") == {("ADV", "maya-maya")}


@pytest.mark.parametrize(
    ("text", "norms"),
    [
        ("p'ano ba", ["paano", "ba"]),
        ("P’ano ba", ["paano", "ba"]),
        ("ganu'n lang", ["ganoon", "lang"]),
        ("gano'n lang", ["ganoon", "lang"]),
        ("'yung sine", ["'", "yun", "-ng", "sine"]),
        # Only when nothing is between the letters and the apostrophe
        ("ganu 'n lang", ["ganu", "'", "n", "lang"]),
    ],
)
def test_contraction(text: str, norms: list[str]) -> None:
    assert _norms(text) == norms


def test_contraction_keeps_its_place_in_the_text() -> None:
    [token, _] = join_contractions(tokenize("P'ano ba"))
    assert (token.surface, token.start, token.end) == ("Paano", 0, 5)


def test_apostrophes_of_two_contractions_are_not_quotation_marks() -> None:
    [top, *_] = _parses("P'ano ba iluto 'yan?")
    [full, *_] = _parses("Paano ba iluto iyan?")
    assert top.feats["PRED"] == full.feats["PRED"]
    assert top.feats["WH_LEMMA"] == "paano"


@pytest.mark.parametrize(
    ("word", "deixis"),
    [
        ("'yong", "DIST"), ("‘yung", "DIST"), ("yung", "DIST"),
        ("'yang", "MED"),
    ],
)
def test_short_demonstrative_before_a_noun(word: str, deixis: str) -> None:
    [top, *_] = _parses(f"Napanood mo na ba {word} sine?")
    assert top.feats["PRED"] == "NOOD <SUBJ, OBJ-AGENT>"
    subj = top.feats["SUBJ"]
    assert isinstance(subj, FStructure)
    assert (subj.feats["LEMMA"], subj.feats["DEIXIS"]) == ("sine", deixis)


@pytest.mark.parametrize("text", [
    "Oo, ito nga 'yun.",
    "'Wag kang matulog diyan.",
    "Wag mong kainin 'yan.",
    "Hindi sila nakapag-text sa akin.",
    "Kung kailangan mo ang tulong ko, mag-text ka lang sa akin!",
    "Mag-spray ka nang alas tres.",
    "Kailan nagka-emergency si Dr. Dancel?",
    "Mag-window-shopping tayo.",
    "Makakapag-retiro na ako sa trabaho.",
    "Kumuha ng mga x-rays ang mga doktor.",
    "Nag-aaral ako ng pre-med.",
])
def test_sentence_with_a_short_or_hyphenated_word_parses(text: str) -> None:
    assert _parses(text)


@pytest.mark.parametrize(
    ("word", "pos", "lemma"),
    [
        ("wag", "PART", "huwag"),
        ("yun", "DET", "iyon"),
        ("e", "PART", "eh"),
        ("mag-window-shopping", "VERB", "window-shopping"),
        ("nagwi-window-shopping", "VERB", "window-shopping"),
        ("magte-text", "VERB", "text"),
        ("nagka-emergency", "VERB", "emergency"),
        ("pan-down", "ADJ", "pan-down"),
        ("x-ray", "NOUN", "x-ray"),
        ("x-rays", "NOUN", "x-ray"),
        ("pre-med", "NOUN", "pre-med"),
    ],
)
def test_short_or_hyphenated_word(word: str, pos: str, lemma: str) -> None:
    assert (pos, lemma) in _pos_and_lemma(word)


def test_quotation_marks_are_still_quotation_marks() -> None:
    [top, *_] = _parses("Ano ang ‘bata’?")
    [ascii_, *_] = _parses("Ano ang 'bata'?")
    assert top.feats["PRED"] == ascii_.feats["PRED"]
    assert _parses("‘Kumain ako.’")


def _adjunct_lemmas(f: FStructure) -> set[object]:
    adjuncts = f.feats.get("ADJUNCT", ())
    assert isinstance(adjuncts, (set, frozenset, tuple, list))
    return {a.feats.get("LEMMA") for a in adjuncts if isinstance(a, FStructure)}


@pytest.mark.parametrize("eh", ["E", "Eh", "E,", "Eh,"])
def test_eh_opens_a_sentence(eh: str) -> None:
    """*E* is a spelling of *eh*."""
    [top, *_] = _parses(f"{eh} ano ang sinabi mo?")
    assert (top.feats["Q_TYPE"], top.feats["WH_LEMMA"]) == ("WH", "ano")
    assert "eh" in _adjunct_lemmas(top)
    [top, *_] = _parses(f"{eh} hindi umalis si Ana.")
    assert (top.feats["PRED"], top.feats["POLARITY"]) == ("ALIS <SUBJ>", "NEG")


@pytest.mark.parametrize("eh", ["e", "eh"])
def test_eh_after_dapat_and_at_the_end(eh: str) -> None:
    [top, *_] = _parses(f"Dapat {eh} hindi na sumayaw pa si Ana.")
    assert top.feats["PRED"] == "DAPAT <SUBJ, XCOMP>"
    assert _lemma(top, "SUBJ") == "ana"
    assert "eh" in _adjunct_lemmas(top)
    [top, *_] = _parses(f"Masakit ang ulo ko, {eh}.")
    assert "eh" in _adjunct_lemmas(top)


@pytest.mark.parametrize("eh_di", ["Eh, di", "Eh di", "E di", "E, di"])
def test_eh_di_is_so_then(eh_di: str) -> None:
    """Its *di* isn't the negative."""
    parses = _parses(f"{eh_di} umalis si Ana.")
    assert parses
    for f in parses:
        assert f.feats["PRED"] == "ALIS <SUBJ>"
        assert "POLARITY" not in f.feats
        assert "eh di" in _adjunct_lemmas(f)


@pytest.mark.parametrize(
    ("word", "lemma"),
    [("tulong-tulong", "tulung-tulong"), ("linggo-linggo", "linggu-linggo")],
)
def test_doubled_word_that_keeps_its_o(word: str, lemma: str) -> None:
    assert _pos_and_lemma(word) == _pos_and_lemma(lemma)
    assert lemma in {found for _, found in _pos_and_lemma(word)}


@pytest.mark.parametrize("text", [
    "Kumain ka ulit.", "Umalis si Ana ulit.",
    "Mag-spray ka ulit nang alas tres.",
])
def test_ulit_is_again(text: str) -> None:
    [top, *_] = _parses(text)
    assert "ulit" in _adjunct_lemmas(top)


@pytest.mark.parametrize("text", [
    "E di siya umalis.", "E, di siya umalis.", "Eh di ko kinain ang isda.",
])
def test_di_before_a_pronoun_is_not(text: str) -> None:
    """The short *hindi* pulls the pronoun after it."""
    parses = _parses(text)
    assert parses
    for f in parses:
        assert f.feats["POLARITY"] == "NEG"
        assert "eh" in _adjunct_lemmas(f)


def test_mag_isa_is_only_an_adverb() -> None:
    assert _pos_and_lemma("mag-isa") == {("ADV", "mag-isa")}
    [top] = _parses("Mag-isa siya.")
    assert top.feats["ADV_LEMMA"] == "mag-isa"


def test_nag_iisa_is_an_adjective() -> None:
    assert _pos_and_lemma("nag-iisa") == {("ADJ", "nag-iisa")}
    [top, *_] = _parses("Hindi ka nag-iisa.")
    assert top.feats["ADJ_LEMMA"] == "nag-iisa"


@pytest.mark.parametrize("word", ["takpan", "takipan", "tinakpan", "tinakipan"])
def test_takip_may_keep_its_vowel(word: str) -> None:
    """R&G, *Intermediate*, calls the loss optional."""
    assert ("VERB", "takip") in _pos_and_lemma(word)


def test_gising_is_awake() -> None:
    [top, *_] = _parses("Gising siya.")
    assert top.feats["ADJ_LEMMA"] == "gising"


@pytest.mark.parametrize("text", [
    "Matabang ang pakwan.", "Matabang na matabang ang pakwan.", "Matabang ito.",
])
def test_matabang_is_bland(text: str) -> None:
    [top, *_] = _parses(text)
    assert top.feats["ADJ_LEMMA"] == "tabang"


def test_matabang_before_a_noun_is_fat() -> None:
    [top, *_] = _parses("Kumain ang matabang bata.")
    assert "taba" in str(top.feats["SUBJ"])
    assert "tabang" not in str(top.feats["SUBJ"])


@pytest.mark.parametrize(("text", "lemma"), [
    ("Malaki ang barong-barong.", "barong-barong"),
    ("Malaki ang dami-dami ng isda.", "dami"),
    ("Mahal nila ang isa't isa.", "isa at isa"),
    ("Mahal nila ang isa't-isa.", "isa at isa"),
])
def test_doubled_noun(text: str, lemma: str) -> None:
    [top, *_] = _parses(text)
    assert _lemma(top, "SUBJ") == lemma


def test_lahat_lahat_is_all() -> None:
    [word] = _analyses("lahat-lahat")
    assert (word.pos, word.feats["LEMMA"]) == ("Q", "lahat")


def test_mayat_maya_is_every_now_and_then() -> None:
    [top, *_] = _parses("Kumakain siya maya't maya.")
    assert "maya at maya" in _adjunct_lemmas(top)


@pytest.mark.parametrize(("variant", "lemma"), [
    ("dies", "diyes"), ("beynte", "bente"), ("treynta", "trenta"),
    ("isanlibo", "sanlibo"),
])
def test_other_spelling_of_a_number(variant: str, lemma: str) -> None:
    assert {a.feats.get("LEMMA") for a in _analyses(variant)} == {lemma}
