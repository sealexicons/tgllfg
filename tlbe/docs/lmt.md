<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Lexical Mapping Theory (Phase 5)

The `tgllfg.lmt` package uses the Lexical Mapping Theory of Bresnan
& Kanerva 1989 to **check** a parse and to name its obliques. It
doesn't decide which phrase is the subject or the object
([ADR-0014](../../docs/adr/0014-mapping-theory-checks-the-grammar.md)):

- **The grammar rules** give each phrase its function, by its case
  and the voice of the verb (`(↑ SUBJ) = ↓3`, `(↑ OBJ-AGENT) = ↓2`).
- **The lexicon** already says which role is the subject. The
  argument frame of a verb has one profile for each voice, and in
  each profile one role is `[-r, -o]`, which can only be `SUBJ`. (A
  raising verb has none: its subject is that of the other verb.) The
  engine doesn't work out from the voice which role it is.
- **The engine** takes that profile and computes the functions that
  the theory allows for it. They are then compared with the functions
  in the f-structure.

So when the two agree, the lexicon and the grammar are consistent. It
isn't evidence that the theory predicts the subject of a Tagalog verb.
The result has two effects: a parse without the subject that the
profile calls for is rejected, as is one whose profile contradicts
itself, and a *sa* phrase becomes a typed oblique (`OBL-GOAL`,
`OBL-LOC`). Any other difference is only reported.

The computation has seven steps:

1. The lex entry supplies the `[±r, ±o]` features of each role. As
   it has one profile for each voice, they include what the voice
   adds.
2. Voice morphology could supply more `[±r, ±o]` constraints. At
   present it supplies none.
3. Default classifications fill unspecified features. A complete
   profile has none.
4. Subject Mapping picks the SUBJ role, which is the `[-r, -o]` one.
5. Remaining arguments map by feature compatibility.
6. Subject Condition: every PRED-bearing f-structure has a SUBJ.
7. Biuniqueness: each role maps to one GF; each GF receives at
   most one role.

Each step is one named function in `tgllfg.lmt.principles`; the
orchestrator `compute_mapping` chains them. The pipeline-facing
wrapper `apply_lmt_with_check` locates the matrix lex entry by
PRED + percolated features, runs the engine, runs the post-solve
oblique classifier, compares the expected GF set against the
parsed f-structure, and surfaces typed diagnostics. The heuristic in
`src/tgllfg/lmt/legacy.py` is used only when there is no lex entry.

The other modules of the package have nothing to do with the theory.
They reject readings that the grammar rules can't tell from the right
one, such as a time that is read as a place, or give them a lower rank.

## Components

