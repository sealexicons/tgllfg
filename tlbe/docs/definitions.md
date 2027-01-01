<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Definitions

<!-- markdownlint-disable-file MD013 -->
<!-- This file is dominated by reference tables whose Notes column
     exceeds the 120-char line-length limit. Markdown table rows
     must be on a single line, so MD013 is disabled file-wide. -->

Two reference tables for the tgllfg codebase: abbreviations used in
code, comments, tests, and other docs; and the source texts behind
each algorithm or analytical decision the engine implements.

## 1. Acronyms and abbreviations

Grouped by category for readability; alphabetical within each
group.

### LFG framework

| Abbrev | Expansion | Notes |
| ---------- | ------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| ADJ | Adjunct | Set-valued, non-governable f-structure attribute. Synonym of ADJUNCT in the code. |
| ADJUNCT | Adjunct | Long form used in equations (`↓ ∈ (↑ ADJUNCT)`). |
| ANTECEDENT | Quantifier antecedent | Phase 4 §7.8 — binding feature on a floated quantifier; `(↓ ANTECEDENT) = (↑ SUBJ)` links *lahat* to the SUBJ. Also used for Phase 6.F reflexive `sarili` binding (`(↑ SUBJ ANTECEDENT) = (↑ obj_target)` per Kroeger 1993 §2.3 actor-binder). |
| AltFeature | Alternation in regex-path | Phase 6.B equation AST — `{F \| G}` element of a regex path. Used with `StarFeature` / `PlusFeature` for FU body / bottom partition. |
| atomic unify | Snapshot/rollback unification | Phase 6.A — `FGraph.unify` records mutations into an undo journal; on failure rewinds to pre-call state. Prerequisite for FU evaluation (enumerating multiple endpoints requires per-attempt rollback). |
| binding equation | Reentrancy-introducing equation | Phase 6.B C5 — an equation whose RHS is a regex path on an existing f-graph and whose LHS is a fresh designator; the unifier resolves the RHS endpoint then `graph.unify(lhs, endpoint)`. Used for Phase 6.D LDD relativization, Phase 6.F `sarili` binding. |
| ConstrainingEquation | `=c` equation kind | Equation `(path) =c value` — succeeds only if `path` is already defined and unifies with `value`. AST node in `fstruct/equations.py`; evaluated in pass 2 after defining equations have run. K&Z 1989 idiom for agreement / selectional gating. |
| DefiningEquation | `=` equation kind | Equation `(path) = value` — sets `path` to `value` (creating-if-absent semantics; unifies if already present). Copying a missing feature copies nothing: after pass 1, features that never got a value are dropped, except shared gaps (`SUBJ` = `REL-PRO`) and daughters without features (#267). AST node in `fstruct/equations.py`; evaluated in pass 1. |
| NegEquation | `≠` equation kind | Equation `(path) ≠ value` — strict-undefined-fails semantics (requires `path` defined AND not equal to `value`). AST node in `fstruct/equations.py`. Phase 6.H exploration documents the strict-failure behavior; for "undefined OR ≠ value" semantics use `NegExistentialConstraint` in a separate rule variant. |
| NegExistentialConstraint | `¬` existential | Equation `¬ (path)` — succeeds iff `path` is undefined. AST node in `fstruct/equations.py`. Used heavily in Phase 6.H L33 (three-variant float rule split) and across cfg/ rules where "feat absent" is the discriminator. |
| SetMembership | `∈` equation kind | Equation `(designator) ∈ (path)` — adds the LHS designator to the set-valued attribute named by the RHS path. AST node in `fstruct/equations.py`; used for ADJ / ADJUNCT / CONJUNCTS membership (Bresnan 2001 ch. 4). |
| S_GAP | Subject-gap RC body | Non-terminal for Phase 4 §7.5 SUBJ-only relative clause body — depth-1 RC where the gap is the embedded SUBJ. Consumed by the matrix RC wrap rule with `(↑ REL-PRO) =c (↓3 SUBJ)`. |
| S_XCOMP | XCOMP-bodied RC body | Non-terminal for Phase 6.D long-distance RC body — RC whose embedded clause has a control chain (XCOMP path) to the gap site. Consumed by the LDD RC wrap rule with FU binding `(↓3 REL-PRO) =c (↓3 XCOMP* SUBJ)`. |
| S_INTERROG_COMP | Indirect-Q complement | Non-terminal for Phase 5i / 5n.B `kung`-headed wh / yes-no indirect-question complement. Phase 6.E reuses it as the daughter of NP wrap rules to produce free relatives. |
| S_TIMED | Clause that ends with a time | Non-terminal that lets a place follow a time or an adverb such as *uli*: `Kumain ako kahapon sa bahay.`, `Pumunta uli siya sa Maynila.` It exists so that a *sa* phrase is not tried after every clause, as with `S_WEATHER` (#291). |
| MidTime | Time in the middle of a clause | Non-terminal for *kahapon*, *uli*, *noong Lunes*, *tuwing Sabado* and *nang alas otso* between a predicate and its phrases: `Kinain ko kahapon ang isda.`, `Malaki ngayon ang bata.` See `cfg/between_phrases.py` (#334). |
| TimeNames | Names of times | Non-terminal for what follows *noong* and *tuwing*: one `TimeName` (*Lunes*, *araw ng Pasko*, *unang panahon*) or several (*Lunes, Miyerkules at Biyernes*; a `TimeList` is all but the last). A `PeriodName` (*araw*, *buwan*, *taon*, *oras*) stands alone only after *noong*. See `cfg/time_phrases.py` (#334). |
| NangTime | *Nang* and a time of the day | Non-terminal for *nang alas otso* and *nang umaga*. It keeps other *nang* clauses from being tried as a time (#334). |
| S_MID | Clause with a time or place in the middle | Non-terminal for `Sumulat ng liham kahapon kay Maria si Juan.` and `Ibinigay niya sa bata ang pera.` It is made from `V_MID`, `V_NG_MID`, `V_ANG_MID` and `V_BOTH_MID`: a verb and what follows it up to the last time or place, without another phrase or with its *ng* phrase, its *ang* phrase or both. At the end of these names, `_AGENT` and `_CAUSER` say what the *ng* phrase is in voices other than the actor voice, and `V_OTHER_AGENT` and `V_OTHER_CAUSER` are the verbs. They save a rule for each order of the phrases, so the ranker doesn't count them (#334). |
| NgAfterTime | *Ng* phrase after a time | Non-terminal for a *ng* phrase that isn't part of the time before it: *ng isda*, but not *ng umaga* in `Kumain kahapon ng umaga ang bata.` (#334) |
| DayP | Time that points to a day | Non-terminal for *kahapon*, *kagabi*, *bukas ng gabi* and *mamayang gabi*, which are also `AdvP`. It can start a clause: `Kahapon siya kumain.` (#291) |
| ClockTime | Clock time | Non-terminal for *alas otso*, *alasotso*, *alas otso y medya* and *alas otso ng gabi*, but no other time noun. It can start a clause: `Alas otso siya kumain.` (#291) |
| FirstPhrase | Phrase that starts a clause | Non-terminal for a time, place, person or reason before a clause without a comma or *ay*, which is the clause's `FOCUS`: a `DayP`, a `ClockTime`, *noong Lunes*, *taun-taon*, *madalas*, *magdamag*, *tatlong oras*, *isang araw*, a *sa* or *kay* phrase, *dito*, or a phrase with *para*, *mula*, *dahil* and the like, but not *tungkol*. A `PartOfDay` (*umaga*) is one only before a verb, and a `LaterTime` can follow: `Bukas ng gabi nang alas otso siya aalis.` See `cfg/first_phrases.py` (#334). |
| LinkedAdv | Adverb with a linker | Non-terminal for *palagi*, *madalas*, *bigla*, *agad*, *magdamag* and their kind before the linker of a clause: `Palagi kang nasa bahay.`, `Biglang umalis ang bisita.` The adverb is in the clause's `ADJ`, and *hindi* before it gives it `POLARITY=NEG`. See `cfg/linked_adverbs.py` (#334). |
| LaterAdv | Adverb behind the verb | Non-terminal for the linker and a `LaterLinkedAdv` (`Umalis na bigla ang bisita.`, `Kumakain siyang palagi.`), or *nang* and a `NangAdv` (`Umalis nang bigla ang bisita.`), which *palagi* isn't (#334). |
| SurroundingsClause | Adjective without a subject | Non-terminal for *mainit* or *hindi mainit* after a `FirstPhrase`: `Dito mainit.`, `Sa Maynila ay hindi mainit.` (#334) |
| SaGap, PrepGap, AwayGap | Phrase as the predicate, without its subject | Non-terminals for a *sa* phrase, *akin* or *sa 2020* (`SaGap`), a phrase with *para*, *tungkol*, *buhat*, *mula*, *galing* or *dahil* (`PrepGap`), and *wala* without a place (`AwayGap`). `AfterAy` is any of them after an *ang* phrase and *ay*, and `AfterAng` any of them after *ang* alone, where a `MarkedSaGap` must have its *sa* or *kay* (`MarkedSa`): `Ang libro ay sa akin.`, `Alin ang sa iyo?` A `PrepGap` can also describe a noun: `ang librong para sa bata`. See `cfg/place_predicates.py` (#334). |
| Wala, WalaSubject | *Wala* "not at" and its subject | Non-terminals for *wala* in `Wala siya kahapon sa bahay.`, and for an *ang* phrase or pronoun that nothing describes, unlike the one in `Wala akong nakita.` (#334) |
| SaNumber | *Sa* and a year or clock time | Non-terminal for *sa 2020* and *sa alas otso* as a predicate: `Sa alas otso ang miting.` (#334) |
| NearPlace | *May* "near" and a place | Non-terminal for *may simbahan* in `Nasa may simbahan siya.` and `Nakita ko sila sa may teatro.` (#334) |
| S[FRONT=ANG] | Clause with an *ang* phrase and *ay* | An `S` that starts with its *ang* phrase and *ay*. A time or place can come before it: `Bukas, ang bata ay tatakbo.` `FRONT` is only part of the category, and isn't in the f-structure (#334). |
| S_CLOCK | Clause that is a clock time | Non-terminal for "it is eight", made from `ClockTime`. Only two of them can be joined: `nang alas otso o alas nuwebe` (#291). |
| S_CLOCK_NOW | Clock time with *na* or *pa* | Non-terminal for *alas otso na*. Unlike a bare `S_CLOCK`, it can be joined to any clause: `Alas otso na at umalis siya.` See `cfg/time_predicates.py` (#334). |
| DayName, DayNow | Day as the predicate | Non-terminals for a day, month or season (*Lunes*, *Enero*, *Pasko*) before or after a time such as *ngayon* (`Lunes ngayon.`, `Ngayon ay Lunes.`), and for one with *na* or *pa* (`Lunes na.`). Without either, a day is no clause. See `cfg/time_predicates.py` (#334). |
| LengthOfTime | How long something takes | Non-terminal for *tatlong oras*, *ilang taon* and *kalahating oras* (`CountedTime`, with a `PeriodNoun`), *buong araw* and *buong magdamag* (`WholeTime`), and *isang oras at labinlimang minuto*. Before a clause it takes a linker (`Dalawang taon na akong nagtatrabaho.`) or is the focus (`Tatlong oras kumain si Ana.`). `AskedTime`, `HowLong` and `HowLongFirst` are the question: `Ilang oras ka natulog?` See `cfg/lengths_of_time.py` (#334). |
| LaterLength | Length of time behind the verb | Non-terminal for *nang* and a `LengthOfTime`, or a `WholeTime` without *nang*: `Natulog siya nang tatlong oras.`, `Natulog siya buong araw.` (#334) |
| S_GAP_WANTED | Clause about what is wanted | Non-terminal for *gusto mong kainin*, where the gap is what is eaten: `Ano ang gusto mong kainin?` `S_GAP_WANTER` (*gustong kumain*, *pumayag na umalis*) has the person as the gap. Both can stand where `S_GAP` can. See `cfg/wanting.py`, which has more of them for *may gusto* (#330). After a verb such as *subukan* the clause is the subject: `Ano ang sinubukan mong gawin?` See `cfg/same_actor.py` (#332). |
| S_WANTED_BY_* | Action with the one who wants it | Non-terminals for *kumain ni Maria* in `Gustong kumain ni Maria.`, by the function of that person: `SUBJ`, `AGENT` or `CAUSER` (#330). |
| S_GERUND | Clause whose verb is a gerund | Non-terminal for *pagdating ni Ana* "when Ana arrives" and *pagkagising ko* "after I wake up". The subject is a *ng* phrase. The word has a `GERUND` reading from the analyzer, beside the noun in *ang pagdating ni Ana*. See `cfg/time_clauses.py` (#332). |
| S_LACKING | Clause without its *ang* phrase or actor | Non-terminal after *bago*, *habang*, *para*, *kung* and the like: *Umalis siya para **bumili ng kotse***. Its equations take the missing phrase from the main clause, `((ADJUNCT ↑) SUBJ)`. `lmt/shared_subjects.py` rejects the wrong ones. See `cfg/shared_subjects.py` (#332). |
| PRED_GAP | Adjective without what it is about | Non-terminal in *Hindi ko bibilhin ang damit kung **mahal***. See `cfg/shared_subjects.py` (#332). |
| S_GAP_LIST, S_GAP_NA_LIST | Joined verbs before a comma | Non-terminals for *kumanta, sumayaw,* in *Kumanta, sumayaw, at tumawa ang mga bata*. See `cfg/joined_verbs.py` (#332). |
| S_NG_ACTOR | Actor-voice clause with a *ng* subject | Non-terminal for *kumain ni Ana* after *pagkatapos*: `Umalis siya pagkatapos kumain ni Ana.` (#332). |
| S_THEN | Clause that starts with "then" | Non-terminal for *pagkatapos, aalis kami* and *tapos aalis kami* after another clause. The two are joined with `COORD=AND` (#332). |
| Remark | What the speaker thinks of a fact | Non-terminal for *mabuti na lang* and *salamat sa Diyos* before *at*: `Mabuti na lang at umalis si Ben.` "It's a good thing that Ben left." The clause after *at* is the main one, and the remark joins its `ADJUNCT`. See `cfg/side_by_side.py` (#332). |
| SaidClause | What is said, thought or asked | Non-terminal for a linker and `S_DECL_COMP`, or `S_INTERROG_COMP`, after a verb of saying, a quotation tag or a noun: `Sinabi niya na umalis si Ana.` See `cfg/reported_speech.py` (#332). |
| SpeechTag, AngTag | Quotation tag | Non-terminals for *sabi ni Nanay* and *ang sabi niya*, *ang sinabi ni Ben* (`SaidGap` is what follows *ang* here) and *ang totoo*. With a clause they make a sentence whose `PRED` is `BE-CLAUSE <SUBJ, COMP>`: the tag is the `SUBJ`, and the clause the `COMP` (Schachter & Otanes 1972 §3.28; #332). |
| AboutClause | Noun and the clause that spells it out | Non-terminal for *balita na umalis si Juan*, and for *magandang balita ni Ana na …* through `ContentN`. The clause is the noun's `COMP` (Ramos & Cena 1990 pp. 165-166; #332). |
| Almost | *Muntik* and its particles | Non-terminal for *muntik na* and *muntik na po* before a linker and a clause. The clause is the `XCOMP`, since it didn't happen, and shares its `SUBJ`: `ALMOST <XCOMP> SUBJ` in `Muntik na akong malunod.` "I almost drowned." See `cfg/set_words.py` (#332). |
| ContentPhrase | Noun like *balita* with its owner | Non-terminal for *balita* and *sabi ni Ana* where the clause that spells it out comes later: `May balita na umalis si Juan.` See `cfg/reported_speech.py` (#332). |
| RaisedPred | What is expected or said of somebody | Non-terminal for *umalis*, *maganda*, *mabuting guro* and *malapit nang mamatay* after a verb with `RAISES`: `Pinag-iisipan si Ana na mabuting guro.` It is the verb's `XCOMP`, and its `SUBJ` is the *ang* phrase of the verb. See `cfg/other_actor.py` (#332). |
| S_GAP_NA_TOLD | Order or attempt after *may* and *wala* | Non-terminal for *inutusang bumili ng tinapay* in `Wala akong inutusang bumili ng tinapay.`, where the one who gives the order comes before it. See `cfg/other_actor.py` (#332). |
| Judgement | What a *kung* clause would be | Non-terminal for *mabuti*, *mahirap na* and *hindi kayabangan* before `S_COND_COMP`, the *kung* clause that is its `SUBJ`: `Mabuti kung aalis kayo.` (Zamar 2023 p. 167; #332). |
| NP_LONG_LIST_NOM | Left-recursive coord NP | Non-terminal for Phase 5n.A 4+-conjunct flat NOM coordination. Combined with the 4+-wrap rule produces flat `CONJUNCTS` sets of arbitrary arity; Phase 6.C strict matcher unblocks 5+-conjunct; Phase 6.H stress-tests through 10 conjuncts. |
| AVM | Attribute-Value Matrix | The shape of an f-structure. |
| a-structure | Argument structure | The thematic-role list a verb projects (e.g. `[AGENT, PATIENT]`). |
| CFG | Context-Free Grammar | The c-structure layer of LFG; productions live in per-area modules under `src/tgllfg/cfg/`; `cfg/grammar.py` lists and composes them. |
| COMP | Clausal complement | Closed sentential argument; governable. A noun with `CONTENT` may have one although its `PRED` doesn't name it: *ang balita na umalis si Juan* (#332). |
| c-structure | Constituent structure | Phrase-structure tree produced by the parser. |
| f-structure | Functional structure | AVM produced by unification; carries grammatical functions. |
| FOCUS | Focus | Discourse function; non-governable in the LFG sense. It is the time, place or other phrase before a clause without a comma or *ay*, which is a member of `ADJUNCT` or an oblique as well: `Kahapon siya kumain.`, `Dito siya kumain.`, `Kay Maria siya sumulat.` The clause can also have a `TOPIC`, which comes first: `Kahapon, dito siya kumain.` After *hindi* it has `POLARITY=NEG`, and the clause doesn't: `Hindi kahapon bumili si David.` (Schachter & Otanes 1972 §7.2, Kroeger 1991 ch. 5; #334) |
| FREE_REL | Free-relative marker | Phase 6.E — binary feat (in `BINARY_FEATS`) set by the free-relative NP wrap rules when a `kung`-headed wh-clause functions as an NP argument. §18.1.2 L93. |
| FU | Functional Uncertainty | Kaplan & Zaenen 1989 §3 — regex-path designators on f-structures (`↑ COMP* OBJ`, `↑ XCOMP* SUBJ`). The unifier evaluates these against the live f-graph via finite-state traversal (Kaplan & Maxwell 1988). Phase 6.B implementation. |
| inside-out designator | Reverse-lookup FU path | Dalrymple 2001 ch. 14/15 — designators of the form `(FEAT INNER)` that resolve "from the inside out": find a parent f-structure whose `FEAT` attribute equals the INNER designator's value, then continue resolving from there. Phase 10.N implementation (`fstruct/equations.py:InsideOut` AST node + `FGraph.parents_via()` reverse-lookup). Used heavily in Phase 11.B.2 sarili NP-layer rules (`((SUBJ ↑) GF)` / `((OBJ ↑) SUBJ)` etc.), Phase 11.B.3 purposive PRO binding (`((ADJUNCT ↑) SUBJ)`), and Phase 11.B.4.chart coord CONJUNCTS body-level (`((CONJUNCTS ↑) FEAT)`). |
| InsideOut | Inside-out AST node | Phase 10.N equation AST — `(FEAT INNER)` form. Parser/unparser symmetric; resolver delegates to `FGraph.parents_via()`. Failure mode `inside-out-no-parent` is non-recoverable (not in `NON_BLOCKING_KINDS`). |
| `parents_via` | Reverse-edge lookup | `FGraph.parents_via(target, feat)` — O(N) scan finding all parent f-structures `p` such that `p.attrs[feat]` canonicalizes to `target`. Phase 10.N introduction (direct edges); Phase 11.B.4.eng extension (`SetValue` members also matched, enabling CONJUNCTS-set inside-out for coordinated structures). |
| cyclic-endpoint pruning | FU resolver filter | Phase 11.B.5 U-bucket prototype — optional `exclude_cyclic_with: NodeId \| None = None` kwarg on `resolve_regex_for_read`. Filters resolved endpoints whose canonical root equals `graph.find(exclude_cyclic_with)`, blocking the cyclic case (RHS endpoint same node as LHS, which would unify to a self-loop). No chart consumer opts in yet; available for future alternation-form binding constructions (reciprocals, multi-binder symmetric anaphora). |
| GF | Grammatical Function | SUBJ, OBJ, OBL-θ, ADJ, etc. (Distinct from "Goal Focus" in S&O — disambiguated by context.) |
| graph-constraint matcher | Strict category matcher | Phase 6.C — `cfg/compile.py:matches` requires `expected.keys() ⊆ candidate.keys()` plus value compat on shared keys. Replaces the pre-6.C "non-conflict" matcher which silently admitted shared-key-absence matches. K&Z 1989 §3 c-structure faithfulness. |
| [±r, ±o] | Bresnan–Kanerva intrinsic features | The feature pair that drives LMT mapping. `r` = restricted (cannot be SUBJ); `o` = objective (object-like). Truth table in `docs/lmt.md`. |
| LDD | Long-Distance Dependency | A filler–gap relation spanning clause boundaries (e.g. relativization through an `XCOMP` body); resolved via functional uncertainty. See `FU`, `XCOMP*`, Kaplan & Zaenen 1989. |
| LEX-ASTRUCT | Lexical a-structure | F-structure attribute carrying the verb's role list, used by LMT. |
| LFG | Lexical-Functional Grammar | The formalism the parser implements. |
| LINK | Linker | Phase 4 §7.5 — `na` / `-ng` allomorphs that join a head NP to its relative clause or modifier. |
| LMT | Lexical Mapping Theory | Maps thematic roles to GFs via [±r, ±o] features. Implemented in Phase 5 §8 — see `docs/lmt.md`. |
| N_RC | N-level RC tag | Phase 6.G — binary feat (in `BINARY_FEATS`) set by the Phase 5n.A N-level relative clause rule. Distinguishes N-level RCs (which feed the bare-N existential `May` construction) from NP-level RCs to prevent simple NP-rule double-firing under SHARE+SHARE. §18.1.2 L32. |
| off-path constraint | Local FU constraint | Phase 6.B C4 — `(↑ XCOMP*<(→ TENSE) =c 'PAST'> SUBJ)` restricts FU traversal to intermediate nodes satisfying the bracketed predicate. Per K&Z 1989, the constraint fires at each intermediate node. |
| OBJ | Object | Governable GF; second core argument in transitives. |
| OBJ-θ | Typed object | OBJ-GOAL, OBJ-RECIPIENT, etc. Generic prefix `OBJ-` is recognised as governable. |
| OBL | Oblique | Governable GF prefix; OBL-LOC, OBL-GOAL, OBL-BEN. |
| OBL-AG | Oblique agent | Demoted-agent analysis used in older "passive" treatments of non-AV. Rejected; see §1 of this doc. |
| OBL-BEN | Benefactive oblique | Typed OBL-θ; assigned by the LMT engine when a sa-NP role's intrinsics are `[+r, -o]` and the role is `BENEFICIARY`. |
| OBL-GOAL | Goal oblique | Typed OBL-θ; LMT engine assigns it for `GOAL` roles with `[+r, -o]` intrinsics. With *gusto*, *ayaw*, *nais* and *ibig* it is the *sa* phrase: the place where someone wants to be, or the person who is liked (*Ayaw ko kay Pedro*; #330). |
| OBL-INSTR | Instrumental oblique | Typed OBL-θ; LMT engine assigns it for `INSTRUMENT` roles. No current Phase 4 BASE entry emits one. |
| OBL-LOC | Locative oblique | Typed OBL-θ; LMT engine assigns it for `LOCATION` roles. Used by motion verbs (e.g. `lakad`). |
| OBL-RECIP | Recipient oblique | Typed OBL-θ; LMT engine assigns it for `RECIPIENT` roles in non-DV voices. |
| OBL-θ | Typed oblique | Generic prefix `OBL-` is recognised as governable; specific suffixes follow `Role.gf_suffix` (LOC, BEN, INSTR, RECIP, GOAL, …). |
| PlusFeature | One-or-more in regex-path | Phase 6.B equation AST — `F+` element of a regex path. Mirrors `StarFeature` but excludes the zero-traversal case. |
| PRED | Predicate | F-structure attribute holding the predicate template (e.g. `EAT <SUBJ, OBJ>`). |
| Q | Quantifier | POS for floated quantifiers (`lahat`, `iba`); Phase 4 §7.8. |
| QUANT | Quantifier feature | F-structure attribute on a floated quantifier (e.g. *lahat*); Phase 4 §7.8. |
| REL-PRO | Relative pronoun | Constraining-equation target for SUBJ-only relativization (Phase 4 §7.5). Extended in Phase 6.D to use FU body `XCOMP*` for cross-clausal LDD: `(↓3 REL-PRO) =c (↓3 XCOMP* SUBJ)`. §18.1.2 L47. |
| StarFeature | Zero-or-more in regex-path | Phase 6.B equation AST — `F*` element of a regex path. The unifier's FSA traversal enumerates well-formed paths matching the regex, K&Z 1989 §3 minimality clause picks the shortest endpoint. |
| SUBJ | Subject | Governable GF; corresponds to the *ang*-NP pivot in Tagalog. |
| TOPIC | Topic | Non-governable discourse function; targeted by *ay*-inversion (Phase 4 §7.4). |
| XCOMP | Open complement | Sentential complement with shared SUBJ (control verbs). |
| XCOMP\* | XCOMP body (FU) | Phase 6.D — the zero-or-more `XCOMP` traversal in the LDD relativization binding `(↓3 REL-PRO) =c (↓3 XCOMP* SUBJ)`. Per K&Z 1989 §3 eq. 39 (English topicalization). Calibrated to `XCOMP*` (not `{COMP, XCOMP}*`) for Tagalog where COMP carries its own SUBJ pivot, not control-shared. |

### Tagalog voice / focus inventory

| Abbrev | Expansion | Tradition | Notes |
| -------- | ---------------------------- | -------------------- | -------------------------------------------------------------------------------- |
| AF | Actor Focus | Schachter & Otanes | Maps to AV in Kroeger's reduction. |
| AV | Actor Voice | Kroeger 1993 | Pivot is the actor; `-um-` / `mag-` / `mang-` / `maka-` / `ma-` AV affix classes. |
| BF | Benefactive Focus | Schachter & Otanes | Maps to IV with APPL=BEN. |
| CF | Causative Focus | Schachter & Otanes | Maps to AV with CAUS=DIRECT for the bare `pa-` form; biclausal otherwise. |
| DF | Directional Focus | Schachter & Otanes | Maps to DV. |
| DV | Dative Voice | Kroeger 1993 | Pivot is the locative / source / recipient; `-an` suffix. |
| GF | Goal Focus | Schachter & Otanes | Maps to OV. (Disambiguated from "Grammatical Function" by context.) |
| IF | Instrumental Focus | Schachter & Otanes | Maps to IV with APPL=INSTR. |
| IV | Instrumental Voice | Kroeger 1993 | Pivot is the conveyed / instrument / benefactive; `i-` prefix. |
| LF | Locative Focus | Schachter & Otanes | Maps to DV. |
| OV | Objective Voice | Kroeger 1993 | Pivot is the patient / theme; `-in` suffix or realis `-in-` infix. |
| PF | Patient Focus | Older terminology | Synonym of GF; maps to OV. |
| PV | Patient Voice | Older terminology | Synonym of OV. The codebase migrated to OV in Phase 2. |
| RF | Reason Focus | Schachter & Otanes | Maps to IV with APPL=REASON. |

### Aspect / mood / polarity

| Abbrev | Expansion | Notes |
| ---------- | ---------------------------- | ---------------------------------------------------------------------------------------------------- |
| ABIL | Abilitative mood | `maka-` class (e.g. `nakakain` "was able to eat"). |
| ASPECT | Aspect feature | F-structure attribute taking PFV / IPFV / CTPL / RECPFV. |
| ASPECT_TYPE | Enum sub-aspect | Phase 7a.C: `JUST_FINISHED` lifted to matrix by `katatapos + V` raising-from-XCOMP (`Katatapos kainin ang isda.` "The fish had just been eaten"). Distinguishes the analytic "just-finished" matrix from a synthetic ASPECT=RECPFV form. |
| CTPL | Contemplative aspect | "Future" / irrealis. CV-redup without realis `-in-`. |
| IMP | Imperative mood | Phase 4 §7.2. |
| IND | Indicative mood | The default mood feature value. |
| IPFV | Imperfective aspect | "Progressive". CV-redup + realis `-in-` infix. |
| IRREALIS | Irrealis | Aspectual feature opposing REALIS; CTPL is irrealis. |
| MOOD | Mood feature | F-structure attribute taking IND / IMP / ABIL / NVOL / SOC. |
| NEG | Negation | F-structure attribute set by `hindi` / `huwag` (Phase 4 §7.2). |
| NVOL | Non-volitional mood | `ma-` non-volitional class (e.g. `natulog` "happened to fall asleep"). |
| PFV | Perfective aspect | "Past / completed". Realis `-in-` without CV-redup. |
| POL | Polarity | NEG vs. affirmative. |
| REALIS | Realis | Aspectual feature opposing IRREALIS; PFV/IPFV are realis. |
| RECPFV | Recent perfective | "Just-completed" aspect (`katatapos`-style); Phase 4 §7.2. |
| SOC | Social mood | "Common" or social-deontic mood; Phase 4 §7.2. |
| STAT | Stative | Subset of NVOL / `ma-` semantics (e.g. *natulog*). |
| TR | Transitivity | Lemma feature taking TR (transitive) / INTR (intransitive); from `verbs.yaml`. |
| INTR | Intransitive | Value of TR. |

### Case / nominal features

| Abbrev | Expansion | Notes |
| ---------- | ---------------------------- | ---------------------------------------------------------------------------------------------------- |
| 2P | Second-position (clitic) | Clitic class for Wackernagel placement. (Phase 4 §7.3.) |
| CASE | Case feature | F-structure attribute taking NOM / GEN / DAT. |
| CLUSV | Clusivity | INCL / EXCL on first-person plural pronouns. |
| DAT | Dative case | *sa*-marker (`sa`, `kay`). |
| DEIXIS | Deixis | PROX / MED / DIST on demonstratives. |
| DEM | Demonstrative flag | `YES` / `NO` (Phase 4 §7.8) — gates the standalone-NP rule for demonstratives like *ito* / *iyan*. |
| DET | Determiner | POS for *ang* / *ng* (when functioning as common-noun marker), demonstratives. |
| DIST | Distal | *iyon* / *yon*. |
| EXCL | Exclusive (clusivity) | `kami` (1pl-excl). |
| GEN | Genitive case | *ng* / *ni* marker. |
| HUMAN | Human feature | Triggers personal-name case markers (*si*/*ni*/*kay*) over common-noun markers. |
| INCL | Inclusive (clusivity) | `tayo` (1pl-incl). |
| MED | Medial | *iyan* / *yan*. |
| NOM | Nominative case | *ang* / *si* marker. SUBJ in the four-voice mapping. |
| NUM | Number | SG / PL. |
| PERS | Person | 1 / 2 / 3. |
| PL | Plural | |
| POSS | Possessor | F-structure attribute holding the possessor NP (Phase 4 §7.8 NP-internal possessive `bata ng nanay`). |
| PROX | Proximal | *ito* / *ire*. |
| SG | Singular | |

### Theta roles (a-structure)

| Abbrev | Expansion | Used in |
| ------------- | -------------------------- | ----------------------------------------------------------------------------------------------- |
| ACTOR | Actor | AV intransitive (e.g. *kumain ang aso*). Generic role name when AGENT/PATIENT distinction isn't needed. |
| AGENT | Agent | The volitional doer in transitive predicates. |
| BEN | Beneficiary | Pivot in `ipag-` IV-BEN applicative (e.g. *ipinaggawa*); typed `OBL-BEN` otherwise. |
| CAUSEE | Causee | The forced participant in `pa-` direct (monoclausal) causatives; pivot in *pinakain ang bata*. Surfaces as embedded SUBJ in `magpa-` indirect causatives. |
| CAUSER | Causer | The instigator in causatives. SUBJ in `magpa-` indirect (matrix); `OBJ-CAUSER` (typed OBJ-θ) in `pa-` direct. |
| COMPLEMENT | Open-complement target | The XCOMP-bound argument of control verbs (gusto, payag, iwas, pilit, utos). Off the [±r, ±o] truth table. |
| CONVEYED | Conveyed | The object conveyed in IV (e.g. *liham* in *isinulat ang liham*). |
| EVENT | Caused event | XCOMP-bound argument of `magpa-` indirect causatives. Off the [±r, ±o] truth table. |
| EXPERIENCER | Experiencer | Mental subject of psych control verbs (gusto, ayaw, ibig, nais, kaya). GEN-marked but maps to SUBJ — see `docs/lmt.md`. |
| GOAL | Goal | The endpoint / recipient in DV. Used by the synthesizer fallback for DV; Phase 4 BASE entries use RECIPIENT instead. |
| INSTR | Instrument | The instrument argument; typed `OBL-INSTR`. No current Phase 4 BASE entry emits one. |
| LOC | Location | The location argument; typed `OBL-LOC` for motion verbs (e.g. `lakad`). |
| PATIENT | Patient | The undergoer in transitive predicates; pivot in OV. |
| REASON | Reason / cause | Phase 5 LMT — would be typed `OBL-REASON`. No current Phase 4 BASE entry emits one (pending `ika-` reason applicative). |
| RECIPIENT | Recipient | DV pivot for verbs like *sulat* (e.g. *sinulatan ang ina*). Alternate label for GOAL. |
| STIMULUS | Stimulus | Plan §8.1 role for the cause of a mental state. No current Phase 4 BASE entry emits one. |
| THEME | Theme | Generic patient-like role used for semantic underspecification. |

### Argument-structure secondary features

| Abbrev | Expansion | Values | Notes |
| ---------- | ------------------------------------ | ---------------------------------------------- | -------------------------------------------------- |
| APPL | Applicative | `INSTR`, `BEN`, `REASON`, `CONVEY`, `∅` | Subset of voice that an applicative selects. |
| ASK_CLASS | Verbal-ask class | `true`, `∅` | Verbs that take a question as a clause (`tanong`): *Itinanong niya kung sino ang umalis*. |
| CAUS | Causative | `DIRECT`, `INDIRECT`, `∅` | `pa-` direct vs biclausal indirect. |
| CTRL_CLASS | Control class | `PSYCH`, `INTRANS`, `TRANS`, `NONE`, `MODAL`, `KNOW`, `HABIT` | Phase 4 §7.6 — discriminates control-verb subtypes for the SUBJ-binding equation. Phase 5i adds `KNOW` for indirect-Q embedders. `HABIT` is on the nouns *ugali*, *hilig*, *balak* and *plano*, which can come before a verb like *gusto*: `Ugaling tumakbo si Linda.` (#330), `Ano ang balak gawin ni Belen?` (#332). `INTRANS` (*payag*, *iwas*, and since #332 *subok*, *balak*, *isip*, *takot*, *tuwa* and others) and `TRANS` (*pilit*, *utos*, and since #332 *haya*, *baya*, *payag* "allow", *tulong*, *anyaya*, *sabi* "tell", *hintay* and others) verbs can also have no second verb: `Pumayag si Ed.` (#330). In `TRANS`, the *ang* phrase is who is let, told or helped, and acts in the clause: `Hayaan mo siyang umalis.` Verbs with other uses have an entry of their own for these forms (*sabihan* beside *sabihin*). |
| SAY_CLASS | Verbal-say class | `true`, `∅` | Verbs of saying, thinking and perceiving (`sabi`, `alam`, `kita`): take a clause with a linker, *Nakita ko na umalis siya*, or a question like an `ASK_CLASS` verb. |

### f-structure feats (Phase 5–11) — source of truth

F-structure attributes added across Phases 5–11 for quantifier
semantics, modifier projection, discourse / register tracking,
reduplication taxonomy (Phase 10.A–10.H), and gap-category
restriction (Phase 11.B.1). **This table is the source of truth for feat
definitions** — it glosses every binary feat in
`core/feats.py:BINARY_FEATS` (the `test_every_binary_feat_documented`
gate fails if any is undocumented here) alongside the area's enum /
string feats. `docs/feats-binary-audit.md` carries the complementary
binary-vs-enum classification (the YES/NO → bool migration record) and
links back here for glosses. Type column: `Binary` (`true` / absent),
`Enum`, `String`, or `Numeric-string`.

| Abbrev | Type | Notes |
| -------------- | ---------------- | ---------------------------------------------------------------------------------------------------- |
| ADV_TYPE | Enum | `FREQUENCY`, `MANNER`, `TIME`, etc. Classifies adverb subtype for grammar rule dispatch. |
| APPROX | Binary | Approximator-wrap marker; lifts from inner NUM to NP via Phase 6.G cardinal-NP rule. Also on a place after *may* "near": `Nasa may simbahan siya.` (#334). |
| CARDINAL | Binary | Marks cardinal-numeral surfaces (vs. ordinal). |
| CARDINAL_VALUE | Numeric-string | The cardinal's numeric payload (e.g. `'2'` for `dalawa`). Lifts to matrix NP via Phase 5f cardinal-NP rule, and to the clause when a number phrase is the predicate (`Limang taon na ang bata.`, #293). With *daan*, *libo* and *milyon* it says how many of them: *dalawang daan* has `2` beside the lemma `daan`. |
| COMP_DEGREE | Enum | `COMPARATIVE`, `SUPERLATIVE`, `EQUATIVE`, `INTENSIVE`, `INTENSIFIER`, `CONTRASTIVE`. Phase 5h comparison morphology. |
| COMP_TYPE | Enum | On a clause: `DECLARATIVE` (after a linker), `INTERROG` (after *kung* "whether") or `COND` (the *kung* clause of `Mabuti kung aalis kayo.`; #332). On the word that opens a clause, what kind of clause it opens, such as `TEMP_WHILE` for *habang*. |
| CONTENT | Binary | A noun that a clause can spell out: *sabi*, *tanong*, *balita*, *bagay*, *pag-asa*, *problema* (`Sabi niya, umalis si Ana.`, *ang balita na umalis si Ana*; Schachter & Otanes 1972 §3.28, Ramos & Cena 1990 p. 165; #332). |
| OTHER_ACTOR | Binary | With `CTRL_CLASS=INTRANS`: someone else can act in the clause after the verb, as after *pumayag*, *matuwa*, *matakot* and *mag-atubili*: `Pumayag siyang umalis si Juan.` Not after *sikapin*, *subukan* or *iwasan* (Kroeger 1991 §4.5.1; #332). With `CTRL_CLASS=TRANS`: the one who is persuaded may be who it is done to, as after *himukin*: `Hinimok ni Maria si Juang suriin ng doktor.` (§4.6). |
| CMD_ROOT | Binary | A noun whose root is also used alone as a command: *uwi*, *bili*, *kain*, *labas*, *talon*. So `Uwi na tayo.` "let's go home" isn't "we are a homecoming". See `lmt/commands.py` (#332). |
| FEELING | Binary | An adjective for what only a person or an animal feels: *gutom*, *uhaw*, *pagod*, *busog*, *galit*, *takot*. So `Kumain siya ng isda dahil gutom.` is about the one who eats, and `Kinain niya ang isda dahil gutom.` isn't about the fish. See `lmt/shared_subjects.py`. Also a verb that says what somebody feels: *matakot*, *mahiya*, *matuwa*, *magalak*, *malugod*, *malungkot*. These are as good without an action, so `Natakot ang babaeng umiyak.` is about a woman who cried, but `Nagtangka ang lalaking tumakas.` says that the man tried to flee. See `lmt/wanting.py` (#332). |
| PERSON_OBJ | Binary | A verb for what is done to people (or animals): *hulihin*, *tawagin*, *tanungin*, *pagalitan*, *yakapin*. So in `Nagnakaw ng pera si Ben at hinuli ng pulis.` the police caught Ben, and not the money. Verbs that go both ways, such as *sundan* "follow" and *iwanan* "leave", don't have it. *Turuan* and *bigyan* are known by `CTRL_CLASS=TRANS` and `GIVE_CLASS`. See `lmt/shared_subjects.py` (#332). |
| THING_OBJ | Binary | A verb for what isn't done to people: *kumain*, *uminom*, *magluto*, *bumasa*, *sumulat*, *bumili*, *gumawa*, *kumanta*, *umawit*, *maglaba*. So the doctor gives the order in `Inutusan siyang kumain ng doktor.` See `lmt/wanting.py` (#332). |
| COORD | Enum | What joins the members of `CONJUNCTS`: `AND` (*at*), `OR` (*o*), `BUT` (*pero*), `BUT_NOT` (*hindi*, *kundi*), `SO` (*kaya*), or, for clauses with only a comma between them, `JUXT` (`Kumain ako, wala siya.`, `Maaga pa, madilim na.`; #332). With *at* before the last of three clauses it is `AND`. |
| SUBORD_TYPE | Enum | How a clause in ADJUNCT is related to the main one: `COND` (*kung*, *kapag*, *sakaling*), `CONC` (*kahit*, *gayong*), `REAS` (*dahil*, *kasi*, *palibhasa'y*), `CAUSE` (*sapagkat*), `PURP` (*para*, *nang sa gayon ay*), `TEMP_WHEN` (*nang*, *noong*, *pagdating niya*), `TEMP_EVERY` (*tuwing*, #332), `TEMP_BEFORE`, `TEMP_AFTER` (*pagkatapos*, *matapos*, *pagkagising ko*), `TEMP_WHILE`, `TEMP_UNTIL`, `TEMP_SINCE`, `INSTEAD` (*imbes na*, *sa halip na*, #332). The opening word has the same value as COMP_TYPE. A gerund has it itself. |
| SUBORD_VARIANT | Enum | A shade of SUBORD_TYPE. On a clause: `IMMEDIATE` for *pagdating na pagdating* "as soon as" and *oras na*, *sa sandaling* "the moment that" (#332). The words *sakali*, *nang* and *mula nang* also have one (`IN_CASE`, `WHEN`, `SINCE`), which no rule uses. |
| COUNTERFACTUAL | Binary | Phase 5l `sana` counterfactual lift. |
| DEPICTIVE | Binary | Phase 5n.A depictive-secondary-predicate marker. |
| DISTRIB | Binary | Distributive marker (e.g. `tig-isa` "one each"); lifts via Phase 5n.C.3 / Phase 6.G. |
| DISCOURSE | Enum | What a word before a clause says about it, such as `THEN` (*tapos*), `BECAUSE` (*kasi*, *palibhasa'y*, *mangyari'y*) or `IN_FACT` (*katunayan*). Since #332 also `HOPE` (*manawari*, *nawa*), and for the words with *ka-* and a doubled root `HEAR` (*kadinig-dinig ko*), `SEE`, `HEAR_NEWS`, `SUDDENLY` (*kamukat-mukat ko*), `RESULT` (*kalabas-labas nito*), `SAY` (*kasabi-sabi ba naman*) and `ASK` (Ramos & Cena 1990 p. 143). |
| DISCOURSE_POS | Enum | Where that word stands: `SENTENCE_INITIAL`, or `BEFORE_GEN` if it needs a *ng* phrase or pronoun first, its `POSS`: `Kadinig-dinig ko, umalis na siya.` (#332). |
| DISCOURSE_EMPH | Binary | Phase 5m discourse emphasis (e.g. `nga`). |
| DUAL | Binary | Dual-Q marker on `pareho` / `kapwa`; gates Phase 6.H L33 number agreement. |
| EQUATIVE | Binary | Phase 5h equative-identity ADJ marker (`pareho` ADJ polysemy partner to Q[DUAL]). |
| FRAGMENT_HOST | Binary | Phase 5m fragment-answer host eligibility. |
| FREE_REL | Binary | Phase 6.E free-relative DP marker (kung-S as NP argument). |
| FREQ_VALUE | Enum | `HABITUAL` (*palagi*, *lagi*, *parati*), `HIGH` (*madalas*, *malimit*), `SOMETIMES` (*minsan*), `OCCASIONAL` (*paminsan-minsan*), `LOW` (*bihira*, *madalang*), `DISTRIBUTIVE` (*taun-taon*). Phase 5m / 6.I frequency-adverb value; `LOW` since #334. All but `HABITUAL` can come first without a linker. |
| KITA | Binary | Phase 5e Commit 20 fused 1SG.GEN+2SG.NOM portmanteau clitic; gates the kita-fusion rule family. |
| LABEL | F-structure | What stands before a sentence and a colon, mostly who says it: `B: Umalis siya.`, `Nanay: Kumain ka na.`, but also `Halimbawa: Umalis siya.` (#332). |
| MAGISA | Binary | Phase 5n.A `mag-isa` "alone" manner-adverb marker. |
| MEASURE | Binary | Measure-NP marker (e.g. `kilo`); reserved feat, no current corpus surfaces. |
| MINUTE_VALUE, MINUTE_FRACTION, MINUTE_OP | String | The minutes of a clock time, beside its `TIME_VALUE`: a number (`alas otso y singko`, `alas otso kinse`) or a fraction (`alas otso y medya`), after (`Y`) or before (`MENOS`) the hour. Also on the `BE-TIME` clause after *nang* (#319). |
| MIRATIVE | Binary | Phase 5m mirative discourse marker. |
| MODAL | Binary | Phase 5j modal-Q marker (e.g. `puwede` / `maaari`). |
| N_GUESS | Enum | The `GUESS` of a predicate noun (`Ang pangalan ko ay Patrick.`), beside its `N_LEMMA`. |
| N_LEMMA | String | The lemma of a predicate noun (`Doktor ako.`), also with a question word (`Ilang taon na siya?` has `taon`, beside the `WH_LEMMA` `ilan`) (#293). |
| N_ORIGIN | F-structure | The `ORIGIN` of a *taga-* noun used as a predicate (`Taga-Maynila siya.`, beside its `N_LEMMA`) or asked about (`Taga saan siya?`, beside `WH_LEMMA`) (#286). |
| N_RC | Binary | Phase 6.G tag-feat on N-level RC output; blocks N→NP RC double-firing under SHARE+SHARE. |
| NUM_COMP | Enum | How a number is compared: `GT` (`higit sa sampu`, `mahigit sampu`), `LT` (`kulang sa sampu`), `GE` (`hindi bababa sa sampu`) or `LE` (`hindi hihigit sa sampu`). Lifts to the noun phrase and the predicate (#319). |
| OPERAND_1, OPERAND_2 | Numeric-string | The two parts of a sum such as *limampu't walo* (50 and 8), with `COORD_OP=SUM` in place of a `CARDINAL_VALUE`. On the clause when the number phrase is the predicate (#293). Also the operands of an arithmetic predicate. |
| ORDINAL | Binary | Marks ordinal numerals (`ika-` series). |
| ORDINAL_VALUE | Numeric-string | The ordinal's numeric payload (e.g. `'1'` for `una`). Lifts via Phase 5f ordinal-NP rule. |
| ORIGIN | F-structure | The place in a *taga-* noun, "person from X" (`taga-Maynila`, `taga-rito`, `taga saan`, `tagabukid`); the noun's `LEMMA` is `taga` (#286). |
| PANG_DERIVED | Binary | Phase 5c `pang-` purpose-nominal marker. |
| PFX | Enum | `TAGA` on the prefix *taga-*, which `split_taga_prefix` separates from the place (#286), and `MAG` on *mag-* in *mag-alas singko* "be five o'clock", which `split_clock_prefix` separates from the clock time (#334). |
| PLACE | Binary | Noun for a place (`bukid`, `bahay`, `bintana`) or for a part of one (`harap`, `kabila`). It can follow *taga-* (`tagabukid`), unless it is also the root of a verb, and *sa may* "near" (#334). |
| PLURAL_MARKER | Binary | Phase 5f `mga` PART marker; gates time-NP / cardinal-NP approximation rules. |
| PREDICATIVE | Binary | Phase 5g / 5n.B predicative ADJ / Q clause marker (e.g. `Marami ang aklat`). |
| PREP_TYPE | Enum | What a preposition means, on it and on its `PP`: `BENEFICIARY` (*para sa*), `REASON` (*dahil sa*), `SOURCE` (*mula sa*, *galing sa*), `GOAL` (*papunta sa*), `AFTER` (*pagkatapos ng*), `BEFORE` (*bago ang*), `COMPANION` (*kasama si Ana*, *kasama ng kaibigan ko* "together with"; #332) and others. |
| Q_LEMMA | String | Phase 5n.B predicative-Q lemma lifted from the Q daughter (parallel to ADJ_LEMMA). |
| Q_TYPE | Enum | `WH`, `YES_NO`, `ALTERNATIVE` (*Kakain ka ba o matutulog?*), `TAG` (*di ba?*, *hindi ba?*, and *ano?* at the end). Phase 5i clausal-question-type marker. |
| QUESTION | Binary | Phase 5i question-marker on `ba`; lifts to matrix `Q_TYPE=YES_NO`, except in a clause that is already `Q_TYPE=WH` (`Sino ba siya?`), where `ba` only adds emphasis (#302). |
| RAISES | Binary | Verb of expecting, thinking or saying something of somebody: *asahan*, *pag-usapan*, *pag-isipan*, *pag-akalaan*, *pagbintangan*. The *ang* phrase belongs to the clause only, so it isn't an argument of the verb: `ASA <OBJ-AGENT, XCOMP> SUBJ` in `Inasahan ko siyang umalis.` (Kroeger 1991 §2.4; #332). |
| RECP | Binary | Reciprocal-construction marker. |
| REGISTER | Enum | `POLITE`, `COLLOQUIAL_POLITE`, `LITERARY` (Phase 5m politeness register), `COLLOQUIAL` (Phase 7a.E §3.6 no-linker modal + Phase 7a.F kahit-X no-ay — colloquial-register matrix marker that downstream consumers can filter on). |
| REDUP | Enum | `FULL` (whole-base reduplication; Phase 10.A–10.E). Marks the output of full-redup paradigm cells (`adj_redup`, `card_redup`, etc.); cross-cuts with `REDUP_SEM` for productive-vs-lexicalized analysis. |
| REDUP_SEM | Enum | `DISTR` (10.B place-redup), `FREQ` (10.A time-redup), `QUANT` (10.D card-redup), `ITER` (10.E.3 v-stem productive iter), `ATTEN` (10.E.4 atten-form), `INTENS` (10.E.1 ang-exclamative), `CASUAL` (10.E.3.post-1). Lifts to matrix f-structure via the redup cell's POS-flip path; disambiguates surface-collision cases (e.g. ADJ `mura-mura` "rather cheap" REDUP_SEM=None vs. VERB-iter `mura-mura` "cursing" REDUP_SEM=ITER post-11.Y). |
| REMARK | Binary | A word that can say what the speaker thinks of the fact after *at*: *mabuti*, *magaling*, *malas*, *milagro*, *salamat*, *nakakatuwa* (`Mabuti at umalis siya.`; Schachter & Otanes 1972 §7.20). *Sayang* and *teka* are `INTERJ` (#332). |
| RESULTATIVE | Binary | Phase 5n.A `naka-` resultative stative-locative marker. |
| SEM_CLASS | Enum | `REFLEXIVE` (`sarili`), `SEASON` (`tag-`-prefixed), `TIME` (clock), `PERSON` (`asawa`, `kaibigan`, `guro`; #288. Also tells who can want something: #330), `PERIOD` (`oras`, `araw`, `buwan`, `taon`; #291), `AMBIENT` (adjectives that can describe the surroundings without a subject: `mainit`, `madilim`; #292), `STATE` (states that are usually nouns after *ang* and make no exclamation there: `gutom`, `handa`; #292), etc. Lifts to NP via Phase 6.G SHARE+SHARE. |
| ACTOR_GAP | Binary | Category marker on the `S_XCOMP` rules in which the gap is the actor of a verb with another *ang* phrase: *basahin ang sulat* "to read the letter". A clause of time or purpose without its actor needs only these (`cfg/shared_subjects.py`, #332). |
| SUBJ_GAP | Binary | Phase 11.B.1 — c-structure-level gap-category restriction on S_XCOMP. Tagged on the 15 SUBJ-gap S_XCOMP rules in `cfg/control.py` (4 AV plain + 8 nested PSYCH/INTRANS/MODAL/TRANS + 3 raising); the L47 LDD RC wrap narrows its S_XCOMP daughter to `S_XCOMP[SUBJ_GAP=true]`. Encodes the Kroeger 1993 SUBJ-only relativization restriction at the c-structure level, making the L47 wrap's defining `=` form (post-10.M) safe by construction. |
| OFFSET | f-structure | How long before or after: *tatlong araw* in `Umalis siya tatlong araw pagkatapos ng klase.` It is on the `PP` or clause with *bago* or *pagkatapos* (#334). |
| TIME_N | f-structure | What narrows a time: *gabi* in *kahapon ng gabi*, *mamayang gabi* and *alas otso ng gabi*, or *alas otso* in *kaninang alas otso* (Phase 9.W, #291). |
| UNIV | Binary | Phase 5m universal-quantifier marker (`kahit-X` family). |
| VAGUE | Binary | Phase 5h vague-Q marker (`marami` / `konti` / `kakaunti`); gates predicative-Q clause rule. |
| WH | Binary | wh-Q / wh-PRON marker. Phase 5i. |
| WHOLE | Binary | Phase 5l `buong` / `lahat ng N` whole-NP marker; lifts via dedicated whole-NP rule. |
| WH_LEMMA | String | The lemma of the question word, on a clause with `Q_TYPE=WH` (`Sino siya?`, `Saan ang mesa?`) and on a free-relative head, which takes it from its kung-clause (Phase 6.E). |
| AV_ABSOL | Binary | Root allows a clause that leaves an argument of object voice unsaid (*ang inaani* "what is harvested") or has only a *ng* actor (*Naalala ko.*, *Malimutan ko.*). Actor voice without an object needs no mark (ADR-0030). |
| CF | Binary | Clause is counterfactual (`sakali` / `kahit pa`). Distinct from the S&O voice abbrev CF = Causative Focus in the voice table above. |
| CLOCK_MARKER | Binary | PART is the clock-time hour marker (`alas-`). |
| COLLABORATIVE | Binary | ADV is collaborative-manner (`tulung-tulong`) — Phase 10.J.post-8.5.5. |
| COMPARATIVE | Binary | ADJ is comparative-marked (`mas`). |
| COPULA | Binary | V is a copular verb (`maging` / `naging`); gates the `V[COPULA] N/ADJ NP[NOM]` clause rule (Phase 9.X.post-2). |
| CORREL | Binary | Particle is correlative (`pa` / `pa-rin` paired use). |
| DAY_OF_MONTH | Numeric-string | On a month: `Mayo 5`, `ikalima ng Mayo` and, as a sum, `ikadalawampu't lima ng Mayo` (25) (#319). |
| DECIMAL | Binary | NUM is decimal-form. |
| DECIMAL_SEP | Binary | Particle is a decimal separator (point / comma). |
| DIGIT_FORM | Binary | NUM surfaces as a digit (`1`) rather than spelled out (`isa`). |
| DISPOSITION | Binary | Dispositional / habitual ADJ (`mahiyain`, `matakutin`) — Phase 10.J.post-8.5.2. |
| DISTRIB_POSS | Binary | Distributive possessive (`kanya-kanya`). |
| ELLIPSIS | Binary | Clause has an elided / contextually-recoverable subject (`Wala pa.`; Phase 9.X.c22). |
| EMPHATIC | Binary | Clause carries emphasis. |
| EVENT | Binary | Noun for a feast, a disaster, a meeting or another event (`piyesta`, `bagyo`, `klase`), or for its beginning or end (`simula`, `katapusan`). After `noong` and `tuwing` it says when: `noong eleksyon`, `tuwing katapusan ng buwan` (S&O 1972 §6.8; #334). |
| EXCLAM | Binary | `ang`-exclamative predication (`Ang ganda-ganda mo!`) — Phase 10.E.1. |
| EXISTENTIAL | Binary | Clause is existential (`may`, `mayroon`). |
| EXIST_NEG_PREMOD | Binary | Matrix marker on the negative-existential pre-N modifier rule (Phase 10.J.post-12.2). |
| EXTRACTED | Binary | NP-of-extraction marker. |
| FOCUS_NEG | Binary | `ni`-focus-negation construction marker (Phase 8.V). |
| GAPPING | Binary | Matrix carries a gapping coordination. |
| GEN_SUBJ | Binary | *Napaka-* adjective, whose subject is a *ng* phrase when it follows the adjective (*Napakasariwa ng isda*; S&O §4.12). Set by the *napaka-* cells. |
| GIVE_CLASS | Binary | Verb of giving or getting something (`bigay`, `abot`, `hiram`): a *ng* phrase after its *sa* phrase is the object (*Nagbigay siya sa bata ng libro*), not the owner. |
| GUESS | Enum | `NAME` on a word that the lexicon doesn't have as a noun and that was guessed to be a name from its capital, or on a name of several words such as *Jose Rizal* (ADR-0029). Absent on lexicon entries. |
| HAVE | Binary | Possessive-predicate marker. |
| IDIOM_NEG_INDEF | Binary | NP is the `wh + pa + man` idiomatic NEG-indefinite (`ano pa man` "whatever"); marker stays on the matrix NP — Phase 10.J.post-12.16. |
| IMPERSONAL | Binary | Predicate licenses a bare clause with a synthesized PRO SUBJ (weather `umulan`; atmospheric ADJ `mainit`; Phase 9.X.c49). |
| INCIPIENT | Binary | Adjective says that something is about to be done (*pauwi na ako* "I'm on my way home", *palubog na ang araw*; S&O 1972 §4.7, incipient-activity adjectives). |
| INTENSIFIER | Binary | Particle is an intensifier (`talagang`). |
| INTERACTION | Binary | Verb is a `makipag-` social / participation derivation (S&O 1972 §5.27); distinct from `RECP` (true reciprocal `mag-…-an`) — Phase 10.J.post-12.12. |
| INTERJ | Binary | Element is an interjection. |
| KA_PRED | Binary | N is a `ka-`N companion-predicate (`kasama` / `kasabay`); gates the ka-N S_GAP rule (Phase 9.X.c19). |
| KASING_N | Binary | ADJ surface derived from a NOUN via `kasing-` (Phase 8.L). |
| LENGTH | Binary | On a time that says how long, and not when: *tatlong oras*, *buong araw*. Its `QUANT` is `FEW`, `MANY`, `HOW_MANY`, `HALF` or `WHOLE` if it has no number. See `cfg/lengths_of_time.py` (#334). |
| LEAVE_CLASS | Binary | Verb of leaving a place (`alis`, `labas` "go out"): a *ng* phrase is the place left, and joins `ADJUNCT` (*Lumabas ka ng bahay*) (#288). |
| LEXICALIZED | Binary | Surface is a frozen / lexicalized reduplication, not productively derived (Phase 10.G). |
| LOC | F-structure | Where something is, mostly in a clause with `CLAUSE_TYPE=LOCATIVE_CLEFT` (`Sa bahay ang lapis.`, `Wala siya sa bahay.`). Also the time in `Sa Sabado ang parada.` and `Sa 2020 ang miting.`, and the *sa* phrase of *kasama*. With only `PRED: PRO` it is an understood place: `Wala siya.` "she isn't here" (#289). |
| LOC_EXISTENTIAL | Binary | Locative-existential reading. |
| MENTION | Binary | Quoted span is a metalinguistic mention (mention-vs-use; pairs with `QUOTED`) — Phase 10.J.post-12.6. |
| MGA_INTERNAL | Binary | N is marked by `mga` via the N-level rule; simple-NP-rule disambiguation tag (Phase 9.X.c11). |
| MODAL_STANDALONE | Binary | Modal is non-complement-taking (standalone). |
| NAMAN | Binary | Non-clitic `naman` chart-symbol gate for the topic-contrast NP-attachment rule (Phase 10.K.2). |
| N_CORE | Binary | Base-N marker; c-structure anti-reapply tag on the post-12.2 modifier rule (Phase 10.J.post-12.2). |
| NEG_TAG | Binary | Clause is a negative tag-question (`… hindi ba`). |
| ORTHOGRAPHIC_TERMINATOR | Binary | Sentence-final punctuation marker. |
| POLITE_MARKER | Binary | Clause-level marker on the polite-register lift (Phase 9.O.5). |
| QUOTED | Binary | Element surfaces inside balanced quote brackets (orthographic; pairs with `MENTION`) — Phase 10.J.post-12.6. |
| SEQUENCE | Binary | Clause is in a temporal sequence (`at saka` / `at nang`). |
| SPANISH | Binary | NUM is a Spanish number (`singko`, `kinse`), so it can be the minutes of a clock time (#319). |
| STATIVE_PRED | Binary | Predicate is stative / non-actor-changing (Phase 9.O.3): *kilala*, *mahal*, *gusto*, *ayaw*, *kailangan* with an *ang* object, or in *ang gusto mo* (#287). |
| SYMBOLIC | Binary | Particle is symbolic (a mathematical operator). |
| TRIP | Binary | Noun for a trip or for what one needs for it (`biyahe`, `lipad`, `direksiyon`, `tiket`). A *papunta sa* or *mula sa* phrase right behind it belongs to it: `Mahaba ang biyahe papunta sa Cebu.` See `lmt/trips.py` (#334). |
| UNCERTAIN | Binary | Particle carries uncertainty (`siguro`, `marahil`). |

### Affix-class labels (`verbs.yaml` `affix_class:`)

| Label | Expansion |
| ------------ | -------------------------------------------------------------------------------------------- |
| an_dir | #285 — `-an` DV forms of an intransitive verb of motion (*puntahan*, *pinuntahan*). The cells add `TR`, so the root stays intransitive for *pumunta*. |
| an_oblig | -an obligatory: takes the `-an` DV suffix. |
| in_oblig | -in obligatory: takes the `-in` OV suffix and the realis `-in-` infix. |
| i_oblig | i- obligatory: takes the `i-` IV prefix. |
| in_exp | Experiencer -in-: AV forms with no agent, whose subject is the one affected (*minalat siya* "he got hoarse"; MOOD=NVOL, or SOC in the bare form *malatin*). Intransitive roots only. |
| ipag_obj | #285 — `ipag-` IV forms whose subject is the plain object of a *mag-* verb (*ipagdiwang* "celebrate"; APPL=CONVEY). Contrast `ipag`, whose subject is the beneficiary. |
| ipang_obj | #285 — `ipang-` IV forms whose subject is the plain object of a *mang-* verb (*ipanganak* "give birth to"; APPL=CONVEY). Contrast `ipang`, whose subject is the instrument. |
| ma | ma- non-volitional / stative AV class (MOOD=NVOL). |
| ma_obj | #285 — `ma-` OV forms for what happens by accident (*nakagat ako ng aso* "I was bitten by a dog"; MOOD=NVOL). |
| mag | mag- AV class (e.g. *naglinis*). |
| maka | maka- abilitative AV class (MOOD=ABIL). |
| i_exp | #318 — `i-` forms with no agent (*ikinasal siya* "she got married"; VOICE=AV, MOOD=NVOL). Intransitive roots only. |
| ika_short | #318 — `ika-` forms said without their `i-` (*ang kinatatakot niya* "what he is afraid of"; APPL=REASON). |
| in_bare | #318 — an `-in` verb that never has `-in` (*iniwan*, *iiwan*, *iwan* "leave"). |
| ipa | #318 — `ipa-` causative IV forms (*ipinakita* "showed", *ipatawag* "have called"; CAUS=INDIRECT). |
| ipagpa | #318 — `ipagpa-` causative for someone's benefit (*ipagpagawa* "have made for"; APPL=BEN, CAUS=INDIRECT). |
| magka_an | #318 — `magka-...-an` reciprocal (*nagkahiyaan* "were shy with each other"; RECP). |
| mai | #318 — ability or accident for an `i-` verb (*maitutulong* "can help with", *naiwala* "lost"; VOICE=IV, MOOD=NVOL). |
| makapag | #318 — ability for a `mag-` verb (*nakapagbayad* "was able to pay"; MOOD=ABIL). |
| maki | #318 — `maki-` join others in, or ask for (*makisama*, *makiusap*), with the action noun in `pakiki-` (*pakikisama*). |
| maki_an | #318 — the one asked is the subject (*pakiusapan* "ask (someone)"; VOICE=DV). |
| mang_polite | #318 — the bare *mangyari* of *mangyaring* "please" (POLITE_MARKER). |
| mang_retain_inf | #318 — the bare `mang-` form of a root that keeps its first consonant (*manghuli*, *manghiram*). |
| mapa | #318 — `mapa-` involuntary forms (*napamahal* "became expensive"; MOOD=NVOL). |
| ka_an | #318 — `ka-...-an` DV forms for what a feeling is about (*kinalulugdan* "is pleased with"). |
| ma_an_exp | #318 — `ma-...-an` forms for being left without something (*nawalan siya ng pera* "he lost his money"; VOICE=AV, MOOD=NVOL). The one who loses it is the subject. |
| manga | #318 — a `ma-` verb of several subjects (*nangabulok* "(they) rotted"; DISTRIB). |
| mapag | #318 — `mapag-` OV forms for coming to know (*napagtanto* "realized"; MOOD=NVOL). |
| mapag_an | #318 — ability or accident for a `pag-...-an` verb (*napagsabihan* "was told off"). |
| pagka_an | #318 — `pagka-...-an` DV forms (*pinagkakatiwalaan* "trust"). |
| pa_an_plain | #318 — `pa-...-an` DV forms with no one made to act (*pakinggan* "listen to", *pabayaan* "neglect"). Also without meaning to (*napakinggan*, MOOD=NVOL, #319). Contrast `pa_an`, a causative. |
| pang_an | #318 — `pang-...-an` DV forms of a `mang-` verb (*pinaniniwalaan* "believes"). |
| pang_in | #318 — `pang-...-in` OV forms of a `mang-` verb (*pamutulin* "cut off"). |
| pag_in | `pag-...-in` make someone do what a `mag-` verb says (*pinagluto niya si Juan* "he had Juan cook", #319; CAUS=DIRECT). Also the bare form after a control word (*pag-aralin*; MOOD=SOC). |
| papag_in | #318 — `papag-...-in` direct causative of a `mag-` verb (*papagtrabahuhin* "make work"; CAUS=DIRECT). |
| papag_an | #319 — `papag-...-an`, have someone do it at a place (*Papaglutuan mo kay Ben ang kaserola*; CAUS=DIRECT). |
| ipapang | #319 — `ipapang-`, have someone do it with something (*ipapambili*; APPL=INSTR, CAUS=INDIRECT). |
| magpaka | #319 — `magpaka-`, do it to excess or on purpose (*nagpakalasing*, *magpakasaya*). |
| makipag_an | #319 — `makipag-...-an`, do it with someone, each to the other (*nakipagkuwentuhan*). |
| magsipang | #319 — `magsipang-`, the plural of a `mang-` verb (*nagsipangisda*). |
| in_inf | #319 — only the forms with `-in`, for a verb whose other forms are spelled like those of a more usual one (*basain* "make wet", but *binasa* "read"). |
| paki_an | #318 — `paki-` polite request on an `-an` verb (*pakisabihan*; VOICE=DV). |
| magka | `magka-` AV class: come to have or get what the root names (*magkasipon* "have a cold"; MOOD=NVOL). Always intransitive. *Magkaroon* "have", which has an object, is `mag-` on *karoon*. |
| mang | mang- distributive AV class with nasal substitution. |
| mang_inf | #285 — the bare `mang-` form (*manood*; MOOD=SOC). Opt-in apart from `mang`, because some of its roots keep their first consonant here (*manghuli*). |
| magsi | Phase 7a.B — plural-actor AV pluralizer (S&O 1972 §5.15). 3 aspect cells (`nagsi-V`, `nagsisi-V`, `magsisi-V`); fires on `-um-` verbs. Emits `DISTRIB=true`. |
| magpa_an | Phase 7a.B — reciprocal-distributive causative AV circumfix. 3 aspect cells (`nagpa-V-an`, `nagpapa-V-an`, `magpapa-V-an`). Emits `{MOOD: SOC, RECP: true, DISTRIB: true}`. Locative-distributive subtype dropped per GT-empirical evidence; reciprocal-distributive reading only. |
| um | -um- AV class (e.g. *kumain*). |

### Non-verbal paradigm-cell labels (`paradigms.yaml` `affix_class:`)

Phase 5n.C.3 introduced `base_pos` on `ParadigmCell` so paradigm
cells fire on non-VERB roots (NOUN / ADJ / NUM / PRON). Phase 6.I
extends the same machinery to PART (via `Particle.affix_class`).

| Label | Base | Notes |
| -------------------- | ------ | ---------------------------------------------------------------------------------------------- |
| adv_redup | ADV | Phase 6.I (§18.1.2 L105) — productive `pa-X-X` ADV-FREQUENCY reduplication. `[prefix pa, redup_root]`; LEMMA computed as pre-redup base + `-` + root citation. |
| bare_adj | ADJ | #284, in `adj_paradigms.yaml` — `napaka-`, `pinaka-`, and since #319 `kasing-` and `magkasing-` on an adjective without `ma-` (`sariwa` → `napakasariwa`, `pinakasariwa`, `magkasinsariwa`). Per-root opt-in. |
| card_redup | NOUN | Phase 5n.C.3 — cardinal-NUM reduplication for `libulibo` (`libo` "1000" → "thousands"). |
| kani_redup | PRON | Phase 5n.C.3 Commit 5 — distributive-possessive 3rd-DAT pronoun → Q (`kanya` → `kanyakanya`). |
| kasing_redup_adj | ADJ | Phase 5n.C.3 Commit 8 (§18 L38) — CV-redup equative variant (`kasinggaganda`). |
| redup_intens_adj | ADJ | Phase 5n.C.3 Commit 7 (§18 L37) — reduplicated intensive ADJ (`magandaganda` "rather beautiful"). |
| redup_wh_plural | PRON | Phase 5n.C.3 Commit 9 (§18 L49) — wh-PRON plural redup (`anoano` / `sinosino`). The usual spellings `anuano` / `sinusino` are entries in `pronouns.yaml`. |
| tag_season | NOUN | Phase 5f Commit 14 — season N from a root (`init` → `tag-init` with `SEM_CLASS=SEASON`). |
| tig_distrib | NUM | Phase 5n.C.3 Commit 4 — distributive `tig-` cardinal (`tigisa` "one each"). |
| paki | VERB | Phase 9.X.pre-4 — `paki-` polite request in the voice of an `-in` form (`pakikuha`, `pakiputol`; VOICE=OV). Per-root opt-in, on roots attested in the audit corpus or a reference work. |
| paki_i | VERB | #285 — `paki-` polite request in the voice of an `i-` form (`pakiabot`, `pakibigay`, `pakisara`; VOICE=IV, APPL=CONVEY). The `i-` can be dropped after `paki-` (S&O 1972, Chart 22). Per-root opt-in. |
| ka_adj | ADJ | #318, in `adj_paradigms.yaml` — `ka-` "how ...!" (*kaliit ng mga paa niya*), also after *gaano*. Per-root opt-in, because `ka-` makes nouns too (*kasama*). |
| ka_redup_an | ADJ | #318 — `ka-X-X-an` "the most X", often with disapproval (*kaluma-lumaan*, *kamahal-mahalan*; S&O §4.16). Per-root opt-in, because only some adjectives have it. |
| ka_redup_cause | VERB→ADJ | #318 — `ka-X-X` "causing X in a high degree" (*katawa-tawa*, *kapani-paniwala*; S&O §4.10). |
| ka_redup_intens | ADJ, NOUN→ADJ | #318 — `ka-X-X` "so X", whose subject is a *ng* phrase (*Kabata-bata pa ni Ramon*, *Kamalas-malas niya*). |
| just_past_redup | ADV | #318 — a time that has only just passed (*kani-kanina*, *kaha-kahapon*). |
| naka_n | NOUN→ADJ | #318 — `naka-` wearing or going in what the noun names (*nakadamit*, *nakakotse*). |
| nakaka_adj | VERB→ADJ | #318 — `nakaka-` causing the feeling (*nakakahiya* "embarrassing"). Such a root has no `maka` class, whose *nakaka-* means "able to". |
| pa_incip | VERB→ADJ | #318 — `pa-` on a verb of moving, about to do it (*pauwi*, *paakyat*, *palubog*), and `papa-` (*papaalis*, #319). Per-root opt-in, because `pa-` also makes nouns and requests. |
| ka_gerund | VERB→NOUN | #318 — `ka-` with the first syllable repeated, for doing it all the time (*sa kabibilad* "from always being in the sun"). |
| pagka_gerund | VERB→NOUN | #318 — `pagka-` and `pagkaka-` for a finished action (*pagkagawa*, *pagkakagawa*). |
| pag_redup_gerund | VERB→NOUN | #318 — `pag-X-X` for doing it again and again (*ang pag-iyak-iyak ni Amanda*). |
| v_infl_redup | VERB | #318 — doubled inflected forms, in the object voice too (*tatayu-tayo*, *amuy-amuyin*, *pinagdugtung-dugtong*). Such a root doesn't have the bare doubled adjective of `v_casual_redup` and `v_iter_redup`. No `REDUP_SEM`: the meaning depends on the root. |
| v_pa_redup | VERB→ADJ | #319 — `pa-` and the doubled root, for what is done off and on (*palakad-lakad* "pacing around", *paupo-upo*). |
| ma_soc | VERB | Phase 9.X.pre-4 — `ma-` + SOC (`mauna`). Per-root opt-in; clean alternative to global `ma_adj` cross-POS ambiguity. |
| pag_gerund | VERB→NOUN | Phase 9.X.pre-4 — `pag-` gerund nominalization with VERB→NOUN POS-flip routing (`pagdating` / `pag-aaral` / `pagtulong`). Per-root opt-in. Its words, and those of `pagka_gerund` with *pagka-*, are also verbs in time clauses (#332). |
| pa_direct | ADJ→ADV | Phase 9.X.post-1 — `pa-`-prefixed directional ADV from a directional ADJ root (`pa + baba` → `pababa` "downward"). Per-root opt-in (`baba`, `taas`). |
| i_loc | ADJ→NOUN | Phase 9.X.post-1 — `i-`-prefixed locative-N from a directional ADJ root (`i + baba` → `ibaba` "below/bottom"). Per-root opt-in (`baba`, `taas`). |

### Paradigm operation kinds (`paradigms.yaml` `op:`)

| Op | Effect |
| ------------------ | --------------------------------------------------------------------------------------------------- |
| `cv_redup` | First-CV reduplication (Phase 2C / 4). E.g., `ganda` → `gaganda`. |
| `foot_redup` | Prepends the first two syllables of the current base, or all of a base that has only two: `linis` → `linislinis`, `paniwala` → `panipaniwala` (#318). |
| `full_redup` | Whole-base reduplication with `o`→`u` raising on the first copy (Phase 5n.C.3 Commit 2). |
| `kani_redup` | 3rd-DAT pronoun reduplication: 2-syl full redup; 3-syl truncates first copy to 2 syllables. |
| `redup_root` | Append the original `root.citation` to the current base (post-prefix). Phase 5n.C.3 Commit 6. |
| `infix` | Insert affix after the first consonant (e.g., `-um-`, `-in-`). |
| `prefix` | Prepend a string (e.g., `ma-`, `pa-`, `pinaka-`). |
| `suffix` | Append a string with optional high-vowel deletion (e.g., `-an`, `-in`). |
| `nasal_substitute` | Replace stem-initial obstruent with homorganic nasal (`mang-` distributive). |
| `nasal_assim_prefix` | Prepend a nasal prefix with homorganic assimilation (`mang-` / `pang-` / `nang-`). |

### Per-root sandhi flags (`verbs.yaml` `sandhi_flags:`)

| Flag | Effect |
| ----------------------- | ------------------------------------------------------------------------------------------------------- |
| d_to_r | Apply intervocalic /d/ → /r/ post-processor (e.g. *dadating* → *darating*). A /d/ right after the prefix *i-* stays (*idinaraos*, #318). |
| also_no_d_to_r | With d_to_r: accept the form with /r/ and the one that keeps the /d/ (*pagkarating*, *pagkadating*). |
| ng_to_n | #318 — *mang-* becomes *man-* before the root's /l/ (*manligaw* "court"). |
| high_vowel_deletion | Delete a stem-final /i/ or /u/ before a vowel-initial suffix (e.g. *bili* + *-in* → *bilhin*). |
| also_high_vowel_deletion | Accept the form with the vowel and the one without it (*bilihin*, *bilhin*). |
| medial_vowel_syncope | Delete the vowel before a stem-final consonant when a suffix follows (*masid* + *-an* → *masdan*). |
| also_medial_vowel_syncope | Accept the form with that vowel and the one without it (*kitilin*, *kitlin*). |
| also_no_o_raise | Accept the form with *u* and the one that keeps the *o* (*suutan*, *suotan*). |
| redup_o_raise | In a doubled root, the first copy's last *o* becomes *u* (*tulung-tulong*), and the spelling with *o* is accepted too (*tulong-tulong*, #319). The lemma has the *u*. |
| no_h_epenthesis | Join a vowel-final stem and a vowel-initial suffix without /h/ (e.g. *hiwa* + *-in* → *hiwain*). |

When no flag derives the right stem, the root gives it in `suffix_stem:`. Every form with a suffix is
built on that stem: *kuha* has `kun`, giving *kunin*, *kukunin* and *kinunan*, but *kinuha*.

A loan that keeps its foreign spelling can repeat its first syllable by sound. The root lists the
spellings in `redup_syllables:`: *hiking* has `[ha]`, giving *nagha-hiking*, and *jogging* has
`[dya, jo]`, giving *nagdya-jogging* and *nagjo-jogging*.

### Engineering / project

| Abbrev | Expansion | Notes |
| ---------- | ------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| API | Application Programming Interface | |
| AST | Abstract Syntax Tree | Used in equation-language documentation. |
| AVM | Attribute-Value Matrix | (Listed under LFG too.) |
| CI | Continuous Integration | GitHub Actions runs the test suite on PR. |
| CLI | Command-Line Interface | The `tgllfg` entry point shipped with the package. |
| CSV | Comma-Separated Values | Used by `tgllfg lex import`. |
| DB | Database | The Postgres-backed lexicon (Phase 3). |
| DI | Dependency Injection | FastAPI's `Depends()` wiring (Phase 13.A, `api/deps.py`): a route declares what it needs (DB session, `Principal`) as a `Depends(...)` parameter and FastAPI injects it per request; `app.dependency_overrides` swaps providers in tests. |
| DTO | Data Transfer Object | A data carrier across a boundary. Route request/response models are **Pydantic 2** `BaseModel` subclasses (FastAPI drives validation / serialization / the OpenAPI schema from them) — e.g. the `/parse` request/response models (Phase 13.C); internal value objects like `Principal` (`api/deps.py`) stay plain dataclasses. |
| EBNF | Extended Backus–Naur Form | The equation-language grammar is documented in EBNF. |
| FK | Foreign Key | |
| FST | Finite-State Transducer | Considered for Phase 2 morphology; rejected for the rule cascade due to macOS install friction. |
| GIN | Generalized Inverted Index | PostgreSQL index type used for trigram and FTS columns. |
| HTTP | Hypertext Transfer Protocol | |
| IPA | International Phonetic Alphabet | |
| ISO | International Organization for Standardization | Used in `language.iso_code`. |
| JSON | JavaScript Object Notation | |
| JSONB | JSON binary | PostgreSQL JSON column type, used where the order of keys doesn't matter. It doesn't keep the order of keys, so features use `json`. |
| MORPH | Morphology | The rule-cascade morphological analyzer / generator (Phase 2 / 2C). |
| MR | Merge Request | Synonym for PR in some shops; user uses both. |
| OBE | Overcome By Events | A planned item rendered moot by prior work — e.g. Phase 12.G (`cnode_label` plumbing already shipped in Phases 6/10). Used in plan ledgers + breadcrumb docstrings to mark a carry-forward closed with no new code. |
| OCR | Optical Character Recognition | Used to ingest dictionary scans during Phase 2C scale-up. |
| OOV | Out-Of-Vocabulary | A surface form the morph analyzer can't analyze — falls through to `pos='_UNK'`, unless its capital makes it a guessed name (ADR-0029). The Phase 8 coverage audit (rolled up into `docs/coverage.md` § "Phase 9 — Naturalistic-tier audit closures") reports OOV inventories per source as a lex-gap signal. Probed by `oov_probe` in `scripts/harvest_exemplars.py`; Phase 8.Q corrected the probe to apply `split_linker_ng` before reporting, removing false positives on clitic-glued surfaces (`akong` = `ako` + `-ng`, etc.). |
| ORM | Object-Relational Mapper | SQLAlchemy 2.x. |
| OS | Operating System | |
| PDF | Portable Document Format | |
| PK | Primary Key | |
| POS | Part of Speech | VERB / NOUN / ADJ / DET / ADP / PART / PRON / etc. |
| PR | Pull Request | |
| RHS | Right-Hand Side | Of a CFG rule. |
| LHS | Left-Hand Side | Of a CFG rule. |
| SA | SQLAlchemy | Common shorthand in code comments. |
| SQL | Structured Query Language | |
| TBD | To Be Determined | |
| TSV | Tab-Separated Values | Alternative to CSV for `tgllfg lex import`. |
| UTF-8 | Unicode Transformation Format (8-bit) | Default encoding for YAML and CSV inputs. |
| UUID | Universally Unique Identifier | UUID v4 (`gen_random_uuid()` from `pgcrypto`). |
| WF | Well-Formedness | Refers to the LFG well-formedness checks (completeness, coherence, subject condition). |
| XLE | Xerox Linguistic Environment | The reference LFG grammar-development + parsing platform (Maxwell & Kaplan, PARC); cited for comparison. |
| YAML | YAML Ain't Markup Language | |
| BINARY_FEATS | Binary-feat allowlist | Phase 5n.C.4 — `frozenset[str]` in `src/tgllfg/core/feats.py` enumerating the f-structure features whose values are strictly Boolean (`true` / `false`). 89 entries as of #332; 77 as of #284; 75 as of Phase 11.B.1 (SUBJ_GAP added; 52 pre-Phase-6.G baseline). Gates the compiler's `[FEAT]` shorthand and validates YAML / equation usage. Audit doc at `docs/feats-binary-audit.md`. |
| U-bucket | Engine-prototype cadence | Optional-kwarg-with-default-None engine extension pattern: a new keyword argument with `None` default is added to a `fstruct/` API, behavior unchanged when omitted, canonical fixture covers the new path. Five instances: 10.L (Kleene-on-alternation), 10.M (deferred defining-eq re-pass), 10.N (inside-out designators), 11.B.4.eng (set-valued `parents_via`), 11.B.5 (cyclic-endpoint pruning). All five shipped 0 audit-corpus regressions and 0 chart-level changes (no behavior change until consumer opts in) — canonical safe way to ship engine extensions ahead of chart consumers. |
| PRO class 1/2/3 | PRO placeholder taxonomy | Phase 11.B.3 + audit doc Appendix C three-way classification of `(↑ GF PRED) = 'PRO'` equations in `cfg/*.py` (46 total instances): **Class 1 impersonal** (32 instances — genuinely absorbed agents / placeholder implicit-head referents with no real binder to point at; not actionable for inside-out promotion); **Class 2 anaphoric / discourse-bound** (10 instances — case-by-case binding to discourse antecedent; carries CASE-conflict avoidance commentary at e.g. `clause.py:5263-5265`); **Class 3 controlled** (4 instances — all purposive `para`/`upang` SUBJ slots; structural binder available, inside-out candidate). Phase 11.B.3 flipped the Class-3 subset to `(↑ SUBJ) = ((ADJUNCT ↑) SUBJ)` inside-out form; Classes 1 and 2 stayed as PRO placeholders. |
| bool sentinel | YES/NO → Boolean migration | Phase 5n.C.4 Commits 2–8 — replaced the legacy `"YES"` / `"NO"` string sentinels for binary feats with Python `bool`. ~250 tests swept from `== "YES"` to `is True`. Legacy aliases rejected post-C8. |
| lemma_sense | Per-sense feat row | Phase 5n.C.4 — DB-schema child table indexed by `(lemma_id, sense_index)` and joined via `LexEntry.lemma_sense_id`. Closes §18 L34 (long-standing polysemy across `kuwarto` ROOM vs. FRACTION etc.). |

### Source-text shorthand

| Abbrev | Expansion |
| -------- | -------------------------------------------------------------------------------------------- |
| K | Kroeger 1993, *Phrase Structure and Grammatical Relations in Tagalog*. |
| R71 | Ramos 1971, *Tagalog Dictionary*. |
| R&B | Ramos & Bautista 1986, *Handbook of Tagalog Verbs*. |
| R&C | Ramos & Cena 1990, *Modern Tagalog: Grammatical Explanations and Exercises for Non-native Speakers*. |
| R&G | Ramos & Goulet 1981, *Intermediate Tagalog: Developing Cultural Awareness through Language*. Also used for Ramos 1985, *Conversational Tagalog: A Functional-Situational Approach* (PALI 25), which is by Ramos alone. |
| S&O | Schachter & Otanes 1972, *Tagalog Reference Grammar*. |
| K&Z | Kaplan & Zaenen 1989, "Long-Distance Dependencies, Constituent Structure, and Functional Uncertainty". |

### Coverage audit / harvest

Terms used in the Phase 8/9 audit work (rolled up into `docs/coverage.md` § "Phase 9 — Naturalistic-tier audit closures"; `.claude/plans/tgllfg-harvest-audit.md`; Phase 8/9 plans).

| Term | Notes |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| judged sample | 200 random audit sentences that parse, each with a reading written down before the parse was seen (#336). Measures how often the first parse is right: [measuring-correctness.md](measuring-correctness.md). |
| speaker review | Fluent speakers check the readings of the judged sample by choosing what each sentence can mean (#338): [speaker-review.md](speaker-review.md). |
| unseen sentences | 600 sentences from Tatoeba and Global Voices that were never used for development (#336). They measure coverage and correctness on new text, and only counts are shown: [measuring-correctness.md](measuring-correctness.md#unseen-sentences) |
| all words known | The share of sentences without a word that the lexicon lacks, parsed or not (#336). An unknown word with a capital counts as known, because it is taken for a name, but not at the start of the sentence: [measuring-correctness.md](measuring-correctness.md#strict-coverage) |
| strict coverage | The share of sentences that parse with all of their words (#336). The ordinary figure also counts parses that leave out a word the parser doesn't know; those have the diagnostic `word-left-out`: [measuring-correctness.md](measuring-correctness.md#strict-coverage) |
| Wave 1 | First audit wave (PR #56): R&G hand-transcriptions (`rg81-excerpts.md`) + R&B 1986 verb-base inventory. 118 sentences. |
| Wave 2 | Second audit wave (PR #56): R&C 1990 + R&G Intermediate + Ramos 1971 Dictionary. ~1100 sentences. |
| Wave 3 | Third audit wave (PR #59): S&O 1972 + R&G Conversational, both via `pdftotext -layout` from Acrobat-OCR'd PDFs. 1000 sentences (500/source). |
| clitic-glue / clitic-fused | A surface form whose underlying analysis is `base + clitic` (typically the bound `-ng` linker on vowel-final hosts: `akong` = `ako` + `-ng`, `magandang` = `maganda` + `-ng`). Handled by `split_linker_ng` in `src/tgllfg/text/clitics.py`. Phase 8.Q showed the audit's "clitic-fused-token cluster" was a probe artifact, not a parser gap. |
| `-ng` linker | The bound enclitic linker for vowel-final hosts (consonant-final hosts take the free particle `na`). Phase 4 §7.5 splits it via `split_linker_ng` before morph analysis. In *sinong* and *anong* it can also be short for *ang* (`Sinong kumain?`), and then it gets the analysis of *ang* as well (#290). |
| word-fusion | OCR or transcription artifact where two separate words run together as one surface (`bibilhinko` = `bibilhin` + `ko`). Distinct from clitic-glue (which is natural Tagalog cliticization). |
| DEM-pivot | A predicational clause whose pivot (predicate-position daughter) is a demonstrative determiner: `Ito ang aklat.` "This is the book." Phase 8.X closure. |
| PRON-pivot | A predicational clause whose pivot is a (non-wh) personal pronoun: `Ako ang guro.` "I am the teacher." Phase 8.X closure (N-headed-pivot-NP subset); V-pivot variant (`Tayo ang lumakad.`) remains in Phase 8.S. |
| two-NP equational | A predicational clause whose pivot AND subject are both full NPs: `Si Juan ito.` (Si-pivot, Phase 8.Y) / `Ang lalaki ang doktor.` (ang-pivot, Phase 8.Z). PRED = `'BE-NP <SUBJ>'`. |
| pseudo-cleft | A focus-marked clause of the form `<NP> ang <V-headed-NP>` where the V-headed NP is a headless relative ("the one who Xed"). E.g., `Ang nanay ang nagluto.` "It's the mother who cooked." / "The mother is the one who cooked." Currently zero-parsing in tgllfg (the headless RC doesn't wrap to NP[CASE=NOM]); Phase 8 follow-on. |
| ay-fronting / ay-inverted | The Phase 4 §7.4 topicalization construction `<NP> ay <S>` where the fronted NP is the topic (and typically SUBJ). Examples: `Ako ay kumain.` (V-clause; works), `Ito ay aklat.` (N-pred; Phase 8.Y). |
| naturalistic baseline | The clean-parse rate against unprepared reference-grammar text. The current figures are at the top of [coverage.md](coverage.md). As of the Phase 11 close (2026-06-04): **32.09% (1952/6082 sentences) across the 9 audit buckets** (wave-1 exemplars + waves 2-5 + unattributed constructions). Wave-1 exemplars hold at 122/122 = 100% (achieved in Phase 10.X). The other buckets, unchanged across Phase 11 (zero existing-sentence regressions or improvements; Phase 11 was engineering-driven, not closure-driven): wave2-ramos1971 78/209 (37.32%); wave2-rc1990 220/1022 (21.53%); wave2-rg-intermediate 493/1919 (25.69%); wave3-rg-conversational 333/666 (50.00%); wave3-so1972 321/1265 (25.38%); wave4-kroeger1991 62/215 (28.84%); wave5-zamar2023 159/500 (31.80%); unattributed-constructions 164/164 (100%; +9 Phase-11 additions from 11.B.3 purposive PRO + 11.X bare-Huwag + 11.Y `mura-mura` curse-iter). Trajectory: Phase 8 close ~11% → Phase 9 close (2026-05-24) 30.91% on Waves 1-4 → Phase 10.Z wave-5 harvest 30.42% on Waves 1-5 → Phase 10 close 31.99% → Phase 11 close 32.09%. The curated `coverage_corpus.yaml` is at 99.7% throughout. |
| XWAVE | Cross-wave — the combined audit metric across all audit buckets (waves 1–6 + unattributed-constructions). E.g. XWAVE 32.09% = 1952/6082 at the Phase 11 close, before wave 6; reported by `scripts/audit_corpus.py` / `tgllfg audit`. |
| ZPF | Zero-Parse Failure — a sentence the parser returns no complete parse for (it may still yield fragments). Used as a verb in the survey docs ("sentence X ZPFs"). |
| ZPNF | Zero-Parse, No Fragment — a ZPF that also yields no usable fragment. Survey status code `N` (vs `Z` = ZPF, `T` = parse-timeout) in `phase-10-j-post-8-survey.md`. |

## 2. References — algorithms, processes, and analytical decisions

The reference texts behind each computational or linguistic
component. Citations follow author-year; full bibliographic details
appear in the bottom section.

### Parsing and unification

| Component | Where | Reference(s) |
| ---------------------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| Earley chart parser | `src/tgllfg/parse/earley.py` | Earley 1970. |
| Predict / Scan / Complete operations | `src/tgllfg/parse/earley.py` | Earley 1970; Aycock & Horspool 2002. |
| Retroactive complete (for ε-rules) | `src/tgllfg/parse/earley.py` | Aycock & Horspool 2002. |
| Packed forest representation | `src/tgllfg/parse/earley.py:PackedForest` | Tomita 1986; Billot & Lang 1989. |
| Backpointer-based tree extraction | `src/tgllfg/parse/earley.py:_iter_histories` | Tomita 1986. |
| Union-find disjoint-set | `src/tgllfg/fstruct/graph.py:FGraph` | Galler & Fischer 1964; Tarjan 1975. |
| Path compression / union by rank | `src/tgllfg/fstruct/graph.py` | Tarjan 1975. |
| Occurs-check | `src/tgllfg/fstruct/graph.py` | Robinson 1965; Knight 1989 §2.4. |
| Two-pass unification (defining → constraining) | `src/tgllfg/fstruct/unify.py:solve` | Kaplan & Bresnan 1982 §3.6. |
| Atomic unification (snapshot / rollback) | `src/tgllfg/fstruct/graph.py:FGraph.unify` | Per-mutation undo journal; on failure the graph rewinds to its pre-call state. |
| Functional uncertainty (regex-path evaluation) | `src/tgllfg/fstruct/fu.py:resolve_regex_for_read` | Kaplan & Zaenen 1989 §3 / Kaplan & Maxwell 1988; FSA traversal with visited-set; K&Z minimality clause picks shortest endpoint. |
| Off-path constraints in FU | `src/tgllfg/fstruct/fu.py` (Phase 6.B C4) | K&Z 1989 §3 — bracketed predicates `<…>` evaluated at intermediate nodes during FSA traversal. |
| Binding equations (FU with reentrancy) | `src/tgllfg/fstruct/unify.py` (Phase 6.B C5) | Equations whose RHS is a regex path on the existing graph and whose LHS is a fresh designator; unifier resolves the RHS endpoint then `graph.unify(lhs, endpoint)`. Used by Phase 6.D LDD relativization, Phase 6.F `sarili` binding. |
| Graph-constraint category matcher | `src/tgllfg/cfg/compile.py:matches` (Phase 6.C) | Strict matcher: `expected.keys() ⊆ candidate.keys()` plus value compat on shared keys. Replaces the pre-6.C "non-conflict" matcher that silently admitted shared-key-absence matches. K&Z 1989 §3 c-structure faithfulness. |
| Particle paradigm dispatch | `src/tgllfg/morph/analyzer.py:_index_particle_paradigms` (Phase 6.I) | Iterates `paradigm_cells` with `base_pos` matching the particle's `pos` against particles with non-empty `affix_class`. Parallels Phase 5n.C.3 Commit 5 `_index_pronoun_paradigms`. |
| Equation-language EBNF | `src/tgllfg/fstruct/equations.py` | Kaplan & Bresnan 1982 (notation); Bresnan 2001 ch. 4. |

### LFG semantics

| Component | Where | Reference(s) |
| ---------------------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| Defining vs. constraining equations | `src/tgllfg/fstruct/equations.py` | Kaplan & Bresnan 1982 §3.6. |
| Set membership for ADJUNCT | `src/tgllfg/fstruct/equations.py:SetMembership` | Bresnan 2001 ch. 4. |
| Completeness check | `src/tgllfg/fstruct/checks.py:_check_completeness` | Kaplan & Bresnan 1982 §4; Bresnan 2001 ch. 4. |
| Coherence check | `src/tgllfg/fstruct/checks.py:_check_coherence` | Kaplan & Bresnan 1982 §4; Bresnan 2001 ch. 4. |
| Subject condition | `src/tgllfg/fstruct/checks.py:_check_subject_condition` | Bresnan 2001 ch. 5. |
| Governable GF inventory | `src/tgllfg/fstruct/checks.py:_BARE_GOVERNABLE` | Bresnan 2001 ch. 4. |
| Bresnan–Kanerva LMT engine | `src/tgllfg/lmt/principles.py` | Bresnan & Kanerva 1989; plan §8.2. |
| sa-NP → typed OBL-θ classifier | `src/tgllfg/lmt/oblique_classifier.py` | Plan §8 (post-solve mutation rationale in `docs/analysis-choices.md`). |
| Pipeline LMT integration | `src/tgllfg/lmt/check.py` | Plan §8.2 (diagnostic policy in `docs/lmt.md`). |
| LMT defensive fallback (Phase 4 heuristic) | `src/tgllfg/lmt/legacy.py:apply_lmt` | Voice-aware role-to-GF mapping; preserved for the no-lex-entry edge case. |

### Morphology and phonology

| Component | Where | Reference(s) |
| ---------------------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| Rule-cascade morphology | `src/tgllfg/morph/analyzer.py` | Koskenniemi 1983 (two-level model conceptually; the cascade is a project-level simplification). |
| CV-reduplication | `src/tgllfg/morph/sandhi.py:cv_reduplicate` | Schachter & Otanes 1972 §3.7; Marantz 1982. |
| First-CV onset (incl. `ng` digraph) | `src/tgllfg/morph/sandhi.py:first_cv` | Schachter & Otanes 1972 §1.5. |
| Vowel-hiatus repair (h-epenthesis) | `src/tgllfg/morph/sandhi.py:attach_suffix` | Schachter & Otanes 1972 §4.21. |
| High-vowel deletion variant | `src/tgllfg/morph/sandhi.py:attach_suffix` | Schachter & Otanes 1972 §4.21. |
| Stem-vowel raising (o → u) | `src/tgllfg/morph/sandhi.py:_raise_final_o` | Schachter & Otanes 1972 §4.21; R&B 1986 paradigm tables. |
| /d/ → /r/ intervocalic | `src/tgllfg/morph/sandhi.py:d_to_r_intervocalic` | Schachter & Otanes 1972 §3.5. |
| Sonorant-initial -in- → ni- | `src/tgllfg/morph/sandhi.py:infix_after_first_consonant` | Schachter & Otanes 1972 §5.20. |
| Nasal substitution (mang-/pang-/nang-) | `src/tgllfg/morph/sandhi.py:nasal_substitute` | Schachter & Otanes 1972 §3.5; Kroeger 1993 §4.4. |
| Affix infixation (after first C) | `src/tgllfg/morph/sandhi.py:infix_after_first_consonant` | Schachter & Otanes 1972 §5.20–5.30. |

### Tagalog grammar

| Component | Where | Reference(s) |
| ---------------------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| Four-voice analysis (AV/OV/DV/IV) | `src/tgllfg/cfg/clause.py` | Kroeger 1993 chs. 1, 4. |
| Subjecthood diagnostics | `docs/analysis-choices.md` §1 | Kroeger 1993 chs. 2–3. |
| Objecthood diagnostics | `docs/analysis-choices.md` §1 | Kroeger 1993 chs. 2–3. |
| OBJ-uniform analysis (ng-non-pivot → OBJ) | `src/tgllfg/cfg/clause.py` | Kroeger 1993 ch. 2; vs. older OBL-AG analysis (Schachter & Otanes 1972 ch. 5). |
| `mang-` distributive paradigm | `data/tgl/paradigms.yaml` | Kroeger 1993 §4.4. |
| `maka-` abilitative | `data/tgl/paradigms.yaml` | Kroeger 1993 §4.5. |
| `ma-` non-volitional / stative | `data/tgl/paradigms.yaml` | Schachter & Otanes 1972 §5.27; Kroeger 1993 §4.5. |
| Affix-class membership per verb | `data/tgl/verbs.yaml` | Ramos & Bautista 1986 (per-verb index). |
| Verb paradigm tables | `tests/tgllfg/test_morph_paradigms.py` | Ramos & Bautista 1986; Schachter & Otanes 1972 ch. 5. |
| Ang-NP as pivot / SUBJ | `src/tgllfg/cfg/clause.py` | Kroeger 1993 chs. 2–3. |
| Voice-alias mapping (S&O ↔ Kroeger) | `data/tgl/voice_aliases.yaml` | Kroeger 1993 §1.3 (reduction); Schachter & Otanes 1972 §§5.20–5.30 (focus inventory). |
| Wackernagel 2P clitic placement | `src/tgllfg/clitics/` (Phase 4 §7.3) | Wackernagel 1892; Schachter & Otanes 1972 ch. 6; Kroeger 1993 §3.2. |
| `hindi`-wrap (sentential negation) | `src/tgllfg/cfg/negation.py` (Phase 4 §7.2) | Schachter & Otanes 1972 §6.4; recursive `S → PART[POLARITY=NEG] S` clause-wrap. Sets `POL=NEG` on the matrix. |
| `kita`-fusion (1SG.GEN+2SG.NOM portmanteau) | `src/tgllfg/cfg/clitic.py` (Phase 5e Commit 20) | Schachter & Otanes 1972 §3.2; Kroeger 1993 §2.2. Three-frame rule family with synthetic SUBJ + 1sg-actor projection from the `kita` atomic-feat carrier. |
| Hyphen-merge tokenizer pre-pass | `src/tgllfg/text/multiword.py:merge_hyphen_compounds` (Phase 5f Commit 14) | Collapses canonical hyphenated surfaces (`tag-init`, `mag-isa`, `paminsan-minsan`, `tig-isa`, `humigit-kumulang`, `kani-kaniya`, `daan-daan`, `magkapareho`, etc.) into single tokens for analyzer lookup; the LEMMA feat preserves the user-visible hyphenated form. Still load-bearing post Phase 6.I (generalized to support productive ADV-redup paradigm output). |
| *Ay*-inversion / topicalization | `src/tgllfg/cfg/extraction.py` (Phase 4 §7.4) | Schachter & Otanes 1972 §6.5; Kroeger 1993 §3.6. |
| SUBJ-only relativization | `src/tgllfg/cfg/extraction.py` (Phase 4 §7.5) | Kroeger 1993 ch. 5; Bresnan 2001 ch. 5. |
| Long-distance relativization via FU | `src/tgllfg/cfg/extraction.py` (Phase 6.D — §18.1.2 L47) | Kaplan & Zaenen 1989 §3 eq. 39 (English topicalization adapted to Tagalog XCOMP body); 6 S_XCOMP-bodied wrap variants with constraining-form `=c (↓3 XCOMP* SUBJ)`. |
| Free relative `kung sino` / `kung ano` as DP | `src/tgllfg/cfg/extraction.py` (Phase 6.E — §18.1.2 L93) | 3 NP wrap rules consume `S_INTERROG_COMP[Q_TYPE=WH]` as non-COMP NP arguments with `FREE_REL=true` head marker; selectional disambiguation from indirect-Q via matrix predicate's argument frame. |
| Reflexive `sarili` anaphora binding | `src/tgllfg/cfg/control.py` (Phase 6.F — §18.1.2 L104) | Kroeger 1993 §2.3 actor-binder theory; 24 binding-rule variants (6 voice_specs × 2 NP orders × 2 binding directions) with `ANTECEDENT` reentrancy; LEMMA-gated via `=c 'sarili'`. |
| NP-from-N modifier projection | `src/tgllfg/cfg/nominal.py` (Phase 6.G — §18.1.2 L32) | SHARE+SHARE pattern `(↑) = ↓1, (↑) = ↓2` on simple NP rules to propagate modifier feats (SEM_CLASS, APPROX, DISTRIB) onto matrix NP; `N_RC` tag-feat blocks N-level-RC duplication. |
| Floated-Q number agreement | `src/tgllfg/cfg/clitic.py` (Phase 6.H — §18.1.2 L33) | Three-variant base float rule split: bare Q (no DUAL) / Q[DUAL] + `=c 'PL'` / Q[DUAL] + `¬ NUM`. Agreement-by-constraining-equation idiom per Kroeger 1993 §3. |
| Productive ADV reduplication | `data/tgl/paradigms.yaml` + `morph/analyzer.py` (Phase 6.I — §18.1.2 L105) | New `adv_redup` paradigm cell + `_index_particle_paradigms` analyzer dispatch; `Particle.affix_class` field added. LEMMA construction for `redup_root`-final cells: pre-redup base hyphenated with root citation. References Schachter & Otanes 1972 §3.5; R&B 1986 ch. 4. |
| Equi / functional control | `src/tgllfg/cfg/control.py` (Phase 4 §7.6) | Bresnan 1982 ("Control and Complementation"); Kroeger 1993 §6.1. |
| Subject-to-subject raising | `src/tgllfg/cfg/control.py` (Phase 4 §7.6) | Bresnan 2001 ch. 12; Kroeger 1993 §6.2. |
| `pa-` causative | `src/tgllfg/cfg/clause.py` (Phase 4 §7.7) | Schachter & Otanes 1972 §5.30; Kroeger 1993 §4.5. |

### Database / engineering

| Component | Where | Reference(s) |
| ---------------------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| Alembic migration framework | `alembic/` | Alembic documentation; SQLAlchemy 2.x docs. |
| Trigram indexing for fuzzy lemma lookup | `alembic/versions/0001_baseline.py` | PostgreSQL `pg_trgm` extension docs. |
| Full-text search via `tsvector` | `alembic/versions/0001_baseline.py` | PostgreSQL FTS docs. |
| UUID v4 PK generation | `alembic/versions/0001_baseline.py` | PostgreSQL `pgcrypto.gen_random_uuid()` docs. |
| Async SQLAlchemy + asyncpg | `src/tgllfg/lex/` | SQLAlchemy 2.x async docs; asyncpg docs. |
| Testcontainers-based test isolation | `tests/tgllfg/conftest.py` | testcontainers-python docs. |
| Property-based testing | various test files | Hypothesis docs. |

## 3. Bibliography

Full citations for the works referenced above. Project-internal docs
(`docs/analysis-choices.md`, `docs/lexicon.md`, this file) cross-reference
these entries.

- **Aycock & Horspool 2002.** Aycock, John and R. Nigel Horspool. 2002.
  "Practical Earley Parsing." *The Computer Journal* 45(6): 620–630.
- **Billot & Lang 1989.** Billot, Sylvie and Bernard Lang. 1989. "The
  Structure of Shared Forests in Ambiguous Parsing." *ACL '89*.
- **Bloomfield 1917.** Bloomfield, Leonard. 1917. *Tagalog Texts with
  Grammatical Analysis*. University of Illinois.
- **Bresnan 1982.** Bresnan, Joan, ed. 1982. *The Mental Representation of
  Grammatical Relations*. MIT Press. (Includes Bresnan's "Control and
  Complementation" chapter.)
- **Bresnan 2001.** Bresnan, Joan. 2001. *Lexical-Functional Syntax*.
  Blackwell.
- **Bresnan & Kanerva 1989.** Bresnan, Joan and Jonni Kanerva. 1989.
  "Locative Inversion in Chichewa: A Case Study of Factorization in
  Grammar." *Linguistic Inquiry* 20(1): 1–50.
- **Dalrymple 2001.** Dalrymple, Mary. 2001. *Lexical Functional
  Grammar*. Academic Press (Syntax and Semantics 34). Modern
  LFG reference; ch. 14 covers functional uncertainty + LDD.
  Cited for Phase 6.B FU semantics and Phase 6.F inside-out
  designator deferral.
- **Earley 1970.** Earley, Jay. 1970. "An Efficient Context-Free Parsing
  Algorithm." *Communications of the ACM* 13(2): 94–102.
- **Galler & Fischer 1964.** Galler, Bernard A. and Michael J. Fischer. 1964.
  "An Improved Equivalence Algorithm." *Communications of the ACM* 7(5):
  301–303.
- **Kaplan & Bresnan 1982.** Kaplan, Ronald M. and Joan Bresnan. 1982.
  "Lexical-Functional Grammar: A Formal System for Grammatical
  Representation." In Bresnan 1982: 173–281.
- **Kaplan & Maxwell 1988.** Kaplan, Ronald M. and John T. Maxwell.
  1988. "An Algorithm for Functional Uncertainty." *Proceedings of
  COLING-88*. Provides the FSA-based satisfiability algorithm
  underlying Phase 6.B's FU evaluator (`src/tgllfg/fstruct/fu.py`).
- **Kaplan & Zaenen 1989.** Kaplan, Ronald M. and Annie Zaenen.
  1989. "Long-Distance Dependencies, Constituent Structure, and
  Functional Uncertainty." In Mark Baltin and Anthony Kroch (eds.),
  *Alternative Conceptions of Phrase Structure*, University of
  Chicago Press. Reprinted in Mary Dalrymple et al. (eds.) 1995,
  *Formal Issues in Lexical-Functional Grammar*, CSLI Lecture
  Notes. The foundational FU paper; §3 specifies the regex-path
  designators, decidability proofs, and minimality clause that
  Phase 6.B implements. PDF in `data/tgl/references/Kaplan-Zaenen-1989-LSS-CStruct-FU.pdf`
  (gitignored).
- **Knight 1989.** Knight, Kevin. 1989. "Unification: A Multidisciplinary
  Survey." *ACM Computing Surveys* 21(1): 93–124.
- **Koskenniemi 1983.** Koskenniemi, Kimmo. 1983. *Two-Level Morphology: A
  General Computational Model for Word-Form Recognition and
  Production*. University of Helsinki.
- **Kroeger 1993.** Kroeger, Paul. 1993. *Phrase Structure and Grammatical
  Relations in Tagalog*. CSLI Publications.
- **Manueli (TBD).** Cited in `docs/analysis-choices.md` §1 as
  bearing on the OBJ-θ vs OBJ question for DV/IV; full reference to be
  added once the literature review completes.
- **Marantz 1982.** Marantz, Alec. 1982. "Re Reduplication." *Linguistic
  Inquiry* 13(3): 435–482.
- **Mercado (TBD).** Cited in `docs/analysis-choices.md` §1 as
  bearing on the OBJ-θ vs OBJ question for DV/IV; full reference to be
  added once the literature review completes.
- **Ramos 1971.** Ramos, Teresita V. 1971. *Tagalog Dictionary*. University
  of Hawaii Press. (User holds a purchased copy; an electronic copy is
  staged under `data/tgl/references/`, gitignored.)
- **Ramos & Bautista 1986.** Ramos, Teresita V. and Maria Lourdes
  Bautista. 1986. *Handbook of Tagalog Verbs: Inflections, Modes, and
  Aspects*. University of Hawaii Press. (User holds a purchased
  electronic copy under `data/tgl/references/`, gitignored. Cited
  inline in `data/tgl/verbs.yaml` as "R&B" with page numbers.)
- **Robinson 1965.** Robinson, J. A. 1965. "A Machine-Oriented Logic
  Based on the Resolution Principle." *Journal of the ACM* 12(1): 23–41.
- **Schachter & Otanes 1972.** Schachter, Paul and Fe T. Otanes. 1972.
  *Tagalog Reference Grammar*. University of California Press.
- **Tarjan 1975.** Tarjan, Robert E. 1975. "Efficiency of a Good but Not
  Linear Set Union Algorithm." *Journal of the ACM* 22(2): 215–225.
- **Tomita 1986.** Tomita, Masaru. 1986. *Efficient Parsing for Natural
  Language: A Fast Algorithm for Practical Systems*. Kluwer.
- **Wackernagel 1892.** Wackernagel, Jacob. 1892. "Über ein Gesetz der
  indogermanischen Wortstellung." *Indogermanische Forschungen* 1:
  333–436.
