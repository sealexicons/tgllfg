# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Words that audit waves 2 and 3 use and the lexicon lacked (#318)."""

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import merge_hyphen_compounds, split_linker_ng, tokenize

ASPECTS = ("PFV", "IPFV", "CTPL", "CTPL")

# Root, voice, then the completed, incompleted, contemplated and bare form.
PARADIGMS = [
    # Ability, in each voice
    ("bili", "AV", "nakabili nakakabili makakabili makabili"),
    ("bayad", "AV", "nakapagbayad nakakapagbayad makakapagbayad makapagbayad"),
    ("bayad", "AV", "nakapagbayad nakapagbabayad makapagbabayad makapagbayad"),
    ("aral", "AV", "nakapag-aral nakakapag-aral makakapag-aral makapag-aral"),
    ("bili", "OV", "nabili nabibili mabibili mabili"),
    ("tulong", "DV", "natulungan natutulungan matutulungan matulungan"),
    ("tulong", "IV", "naitulong naitutulong maitutulong maitulong"),
    ("sabi", "DV", "napagsabihan napagsasabihan mapagsasabihan mapagsabihan"),
    # Causatives, in each voice
    ("dala", "AV", "nagpadala nagpapadala magpapadala magpadala"),
    ("alis", "OV", "pinaalis pinaaalis paaalisin paalisin"),
    ("tulog", "OV", "pinatulog pinatutulog patutulugin patulugin"),
    ("kita", "IV", "ipinakita ipinapakita ipapakita ipakita"),
    ("kita", "IV", "ipinakita ipinakikita ipakikita ipakita"),
    ("sabi", "DV", "pinasabihan pinasasabihan pasasabihan pasabihan"),
    ("gawa", "IV", "ipinagpagawa ipinagpapagawa ipagpapagawa ipagpagawa"),
    # With others
    ("sama", "AV", "nakisama nakikisama makikisama makisama"),
    ("usap", "DV", "pinakiusapan pinakikiusapan pakikiusapan pakiusapan"),
    ("sayaw", "AV", "nagsayawan nagsasayawan magsasayawan magsayawan"),
    ("hiya", "AV", "nagkahiyaan nagkakahiyaan magkakahiyaan magkahiyaan"),
    ("tiwala", "DV",
     "pinagkatiwalaan pinagkakatiwalaan pagkakatiwalaan pagkatiwalaan"),
    # An -in verb that never has -in
    ("iwan", "OV", "iniwan iniiwan iiwan iwan"),
    ("iwan", "OV", "naiwan naiiwan maiiwan maiwan"),
    # The reason
    ("galit", "IV", "ikinagalit ikinagagalit ikagagalit ikagalit"),
    ("takot", "IV", "kinatakot kinatatakot katatakot katakot"),
    # Without an agent
    ("kasal", "AV", "ikinasal ikinakasal ikakasal ikasal"),
    ("gutom", "AV", "ginutom ginugutom gugutumin gutumin"),
    ("mahal", "AV", "napamahal napapamahal mapapamahal mapamahal"),
    # Roots that end in a glottal stop have no -h-
    ("bati", "OV", "binati binabati babatiin batiin"),
    ("turo", "DV", "tinuruan tinuturuan tuturuan turuan"),
    # mang- before h keeps both sounds
    ("huli", "AV", "nanghuli nanghuhuli manghuhuli manghuli"),
    ("huli", "OV", "nahuli nahuhuli mahuhuli mahuli"),
    # Other new roots and classes
    ("alis", "OV", "inalis inaalis aalisin alisin"),
    ("payag", "DV", "pinayagan pinapayagan papayagan payagan"),
    ("kalimot", "DV", "kinalimutan kinakalimutan kakalimutan kalimutan"),
    ("tama", "DV", "tinamaan tinatamaan tatamaan tamaan"),
    ("intindi", "DV", "naintindihan naiintindihan maiintindihan maintindihan"),
    ("tapat", "IV", "ipinagtapat ipinagtatapat ipagtatapat ipagtapat"),
    ("utos", "IV", "iniutos iniuutos iuutos iutos"),
    ("wala", "IV", "naiwala naiwawala maiwawala maiwala"),
]