<!-- markdownlint-disable MD013 -->
| Module | Purpose |
| --- | --- |
| `tgllfg/lmt/common.py` | Data types (`Role`, `IntrinsicFeatures`, `IntrinsicClassification`, `MappingResult`); typed-GF helpers (`obj_theta`, `obl_theta`); the canonical-intrinsic table (`default_intrinsics`); lex-entry bridges (`intrinsics_for`, `stipulated_gfs_for`). |
| `tgllfg/lmt/principles.py` | The seven BK 1989 principles as named pure functions, plus the orchestrator `compute_mapping` and the `ROLE_HIERARCHY` ordering. |
| `tgllfg/lmt/oblique_classifier.py` | Post-solve mutation that reclassifies `ADJUNCT` members with `CASE=DAT` into typed `OBL-θ` slots based on the engine's mapping. |
| `tgllfg/lmt/unclaimed_object.py` | Rejects a parse that hides a verb's object as the owner of a pronoun or a person, or a place that is left as the owner of the one who leaves it. Gives the ranker two tie-breaks: unlikely owners, and two verbs that could take the object. |
| `tgllfg/lmt/wanting.py` | Rejects a parse that confuses who wants what (*gusto*, *ayaw*, *kailangan*), or who does what somebody tries, plans, orders, allows or expects (*subukan*, *balakin*, *utusan*, *payagan*, *asahan*). |
| `tgllfg/lmt/commands.py` | Rejects a *huwag* command that joins a bare and a future verb form, and a command read as a noun (*Uwi na tayo* as "we are a homecoming"). |
| `tgllfg/lmt/surroundings.py` | Rejects an adjective read as "it is ..." when something else in the sentence could be what it describes. |
| `tgllfg/lmt/time_names.py` | Rejects the name of a time after *noong* or *tuwing* read as a clause, and a clock time read as the object. For the ranking: a time or place read apart from what happens then or there (*Ano ang binili mo kahapon?*), and *noong araw* without its *ng* phrase. |
| `tgllfg/lmt/lengths_of_time.py` | Rejects a length of time (*dalawang taon na akong*, *tatlong oras nang*) read as an age, a subject or a clause. |
| `tgllfg/lmt/first_phrases.py` | Checks the time, place or adverb before a clause: that *hindi* in front of it denies it and not the clause, that no topic comes behind it, and that *akin* without *sa* isn't taken for one. |
| `tgllfg/lmt/trips.py` | For the ranking: a trip read without the phrase behind it that says where it goes, and *galing* "from" read as "skill". |
| `tgllfg/lmt/place_predicates.py` | Checks a place or another phrase as the predicate: that a time after *wala* isn't taken for the place, or the place for something else, and that no unknown word is skipped between *ang* or *ay* and the phrase. |
| `tgllfg/lmt/shared_subjects.py` | Rejects a clause that takes the wrong person or thing from another one (*Nagluto si Ana ng isda at kinain ni Ben*: he didn't eat Ana). Also rejects *Ang relos, nakita mo?* with *mo* as what was seen. Gives the ranker a tie-break: clauses that go with another one than the nearest, one weather verb without the other as the reason, and an adjective that isn't said to be about anybody. |
| `tgllfg/lmt/side_by_side.py` | Rejects clauses side by side that belong together in another way, such as those that *kaya* or *bago* joins. |
| `tgllfg/lmt/reported_speech.py` | Rejects a clause as what a noun such as *balita* is about when it describes that noun, or belongs to the verb. |
| `tgllfg/lmt/check.py` | Pipeline-facing `lmt_check` / `apply_lmt_with_check`. Locates the matrix lex entry, runs engine + classifier, surfaces diagnostics. |
| `tgllfg/lmt/legacy.py` | Phase 4 voice-aware heuristic. Used only when `find_matrix_lex_entry` returns `None` (defensive fallback). |
<!-- markdownlint-enable MD013 -->

## Data types

### `Role`

The role inventory unions the plan §8.1 core (`AGENT`, `PATIENT`,
`THEME`, `GOAL`, `RECIPIENT`, `BENEFICIARY`, `INSTRUMENT`,
`LOCATION`, `EXPERIENCER`, `STIMULUS`) with Tagalog augmentation:

<!-- markdownlint-disable MD013 -->
| Augmentation role | Why it's separate |
| --- | --- |
| `ACTOR` | Intransitive AV pivot. Synonymous with `AGENT` thematically but kept distinct for the synthesizer-fallback path that emits `[ACTOR]` when transitivity is unspecified. |
| `CONVEYED` | IV-pivot for transferred entities (`itinapon`, `ibinili`, `isinulat`). Behaves like `THEME` in the truth table but voice-marked differently. |
| `CAUSER` / `CAUSEE` | §7.7 causative frames. `CAUSER` is agent-like, `CAUSEE` patient-like in monoclausal `pa-` direct causatives; in biclausal `magpa-` the causee surfaces as the embedded XCOMP's SUBJ. |
| `EVENT` | The caused event in `magpa-` indirect causatives; XCOMP-bound (off the truth table). |
| `COMPLEMENT` | Open-complement target for §7.6 control verbs (`gusto`, `payag`, `pilit`, `utos`); XCOMP-bound. |
| `REASON` | Pivot of the `ika-` reason applicative (Phase 5c §7.7 follow-on, Commit 4). Patterns like `INSTRUMENT` — non-volitional, secondary-topic capable; default intrinsic `(r=None, o=False)`. |
<!-- markdownlint-enable MD013 -->

`Role.gf_suffix` returns the short tag used in typed-GF strings —
`LOC` (LOCATION), `BEN` (BENEFICIARY), `INSTR` (INSTRUMENT), `RECIP`
(RECIPIENT). Other roles use the bare role name.

### `IntrinsicFeatures`

The `[±r, ±o]` feature pair as ternary booleans. `True` =
`+`, `False` = `-`, `None` = unspecified. The truth table:

| `(r, o)` | Maps to |
| --- | --- |
| `(False, False)` | `SUBJ` |
| `(False, True)` | `OBJ` (bare) |
| `(True, True)` | `OBJ-θ` (typed: `OBJ-<role.gf_suffix>`) |
| `(True, False)` | `OBL-θ` (typed: `OBL-<role.gf_suffix>`) |

`merged_with(other)` lets voice morphology layer constraints on
top of lexical intrinsics; raises `ValueError` on conflict.

### `IntrinsicClassification`

A `(role, intrinsics)` pair. Lex entries store a list of these
as `LexicalEntry.intrinsic_classification`, keyed by role name,
which can be stored as JSON.

### `MappingResult`

The output of `compute_mapping`: `mapping: dict[Role, str]` plus
`diagnostics: tuple[Diagnostic, ...]`.

## The seven principles

### Step 1 — lex entry intrinsics

Happens at the call site. The lexicon (the argument frames in
`data/tgl/lexicon/`, and `_synthesize_verb_entry` in
`src/tgllfg/core/lexicon.py`) attaches a per-voice profile
to each entry. Each profile pins one role at `[-r, -o]`
(the pivot for that voice form); non-pivot ng-NPs are `[+r, +o]`
(typed `OBJ-θ`) and non-pivot sa-NPs are `[+r, -o]` (typed
`OBL-θ`).

### Step 2 — `apply_voice_constraints`

Layers voice-imposed `[±r, ±o]` stamps on top of the lex
profile. For Tagalog this is usually a no-op (each voice form has
its own lex entry row), but the function exists so the seven-step
pipeline is explicit.

### Step 3 — `fill_defaults`

Fills remaining `None` slots:

- If no role currently has `o=False`, the highest-hierarchy role
  with `o=None` gets `o=False` (so step 4 has at least one
  SUBJ candidate).
- All remaining `None` `o` components default to `True`.
- All remaining `None` `r` components default to `True`.

For lex entries that already supply complete profiles, this is a
no-op.

### Step 4 — `subject_mapping`

Three-tier cascade:

1. Highest-hierarchy role with `[-r, -o]` (full SUBJ-eligibility).
2. Else highest-hierarchy role with `o=False` (the plan's
   "compatible with [-o]").
3. Else highest-hierarchy role with `r=False`.
4. `None` (Subject Condition will fail).

The `[-r, -o]` tier dominates so IV-CONVEY's `CONVEYED [-r, -o]`
wins over its `GOAL [+r, -o]` co-argument.

### Step 5 — `non_subject_mapping`

The truth table above. Raises `ValueError` if called on a `[-r,
-o]` role (the orchestrator catches this and surfaces as a
biuniqueness violation).

### Step 6 — `check_subject_condition`

Emits `subject-condition-failed` if no role maps to SUBJ. The
diagnostic kind already exists in `tgllfg.fstruct` as part of
the §4.4 well-formedness inventory.

### Step 7 — `check_biuniqueness`

Emits `lmt-biuniqueness-violated` when two roles share a
fully-qualified GF string. Typed forms `OBJ-AGENT` and
`OBJ-PATIENT` are distinct GFs and don't clash.

## Worked examples per voice

Each example shows the lex entry's intrinsic profile, the engine's
output, and notes on the f-structure interaction.

### AV transitive (`kumain ng isda`)

```text
profile: AGENT (-r, -o), PATIENT (-r, +o)
mapping: AGENT → SUBJ, PATIENT → OBJ
```

Bare `OBJ` from the truth table. Engine and grammar agree
on both slots; no diagnostic fires.

### OV transitive (`kinain ng aso ang isda`)

```text
profile: AGENT (+r, +o), PATIENT (-r, -o)
mapping: AGENT → OBJ-AGENT, PATIENT → SUBJ
```

The engine produces typed `OBJ-AGENT` per the upgrade decision. So
does the grammar since Phase 5b, and no diagnostic fires.

### DV transitive (`sinulatan ng bata ang ina`)

```text
profile: AGENT (+r, +o), RECIPIENT (-r, -o)
mapping: AGENT → OBJ-AGENT, RECIPIENT → SUBJ
```

The lex entry uses `RECIPIENT` (the actual thematic role of
sulat's pivot in DV); the legacy heuristic hard-coded `GOAL`.

### IV-CONVEY (`itinapon ng bata ang basura`)

```text
profile: AGENT (+r, +o), CONVEYED (-r, -o)
mapping: AGENT → OBJ-AGENT, CONVEYED → SUBJ
```

### IV-BEN applicative (`ipinaggawa niya ako`)

```text
profile: AGENT (+r, +o), BENEFICIARY (-r, -o)
mapping: AGENT → OBJ-AGENT, BENEFICIARY → SUBJ
```

### `pa-` direct causative (`pinakain niya ang bata`)

```text
profile: CAUSER (+r, +o), CAUSEE (-r, -o)
mapping: CAUSER → OBJ-CAUSER, CAUSEE → SUBJ
```

Monoclausal: the embedded eventuality is folded into the matrix
PRED (`CAUSE-EAT <SUBJ, OBJ>`).

### `magpa-` indirect causative (`nagpakain ang nanay na kumain`)

```text
profile: CAUSER (-r, -o), EVENT (None, None)
stipulated: {EVENT: XCOMP}
mapping: CAUSER → SUBJ, EVENT → XCOMP
```

Biclausal: `EVENT` bypasses the truth table via `stipulated_gfs`
(supplied from the lex entry's `gf_defaults`). The causee surfaces
inside the embedded XCOMP's SUBJ slot.

### Psych control (`gusto kong kumain`)

```text
profile: EXPERIENCER (-r, -o), COMPLEMENT (None, None)
stipulated: {COMPLEMENT: XCOMP}
mapping: EXPERIENCER → SUBJ, COMPLEMENT → XCOMP
```

The `EXPERIENCER → SUBJ` mapping deviates from the
NOM→SUBJ default — the `gusto` lex entry's GEN-experiencer is
the matrix SUBJ, encoded via the `[-r, -o]` intrinsic profile.

### Intransitive control (`pumayag siyang kumain`)

```text
profile: AGENT (-r, -o), COMPLEMENT (None, None)
stipulated: {COMPLEMENT: XCOMP}
mapping: AGENT → SUBJ, COMPLEMENT → XCOMP
```

### Transitive control — OV (`pinilit siyang kumain`)

```text
profile: AGENT (+r, +o), PATIENT (-r, -o), COMPLEMENT (None, None)
stipulated: {COMPLEMENT: XCOMP}
mapping: AGENT → OBJ-AGENT, PATIENT → SUBJ, COMPLEMENT → XCOMP
```

The matrix lex's analysis is independent of the embedded clause's
voice. Phase 5c §7.6 follow-on lifts the AV-only restriction on
`S_XCOMP` so the embedded clause can be OV / DV / IV — e.g.,
`pinilit ko siyang kakainin ang isda` ("I forced him to eat the
fish", with OV embedded). The matrix wrap rule
`(↑ SUBJ) = (↑ XCOMP REL-PRO)` is unchanged; under non-AV embedded
the gap routes to `OBJ-AGENT` (the actor's typed GF), so the
matrix `PATIENT/SUBJ` still controls the embedded actor. The
Phase 5b embedded-clause LMT check then validates the embedded
clause against its own lex's intrinsic profile.

### AV motion with sa-locative (`lumakad ang bata sa palengke`)

```text
profile: ACTOR (-r, -o), LOCATION (+r, -o)
mapping: ACTOR → SUBJ, LOCATION → OBL-LOC
```

The post-solve oblique classifier moves the sa-NP from `ADJUNCT`
into the `OBL-LOC` slot. The locative entry parse coexists with
the bare-intransitive parse (the sa-NP is a setting locative);
both are linguistically valid.

## sa-NP → typed OBL-θ classification

The Phase 4 grammar binds `NP[CASE=DAT]` into the matrix
f-structure's `ADJUNCT` set via `↓N ∈ (↑ ADJUNCT)` equations,
regardless of whether the sa-NP is an argument (locative goal,
recipient, beneficiary) or a modifier (setting locative,
temporal adjunct). Phase 5 reclassifies the argument cases:

`tgllfg.lmt.oblique_classifier.classify_oblique_slots` is a
post-solve mutation. After `solve()` produces the f-structure
and the engine produces a mapping, the classifier:

1. Walks `f.feats["ADJUNCT"]`.
2. Identifies sa-NP members (those with `feats["CASE"] == "DAT"`).
3. For each `OBL-θ` GF in the engine's mapping, moves a sa-NP
   from `ADJUNCT` into the typed slot.
4. Members without `CASE=DAT` (adverbial enclitics from §7.3,
   embedded clauses) are left in `ADJUNCT`.

Why post-solve mutation, not grammar-rule rewrite: the §7.5
relativization, §7.3 clitic placement, §7.4 ay-inversion, and
§7.8 quantifier float all consume the parser's c-tree and the
same `↓N ∈ (↑ ADJUNCT)` equations. Rewriting the grammar to emit
`OBL-X` directly would require duplicating each rule per
verb-class and fighting the non-conflict matcher. Post-solve
mutation contains the blast radius.

Multi-OBL ambiguity (multiple `OBL-θ` roles competing for
multiple sa-NPs) was the original Phase 5 placeholder for
positional matching. Phase 5c §8 follow-on Commit 6 lifted that:
the classifier now consults each sa-NP's head-noun `LEMMA`
(percolated through the grammar's N / NP rules) against small
lemma → semantic-class tables (PLACE, ANIMATE) and prefers a
semantic match before falling back to positional. PLACE lemmas
attract `OBL-LOC` / `OBL-GOAL` slots; ANIMATE lemmas attract
`OBL-RECIP` / `OBL-BEN` slots. Cardinality mismatches still
surface as `lmt-mismatch` diagnostics.

## Diagnostic policy

<!-- markdownlint-disable MD013 -->
| Source | Kind | Routing |
| --- | --- | --- |
| Engine predicts SUBJ but f-structure has none | `subject-condition-failed` | **Blocking** |
| Engine emits `lmt-biuniqueness-violated` | `lmt-biuniqueness-violated` | **Blocking** |
| Engine emits `subject-condition-failed` (lex-only) | dropped | Structural well-formedness catches the case where the f-structure also lacks SUBJ |
| A *ng* phrase owns a phrase that can't have an owner, and the verb lacks its object (`unclaimed_object.py`) | `object-read-as-owner` | **Blocking** |
| The same with *gusto*, *ayaw* or *kailangan*: the *ng* object owns the person (*Gusto ko ng isda ng bata*; `wanting.py`) | `object-read-as-owner` | **Blocking** |
| With *umalis* or *lumabas*, the *ng* phrase owns the one who leaves (*Lumabas ka ng bahay*; `unclaimed_object.py`) | `object-read-as-owner` | **Blocking** |
| A *ng* phrase owns a *sa* pronoun (*Ipinalilinis niya sa akin ng bakuran ang walis* as "my yard's me"), or the pronoun that a time is about (*Kagabi siya ng alas otso umalis* as "the one who left at eight's her"); `unclaimed_object.py`, #334 | `object-read-as-owner` | **Blocking** |
| *Huwag* with a bare and a future verb form (*Huwag kayong kumain ng kendi at matatamis* as "don't eat candy and will be sweet"; `commands.py`) | `mixed-command` | **Blocking** |
| A person who is an action, from a command that is only a root (*Uwi na tayo* as "we are a homecoming"; `commands.py`, #332) | `person-as-action` | **Blocking** |
| An adjective is read as "it is ..." although it describes something that is mentioned elsewhere, a person, or how something is done (*Masarap ang kape at mainit pa*, *Mainit kay Maria*, *Kumain siya nang tahimik sa bahay*; `surroundings.py`). A person isn't dark or rainy: *Umuwi siya noong madilim na* is fine | `adjective-read-as-it-is` | **Blocking** |
| A time after *noong* or *tuwing* is read as a clause (*Hindi tuwing Hunyo ang piyesta* as "No, every time that the feast is June"; `time_names.py`, #334) | `time-read-as-clause` | **Blocking** |
| A clock time after *ng umaga o* is read as the object (*Kumain siya nang alas otso ng umaga o alas nuwebe* as "ate the morning or nine o'clock"; `time_names.py`, #334) | `time-read-as-object` | **Blocking** |
| A length of time with a linker or *nang* is read as an age, a subject or a clause (*Dalawang taon na akong nagtatrabaho* as "I am two years that work", *Sa bahay ka lang ba buong araw?* as "are you the whole day?"; `lengths_of_time.py`, #334) | `length-of-time-misread` | **Blocking** |
| *Hindi* before a time or place is read as denying the clause (*Hindi kahapon bumili si David* as "yesterday David didn't buy"; `first_phrases.py`, #334) | `denied-phrase-read-as-clause` | **Blocking** |
| *Hindi* before *palagi* or its like is read as denying the clause (*Hindi palaging nagluluto si Juan* as "Juan always doesn't cook"; `first_phrases.py`, #334) | `denied-adverb-read-as-clause` | **Blocking** |
| A topic is read behind the focus (*Bukas ng gabi, aalis siya* as "tomorrow [at night, he will leave]"; `first_phrases.py`, #334) | `topic-behind-focus` | **Blocking** |
| A pronoun without *sa* is read as a place (*Doon ka sa amin maghapunan* as "there with those who have supper at ours"; `first_phrases.py`, #334) | `pronoun-read-as-place` | **Blocking** |
| After *wala*, a time is read as the place where somebody isn't (*Wala siya sa isang Sabado* as "she isn't at a Saturday"), or the place as part of another phrase; `place_predicates.py`, #334 | `time-and-place-confused` | **Blocking** |
| A word that isn't in the lexicon is skipped between *ang* or *ay* and a phrase, which leaves "the one at home" or "is mine" (`place_predicates.py`, #334) | `word-skipped-before-phrase` | **Blocking** |
| A clause that leaves out its *ang* phrase or actor takes the wrong one from the clause it goes with (*Hinugasan niya ang mga plato bago umalis*, *Binigyan si Ben ng pabor, at umalis*), or the phrase before a comma has the wrong part in it (*Ang relos, nakita mo?*; `shared_subjects.py`) | `wrong-shared-subject` | **Blocking** |
| Two clauses are read as joined by a comma, but another word joins them (*Umulan, kaya umuwi siya*), or a particle or *hindi* of one of them is read as about both (*Maaga pa, madilim na*). Or *bago* "before", *tapos* "then", *oras na* "the moment that" or *saan man* "wherever" is read as a clause of its own. Or the pronoun of the word before a comma is read as a topic (*Kasabi-sabi niya, umalis daw ako*) (`side_by_side.py`) | `not-side-by-side` | **Blocking** |
| A clause without its *ang* phrase is read as what a noun is about, though the noun is that phrase: *ang balita na narinig ko* "the news I heard" (`reported_speech.py`) | `not-what-it-is-about` | **Blocking** |
| What is wanted is a clause, but it is read as a relative clause (*Gusto kong kumain ng isda* as "I, who ate, want fish", *Pumayag si Mariang kumain* as "Maria, who ate, agreed", *Sino ang inutusan mong umalis?* as "who left, and was ordered by you") | `wanted-clause-read-as-relative` | **Blocking** |
| The *ng* object of *gusto*, *ayaw* or *kailangan* is a personal pronoun or is marked as a person's name (*ni*), or so is the object of what is not wanted (*Ayaw kumain ni Juan* as "eating Juan"), of what somebody is ordered to do (*Pinilit akong kumain ni Maria* as "eating Maria"), or of *nakakausap* in actor voice (*Nakakausap ko si Maria* as "Maria talked to me"). What is given or fed isn't one either | `person-as-ng-object` | **Blocking** |
| The *ng* phrase after the action is its object, but it is read as the one who wants it (*Ayaw kumain ng isda* as "the fish doesn't want to eat", and the same with *ugaling* and *hilig na*), or it is what is given or fed (*Gustong bigyan ng pera ang bata* as "the money wants to give") | `object-read-as-wanter` | **Blocking** |
| The *ang* phrase is not a person, or the *ng* phrase is, but *ayaw* is read the other way round (*Ayaw ng bata ang isda* as "the fish doesn't like children") | `object-read-as-wanter` | **Blocking** |
| A verb that isn't in the basic form is read as what somebody should do (*Gusto ko ang batang nag-aaral* as "I want the child to study", *Pumayag ang batang nag-aaral* as "the child agreed to study", *Ano ang gusto mong binili?*) | `inflected-verb-read-as-wanted` | **Blocking** |
| The parser skipped an unknown verb (*Gusto kong ibalik sa kanya ang libro* as "I want the book to be his"), or took the number from its noun (*Gusto ng dalawang bata ang libro* as "the two want the book to be a child"). Or the clause doesn't say who acts, though someone else should (*Gusto kong tawagin si Maria* as "I want somebody to call Maria"), or a pronoun comes after the action (*Gustong kumain siya*) | `wanted-clause-misread` | **Blocking** |
| With *gusto* and its kind, the *ng* phrase owns the pronoun that is liked (*Gusto ako ni Manuel* as "Manuel's me"; `wanting.py`). The same goes for a pronoun in what is wanted (*Gusto kong tulungan ako ni Maria* as "help Maria's me"), for the one who wants (*Gustong bigyan ni Maria ng pera ang bata* as "Maria of the money"), and for the one who is forced or ordered (*Inutusan ako ng doktor*) | `object-read-as-owner` | **Blocking** |
| The person who is liked is read as a place (*May gusto si Juan kay Maria* as "there is something at Maria's that Juan likes") | `person-as-place` | **Blocking** |
| Other differences between the two sets of GFs, such as OBL classification leftovers | `lmt-mismatch` | Informational (in `NON_BLOCKING_KINDS`) |
<!-- markdownlint-enable MD013 -->

`lmt-mismatch` carries `detail = {"expected": [...], "actual":
[...], "pred": "..."}` so downstream consumers can inspect the
specific GFs that disagreed.

## Open issues / Phase 5b stretch

- **Multi-GEN-NP applicative / causative frames (lifted in
  Phase 5b).** Phase 5 left these out — a 3-arg `ipinaggawa niya
  ng silya ang kapatid niya` ("he made a chair for his sibling")
  has `AGENT [+r, +o]`, `PATIENT [+r, +o]`, `BENEFICIARY [-r,
  -o]` (two distinct OBJ-θ slots: `OBJ-AGENT`, `OBJ-PATIENT`).
  Phase 5b §7.7 follow-on lifted both IV-BEN multi-GEN and
  pa-OV-direct multi-GEN at the grammar + lex layer; the engine
  had handled the profiles all along (see
  `tests/tgllfg/test_lmt_voice_mappings.py::TestMultiGenFrames`).

- **Multi-OBL semantic disambiguation (lifted in Phase 5c).**
  Phase 5 matched positionally when two `OBL-θ` roles competed
  for two sa-NPs. Phase 5c §8 follow-on Commit 6 augments the
  classifier with lemma-keyed semantic-class lookup: PLACE
  lemmas (palengke / eskwela / bahay…) prefer LOC/GOAL slots;
  ANIMATE lemmas (bata / nanay / lalaki…) prefer RECIP/BEN
  slots. Positional remains the fallback when no semantic
  preference applies (e.g., OBL-INSTR slots, unknown lemmas, or
  same-class sa-NPs).

- **Embedded-clause LMT (lifted in Phase 5b).** Phase 5
  `lmt_check` only validated the matrix f-structure. Phase 5b
  extended :func:`apply_lmt_with_check` to recursively walk
  ``XCOMP`` / ``COMP`` slots and run :func:`lmt_check` on each
  embedded f-structure that has its own ``PRED``. Embedded-clause
  diagnostics carry the f-structure path (e.g., ``XCOMP`` /
  ``XCOMP.XCOMP``) so the user can see where they came from.

- **OBJ-θ in the grammar (lifted in Phase 5b).** The Phase 4
  grammar emitted bare `OBJ` for non-AV ng-non-pivots while the
  engine produced `OBJ-θ` — informational `lmt-mismatch` flagged
  the divergence. Phase 5b aligned the grammar to emit typed
  `OBJ-AGENT` / `OBJ-CAUSER` directly per voice/verb class,
  eliminating the diagnostic noise.

## See also

- `docs/analysis-choices.md` — Phase 5 §8 LMT entry for the
  analytical decisions (OBJ-θ upgrade, role-inventory augmentation,
  OBL-X classification approach, diagnostic promotion policy).
- `tests/tgllfg/test_lmt_voice_mappings.py` — the per-voice
  regression corpus.
