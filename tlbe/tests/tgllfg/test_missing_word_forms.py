# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Words that audit waves 2 and 3 use and the lexicon lacked (#318)."""

import pytest

from tgllfg.core.common import FStructure, MorphAnalysis
from tgllfg.core.pipeline import parse_text
from tgllfg.morph import analyze_tokens
from tgllfg.text import (
    merge_hyphen_compounds,
    split_apostrophe_t,
    split_apostrophe_y,
    split_enclitics,
    split_linker_ng,
    tokenize,
)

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
    # New verb roots (commit 4 of #318)
    ("puri", "OV", "pinuri pinupuri pupurihin purihin"),
    ("kumbida", "AV", "nangumbida nangungumbida mangungumbida mangumbida"),
    ("ligaw", "AV", "nanligaw nanliligaw manliligaw manligaw"),
    ("tanggol", "IV", "ipinagtanggol ipinagtatanggol ipagtatanggol ipagtanggol"),
    ("sauli", "IV", "isinauli isinasauli isasauli isauli"),
    ("daos", "IV", "idinaos idinaraos idaraos idaos"),
    ("suri", "OV", "sinuri sinusuri susuriin suriin"),
    ("ligaw", "AV", "nagligawan nagliligawan magliligawan magligawan"),
    ("palo", "AV", "namalo namamalo mamamalo mamalo"),
    ("tiwala", "AV", "naniwala naniniwala maniniwala maniwala"),
    ("panaginip", "AV", "nanaginip nananaginip mananaginip managinip"),
    ("antok", "AV", "inantok inaantok aantukin antukin"),
    ("alam", "OV", "nalaman nalalaman malalaman malaman"),
    ("ramdam", "DV", "naramdaman nararamdaman mararamdaman maramdaman"),
    ("kamit", "DV", "nakamtan nakakamtan makakamtan makamtan"),
    ("luha", "OV", "pinaluha pinaluluha paluluhain paluhain"),
    ("nood", "AV", "nanuod nanunuod manunuod manuod"),
    # Becoming without something: the one who loses it is the subject.
    ("wala", "AV", "nawalan nawawalan mawawalan mawalan"),
    ("ubos", "AV", "naubusan nauubusan mauubusan maubusan"),
    ("ubos", "AV", "nabusan nabubusan mabubusan mabusan"),
    ("patay", "AV", "namatayan namamatayan mamamatayan mamatayan"),
    # pang-...-an, pa-...-an without a causer, and ka-...-an
    ("tiwala", "DV", "pinaniwalaan pinaniniwalaan paniniwalaan paniwalaan"),
    ("kinig", "DV", "pinakinggan pinakikinggan pakikinggan pakinggan"),
    ("baya", "DV", "pinabayaan pinababayaan pababayaan pabayaan"),
    ("lugod", "DV", "kinalugdan kinalulugdan kalulugdan kalugdan"),
    # mapag-: to come to know
    ("tanto", "OV", "napagtanto napagtatanto mapagtatanto mapagtanto"),
    ("hulo", "OV", "napaghulo napaghuhulo mapaghuhulo mapaghulo"),
    # papag-...-in: to make someone do a *mag-* action
    ("trabaho", "OV",
     "pinapagtrabaho pinapagtatrabaho papagtatrabahuhin papagtrabahuhin"),
    # manga-: of several
    ("bulok", "AV", "nangabulok nangabubulok mangabubulok mangabulok"),
    # Words that begin a sentence (commit 6 of #318)
    ("bukas", "DV", "binuksan binubuksan bubuksan buksan"),
    ("tikim", "DV", "tinikman tinitikman titikman tikman"),
    ("tingin", "DV", "tiningnan tinitingnan titingnan tingnan"),
    ("dinig", "OV", "dininig dinirinig diringgin dinggin"),
    ("laba", "DV", "nilabhan nilalabhan lalabhan labhan"),
    ("sakit", "DV", "sinaktan sinasaktan sasaktan saktan"),
    ("sakit", "DV", "nasaktan nasasaktan masasaktan masaktan"),
    ("tawid", "OV", "tinawid tinatawid tatawirin tawirin"),
    ("hubad", "OV", "hinubad hinuhubad huhubarin hubarin"),
    ("ihip", "DV", "hinipan hinihipan hihipan hipan"),
    ("galit", "DV", "pinagalitan pinapagalitan papagalitan pagalitan"),
    ("galit", "DV", "napagalitan napapagalitan mapapagalitan mapagalitan"),
    ("panalo", "DV", "pinanalunan pinapanalunan papanalunan panalunan"),
    ("kailangan", "OV",
     "kinailangan kinakailangan kakailanganin kailanganin"),
    ("nood", "AV", "nakapanood nakakapanood makakapanood makapanood"),
    ("pangako", "AV", "nangako nangangako mangangako mangako"),
    ("dilaw", "AV", "nanilaw naninilaw maninilaw manilaw"),
    ("suot", "AV", "nanuot nanunuot manunuot manuot"),
    ("bangka", "DV",
     "pinamangkaan pinamamangkaan pamamangkaan pamangkaan"),
    # Overtaken or struck by it: the one affected is the subject.
    ("gabi", "AV", "ginabi ginagabi gagabihin gabihin"),
    ("malas", "AV", "minalas minamalas mamalasin malasin"),
    # pag-...-in and pang-...-in: to do it to one thing after another
    ("suntok", "OV",
     "pinagsuntok pinagsusuntok pagsusuntukin pagsuntukin"),
    ("putol", "OV", "pinamutol pinamumutol pamumutulin pamutulin"),
    # The bare form of ipang-
    ("hiwa", "IV", "ipinanghiwa ipinanghihiwa ipanghihiwa ipanghiwa"),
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
    ("kabibilad", "NOUN", "bilad", "NOMINALIZED"),
    ("pagkamatay", "NOUN", "patay", "NOMINALIZED"),
    ("pagtataguyod", "NOUN", "taguyod", "NOMINALIZED"),
    # sing-: as ... as
    ("singgaganda", "ADJ", "ganda", "PREDICATIVE"),
    ("singlalaki", "ADJ", "laki", "PREDICATIVE"),
    # ka-X-X-an: the most
    ("kaluma-lumaan", "ADJ", "luma", "PREDICATIVE"),
    ("kamahal-mahalan", "ADJ", "mahal", "PREDICATIVE"),
    ("kalinis-linisan", "ADJ", "linis", "PREDICATIVE"),
    ("kamura-murahan", "ADJ", "mura", "PREDICATIVE"),
    # ka-X-X: causing a feeling
    ("kapani-paniwala", "ADJ", "paniwala", "PREDICATIVE"),
    ("kapuri-puri", "ADJ", "puri", "PREDICATIVE"),
    ("kataka-taka", "ADJ", "taka", "PREDICATIVE"),
    ("katawa-tawa", "ADJ", "tawa", "PREDICATIVE"),
    # ka-X-X and pagka-X-X: to a high degree
    ("kabata-bata", "ADJ", "bata", "INTENSIFIER"),
    ("kamalas-malas", "ADJ", "malas", "INTENSIFIER"),
    ("pagkalakas-lakas", "ADJ", "lakas", "INTENSIFIER"),
    # Doubled quality words
    ("ali-aliwalas", "ADJ", "aliwalas", "PREDICATIVE"),
    ("patung-patong", "ADJ", "patung-patong", "PREDICATIVE"),
    ("layu-layo", "ADJ", "layu-layo", "PREDICATIVE"),
    ("dahan-dahan", "ADJ", "dahan-dahan", "PREDICATIVE"),
    # Again and again
    ("pag-iyak-iyak", "NOUN", "iyak", "NOMINALIZED"),
    # pa-: about to do it (S&O 1972 §4.7)
    ("pauwi", "ADJ", "uwi", "INCIPIENT"),
    ("paakyat", "ADJ", "akyat", "INCIPIENT"),
    ("palubog", "ADJ", "lubog", "INCIPIENT"),
    ("paalis", "ADJ", "alis", "INCIPIENT"),
    # tig- with the first syllable repeated is the same as without
    ("tigsasampu", "NUM", "sampu", "DISTRIB"),
]