# Word, part of speech, lemma, and a feature that it has.
WORDS = [
    # ka- on an adjective: how much
    ("kaganda", "ADJ", "ganda", "INTENSIFIER"),
    ("kaliit", "ADJ", "liit", "INTENSIFIER"),
    ("karunong", "ADJ", "runong", "INTENSIFIER"),
    # naka- on a garment, a colour or a vehicle
    ("nakadamit", "ADJ", "damit", "PREDICATIVE"),
    ("naka-amerikana", "ADJ", "amerikana", "PREDICATIVE"),
    ("nakapula", "ADJ", "pula", "PREDICATIVE"),
    ("nakakotse", "ADJ", "kotse", "PREDICATIVE"),
    # nakaka-: causing a feeling
    ("nakakahiya", "ADJ", "hiya", "PREDICATIVE"),
    ("nakakatakot", "ADJ", "takot", "PREDICATIVE"),
    # Degree and number
    ("nakakabata", "ADJ", "bata", "PREDICATIVE"),
    ("pinakabata", "ADJ", "bata", "PREDICATIVE"),
    ("pinakamaiingay", "ADJ", "ingay", "PREDICATIVE"),
    ("luluma", "ADJ", "luma", "PREDICATIVE"),
    ("makukulay", "ADJ", "kulay", "PREDICATIVE"),
    # Names of actions
    ("pagbili", "NOUN", "bili", "NOMINALIZED"),
    ("pagbibigay", "NOUN", "bigay", "NOMINALIZED"),
    ("pag-iisip", "NOUN", "isip", "NOMINALIZED"),
    ("pagkagawa", "NOUN", "gawa", "NOMINALIZED"),
    ("pagkakagawa", "NOUN", "gawa", "NOMINALIZED"),
    ("pakikisama", "NOUN", "sama", "NOMINALIZED"),
]

# The words of roots that the lexicon had, apart from those above.
KNOWN = """
handaan paghahanda pinanggalingan manggaling nanggaling pinagkagalitan
nagkagalit nagmamalaki kakilala magkakilala makilala magtutulungan lumiwanag
paliwanag sumira nasiraan pinulaan mapulang nagulat pinasasama pagsasamahan
nasama nagbago mababago magbago tandang katandaan pagtanda tumakot takutin
nagtapat humusay bumuti igagalang tumaas humaba nagkakaintindihan
nakakaintindi nakaintinding humihina pagtayo pinagpatungan nagpasaya
nagmamadali kapareho nakaputing nabubusog magkasya pagkakaiba kalayo
masuwerte masarapan nagkakagulo tinatamad kapusin palihim ibukas aayawan
kahirapan nagpapalinis paglilinis ibabalot binata bumata nagbabata mag-anak
inaanak balutan balutang pagsasalita itatanong itanong itinanong pintuan
nagbantay binabantayan tagapagbantay mahalaga kahalagahan magpinsang
pagtitinginan kasamahan makakasama bilangguan pinagsulatan ipinangsulat
hagdanan sasabunin pinakamaanghang nag-abogado napangasawa kinalabasan
bumuhos ibuhos binaha nagbaha maalaala isinigaw harapan magasin matulin
pang-umaga pakikumusta makumusta namumukhaan kamukha mag-tagalog bumisita
kababayan pakisabihan nasasabihan nagdadamit magdamit magkamay pagluto
ipagluluto pagluluto maginoo magpaiksamen mag-iksamen pagtaba mataba
pagbabayad pinauutang paghahalaman magkakaibigan pagkakaibigan
magkakaibigang pag-usapan pag-uusap tagapag-alaga nagparaan pagpuna ipatawag
itawag nagpapasensiya kalaro magsarili madadala padala paglakad nadaan
dadaanan magastos nagkakabalitaan pag-ibig iniaalay gulayan madahon
nakakapag-almusal pagsisimula nakakaapat pumipito mapag-alis makakaalis
magagawa nagpagawa magawa nagawa pagtugtog pagsakay katagal matagal
natagalan huminto hihinto paghinto makakayari mayari yaring pagtuturo
pagtuturuan ibinulong sipag galang kapasyahan kagamitan tatakbuhan tinatakbo
nabasa basag maaabot maabot naabutan iabot pinag-aaralan maisip naisipan
naiinom pag-inom maiinom nakakakita nagbibilang pagbilang inihagis naipon
nasilip pagdalaw pagbagsak paglundag pagtawid kaligtasan makakatanggap
pabitin ilubog pag-iiyak iniiyak nag-iiyakan paiyakin tagpong bayong
nasalubong inirereklamo makalimutan isasaing mabawasan magpatahi tulugan
nagpapatulog pagsagot sagutan pasyalan mapasyal pinapunta mapupunta
kayabangan pabirong paalala pagbati nagbati nagbabati magbati ipinilit
nakapagtataka sasapitin pinatigil pinag-aawayan pinag-awayan kaaway
nagpapatahan matunaw kahulugan ipinagtatampo tampuhan pagdaing pagsusugal
pagsasayaw pinaghahaluan manghiram pinagsusuntok pagbantaan matuluyang
makakapasok kainit nag-kalma
""".split()


