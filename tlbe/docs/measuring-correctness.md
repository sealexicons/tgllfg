<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Measuring correctness

The corpus audit ([coverage.md](coverage.md)) counts the sentences that get a parse. It doesn't say
whether the parse is right. This document says how that is measured: on a random sample of
sentences, each with a reading that was written down before the parse was looked at. A second set,
the [unseen sentences](#unseen-sentences), shows how the parser does on text it wasn't developed
with.

The method was fixed before the first sentence was judged. Later changes to it are listed in
[Changes to the method](#changes-to-the-method).

The latest figures are in [Results](#results).

**Two limits apply to every figure here.** So far all judgements are made by Claude, a language model
that also helps to develop the parser. No fluent speaker of Tagalog has checked them yet.

## What "correct" means

A parse is right if its f-structure says what the sentence means: who does what to whom, and which
word each modifier belongs to. These must match the reading:

| Part | Example |
| --- | --- |
| The main predicate | in *Mangingisda si Ben*, the noun *mangingisda* |
| Which word it is, if two are spelled alike | *baka* "maybe" or *baka* "cow" |
| Who or what fills each function | in *Kinain ng bata ang isda*, *bata* is the one who eats |
| What each modifier belongs to | in *Bumili siya ng bahay sa Baguio*, whether the house or the buying is in Baguio |
| What is denied, asked or ordered | *hindi*, a question word, a command |
| Aspect | begun and completed, begun and not completed, or not begun |
| How clauses are joined | a condition, a reason, a wanted action, "and" |

Every content word (noun, verb, adjective, adverb, number, name) must be in the f-structure. A parse
that drops one is wrong.

These differences don't count:

- **Names for the same thing.** `ADJ`, `ADJUNCT` and `ADJ-MOD` are the same function.
- **Argument or adjunct.** Whether a *sa* phrase is an oblique (`OBL-GOAL`) or an `ADJUNCT` of the
  same verb. The grammars don't settle this for most verbs. So the figures say nothing about how
  well the parser makes this distinction.
- **Documented choices.** [analysis-choices.md](analysis-choices.md) gives the reasons for the
  project's analyses, such as the wanter as the `SUBJ` of *gusto*. The parse is measured against
  that choice, not against another theory.
- **The aspect of basic forms.** In commands, after words like *gusto* and *marunong*, and after
  *nang* or *pagkatapos*, a verb stands in its basic form, which has no aspect (Schachter & Otanes,
  §2.8). The parser marks it `CTPL`. `PFV` in these places is wrong.
- **The one who wants or needs** may be the `SUBJ` or the `OBJ-AGENT` of *gusto*, *ayaw* and
  *kailangan*, as long as the wanted thing isn't taken for the one who wants.
- **A time or place with *dapat*, *puwede* or *maaari*** may belong to that word or to the action.
- **Word order.** The c-structure shows the words after the clitics are moved, so the reading is
  compared with the f-structure alone.

**What the f-structure leaves out** is recorded, but doesn't make a parse wrong. This concerns
function words that leave no trace, such as *mas* "more", *lang* "only" or *pala*, and *napaka-* "very". The
figures give their number next to the correct parses. One omission is so general that it isn't recorded per
sentence: a pronoun has case and number but usually no person, so *ko* "I" and *mo* "you" can look
alike.

### More than one reading

- **Two readings that fit** the sentence are both written down. The parser sees a sentence without
  its context, so a parse with either is right. This holds only if a speaker could well mean both. A
  reading that is only possible by the rules of grammar isn't listed.
- **The grammars disagree:** the reading follows the project's documented choice. If there is none,
  it is doubtful.
- **The text itself is in doubt**, because of a misprint or a scanning error: the sentence isn't
  sampled.

## How a sentence is judged

1. **Read it where the book has it**, with the lines around it and its translation, if there is one.
   Only Kroeger (1991) and Zamar (2023) translate every example. Schachter & Otanes (1972) and
   *Conversational Tagalog* translate some.
2. **Look up the evidence outside the parser**, in the sources below. The project's own lexicon,
   grammar and tests are what is being measured, so they aren't evidence. Neither is a machine
   translation.
3. **Save the reading** before the parser's output is shown.
4. **Judge it a second time.** A separate run of the model gets the sentence, its context and the
   same books, but neither the first reading nor the parse. Where the two differ, a source decides.
   If none does, the sentence is doubtful. This catches slips. It doesn't catch an error that both
   make, because it is the same model.
5. **Only then compare with the parse.** After that, a reading changes only with a cited source, and
   the record says so.
6. **Fluent speakers check** all doubtful readings and a random part of the clear ones.
   [speaker-review.md](speaker-review.md) says how. This step is still to come.

### Kinds of evidence

Every reading names its evidence. One that rests on nothing outside the model is never called clear.

| Evidence | Meaning | Clear? |
| --- | --- | --- |
| `translated` | the source translates the sentence itself | yes, unless contradicted |
| `supported` | dictionaries and a cited page or section of a grammar settle it | yes, unless contradicted |
| `own` | only the model's knowledge of Tagalog | no, until a fluent speaker confirms it |

### Sources

| Source | Used for | Limits |
| --- | --- | --- |
| The book the sentence is from | its translation and context | most books translate few sentences |
| S&O 1972, Ramos & Cena 1990, Kroeger 1991, Zamar 2023 | the construction, by section or page | they differ in places |
| Ramos 1971, a dictionary | the meaning of words, and the focus of verbs. Comes first | from 1971, and small |
| Ramos & Bautista 1986, a handbook of verbs | the forms and focus of common verbs | verbs only |
| Kaikki, from the English Wiktionary | words and forms that Ramos lacks | by volunteers. Few verbs give the focus |
| tagalog.com, through web search | words in neither dictionary | its pages may not be read automatically |
| Tatoeba, sentences by volunteers | how a word is really used | never settles a reading: some writers aren't native |

Many words of the project's lexicon come from Ramos and Kaikki. A mistake in either can be in the
parser too, and then this check doesn't find it.

## How a reading is written

A reading is a translation and a list of relations between words of the sentence. This is *Hindi
binili ng matandang mangingisda ang bangka ni Ben kahapon* "The old fisherman didn't buy Ben's boat
yesterday":

```text
ROOT binili
binili NOT
binili SUBJ bangka
binili AGENT mangingisda
binili MOD kahapon
mangingisda MOD matanda
bangka POSS Ben
```

| Relation | Use |
| --- | --- |
| `ROOT` | the main predicate. Joined clauses have one each |
| `SUBJ` | the *ang* phrase, and what stands in its place. Also the wanter of *gusto*, *ayaw*, *alam* and so on |
| `AGENT` | the *ng* phrase that acts, if the verb isn't in actor voice |
| `OBJ` | another *ng* phrase that the verb needs |
| `COMP` | a clause or action that is said, wanted, known, tried and so on |
| `MOD` | a modifier of any kind: adjective, number, relative clause, time, place, *sa* phrase, reason |
| `POSS` | the owner, or the *ng* phrase after a noun |
| `AND`, `OR` | words or clauses that are joined |
| `NOT` | the word is denied |
| `CALL` | a person who is addressed, as in *Ana, kumain ka na* |
| `SAME` | two names for one person or thing, as in *si Ben, ang mangingisda* |

Conventions:

- Words are written as in the sentence, without the linker, and in lower case unless they are names.
- *May*, *mayroon* and *wala* are the predicate. What exists is the `SUBJ`, and the owner is the
  `POSS` of *may*.
- *Nasa*, *taga-*, and *sa* or *para sa* as a predicate, are named by their noun: *Nasa bahay siya*
  has `ROOT bahay` and `bahay SUBJ siya`.
- In *Ang bangka ang binili ko* and *Sino ang bumili?*, the first part is the predicate and the
  second the `SUBJ`.
- *Bakit*, *saan*, *kailan*, *paano* and *anong oras* before a verb are a `MOD` of the verb.
- *Dapat*, *puwede* and *maaari* are the predicate, with the action as their `COMP` and no `SUBJ`.
  *Kailangan* and *kaya* have the one who needs or can as their `SUBJ`.
- In an exclamation or a sentence with *napaka-*, the thing described is the `SUBJ`, although it has
  *ng*: *Ang ganda ng bahay!* has `ganda SUBJ bahay`.
- What something is compared with is a `MOD` of the adjective.
- A relative clause is a `MOD` of its noun. If there is no noun, its verb names the phrase: *ang
  binili ko* is *binili*, with `binili AGENT ko`.
- Joined words: only the first has the relation to the rest, as in `ROOT kumain`, `kumain SUBJ Ana`,
  `Ana AND Ben`. Joined clauses each have a `ROOT`.
- A word that joins clauses stands in brackets after the relation: `umalis MOD umulan (dahil)`,
  `ROOT pagod`, `pagod AND umalis (pero)`.
- One word can have two relations: in *Gusto kong kumain*, *ko* is the `SUBJ` of *gusto* and of
  *kumain*.
- *May* before a verb, as in *May naisip ang mama* "The man thought of something": the owner is also
  the one who acts, so the reading has both `may POSS mama` and `naisip AGENT mama`. A parse with
  either is right, if what exists is the thing acted on ([see below](#changes-to-the-method)).
- A participant that is only understood may stand in the reading, but a parse without it isn't
  wrong.
- The actor of a noun made from a verb, as in *pagdating niya*, may be `POSS`, `SUBJ` or `AGENT`.
- Particles (*na*, *pa*, *ba*, *po*, *lang*, *naman* and so on), linkers, *ay* and *mga* have no
  relation. If the sentence has no other word, as in *Oo nga*, the `ROOT` is all it has.

## Sampling

- **Population:** the different sentences that got a parse in the audit baseline of commit
  `e216e22`. Left out are repeats, sentences with doubtful text (`tgllfg audit curating`), and the
  sentences that the project wrote itself (`unattributed-constructions`), because they were made to
  parse. This leaves 5,379 sentences.
- **Size:** 200 sentences.
- **Spread:** each source gets its share of the population, so that the sample's overall figure
  needs no weights.
- **Draw:** within a source, the sentences are ordered by the SHA-256 of the seed and the sentence,
  and the first ones are taken. The seed is `336`. The same baseline and seed give the same sample
  again. `tgllfg audit sample --baseline FILE` prints it.
- **No replacements.** A sentence that is hard to judge stays in and is marked doubtful.

With 200 sentences the figure is accurate to about 7 percentage points either way, at 95%
confidence. For a single source, with 6 to 46 sentences, it is much less accurate.

The figure is about sentences that parse. It says nothing about those that don't, and nothing about
text that the parser wasn't developed with. The unseen sentences are there for that.

## Unseen sentences

The audit's sentences are also what the parser is developed with: words were added and rules written
because one of them failed. So the audit can't say how the parser does on other text. A second set
does that. It was never used for development, and it is reported apart from the audit.

### Where they are from

| Group | Number | What it is | Licence |
| --- | --- | --- | --- |
| Everyday sentences | 400 | [Tatoeba](https://tatoeba.org), sentences by volunteers, with English translations | CC BY 2.0 FR |
| News | 200 | [Global Voices](https://fil.globalvoices.org) in Filipino, articles from 2009 to 2018 translated by volunteers, in the OPUS collection (v2018q4) | CC BY 3.0 |

The two are reported apart, because news sentences are longer and harder. Tatoeba alone would make
the parser look better than it is on ordinary text.

### How they were chosen

These rules were written before the sentences were drawn.

A sentence can be drawn if:

- it has three words or more, is a single sentence, and ends in a full stop, question mark or
  exclamation mark;
- an English translation is linked to it;
- **Tatoeba:** its writer gives Tagalog as a native language, and no reader has marked the sentence
  as wrong, archaic, dialect or in need of a check;
- **Global Voices:** one Filipino sentence matches one English sentence, the two differ, and it has
  no web address, user name or hashtag;
- **nobody has looked at it** during development, as described next.

**Finding out what was looked at.** Tatoeba was searched for examples while the parser was
developed. All that was shown or read then is still in the records of the development sessions. So a
sentence is left out if its words occur anywhere in those records, in the scratch files, or in the
repository: exemplars, lexicon, tests, documents and plans. This is done by a script that compares
the words without capitals and punctuation. A sentence inside a longer text counts too, and of a
long sentence the first 12 words are enough. The records go back to 2026-12-20. The copy of Tatoeba
that was searched is from 2026-12-28.

**Draw:** the sentences are ordered by the SHA-256 of the seed `336-unseen` and the sentence, and
taken in that order. One writer wrote 78% of the native speakers' sentences on Tatoeba, so at most
100 are taken from each writer. From each article at most two are taken. Sentences with the same
words count once.

### How they are judged

The same way as the audit sample, with these differences:

- **Which ones:** of the sentences that get a parse, the first 200 of Tatoeba in the order of the
  draw, and all of Global Voices.
- **By whom:** separate runs of the model make both judgements and the comparison with the parses.
  They give the run that develops the parser only counts, never a sentence.
- **Evidence:** a translation on Tatoeba or Global Voices can be free. If it doesn't fit the words,
  the Tagalog decides, with the dictionaries and grammars.
- **Text in doubt:** a sentence with a mistake in it stays in the set. If the mistake makes the
  reading uncertain, it is doubtful, and there may be no second reading to list.

### How they stay unseen

- **No gap is fixed or noted because of a sentence in the set.** Only the figures and the kinds of
  error are reported.
- **Don't open the files `unseen*.jsonl`**, and don't parse a sentence from them by itself. The set
  is run with `tgllfg audit unseen`, which prints counts only.
- **Leave them out when searching Tatoeba** or Global Voices for examples. The files have the number
  or article of each sentence.
- A test fails if one of the sentences turns up in the exemplars, tests, lexicon or documents. It
  names the sentence by its number.
- If a sentence is looked at anyway, it is marked `used` and no longer counts. If more than one in
  ten are, a new set is drawn with a new seed.

### Limits

- Being a native speaker is what the writers say of themselves.
- Many of the sentences are translations from English, and can sound like it.
- 3,468 of the 32,509 suitable Tatoeba sentences were left out because they had been looked at. Most
  of these had been picked out for a construction that was being worked on, such as places, times
  and *wala*. So the set has fewer of those than Tatoeba has.
- Some words of the set are in the lexicon because the same word was looked up on Tatoeba earlier.

## What is reported

The parser's first ten parses are compared with the reading:

| Result | Meaning |
| --- | --- |
| `top` | the first parse is right |
| `other` | the first is wrong, but another of the ten is right |
| `none` | none of the ten is right |

- Figures come with a 95% interval (Wilson).
- Doubtful sentences are counted apart, and the figures are also given by kind of evidence.
- The audit sample and the unseen sentences are never added together.
- Sentences written by the project and starred sentences are not part of either figure.

### Strict coverage

The parser ignores a word that it doesn't know and parses the rest. So *Kumain ang bata blorpe*
gets the parse of *Kumain ang bata*, and counts as parsed. **Strict coverage** leaves such sentences
out: it counts only those that parse with all of their words. It stands next to the ordinary
coverage and doesn't replace it.

- Each such parse has the diagnostic `word-left-out`, which names the word. It doesn't block the
  parse.
- `tgllfg audit run` prints both figures and lists the sentences with their unknown words.
  `tgllfg audit unseen` prints only the numbers.
- Only the attempt that gave the parse counts. The parser may first fail to know a word, as in
  *kadalasa'y*, and then read it as *kadalasan ay*.
- An unknown word that is taken for a name, because of its capital, isn't left out. It is in the
  f-structure.
- **All words known** counts the sentences without an unknown word, whether or not they parse. `tgllfg
  audit run` and `tgllfg audit unseen` print it too. It suggests whether a missing parse is due to
  missing words or to something else. The words are looked up in the whole sentence, or as the parse
  read them if there is one. A known word can still lack the meaning or the verb frame that the
  sentence needs.
- An unknown name at the start of a sentence counts as an unknown word, because its capital doesn't show
  that it is a name. About a quarter of the 103 audit sentences with an unknown word are such cases.
- Strict coverage says nothing about words that the parser knows but that leave no trace in the
  f-structure. The judgements record those.

## The records and the test

`data/tgl/correctness/audit-sample.jsonl` has one record for each sentence, the clear ones too:

| Field | Content |
| --- | --- |
| `wave`, `source`, `locator`, `text` | the sentence and where it is from |
| `translation`, `relations` | the reading |
| `also` | other acceptable readings, each with a translation and the relations that differ |
| `certainty` | `clear` or `doubtful` |
| `evidence`, `cites` | the kind of evidence, and the pages, sections or entries |
| `doubt` | why the reading is doubtful |
| `second` | whether the second judgement agreed, and if not, what decided |
| `result` | `top`, `other` or `none` |
| `wrong` | what is wrong with the first parse, by kind: see below |
| `left_out` | function words that leave no trace |
| `changed` | a change to the reading after the parse was seen, with its source |
| `fstructure` | the main relations of the first parse, if it is right |

`wrong` starts with a kind, so that errors can be counted: `function` (a phrase has the wrong role),
`missing` (a word or owner is lost), `aspect`, `attachment` (a modifier belongs to the wrong word),
`word` (another word is meant), `joined` (clauses or phrases are joined wrongly) or `clause` (the
wrong predicate). If there are several, the first counts.

The unseen set has two files in the same folder. `unseen.jsonl` has the sentences, with `group`,
`locator`, `text`, `writer`, the English translation (`english`) and where that is from, and `used`
if somebody looked at the sentence. `unseen-judgements.jsonl` has the records of the judged ones,
with the fields above. `wave` is the group there, and `source` the writer.

`tgllfg audit correctness` prints the figures. A test parses every clear sentence with the result
`top`, and compares the main relations of the f-structure with the saved ones. If they differ,
either the parse got worse or the notation changed. In the second case, check the new parse against
the reading, then save it with `tgllfg audit correctness --update`.

## Results

| Of all sentences | Audit, used for development | Unseen, everyday | Unseen, news |
| --- | --- | --- | --- |
| Number | 7,217 | 400 | 200 |
| All words are known | 7,114 (98.6%) | 253 (63.2%; 58% to 68%) | 16 (8.0%; 5% to 13%) |
| They parse | 5,783 (80.1%) | 204 (51.0%; 46% to 56%) | 3 (1.5%; 1% to 4%) |
| They parse with all words (strict) | 5,775 (80.0%) | 195 (48.8%; 44% to 54%) | 2 (1.0%; 0% to 4%) |
| The first parse is right | about 4,800 (66%; 62% to 70%) | about 145 (36%; 33% to 39%) | 2 (1.0%) |

| Of the parses that were judged | Audit | Unseen, everyday | Unseen, news |
| --- | --- | --- | --- |
| The first parse is right | 82.8% (77% to 87%) | 71.1% (64% to 77%) | 2 of 3 |

**The judge was Claude, which also helps to develop the parser. No fluent speaker has checked the
readings yet.**

**How many are right of all sentences** is an estimate: the share of the judged parses that is right,
times the share of the sentences that parse (82.8% of 80.1%, and 71.1% of 51.0%). For the audit it
takes the repeated sentences and those that the project wrote to be like the rest, although neither
were in the draw. The ranges in this row come from the judged sample alone.

**What is missing** differs. Of the 1,434 audit sentences without a parse, only 95 have an unknown
word, so for the other 1,339 it is mostly the grammar, or a meaning or verb frame in the lexicon. Of
the 196 unseen everyday ones, 138 have an unknown word. The parser can't handle news yet.

A parse leaves out an unknown word in 8 of the 5,783 parsed audit sentences, in 9 of the 204
everyday ones and in 1 of the 3 from the news.

### The audit sample

Judged on 2026-12-30 with the parser of commit `e216e22`. **No fluent speaker has checked these
figures yet.**

| Sentences | Number | First parse right | 95% interval | Another right | None right |
| --- | --- | --- | --- | --- | --- |
| All clear ones | 198 | 164 (82.8%) | 77% to 87% | 14 | 20 |
| Evidence: translated | 64 | 53 (82.8%) | 72% to 90% | 4 | 7 |
| Evidence: supported | 134 | 111 (82.8%) | 76% to 88% | 10 | 13 |
| 1 to 4 words | 59 | 52 (88.1%) | 77% to 94% | 2 | 5 |
| 5 to 7 words | 96 | 84 (87.5%) | 79% to 93% | 4 | 8 |
| 8 words or more | 43 | 28 (65.1%) | 50% to 78% | 8 | 7 |

- **Doubtful:** 2 sentences. The first parse agrees with a listed reading in both.
- **Kinds of error** in the 34 wrong first parses: 10 `function`, 8 `missing`, 5 `aspect`, 4
  `attachment`, 4 `word`, 2 `joined`, 1 `clause`.
- **Function words:** in 2 of the correct parses one leaves no trace (*mas* and *napaka-*).
- **Sources used:** the books, the grammars, Ramos 1971, Ramos & Bautista 1986 and Kaikki. No
  reading needed tagalog.com or Tatoeba.
- **The two judges** wrote the same relations for 183 of the 200 sentences. The other 17 differ in
  notation, or one judge added an understood participant. They never disagreed on who does what.
  Both doubtful sentences are doubtful because the second judge found no source that settles them.
- **The comparison with the parses** was also made twice, by separate runs. They agreed on 194 of
  the 200. Of the other six, three were settled as right, under rules that are listed below, and
  three as wrong. If those rules were decided the other way, the figure would be 162 of 198 (81.8%).
  One result that both had as right was changed to wrong later, by the first rule for unseen
  sentences [below](#changes-to-the-method).

The figure is for sentences that parse. In the same audit, 80.1% of the sentences parse.

### The unseen sentences

Judged on 2026-12-30 with the parser of commit `3ce8843`, whose grammar and lexicon are those of
`e216e22`. **No fluent speaker has checked these figures yet.**

| Everyday sentences | Number | First parse right | 95% interval | Another right | None right |
| --- | --- | --- | --- | --- | --- |
| All clear ones | 197 | 140 (71.1%) | 64% to 77% | 4 | 53 |
| Evidence: translated | 191 | 137 (71.7%) | 65% to 78% | 3 | 51 |
| Evidence: supported | 6 | 3 | 19% to 81% | 1 | 2 |
| 1 to 4 words | 72 | 59 (81.9%) | 72% to 89% | 0 | 13 |
| 5 to 7 words | 101 | 68 (67.3%) | 58% to 76% | 2 | 31 |
| 8 words or more | 24 | 13 (54.2%) | 35% to 72% | 2 | 9 |

- **Why sentences don't parse:** mostly vocabulary. Of the 196 everyday sentences without a parse,
  138 have a word that the parser doesn't know. Of the 253 sentences without one, 195 parse (77%).
  In the news, only 16 of 200 sentences have no unknown word, and 2 of those parse. Half of the news
  sentences have more than 20 words.
- **Doubtful:** 3 everyday sentences. The first parse agrees with a listed reading in 2.
- **Kinds of error** in the 57 wrong first parses of everyday sentences: 16 `missing`, 12 `aspect`,
  9 `function`, 6 `attachment`, 6 `joined`, 5 `word`, 3 `clause`. The wrong one in the news is
  `missing`.
- **Function words:** in 2 of the correct parses one leaves no trace.
- **The two judges** wrote the same relations for 194 of the 203 sentences. In 7 others only the
  notation differs, and in 2 the meaning. A source settled one of these, and the other is doubtful.
- **The comparison with the parses** was made twice and agreed on 200 of the 203. Of the other
  three, one was settled as right and two as wrong. Two results that both had as right were changed to
  wrong.
- **Strictness:** four results are wrong only by the first two rules for unseen sentences
  [below](#changes-to-the-method). Without those rules, the figure would be 144 of 197 (73.1%).

## Upkeep

- **New figures** also go into the main [README](../../README.md) and the top of
  [coverage.md](coverage.md).
- **A judgement turns out to be wrong:** correct the record, give the source in `changed`, and
  update the figures.
- **The parser gets better:** the sentences whose first parse was wrong are judged again against the
  same reading. The sample was drawn from what parsed at one commit, so it slowly gets out of date.
  Draw a new one, with a new seed, before publishing a new figure for a much changed parser.
- **The unseen set:** after a change to the parser, `tgllfg audit unseen` gives the new coverage,
  and says how many of the parses that were judged right are still the same. Sentences that didn't
  parse before have no judgement yet. Have them judged in the same way before giving a new figure
  for correctness.
- **Wrong parses are fixed as classes**, not one sentence at a time. A sample whose sentences were
  fixed one by one no longer says anything about the others.

## Changes to the method

Made after the readings were written, but before any parse was compared with them:

- 2026-12-30: the rules for *may* before a verb, for understood participants, and for the actor of a
  noun made from a verb. The two judges had written these differently.

Made after the parses were seen. None changes a reading, but each makes a difference count or not
count. (One doubtful record got a second possible reading later. Its field `changed` says why.)

- 2026-12-30: basic forms after *nang* and *pagkatapos* count as basic forms, and a time or place
  may belong to *maaari* or to its action. This decided *Nang makita ko siya …*, *Sa loob man o sa
  labas …* and *At pagkatapos magkolehiyo …* (doubtful, so not in the figure).
- 2026-12-30: the one who wants or needs may be the `OBJ-AGENT`. The readings write `SUBJ`, and the
  parser uses both. This concerns five correct parses, with *gusto*, *ayaw* and *kailangan*, and no
  difference in meaning.
- 2026-12-30: `wrong` starts with a kind.

Made while the parses of the unseen sentences were compared. The examples are made up, and aren't in
the set. The correct parses of the audit sample were checked against the first two:

- 2026-12-30: naming a word by its root is no error in itself. But the parse is wrong (`word`) if the
  sentence's own word means something else than the f-structure says, as when *nakakapagod* "tiring"
  gets the same one as *pagod* "tired". A plain word stays right: *Kumain ako* "I ate" isn't wrong
  because *Nakikain ako* "I ate at somebody's place" gets the same f-structure. At first this made
  two parses wrong. A review then found that *Makikinood sila ng telebisyon* "They will watch
  television at someone else's place", in the audit sample, reads like *manonood* "will watch". So a
  script put every form of the same root that the lexicon has in the place of each word of the
  correct parses, in both sets, and listed those with the same f-structure. *Makikinood* was the only
  wrong one in the audit sample, and there was one in the unseen set.
- 2026-12-30: with *may* before a verb, the owner can stand for the one who acts only if what exists
  is the thing acted on. *May narinig si Ana* "Ana heard something" is wrong (`function`) if it is
  read as "Ana has someone who heard". This made one parse wrong.
- 2026-12-30: an adjective, a linker and a verb: the adjective may be a modifier of the verb if it
  says how something is done, as in *Matulin siyang maglaro* "He plays fast". It may not if it says
  what somebody feels about it, as in *Sabik siyang maglaro* "He is eager to play" (`clause`). One
  parse was right by this rule and one wrong.
- 2026-12-30: a *sa* phrase or a purpose after *may* may belong to *may* only if a listed reading
  has it there. This made three parses wrong (`attachment`). In two of them the meaning hardly
  changes.
- 2026-12-30: a state with *naka-*, as in *Nakahiga si Ana* "Ana is lying down", is wrong as a
  completed action (`aspect`). The audit sample was judged this way too. This made three parses
  wrong.
- 2026-12-30: a name that is read as the noun it is spelled like is another word (`word`). This made
  one parse wrong.