# Doubled verb forms: lemma, voice, aspect and form.
DOUBLED_VERBS = [
    ("amoy", "OV", "CTPL", "amuy-amuyin"),
    ("amoy", "OV", "PFV", "inamuy-amoy"),
    ("dugtong", "OV", "PFV", "pinagdugtung-dugtong"),
    ("tayo", "AV", "CTPL", "tatayu-tayo"),
    ("lakad", "AV", "PFV", "naglakad-lakad"),
]

# A word, and what it is after its contraction is undone.
CONTRACTIONS = [
    ("pagka't", "pagkat"),
    ("sapagka't", "sapagkat"),
    ("nguni't", "ngunit"),
    ("kahi't", "kahit"),
    ("bawa't", "bawat"),
    ("bagama't", "bagamat"),
    ("binata't", "binata at"),
    ("sago't", "sago at"),              # not *sagot* "answer"
    ("gayo'y", "gayon ay"),
    ("ganoo'y", "ganoon ay"),
    ("karaniwa'y", "karaniwan ay"),
    ("tutuusi'y", "tutuusin ay"),
    ("mandi'y", "mandin ay"),
    ("nama'y", "naman ay"),
    ("ika'y", "ikaw ay"),
    ("kami\u2019y", "kami ay"),
    ("Maria\u2019t", "Maria at"),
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

# The words of new verb roots, apart from those above.
NEW_VERB_FORMS = """
nasagasaan masagasaan humahagibis lumigaw abangan aabangang bumangga naibangga
nagbanggaang dumayo dumayong kumbidahin kinumbida kumumbida lisanin lumingon
lumilingon magdisko nag-aya ayain nag-complain nahahawig nalaglag namaywang
nilindol papaksiwin sumaglit sumasala babalibagin binanggit binihag bumagabag
bumitiw bumubukod diretsuhin hihilingin mahilingan humahagikhik humula manghula iaahin
ibinaling ikokonekta ilalaga inaaliw maaliw inaanyayahang inihandog
maihahandog iniuugnay inuna uuna ipahiwatig ipapasuri ipinagbilin isasahog
kadarating kamtan kanselin kinakarga kinalulugdang kinamot kinontak kinula
kumbinsihin kumidnap kumindat kumokak kumpunihin lumawit mag-adorno mag-invest
mag-istrayk magbabad magbaraha magdahan-dahan magdamdam maghilik magiging
magkumpadreng magkumpare maglibang-libang magpalista magpipiknik nagpiknik
magtali mahibang makakadalo makakaya makikipag-usap nakulong makulong
mapapalo paluin pamamalo mamamalagi mangangayayat mangayayat mangharana
manunood marinig matutulusan matutuwa na-flu nag-aapura nag-iinterbyu
nag-sirko nagbulakbol nagbulatlat nagdarasal naglalasing paglalasing nagmana
nagpundar nagsigarilyo nagsiyaping nagsusukli nahahambing naiiba nakiinom
nakikidalamhati nalugi namamanglaw namula nananaba nangangailangan
nangangapitbahay nanira nanunukso napapanaginipan napaupo natauhan naulinigan
nauuwi uuwian nilabanan nilibot umamot paamutin pagbibigyan pagdidisiplina
pagdidiyeta paghabi paghehersisyo paglayang pagmemeryenda pagpaparaya
pagsinta pagsubaybay pagsuyong pagtatrabaho pakikipagkapwa-tao pamumuri
paparito papatol parusahan patatangisin pinanigan pinapanigan
pinawalang-halaga pupuin sumibad sumingil sumugod tadyakan tinadyakan
tigalawang kinikilig pumikit nalagas tinitigan tinitirhan tumestigo tumutol umamin umaresto umasta
umingos umitim umunlad
""".split()


# Words that begin a sentence, apart from those above.
INITIAL_FORMS = """
sinakyan sinasakyan sakyan lumaki lumalaki aawitan agarin alisan amuin bagalan bagayan balikan baltakin banlawan batakin
bayaan bihisan binalikan binangga binibigla bumangon bunuin dinadayo dumito
ginambala hinahaluan hinahangaan hinapon hinawakan humalili humanga iakma
ibabad ibilad ibinaba igisa ihalal iinitin ikinaila ikinalat ikumusta ikuskos
ilalakip iliko ilulon inabala inambaan inamin iniba inihulog iniyakan inubo
inulan inumaga ipagpaalam ipagpalagay ipagpapaalam ipaliwanag ipanhik ipasyal
ipinaalis ipinaligo isadula isalin isinga isusi itagilid itanan itinatabi
itinatwa itinulak itulak iuwi kakandidato kakapalan kantahin kapalan
kasusuweldo kinaawaan kinagagalitan kinamatayan kinawayan kinukunsulta
kinukwaltahan kinulayan kinupkop kulungin kumayod kumukulo lalakipan
linaktawan lumangitngit lumusong maaabala mabubuhat mag-aapat mag-iwi
magbukod magdadalawa magdyip maghimagas magkabati magkakasundo maglalakip
magmadyong magmiting magmumug magpabigay magpabili magpalakpakan magpaluto
magpapakamatay magpapalabas magpapatulong magpapaturo magpaturo magpitpit
magputol magsasawa magsiga magtiyaga magwawalo makapagdala makibasa makibili
makikibili makikikain makikiluto makikipagsayaw makikuha makiputol makitawag
malulusaw manghingi mangilag mapapahiyaw minasama na-approve naaalangan naalis
naamoy naanghangan nabali nabalitaan nabangga nabinat nabuwal nadestino
nag-aagawan nag-atubili nag-iiba nag-iinuman nag-panic nag-uunahan
nag-volunteer nag-worry nagagalak nagamit nagbatay nagbili nagdaraan nagduktor
naghihilamos nagkahiwalay nagkakahalaga nagkakotse nagkamot nagkanulo
nagkasala nagkasalubong nagkasunog naglambing nagmatigas nagpabili nagpahiram
nagpaiyak nagpaluto nagpapaayos nagpapalabas nagpasulat nagpatigil nagpatulong
nagpilit nagpiprisinta nagsimba nagsisilbi nagsisimba nagsisipilyo nagsuka
nagustuhan nahahanda naimbita naiwanan nakagalitan nakakapagluto
nakakapagmaneho nakapagluto nakapagtatrabaho nakapagturo nakaramdam nakasulit
nakikipagkontest nakikituloy nalasahan nalito nalulunod nalumpo nalusaw
nalutas namana namayat nambola namigay namumulaklak namutla nanakal nangalap
nangamot nangapa nanggulat nanghihiya nanghingi nangiinggit nangingimi
nangingintab nanglamas nangungwalta nangutang nangutngot nanlaki nanlambot
naoperahan napag-alaman napangiti naparami napatid napatihaya napawi napilit
napilitan napipiho nasamid nasanay natabunan natanggal natapilok natawa
natukso naumpog nauntog nauukol nauunawaan nginatngat nginitian nilagyan
paarawan pagbutihan pagpuputulan pagpuputulin pagsasabihan pakakasal pakuluin
paliguan pamutulan papagtuturuin pasulatan patutuyuin paupuin pinabalik
pinabuksan pinagbatayan pinagbilhan pinagpasyahan pinakyaw pinasalamatan
pinasaya pinasulatan pinasuntok pinunit pinuwersa pitpitin prituhin pumili
pumutok sinabayan sinala sinalpok sinasabik sinisita sinubukan sinundot sinupin
sumabay sumang-ayon tadtarin tawaran teteleponohan tinakasan tinalon tinalupan
tipunin tumagal tumahimik tumapat tumatagaktak tumilaok tuparin umaasim umahon
umakbay umalalay umalkila umalma umani umarkila umiikot walisan winawalisan
kaliit kalaki kataas katahimik katalas kakapal napakapabaya
""".split()


# New nouns, and nouns whose root was only a verb or an adjective.
NEW_NOUNS = """
beach bir computer downtown garden pop snow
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
abala abono ahente hain album alila alimango alis alon amo andar antiques apelyido
ari-arian arko aspirina aswang badminton baho bakante bakuran bakya balabal balak balon
banda bangos barbel barbero barkada baseball basket bilin bilingguwalismo binggo
binyag birthday biro bisnes bitamina biyuda blow-out boksingero bote buko bulilit
chlorine classroom clip coke customer dalanghita dalas dalaw dami darak
dekorasyon deposito diborsiyo direksiyon diyalogo diyeta donya dormitoryo dulang
eksamen ekskursiyon ektarya gas gasolina gatang ginatan gobernador golp goma
groseri gulok gumamela guwantes halaya hardinero heneral hilig hiling hitsura
huwaran isno istroberi kaban kabilugan kagipitan kakayahan kalaguyo kalukohan
kaluluwa kambal kamisadentro kamote kampanya kampus kapareha kapote karamdaman
karetela kariton karnabal karpintero kartolina kayod kilos kinis kombinasyon
komersiyante konsiyensiya konsiyerto kontak kontrabida kriminal kuru-kuro
kusinera kuwarto labi lagay lambot lamok lana langgam lantik larawan lathalain
layaw layunin leeg ligawan likodbahay likuran lingkod lipat lipstick lisensiya
lobo lugi luha lumpiya luya madre madyong madyungan maintenance make-up makopa maleta manedyer
mangingibig manghaharana manlalaro mantsa martilyo maruya medyas meyor moda
modelo monumento mungkahi musiko ngiti ningning ninong ninuno nobena okasyon
onsa opera pabor padron pag-ingit pakay pakete pakialam pakpak
palaka palamuti palasyo pamahiin pampaganda pampang pampatulog pamuri
panaginip panalangin pananahi pananamit panghimagas pangingisda paninigaw
paninilbihan paniwala panlaban papaya parte parusa pasahe pasahero passport
patis patron peyneta piknik pilay pildoras pilikmata pinagmulan pinamili pinta
pintura pinya pisngi pitsel plaka planeta plorera ponograpo porselana posporo
poste preno politiko punerarya rebolusyon recorder rekord renta repolyo retrato
rikado rosas ruwisenyor sadya salabat salawikain sanaysay sandwits sarhento
sarsa saya sayaw seguro sekreto silong sinta sisiw sitaw sitwasyon sombrero
sopas stereo strike sugal sugpo sulyap sumpa suso tabako tagal tagapamahala
tagumpay takaw taksi tali talim talino tambakan tangos tari tawa terno tibay
tikling tindero tipan tokador tolda transper tropa tuksuhan tutol tuwa tuwalya
ube ukelele umpisa uod upa usbong uwak walanghiya walis zoo
aruga batay buwal dula fellow gambala gisa halal halili hanga hubog insik kalat
kausap konsulta kontest labandera lasa milagro pagkakataon palabas paliwanag
palakpak panalo panghabi panghukay puwersa retaso saksi siga simba singa sipilyo
suki sutla tagatalop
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
    ("akuwarium", "akwaryum"),
    ("direksyon", "direksiyon"),
    ("duktor", "doktor"),
    ("dyeta", "diyeta"),
    ("iksamin", "eksamen"),
    ("iskarsyon", "ekskursiyon"),
    ("itsura", "hitsura"),
    ("kalulwa", "kaluluwa"),
    ("komersyante", "komersiyante"),
    ("concerto", "konsiyerto"),
    ("kuarto", "kuwarto"),
    ("kwarto", "kuwarto"),
    ("lumpya", "lumpiya"),
    ("plaza", "plasa"),
    ("restauran", "restawran"),
    ("restaurant", "restawran"),
    ("situwasyon", "sitwasyon"),
    ("sweldo", "suweldo"),
    ("taxi", "taksi"),
    ("pulitiko", "politiko"),
    ("ubi", "ube"),
    ("payneta", "peyneta"),
    ("bisnis", "bisnes"),
    ("bilinggwalismo", "bilingguwalismo"),
    ("ahin", "hain"),
    ("a-sais", "a-seis"),
    ("miyerkoles", "miyerkules"),
    ("pasensya", "pasensiya"),
    ("kunsulta", "konsulta"),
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
    ("abala", "abala"),
    ("aksayado", "aksayado"),
    ("bakante", "bakante"),
    ("bakya", "bakya"),
    ("bantog", "bantog"),
    ("berde", "berde"),
    ("bilib", "bilib"),
    ("daig", "daig"),
    ("delikado", "delikado"),
    ("espesyal", "espesyal"),
    ("gawa", "gawa"),
    ("gulat", "gulat"),
    ("hubad", "hubad"),
    ("interesado", "interesado"),
    ("isahan", "isahan"),
    ("itim", "itim"),
    ("kagaya", "kagaya"),
    ("kahambing", "kahambing"),
    ("kahiya-hiya", "kahiya-hiya"),
    ("bale", "bale"),
    ("bitbit", "bitbit"),
    ("pambinyag", "pambinyag"),
    ("pambungad", "pambungad"),
    ("part-time", "part-time"),
    ("kapurol", "purol"),
    ("kabida", "bida"),
    ("komportable", "kumportable"),
    ("labis", "labis"),
    ("libre", "libre"),
    ("lubog", "lubog"),
    ("lugi", "lugi"),
    ("mabini", "bini"),
    ("magaan", "gaan"),
    ("mahimbing", "himbing"),
    ("malabnaw", "labnaw"),
    ("malantik", "lantik"),
    ("malupit", "lupit"),
    ("malulupit", "lupit"),
    ("maluwag", "luwag"),
    ("mapurol", "purol"),
    ("maramdamin", "damdam"),
    ("marahan", "marahan"),
    ("masustansiya", "sustansiya"),
    ("matagtag", "tagtag"),
    ("matakaw", "takaw"),
    ("matangkad", "tangkad"),
    ("matangos", "tangos"),
    ("matinik", "tinik"),
    ("matulis", "tulis"),
    ("makinis", "kinis"),
    ("mature", "mature"),
    ("moderno", "moderno"),
    ("nakabikini", "bikini"),
    ("nakakulong", "kulong"),
    ("nakarosas", "rosas"),
    ("nakasabit", "sabit"),
    ("pabalang", "pabalang"),
    ("paismid", "paismid"),
    ("palabiro", "palabiro"),
    ("palakain", "palakain"),
    ("patay", "patay"),
    ("pino", "pino"),
    ("pintado", "pintado"),
    ("popular", "popular"),
    ("pulido", "pulido"),
    ("responsable", "responsable"),
    ("rosas", "rosas"),
    ("salbahe", "salbahe"),
    ("sigurado", "sigurado"),
    ("sikat", "sikat"),
    ("simple", "simple"),
    ("sinungaling", "sinungaling"),
    ("sugatan", "sugatan"),
    ("suko", "suko"),
    ("talo", "talo"),
    ("tanga", "tanga"),
    ("taos", "taos"),
    ("tapos", "tapos"),
    ("tigib", "tigib"),
    ("kulay-berde", "kulay-berde"),
    ("pinakatampok", "tampok"),
    ("pakendengkendeng", "pakendengkendeng"),
    ("basa", "basa"),
    ("bilog", "bilog"),
    ("dakila", "dakila"),
    ("dapa", "dapa"),
    ("depende", "depende"),
    ("galante", "galante"),
    ("importante", "importante"),
    ("kaawaawa", "kaawa-awa"),
    ("karapatdapat", "karapat-dapat"),
    ("kawawa", "kawawa"),
    ("kulot", "kulot"),
    ("kulubot", "kulubot"),
    ("kuripot", "kuripot"),
    ("maalalahanin", "maalalahanin"),
    ("magkasama", "magkasama"),
    ("magugol", "gugol"),
    ("mainam", "inam"),
    ("mainggitin", "inggit"),
    ("mala-sutla", "mala-sutla"),
    ("malilikot", "likot"),
    ("mapagdala", "mapagdala"),
    ("mapanghiya", "mapanghiya"),
    ("matalas", "talas"),
    ("matamig", "lamig"),
    ("matipid", "tipid"),
    ("matiyaga", "tiyaga"),
    ("matumal", "tumal"),
    ("pabulong", "pabulong"),
    ("padabog", "padabog"),
    ("patagilid", "patagilid"),
    ("pambata", "pambata"),
    ("pandalawa", "pandalawa"),
    ("pang-opisina", "pang-opisina"),
    ("pangkamay", "pangkamay"),
    ("pangkape", "pangkape"),
    ("pangkumot", "pangkumot"),
    ("paos", "paos"),
    ("puyat", "puyat"),
    ("sabik", "sabik"),
    ("sawa", "sawa"),
    ("siksikan", "siksikan"),
    ("tangi", "tangi"),
    ("tuso", "tuso"),
    ("tutuo", "totoo"),
]

# Word, part of speech and lemma of the new closed-class words.
NEW_PLAIN_WORDS = [
    ("a-dos", "NOUN", "a-dos"),
    ("a-katorse", "NOUN", "a-katorse"),
    ("a-kinse", "NOUN", "a-kinse"),
    ("alang-alang", "PREP", "alang-alang"),
    ("aruy", "PART", "aruy"),
    ("ayan", "PART", "ayan"),
    ("ayon", "PREP", "ayon"),
    ("ayun", "PART", "ayun"),
    ("basta", "PART", "basta"),
    ("bilyon", "NOUN", "bilyon"),
    ("buhat", "PREP", "buhat"),
    ("dili", "PART", "dili"),
    ("eh", "PART", "eh"),
    ("ewan", "VERB", "ewan"),
    ("ganiyan", "PART", "ganiyan"),
    ("ganyan", "PART", "ganiyan"),
    ("hayan", "PART", "ayan"),
    ("hayun", "PART", "ayun"),
    ("imbis", "PART", "imbis"),
    ("ispesyal", "ADJ", "espesyal"),
    ("kaanu-ano", "PRON", "kaano-ano"),
    ("kako", "PART", "kako"),
    ("kamo", "PART", "kamo"),
    ("kangino", "PRON", "kanino"),
    ("maari", "VERB", "maaari"),
    ("manawari", "PART", "manawari"),
    ("muntik", "PART", "muntik"),
    ("nino", "PRON", "nino"),
    ("niyo", "PRON", "ninyo"),
    ("tapos", "PART", "tapos"),
    ("uy", "PART", "uy"),
    ("halata", "ADJ", "halata"),
    ("palabasa", "ADJ", "palabasa"),
    ("sipunin", "ADJ", "sipunin"),
    ("kiliti", "ADJ", "kiliti"),
    ("halu-halo", "NOUN", "halohalo"),
    ("kapagdaka", "PART", "kapagdaka"),
    ("mandin", "PART", "mandin"),
    ("pagkat", "PART", "sapagkat"),
    ("saka-sakali", "PART", "sakali"),
    ("tayu-tayo", "PRON", "tayo"),
    ("kaha-kahapon", "ADV", "kahapon"),
    ("kani-kanina", "ADV", "kanina"),
    ("akina", "VERB", "akina"),
    ("ere", "PART", "ere"),
    ("gayun", "PART", "gayon"),
    ("hala", "PART", "hala"),
    ("halika", "PART", "halika"),
    ("helo", "PART", "helo"),
    ("hey", "PART", "hey"),
    ("hinggil", "PREP", "hinggil"),
    ("hoy", "PART", "hoy"),
    ("liban", "PREP", "liban"),
    ("magdamag", "ADV", "magdamag"),
    ("malimit", "ADV", "malimit"),
    ("meron", "PART", "mayroon"),
    ("nakanino", "ADV", "nakanino"),
    ("oy", "PART", "uy"),
    ("porke", "PART", "porke"),
    ("susmaryosep", "PART", "susmaryosep"),
    ("teka", "PART", "teka"),
    ("tena", "PART", "tena"),
    ("tigi-tigisa", "NUM", "isa"),
    ("tuwi", "PART", "tuwing"),
    ("ukol", "PREP", "ukol"),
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


@pytest.mark.parametrize("word", KNOWN + NEW_VERB_FORMS + INITIAL_FORMS)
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
    assert ("ADJ", lemma) in {
        (a.pos, a.feats.get("LEMMA", a.lemma)) for a in _analyses(word)
    }


@pytest.mark.parametrize(("word", "pos", "lemma"), NEW_PLAIN_WORDS)
def test_new_plain_word(word: str, pos: str, lemma: str) -> None:
    assert (pos, lemma) in {
        (a.pos, a.feats.get("LEMMA", a.lemma)) for a in _analyses(word)
    }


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
        ("Itinanim ng hardinero ang halaman.", "halaman"),
        ("Tapos na ang programa.", "programa"),
        ("Hindi ba delikado ang daan?", "daan"),
    ],
)
def test_subject_of_top_reading(text: str, subject: str) -> None:
    assert _lemma(_parses(text)[0], "SUBJ") == subject


@pytest.mark.parametrize("text", [
    "Ang bagal ng kotse!", "Ang gara ng kotse mo!", "Ang kinis ng kutis mo.",
    "Ang tagal ninyo!", "Ang lambot ng baka!",
])
def test_how_exclamation(text: str) -> None:
    assert any(f.feats.get("EXCLAM") is True for f in _parses(text))


@pytest.mark.parametrize("text", [
    "Nagpunta ako sa post office.", "Masarap ang leche flan.",
    "Tumawag ka ng long distance.", "Umalis siya nang ala una.",
])
def test_compound_noun(text: str) -> None:
    assert _parses(text)


def test_wrapped_up_is_not_an_egg() -> None:
    assert _parses("Balut na balot sila.")[0].feats["PRED"] == "ADJ <SUBJ>"


def _adjuncts(text: str, name: str = "ADJUNCT") -> list[FStructure]:
    found = _parses(text)[0].feats.get(name)
    assert isinstance(found, (set, frozenset, list, tuple)), text
    return [f for f in found if isinstance(f, FStructure)]


@pytest.mark.parametrize(
    ("text", "feat", "value"),
    [
        ("Aalis siya ayon kay Juan.", "PREP_TYPE", "ACCORDING"),
        ("Naglakbay kami sa Cebu buhat sa Maynila.", "PREP_TYPE", "SOURCE"),
        ("Umalis siya, buhat nang dumating si Ana.", "SUBORD_TYPE", "TEMP_SINCE"),
        ("Basta mag-ipon ka, makabibili ka ng bahay.", "SUBORD_TYPE", "COND"),
        ("Basta dadaanan ko kayo.", "DISCOURSE", "JUST"),
        ("Tapos, umalis siya.", "DISCOURSE", "THEN"),
        ("Masakit ang ulo ko, eh.", "LEMMA", "eh"),
        ("Gusto ko ang bahay mo eh.", "LEMMA", "eh"),
        ("Uy, ang ganda ng buhok mo.", "LEMMA", "uy"),
    ],
)
def test_adjunct_of_plain_word(text: str, feat: str, value: str) -> None:
    assert value in [f.feats.get(feat) for f in _adjuncts(text)]


def test_i_said_and_you_said() -> None:
    """*Kako* and *kamo* take the second place, like *daw*."""
    for text, word in (
        ("Susulatan ko 'kamo sila.", "kamo"),
        ("Mayayaman ba 'kako sila.", "kako"),
    ):
        assert word in [f.feats.get("LEMMA") for f in _adjuncts(text, "ADJ")]


def test_eh_di_is_not_negative() -> None:
    """*Eh, di* means "so then"."""
    assert all(
        f.feats.get("POLARITY") != "NEG" for f in _parses("Eh, di huli na tayo.")
    )


def test_according_to_the_news() -> None:
    top = _parses("Ayon sa balita, aaraw bukas.")[0]
    topic = top.feats["TOPIC"]
    assert isinstance(topic, FStructure)
    assert topic.feats["LEMMA"] == "ayon"


@pytest.mark.parametrize(
    ("text", "subject"),
    [
        ("Buhat sa Maynila ang drayber.", "drayber"),
        ("Mula sa Maynila si Ben.", "ben"),
        ("Para sa bata ang libro.", "libro"),
    ],
)
def test_prepositional_predicate(text: str, subject: str) -> None:
    top = _parses(text)[0]
    assert (top.feats["PRED"], _lemma(top, "SUBJ")) == ("BE-PP <SUBJ>", subject)


@pytest.mark.parametrize("text", ["Para kanino ba ang regalo?", "Para sa ano ba ito?"])
def test_prepositional_question(text: str) -> None:
    assert {f.feats.get("Q_TYPE") for f in _parses(text)} == {"WH"}


def test_eleven_is_not_a_lip() -> None:
    """The first part of *labing-isang* isn't *labi* with a linker."""
    assert "labi" not in {
        a.lemma
        for token in analyze_tokens(merge_hyphen_compounds(
            split_linker_ng(tokenize("labing-isang taon"))
        ))
        for a in token
    }


def test_whose_question() -> None:
    top = _parses("Ninakaw nino ang kotse mo?")[0]
    assert (_lemma(top, "OBJ-AGENT"), top.feats["Q_TYPE"]) == ("nino", "WH")


def test_never_mind() -> None:
    top = _parses("Di bale na lang.")[0]
    assert (top.feats["ADJ_LEMMA"], top.feats["POLARITY"]) == ("bale", "NEG")


def test_mabini_is_also_a_name() -> None:
    """The adjective *mabini* "modest" doesn't hide the name."""
    assert _parses("Bumaba ka sa kalye ng Mabini.")


@pytest.mark.parametrize(
    ("text", "pred", "roles"),
    [
        # The one who is left without something is the subject.
        ("Nawalan siya ng trabaho.", "WALA <SUBJ, OBJ>", {"OBJ": "trabaho"}),
        ("Nang mabusan ng tubig si Ben, natauhan siya.", "TAUHAN <SUBJ>", {}),
        # No one is made to act.
        ("Pinakinggan ni Ben ang radyo.", "KINIG <SUBJ, OBJ-AGENT>",
         {"SUBJ": "radyo", "OBJ-AGENT": "ben"}),
        ("Hindi raw sila pababayaan.", "BAYA <SUBJ, OBJ-AGENT>", {}),
        ("Nananaginip siya ng artista.", "PANAGINIP <SUBJ, OBJ>",
         {"OBJ": "artista"}),
        ("Kanin ninyo ang pinya.", "EAT <SUBJ, OBJ-AGENT>", {"SUBJ": "pinya"}),
        ("Baka mag-istrayk na naman ang mga drayber.", "MIGHT <XCOMP> SUBJ",
         {"SUBJ": "drayber"}),
        ("Isinauli ng estudyante ang libro.", "SAULI <SUBJ, OBJ-AGENT>",
         {"SUBJ": "libro", "OBJ-AGENT": "estudyante"}),
        ("Nagiging puti na ang buhok ni Rosa.", "BECOME-ADJ <SUBJ>",
         {"SUBJ": "buhok"}),
    ],
)
def test_new_verb_in_a_clause(text: str, pred: str, roles: dict[str, str]) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == pred
    assert {name: _lemma(top, name) for name in roles} == roles


def test_always_being_in_the_sun() -> None:
    [adjunct] = _adjuncts("Nagkasakit siya sa kabibilad sa araw.")
    assert adjunct.feats["LEMMA"] == "bilad"
    assert adjunct.feats["NOMINALIZED"] is True


@pytest.mark.parametrize(("lemma", "voice", "aspect", "form"), DOUBLED_VERBS)
def test_doubled_verb(lemma: str, voice: str, aspect: str, form: str) -> None:
    assert (lemma, voice, aspect, "FULL") in {
        (a.lemma, a.feats["VOICE"], a.feats["ASPECT"], a.feats.get("REDUP"))
        for a in _analyses(form) if a.pos == "VERB"
    }


@pytest.mark.parametrize(("word", "expected"), CONTRACTIONS)
def test_contraction(word: str, expected: str) -> None:
    tokens = split_apostrophe_y(split_apostrophe_t(tokenize(word)))
    assert " ".join(token.surface for token in tokens) == expected


def test_closing_quotation_mark_is_not_a_contraction() -> None:
    tokens = split_apostrophe_y(split_apostrophe_t(tokenize("Maria\u2019 t")))
    assert [token.surface for token in tokens] == ["Maria", "\u2019", "t"]


@pytest.mark.parametrize(
    ("text", "discourse"),
    [
        ("Kung gayon, umalis na siya.", "IF_SO"),
        ("Kung gayo'y umalis na siya.", "IF_SO"),
        ("Kung ganoo'y mahusay ka sa ispeling.", "IF_SO"),
        ("Mahusay ka sa ispeling, kung ganoon.", "IF_SO"),
        ("Kung tutuusi'y malaki rin naman ang hirap niya.", "SUM_UP"),
        ("Gayunma'y mahalaga pa rin siya sa akin.", "HOWEVER"),
        ("Kapagdaka'y umalis siya.", "SUDDENLY"),
    ],
)
def test_sentence_opener(text: str, discourse: str) -> None:
    assert discourse in {f.feats.get("DISCOURSE") for f in _adjuncts(text)}


@pytest.mark.parametrize(
    ("text", "adjective"),
    [
        ("Ang aga-aga mo yata.", "aga"),
        ("Ang buti-buti ng buhay niya.", "buti"),
        ("Ang mahal-mahal ng bahay.", "mahal"),
        ("Kapuri-puri ang ginawa ng sundalo.", "puri"),
        ("Kapani-paniwala ang kuwento niya.", "paniwala"),
        ("Kamalas-malas naman niya.", "malas"),
        ("Singgaganda sila ng mga artista.", "ganda"),
        ("Singlalaki nito ang mga iyon.", "laki"),
        ("Patung-patong ang damit ng tao.", "patung-patong"),
        ("Kiliting-kiliti ang kaluluwa ni Curtis.", "kiliti"),
    ],
)
def test_doubled_adjective_in_a_clause(text: str, adjective: str) -> None:
    assert _parses(text)[0].feats["ADJ_LEMMA"] == adjective


@pytest.mark.parametrize("text", [
    "Lumakad siya nang dahan-dahan.",
    "Umiyak siya nang pagkalakas-lakas.",
    "Ang kaluma-lumaang libro niya ang ibinigay niya sa akin.",
    "May mga batang palabasang-palabasa sa klase.",
    "Pinagdugtung-dugtong ko ang tali.",
    "Gusto ni Dan ang halu-halo.",
    "Pagka't mataba ang lupa, umunlad ang mga dayuhan.",
    "Huminto na ang pag-iyak-iyak ni Amanda.",
    "Karga-karga niya ang bata.",
    "Kay ali-aliwalas ng panahon!",
    "Ano'ng gagawin mo kung saka-sakali't maging milyunaryo ka?",
])
def test_doubled_word_in_a_clause(text: str) -> None:
    assert _parses(text)


@pytest.mark.parametrize("text", [
    "Halika, maghapunan ka.",
    "May mga bisita po tayo sa ibaba.",
    "Tahimik ang mga bata.",
    "Papunta ako sa Maynila.",
    "Teka muna, tatawag lang ako sa bahay.",
    "Pauwi na ako.",
    "Palubog na ang araw.",
    "Hinggil sa negosyo ang usapan nila.",
    "Kausap ko si Amy.",
    "Pangkape ang asukal na ito.",
    "Meron ba akong maitutulong sa iyo?",
    "Tingnan mo ito.",
    "Nakanino ba ang kotse?",
    "Ayoko ng gulay.",
    "Ayokong kumain.",
    "Tigsasampung libro raw kayo.",
    "Katunayan, mahusay pa ang kotse.",
])
def test_sentence_with_a_new_first_word(text: str) -> None:
    assert _parses(text)


@pytest.mark.parametrize(("text", "expected"), [
    ("Ayoko", "Ayaw ko"),
    ("Ayokong", "Ayaw ko -ng"),
])
def test_ayoko_is_two_words(text: str, expected: str) -> None:
    tokens = split_enclitics(split_linker_ng(tokenize(text)))
    assert " ".join(token.surface for token in tokens) == expected


@pytest.mark.parametrize(
    ("text", "pred", "roles"),
    [
        ("Binuksan ni Pedro ang kahon.", "BUKAS <SUBJ, OBJ-AGENT>",
         {"SUBJ": "kahon", "OBJ-AGENT": "pedro"}),
        ("Nabangga ng trak ang kotse.", "BANGGA <SUBJ, OBJ-AGENT>",
         {"SUBJ": "kotse", "OBJ-AGENT": "trak"}),
        ("Pinasuntok ni Bob si Bill kay John.", "CAUSE-SUNTOK <SUBJ, OBJ-CAUSER>",
         {"SUBJ": "bill", "OBJ-CAUSER": "bob"}),
        ("Pakuluin mo ang tubig.", "CAUSE-KULO <SUBJ, OBJ-CAUSER>",
         {"SUBJ": "tubig"}),
        ("Kinakailangan namin ang tulong ninyo.", "KAILANGAN <SUBJ, OBJ-AGENT>",
         {"SUBJ": "tulong"}),
        ("Ginabi nga ho ako.", "GABI <SUBJ>", {}),
        ("Akina ang dala mo.", "AKINA <SUBJ>", {"SUBJ": "dala"}),
        ("Nalutas na ang problema ni Amanda.", "LUTAS <SUBJ>",
         {"SUBJ": "problema"}),
        ("Makikuha nga ako ng tubig.", "KUHA <SUBJ, OBJ>", {"OBJ": "tubig"}),
        ("Nagkakahalaga ito ng sandaang piso.", "HALAGA <SUBJ, OBJ>",
         {"OBJ": "piso"}),
        ("Hinggil sa negosyo ang usapan nila.", "BE-PP <SUBJ>", {}),
        ("Kumukulo na ang tubig.", "KULO <SUBJ>", {"SUBJ": "tubig"}),
    ],
)
def test_first_verb_in_a_clause(text: str, pred: str, roles: dict[str, str]) -> None:
    [top, *_] = _parses(text)
    assert top.feats["PRED"] == pred
    assert {name: _lemma(top, name) for name in roles} == roles


@pytest.mark.parametrize(("text", "path", "lemma"), [
    ("Kinuha niya ang laruan mo.", "SUBJ", "laruan"),
    ("Kinuha niya ang kanin mo.", "SUBJ", "kanin"),
    ("Kumakain sila ng balut.", "OBJ", "balut"),
    ("Maganda ang usapan nila.", "SUBJ", "usapan"),
    ("Maganda ang sayawan nila.", "SUBJ", "sayawan"),
])
def test_noun_that_is_also_a_verb(text: str, path: str, lemma: str) -> None:
    """After *ang* or *ng* the noun comes first: *ang laruan mo* is "your
    toy", not "what you will play with"."""
    phrase = parse_text(text)[0][1].feats[path]
    assert isinstance(phrase, FStructure)
    assert phrase.feats.get("LEMMA") == lemma


def test_verb_that_is_also_a_noun() -> None:
    f = parse_text("Kanin ninyo ang pinya.")[0][1]
    assert f.feats["PRED"] == "EAT <SUBJ, OBJ-AGENT>"


def test_balut_the_food() -> None:
    f = parse_text("Balut ang kinain niya.")[0][1]
    assert f.feats["PRED"] == "BE-N <SUBJ>"