# New nouns, and nouns whose root was only a verb or an adjective.
NEW_NOUNS = """
sagot negosyo suot baro drayber kaibahan marka bagay ispeling pasok payo piyesa
talumpati taya tenis unibersidad anyaya baon barya bati bulanglang gobyerno
gunting imbitasyon kalesa kamera kundiman kutis laman maestro manika maysakit
modista nilaga pasyente propesor senador serbesa takbo aksidente ale alkalde
amoy aritmetika asenso atis awa bagoong balut bangka bida bunga cake eleksiyon
hinanakit hipon hukbo interes istorya kabisera kain kasal kasinungalingan
katangian komedya kuna labuyo leksiyon ligaw ligaya makinilya mali mangingisda
manliligaw mapa maraton maybahay milya museo nars opisyal paanyaya pabrika pag-asa
pakipot paligsahan pangako pasigan pasyal pison plano programa prusisyon pugad
puhunan pulubi resulta rosaryo sako salas salu-salo sastre sigarilyo sikmura
solar summer supot tiket tinda tsinelas tubo tugtog uwi
""".split()

# Spelling variants, and the word that they stand for.
VARIANTS = [
    ("balot", "balut"),
    ("diyep", "dyip"),
    ("eleksyon", "eleksiyon"),
    ("iskuwela", "eskwela"),
    ("iskuwelahan", "eskwelahan"),
    ("iskwela", "eskwela"),
    ("manyika", "manika"),
    ("parti", "party"),
    ("probinsya", "probinsiya"),
    ("sala", "salas"),
]

# Word and lemma of the new adjectives.
NEW_ADJECTIVES = [
    ("ayos", "ayos"),
    ("balot", "balot"),
    ("bihis", "bihis"),
    ("kaawa-awa", "kaawa-awa"),
    ("magara", "gara"),
    ("maliksi", "liksi"),
    ("mali", "mali"),
    ("nakaraan", "nakaraan"),
    ("pandak", "pandak"),
    ("pangit", "pangit"),
    ("takda", "takda"),
    ("tubo", "tubo"),
]


def _analyses(word: str) -> list[MorphAnalysis]:
    tokens = analyze_tokens(merge_hyphen_compounds(split_linker_ng(tokenize(word))))
    return tokens[0]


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
    lemma = {"kalimot": "limot"}.get(lemma, lemma)
    assert (lemma, voice, aspect) in {
        (a.lemma, a.feats["VOICE"], a.feats["ASPECT"])
        for a in _analyses(form) if a.pos == "VERB"
    }


@pytest.mark.parametrize(("word", "pos", "lemma", "feat"), WORDS)
def test_derived_word(word: str, pos: str, lemma: str, feat: str) -> None:
    assert any(
        a.pos == pos and a.lemma == lemma and a.feats.get(feat) is True
        for a in _analyses(word)
    )


@pytest.mark.parametrize("word", KNOWN)
def test_word_is_known(word: str) -> None:
    assert all(a.pos != "_UNK" for a in _analyses(word))


@pytest.mark.parametrize(
    ("word", "lemma"), [(word, word) for word in NEW_NOUNS] + VARIANTS
)
def test_new_noun(word: str, lemma: str) -> None:
    assert ("NOUN", lemma) in {
        (a.pos, a.feats.get("LEMMA", a.lemma)) for a in _analyses(word)
    }


@pytest.mark.parametrize(("word", "lemma"), NEW_ADJECTIVES)
def test_new_adjective(word: str, lemma: str) -> None:
    assert ("ADJ", lemma) in {(a.pos, a.lemma) for a in _analyses(word)}


@pytest.mark.parametrize("word", ["batihin", "turuhan", "iwanin", "iiwanin"])
def test_wrong_form_is_unknown(word: str) -> None:
    assert [a.pos for a in _analyses(word)] == ["_UNK"]


def test_no_analysis_is_listed_twice() -> None:
    """Two cells can make the same form of a root in *ka-*."""
    for word in ("nakakakain", "makakakita", "papasukin"):
        found = _analyses(word)
        assert all(a not in found[:i] for i, a in enumerate(found))


@pytest.mark.parametrize(
    ("text", "pred", "roles"),
    [
        # An intransitive verb: the one made to act is the subject.
        ("Pinaalis ni Derek si Marvin.", "CAUSE-ALIS <SUBJ, OBJ-CAUSER>",
         {"SUBJ": "marvin", "OBJ-CAUSER": "derek"}),
        # A transitive one can have its object too.
        ("Pinatawag ng nanay ang bata ng doktor.",
         "CAUSE-TAWAG <SUBJ, OBJ-CAUSER, OBJ-PATIENT>",
         {"SUBJ": "bata", "OBJ-CAUSER": "nanay", "OBJ-PATIENT": "doktor"}),
        ("Nagpagawa si Ben ng bahay.", "CAUSE-GAWA <SUBJ, OBJ>",
         {"SUBJ": "ben", "OBJ": "bahay"}),
        ("Nagpapatulog ang nanay ng bata.", "CAUSE-TULOG <SUBJ, OBJ>",
         {"SUBJ": "nanay", "OBJ": "bata"}),
        ("Ipinakita ni Ben ang bahay.", "CAUSE-KITA <SUBJ, OBJ-AGENT>",
         {"SUBJ": "bahay", "OBJ-AGENT": "ben"}),
    ],
)
def test_causative_parse(text: str, pred: str, roles: dict[str, str]) -> None:
    assert any(
        f.feats.get("PRED") == pred
        and all(_lemma(f, name) == lemma for name, lemma in roles.items())
        for f in _parses(text)
    )


@pytest.mark.parametrize(
    ("text", "subject", "agent"),
    [
        ("Papayagan siya ng tatay.", None, "tatay"),
        ("Tinamaan ng kidlat si Miguel.", "miguel", "kidlat"),
        ("Nabili ni Ursula ang isda.", "isda", "ursula"),
        ("Iniwan ni Ben ang bata.", "bata", "ben"),
    ],
)
def test_agent_and_subject(text: str, subject: str | None, agent: str) -> None:
    [top, *_] = _parses(text)
    assert _lemma(top, "OBJ-AGENT") == agent
    assert _lemma(top, "SUBJ") == subject


@pytest.mark.parametrize(
    "text",
    [
        "Tinatamad si Ben.",
        "Ikakasal si Rosa sa Hunyo.",
        "Kaganda ng bahay!",
        "Nakapula ang babae.",
        "Ang sipag ng bata!",
    ],
)
def test_sentence_parses(text: str) -> None:
    assert _parses(text)


@pytest.mark.parametrize(
    ("text", "pred"),
    [
        # Words that are spelled alike
        ("Nabasa si Jane.", "BASA <SUBJ>"),            # got wet, not READ
        ("Masama ang loob niya.", "ADJ <SUBJ>"),       # bad, not "go along"
        ("Nakakatakot siya.", "ADJ <SUBJ>"),           # not "can be afraid"
        # Coming to a stop and standing up have no object.
        ("Huminto ang kotse sa gitna ng daan.", "HINTO <SUBJ>"),
        ("Tumayo ang bata sa gitna ng bahay.", "TAYO <SUBJ>"),
    ],
)
def test_top_reading(text: str, pred: str) -> None:
    assert _parses(text)[0].feats["PRED"] == pred


@pytest.mark.parametrize(
    ("text", "subject"),
    [
        ("Malakas ang negosyo ni Fred.", "negosyo"),
        ("Mabili ang tinda ko.", "tinda"),
        ("Ginawa ng modista ang baro.", "baro"),
        ("Mabagal ang takbo ng kalesa.", "takbo"),
        ("Pangit ang sine.", "sine"),
        ("Nahulog ang bata sa kuna.", "bata"),
    ],
)
def test_subject_of_top_reading(text: str, subject: str) -> None:
    assert _lemma(_parses(text)[0], "SUBJ") == subject


@pytest.mark.parametrize("text", ["Ang bagal ng kotse!", "Ang gara ng kotse mo!"])
def test_how_exclamation(text: str) -> None:
    assert any(f.feats.get("EXCLAM") is True for f in _parses(text))


@pytest.mark.parametrize("text", ["Nagpunta ako sa post office.", "Masarap ang leche flan."])
def test_compound_noun(text: str) -> None:
    assert _parses(text)


def test_wrapped_up_is_not_an_egg() -> None:
    assert _parses("Balut na balot sila.")[0].feats["PRED"] == "ADJ <SUBJ>"
