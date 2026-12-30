<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# tgllfg coverage report

**As of 2026-12-30**, after #334. Coverage is the share of sentences that get a parse. Whether the
parse is right was judged for a random sample, and
[measuring-correctness.md](measuring-correctness.md) says how. The last column applies that to all.

| Sentences | All words known | Parsed | Parsed with all words (strict) | First parse right (estimate) |
| --- | --- | --- | --- | --- |
| Audit corpus | 7,114 (98.6%) | 5,783 / 7,217 (80.1%) | 5,775 (80.0%) | about 4,800 (66%) |
| Curated corpus | not counted | 1,456 / 1,461 (99.7%) | not counted | not judged |
| Unseen, everyday | 253 (63.2%) | 204 / 400 (51.0%) | 195 (48.8%) | about 145 (36%) |
| Unseen, news | 16 (8.0%) | 3 / 200 (1.5%) | 2 (1.0%) | 2 (1.0%) |

- **The audit corpus** is harvested from reference works and textbooks, in six waves, with four songs
  and 168 sentences of our own. The parser is developed with it, so its figure says little about
  other text. The target of 80% (Phase 9) applies to it, and was reached with #334.
- **The curated corpus** is written for the project, to exercise each construction that the parser
  claims to handle. The five that don't parse aren't meant to: they are ungrammatical or incomplete.
- **The unseen sentences** were never used for development. See
  [how they were chosen](measuring-correctness.md#unseen-sentences).

[Strict coverage](measuring-correctness.md#strict-coverage) counts only the parses that don't leave
out an unknown word.

## The audit corpus by source

| Source | Wave | All words known | Parsed | Strict, if fewer |
| --- | --- | --- | --- | --- |
| Transcriptions and songs | 1 | 210 (99.5%) | 154 / 211 (73.0%) | |
| Ramos 1971 | 2 | 204 (99.0%) | 194 / 206 (94.2%) | |
| Ramos & Cena 1990 | 2 | 966 (98.5%) | 838 / 981 (85.4%) | 835 |
| Ramos & Goulet, *Intermediate* | 2 | 1,865 (98.1%) | 1,315 / 1,902 (69.1%) | 1,313 |
| Ramos & Goulet, *Conversational* | 3 | 645 (99.5%) | 559 / 648 (86.3%) | |
| Schachter & Otanes 1972 | 3 | 885 (98.1%) | 714 / 902 (79.2%) | |
| Kroeger 1991 | 4 | 215 (100.0%) | 192 / 215 (89.3%) | |
| Zamar 2023 | 5 | 498 (99.6%) | 453 / 500 (90.6%) | 452 |
| Domigpe & Domingo 2012 | 6 | 1,459 (98.3%) | 1,196 / 1,484 (80.6%) | 1,195 |
| Our own (`unattributed-constructions`) | none | 167 (99.4%) | 168 / 168 | 167 |
| All | | 7,114 (98.6%) | 5,783 / 7,217 (80.1%) | 5,775 |

How it got there. The corpus grew too, so the rates before #314 are not of the same sentences:

| When | Parsed |
| --- | --- |
| Phase 8 begins, May 2026 (waves 1 to 3) | 173 / 2,327 (7.4%) |
| Phase 11 ends, 2026-06-04 (waves 1 to 5) | 1,952 / 6,082 (32.1%) |
| [Wave 6](#wave-6-domigpe--domingo-2012) is added, December 2026 | 2,312 / 7,570 (30.5%) |
| Songs, and #282 to #294: names, common constructions and words | 3,312 / 7,659 (43.2%) |
| [#314](#proofreading-waves-2-and-3-314), proofreading | 3,454 / 7,217 (47.9%) |
| [#318](#words-that-audit-waves-2-and-3-lacked-318), missing words | 4,774 / 7,217 (66.1%) |
| [#319](#words-that-audit-waves-1-4-5-and-6-lacked-319), missing words | 5,147 / 7,217 (71.3%) |
| [#330](#clauses-with-gusto-ayaw-and-similar-words-330), *gusto*, *ayaw* and similar words | 5,222 / 7,217 (72.4%) |
| [#332](#subordinate-clauses-and-reported-speech-332), subordinate clauses | 5,605 / 7,217 (77.7%) |
| [#334](#places-and-times-before-the-verb-and-place-words-334), places and times | 5,783 / 7,217 (80.1%) |

**The rest of this document is history**, with the newest entries near the end. Each section gives
the counts of its time. [How to regenerate](#how-to-regenerate) has the commands.

## Phase 6 closure summary

After Phase 6.A–6.J, the parser has transitioned to the canonical
LFG architecture per Kaplan & Zaenen 1989 — graph-constraint
matching at parse time, functional-uncertainty (FU) regex-path
designators on f-graphs, atomic snapshot/rollback unification,
and binding equations for anaphora. All 8 §18.1.2 inventory
items have closed across 6.C–6.I:

| Item | Phase | PR | Merge SHA |
| --- | --- | --- | --- |
| L32 NP-from-N projection of modifier feats | 6.G | #43 | `711aeb4` |
| L33 Floated-Q number agreement | 6.H | #44 | `3349e2f` |
| L47 Long-distance wh-extraction (LDD RC) | 6.D | #40 | `4721fc5` |
| L85+ 5+-conjunct flat NP coord | 6.C + 6.H | #39 + #44 | `9bb2ec3` + `3349e2f` |
| Parser non-conflict category-matcher | 6.C | #39 | `9bb2ec3` |
| L93 Free relative `kung sino` / `kung ano` as DPs | 6.E | #41 | `731ad29` |
| L104 `sarili` anaphora binding | 6.F | #42 | `67ab020` |
| L105 Productive ADV reduplication | 6.I | #45 | `a1469af` |

Per-section coverage on the 1436-sentence corpus below is
unchanged from the pre-Phase-6 baseline — Phase 6 unlocked
new construction classes (cross-clausal RC, dual-Q agreement,
free relatives, sarili binding) tested in standalone test
files (`tests/tgllfg/test_phase6_*.py`); the coverage corpus
itself was not extended in Phase 6.

## Phase 7a closure summary

Phase 7a (2026-05-14, 11 sub-PRs 7a.A–7a.K) closed the entire
§18.1.1 deferral inventory — the original plan-§18 v1-out-of-scope
list. Two new feats landed (`ASPECT_TYPE=JUST_FINISHED`,
`REGISTER=COLLOQUIAL`); two new affix classes (`magsi`,
`magpa_an`); seven §18.1.1 items resolved with grammar/lex work and
three reclassified to §18.1.3 (rare or non-attested in modern
Tagalog). +132 fast tests over the Phase 6.J baseline. Phase 6.C
C3f cross-case kahit-PRON xfail flipped to passing in 7a.

Detail per item lives inline in the per-section breakdown below —
the §18.1.1 closures expand `mga`-NP-internal-plural, magsi/magpa-an
AV-distributive, katatapos raising, wh-ADV linker-fronting, modal-rule
variants, kahit-X no-`ay` colloquial, and kahit-X in non-NOM slots.

## Phase 8 closure summary — audit-driven construction sweep

Phase 8 (2026-05-15 to 2026-05-19, ~24 sub-PRs) shifted focus from
the closed §18 inventory to gaps surfaced by the **Wave 1+2+3
audit harvest** — sentences from licensed reference works that the
parser failed on. The audit's no-OOV failure pile (sentences with
no out-of-vocabulary tokens, i.e. pure grammar/feat blockers) is
the highest-signal target. Phase 8 walked it in three parallel
tracks:

- **Construction-class sub-PRs** (8.C / 8.D / 8.E / 8.F / 8.G /
  8.H / 8.I / 8.L / 8.M / 8.O / 8.R / 8.S / 8.T / 8.U / 8.V /
  8.X / 8.Y / 8.Z) — each closes a named construction:
  `pinaka-` superlative on N+ADJ, comma-fronted topic NP,
  `mga` with DEM PRON, existential `may` with V-headed
  nominalized OBJ, `bago` ADJ, AV-CAUS-INDIRECT flat 3-arg,
  `naka-` aptative, the `kasing-` comparative family, `nang`
  temporal "when", AV-CAUS reporting verb with na-S OBJ, `alas`
  clock-time, DAT-PRON possessive-pivot cleft, `kundi`-introduced
  phrasal correction, `parang` similative, `Ni X ay hindi Y`
  focus-negation, DEM-pivot predicational, ay-inverted N-pivot
  equational, ang-pivot equational.
- **Lex sweeps** (8.A Wave 1 / 8.N Wave 2 / 8.W R&G Conv) —
  bulk-import audit-surfaced lex from each wave's harvest pool.
- **Engineering / extractor fixes** (8.Q clitic-glue probe
  artifact, 8.B R&B 1986 verb-base sweep with `pag_an` paradigm
  cell).

Naturalistic baseline: 7.4% → ~16.8% across Phase 8 (post-9.W
seeded baseline was 391/2327 = 16.80%). Per-construction detail
lives in `docs/analysis-choices.md` Phase 8 section.

## Phase 9 — Naturalistic-tier audit closures

Phase 9 (2026-05-19 onward; in flight) targets the **≥80%
naturalistic-tier parse rate** as the closing milestone. Work is
bucketed B1 (lex sweep) → B2 (extractor cleanup) → B3 (block-class
construction) → B4 (long-sentence diagnostic + closure) → B5
(per-chapter cluster: PANAHON 24-row) → B6 (Kroeger harvest +
regression fixture).

### Cumulative naturalistic-tier trajectory

| Phase milestone | Seeded parse rate | Δ abs | Δ pp |
| --- | ---: | ---: | ---: |
| Phase 8 entry (no audit cleanup) | 173 / 2327 = 7.4% | — | — |
| Post-9.W (B1–B3 + cluster B) | 391 / 2327 = 16.80% | +218 | +9.40 |
| Post-9.X.pre-1 (B1 lex sweep, +525 entries) | 524 / 2327 = 22.52% | +133 | +5.72 |
| Post-9.X.pre-2 (+74 proper names + EN loans) | 574 / 2327 = 24.67% | +50 | +2.15 |
| Post-9.X.pre-3 (~70 OCR fixes at-source) | 589 / 2327 = 25.31% | +15 | +0.64 |
| Post-9.X.pre-4 (paradigm-cell engineering) | 633 / 2327 = 27.20% | +44 | +1.89 |
| Post-9.X (PANAHON 33/41 drive) | ~644 / 2327 ≈ 27.7% | +11 | +0.47 |

Wave 1 PANAHON closed 13/41 → 33/41 (80.5%) in the 9.X drive;
overall Wave 1 rose 54% → 63.4%.

### Wave 1 pilot baseline (historical, 2026-05-14)

The original audit pilot ran on the 118-sentence rg81-excerpts
transcriptions (Ramos & Goulet 1981 *Intermediate Tagalog* — four
chapters: ANG MANOK, ANG PAG-AARAL NG ISANG WIKA, PANAHON, ANG
PAMILYA). Pilot snapshot at parser commit pre-Phase-8:

| Bucket | Count | Share |
| --- | ---: | ---: |
| zero-parse-fragment | 75 | 63.6% |
| zero-parse-no-fragment | 22 | 18.6% |
| parse-success-1 | 19 | 16.1% |
| parse-success-N | 2 | 1.7% |

R&B 1986 verb-base extraction: 194 entries; 170 in lex (87.6%
coverage), 24 missing. The 24-missing list drove Phase 8.B
verb-base sweep + `pag_an` paradigm-cell follow-up.

Wave 1 (rg81-excerpts) sources are referenced by the audit-driven
test docstrings (`test_phase8a_wave1_lex.py`,
`test_phase8b_rb_verb_bases.py`, `test_phase8c_pinaka_n_adj.py`,
`test_phase8n_wave2_lex.py`, `test_phase8x_dem_pron_pivot.py`) —
those docstring pointers refer back to this section for the audit
identity (§§4–5 of the original pilot doc; §§ numbering retired
2026-05-22 when this consolidation landed).

### Cross-wave snapshot detail (post-Phase-9.X.pre-4 baseline)

The 27.20% snapshot decomposes per wave:

| Wave | Clean | Total | Rate |
| --- | ---: | ---: | ---: |
| Wave 1 — rg81 transcriptions (pre-9.X) | 45 | 118 | 38.1% |
| Wave 2 — RC 1990 | 95 | 500 | 19.0% |
| Wave 2 — Ramos 1971 | 65 | 209 | 31.1% |
| Wave 2 — R&G Intermediate | 90 | 500 | 18.0% |
| Wave 3 — S&O 1972 | 117 | 500 | 23.4% |
| Wave 3 — R&G Conversational | 221 | 500 | 44.2% |
| **Cumulative** | **633** | **2327** | **27.20%** |

Cumulative bucket distribution (zero-parse + parse-success + edge
cases) and a diagnostic-kind histogram of zero-parse rows are
emitted by `scripts/harvest_exemplars.py xwave-report` —
regenerate after each sub-PR closes.

### Phase 9.X pre-1 lex sweep (B1 reopen, ~525 entries)

2026-05-17 → 2026-05-18, 29 commits, PR #110. The pre-1 sweep
was originally scoped as a small lex add (~6 single-OOV closures
flagged by 9.U diagnostic) and grew substantially as the audit
OOV pool revealed a broader common-Tagalog inventory gap. Final:
~245 NOUN + ~115 VERB + ~30 ADJ + ~17 PART/ADV entries plus
two engineering changes (c19 harvester per-item SIGALRM timeout,
c21 orth-variants migration to `feats: {LEMMA: X}` sole canonical).
Yield 0.25 sents/entry; largest single-PR seeded gain in Phase 9.

### Phase 9.X pre-2 proper-name + EN-loan sweep (+74 entries)

2026-05-18, 3 lex commits, PR #111. 66 PERSON entries (63
gender-tagged given names + 3 surnames), 4 PLACE entries (baguio,
hawaii, honolulu, rizal — PLACE inventory 3 → 7), 4 ENGLISH
code-switch NOUNs (tour, movies, interview, announcer). Per-entry
yield 0.68 sents/entry — proper names sit in dense audit sentences
(`si <Name>` / `ni <Name>` pivots in nearly every R&C / R&G-Conv
dialog turn). R&C 1990 +18 and R&G Conv +19 carry +37 of the +50
gain.

### Phase 9.X pre-3 OCR-source cleanup (~70 fixes, no lex change)

2026-05-18, 1 doc commit, PR #112. ~70 OCR errors fixed at-source
in the gitignored `data/tgl/references/*.txt` files (not in lex —
per `feedback_ocr_eyeball_pdf` convention). Categories: letter
substitution (`l↔i`, `rn↔m`, `0↔6`, `c↔e`, `iii↔ili`, `rv↔nd`,
`nv↔m`, `B↔D`), word-merge (`bibilhinko`→`bibilhin ko`,
`Dukasay`→`Bukas ay` x4, `mgabata`→`mga bata` x5), digit-cluster
garbage (`rn11ngga`→`mangga`, `eagkain`→`pagkain`), 10
user-PDF-verified medium-confidence cases. S&O 1972 carries +9 of
+15 gain (OCR-dirtiest corpus). Brace-alternative extractor
extension parked.

### Phase 9.X pre-4 paradigm-cell engineering (+8 cells, +3 affix classes)

2026-05-19, 8 commits, PR #113. New SOC bare cells
(IV/DV/OV CTPL SOC) close `itapon`/`ituro`/`hugasan`. New
`a_deletion` sandhi flag (third per-root sandhi variant alongside
`high_vowel_deletion`) closes `gawin`/`gagawin`. M-initial `-in-`
infix bug fix (engine fix in `infix_after_first_consonant`) closes
`minamahal` + 9 other m-initial paradigm cells. `ma_adj` plural
CV-redup adjective cell closes `maliliit` + 63 other ma_adj-class
plurals. Three new per-root opt-in affix classes: `paki` (polite
request — `pakiabot`/`pakisara`/etc.), `ma_soc` (bare ma-
hortative — `mauna`), `pag_gerund` (VERB→NOUN POS-flip
nominalization — `pagdating`/`pag-aaral`/`pagtatanim`/etc.).
Engine extension: VERB→NOUN POS-flip routing in
`_index_paradigm_via_base_pos` (mirrors Phase 8.C's NOUN→ADJ
mechanism). Ramos 1971 +12 largest single-wave (dictionary-style
dense paradigm forms).

Three named pre-1 OOV-probe pin chain items deferred from pre-4
(stem-alternation cases needing irregular-form mechanism on
`Root`): `kunin` (`kuha` h→n alternation), `hiwain` (`hiwa`
no-h-epenthesis variant), `naging` (irregular PFV of `maging`).
Issue #272 later closed `kunin` and `hiwain`.

Cumulative pre-1..pre-4: +242 abs / +10.40pp (391 → 633).

### Phase 9.U long-sentence diagnostic (B4 entry, no grammar changes)

2026-05-17, diagnostic-only sub-PR. Categorized the 9–12-word
audit-failure pile (200 sentences, 96.2% failure rate vs 84.1%
corpus-wide) into root-cause clusters. Of 12 NO-OOV failures:

- **Cluster B** (5 sents) — fronted topic + COMMA/ay + main S →
  closure target 9.V (3 rule shapes: COMMA-linked SubordClause,
  fronted-NP/PP topic, fronted-ADV ay-pattern).
- **Cluster E** (1 sent) — SAY-class V + na-S OBJ
  (`Nagpasabi … na hindi …`) → closure target 9.W.
- **Cluster A/H** (3 sents incl. 1 duplicate) — compound time
  NP / pag-temporal subord → closure target 9.W.
- **Cluster G** (1 sent) — PANAHON `'y` clitic-merger
  (`Mangyari'y …`) → closure target 9.X.
- **Defer** (3 sents) — 3-conj `N , N at N` coord, parenthetical
  disambiguators, embedded quotes → Phase 9.Z fixture.

WITH-OOV pile (188 sents) median 3 OOVs/sent; characterization
fed into 9.X.pre-1 scoping.

### Phase 9.X PANAHON drive (B5, 56 commits, PR #114)

2026-05-19 → 2026-05-22, branch `feature/phase-9x-panahon-zero-oovs`.
PANAHON chapter (Wave 1 rg81-excerpts) closed 13/41 → **33/41
(80.5%)**; Wave 1 overall 67/123 → 78/123 (63.4%). 56 commits;
diff +3799 / -189 across 46 files; tests 7110 → 8811 passing.

Key infrastructure landed:

- **IMPERSONAL feat** for weather verbs (`ulan`) — synth PRO
  SUBJ; BINARY_FEATS 61 → 62.
- **chart_state_cap** (Earley state-count limit) closes forest-cap
  pin (task #254).
- **forest_size_cap** via `max_candidates` / `max_tree_iterations`
  — colon-list cost fix.
- **AV_ABSOL synth-injection for BASE-listed verbs** in
  `lookup_lexicon` — admits OV-INTR variant alongside BASE entries
  when AV_ABSOL=true.
- **LMT PRED type defensive guard** (`lmt/legacy.py`) — fixes
  `FStructure.split` crash on wave3-rg-conv sent-560 OCR-noise
  input; unblocks cross-wave audit.
- **mang-paradigm vowel-initial sandhi** —
  `nasal_substitute` prepends `ng` for vowel-initial bases (closes
  `mangitlog` / `nangitlog` / `mangingitlog` class).

8 remaining unclosed PANAHON sentences split into Tier 1
(forest-depth / colon-list — sent-2/3/9/39) and Tier 2 (multi-piece
chart-disambiguation parallel to c46 kaya+RC+na family —
sent-10/28/36/41).

### Phase 9.V / 9.W Cluster B + E + A/H closures (B4)

9.V (PR #108) closed Cluster B (sentence-initial fronted topic,
COMMA/ay-mediated, plus main S) — +8 abs. 9.W (PR #109) closed
Cluster E (SAY-class inner-clitic) plus 2 ANG MANOK pag-N with
time-NP-AdvP and 1 ANG MANOK compound TIME-AdvP — +12 abs.
Combined +20 abs on the 9-12 token NO-OOV failure cluster
identified by 9.U.

### Phase 9.X.post-1 stopwords coverage (post-PANAHON follow-on)

External probe: stopwords-iso/stopwords-tl (147 high-frequency
function/discourse forms, MIT-licensed). Pipeline-level coverage
**123/147 (83.7%) → 145/147 (98.6%)** with the remaining 2
excluded (`am` = English contamination in upstream source;
`napaka` = bare intensifier prefix with no audit-corpus
evidence for standalone usage). 23 closures: 10 content-lemma
lex adds + 5 discrete VERB-surface lex + 1 pag_gerund opt-in
(`paggawa`) + 4 directional closures via new `pa_direct` /
`i_loc` paradigm cells (ADJ→ADV `pababa`/`pataas`; ADJ→NOUN
`ibaba`/`itaas`) + 1 verb-sense `i_oblig` on `taas` for the
toasting idiom `Itaas mo!` (JP `kanpai` / ZH `gānbēi` analog).

Wave-1 regression: discrete `naging` VERB[COPULA,PFV] entry
shadowed UNK→synth-VERB fallback for `Naging tamad ito.`
(ANG MANOK sent-41), reducing wave 1 by -1; closed by
9.X.post-2 with new `S → V[COPULA] N/ADJ[PREDICATIVE]
NP[CASE=NOM]` rules + `COPULA` BINARY_FEATS entry (62 → 63).

### Phase 9.X.post-3 ANG MANOK wave-1 closure drive

12-commit follow-on closing 10 of the 11 open ANG MANOK
exemplars. Wave 1: **78/123 → 88/123 (+10, 0 regressions)**;
ANG MANOK specifically: 40/51 → 50/51. Closures: sent-19/28
(`kakanin` discrete OV-CTPL); sent-21 (impersonal ADJ-pred
with time ADV); sent-25 (`may + V + PRON + linker + N`
HAVE-with-RC); sent-34 (bare-Q NP[CASE=GEN] coercion);
sent-35 (`tasa` MEASURE opt-in); sent-38 (`arawaraw`
distributive-FREQ ADV joined-form); sent-43 (DEM-NOM
SUBJ-leading rule); sent-50/51 (wala + RC, and wala-with-nang-
plus-V[AV] HAVE-with-RC variants). Sent-29 deferred —
`Pinakain niya ang manok ng isang tasang palay.` exceeds
default `max_tree_iterations=5000` budget; cap raise to
10000 closes it but regresses PANAHON sent-16 (7.66s →
14.81s exceeds 10s audit per-item timeout). 3 forest-density
guards on the CARDINAL+MEASURE+N pattern (MEASURE/MEASURE_HEAD
propagation; possessive-N negation guard) reduce but don't
eliminate the over-generation. Per-commit wave-1-audit-diff
workflow per `[[feedback_wave1_audit_before_pr]]` validated
end-to-end.

### Phase 9.Y Kroeger 1991 dissertation harvest (B6)

Sixth corpus source, first native-PDF (non-OCR) input. PK91 =
Paul Kroeger's 1991 Stanford PhD dissertation
`PK91-Thesis-Revised.pdf` (234 pages, ~210 numbered example
blocks). Extractor at `scripts/harvest_exemplars.py`
(`extract_kroeger1991` + 4 helpers) handles LFG-standard
glossing: `(N)`/`(N) a.` block + sub-label detection;
`=`-clitic boundary; inter-alphabetic `-` morpheme boundary;
`-Ø`/`Ø` zero-morpheme; `[...]` constituent brackets;
`__nom`/`__gen`/`__dat` ch. 7 gap markers (rejected); leading
`(*)`/`(?)` ungram markers; `i`/`j`/`k` LFG binding subscripts
(two-tier strip via closed pronoun set anchoring detection plus
closed proper-name set Juan/Maria/Rosa).

**Wave 4 baseline** (full audit 2026-05-24): **44/201 (21.89%)**
— 28 parse-success-1 + 16 parse-success-N + 18
zero-parse-no-fragment + 139 zero-parse-fragment. Lower than
wave 1+2+3 cumulative (~31%) as expected: PK91 dissertation
prose probes constructions the existing audit corpora don't
exercise. 69.2% zero-parse-fragment share characterizes the
Phase-10-targeted failure pile.

9.Y.post-1 added 4 cleanup rules (mid-sentence parenthetical,
`=g` linker fold, medial-period split, two-variant parenthetical
emit) + a PK91-relaxed Tagalog-shape check; wave 4 grew 201 →
**216 (+15)**.

### Phase 9.Z naturalistic-tier regression fixture (B6)

`scripts/generate_audit_regression_fixture.py` reads per-wave
`parse-results.jsonl`, samples 51 parse-success closures
proportionally across 4 waves / 7 sources (each ≥1 sample),
emits checked-in `tests/tgllfg/data/audit_regression_fixture.yaml`
along with a regression test that asserts each entry parses with
≥ `expected_parses_ge` trees. Protects all audit closures from
silent regression during Phase 10+ work. Generator is
idempotent (fixed seed=42 + deterministic sort) — re-run after
Wave 5+ audits land or after major construction-class PRs that
change the audit-closure pile shape.

### Phase 9 final closing snapshot

**Cross-wave cumulative** (wave 1+2+3+4, post-9.Y full audit
2026-05-24): **783 / 2533 (30.91%)**. Wave 1+2+3 only
(like-for-like comparison with pre-Phase-9 baselines):
**739 / 2332 (31.69%)**. Phase 9 net gain: ~11% → ~31% (3×
improvement) on wave 1+2+3.

Per-wave breakdown:

| Wave | Source | Closures / Sample | % |
| --- | --- | --- | --- |
| 1 | rg81 transcriptions | 88 / 123 | 71.5% |
| 2 | RC 1990 | 108 / 500 | 21.6% |
| 2 | RG Intermediate | 110 / 500 | 22.0% |
| 2 | Ramos 1971 | 73 / 209 | 34.9% |
| 3 | S&O 1972 | 124 / 500 | 24.8% |
| 3 | RG Conversational | 236 / 500 | 47.2% |
| 4 | Kroeger 1991 | 44 / 201 | 21.9% |

≥80% target not met (current 30.91% leaves the largest gap on
the heavily-OCR'd reference grammars). Phase 10 is scoped to
target the redup + forest-density + construction-class
failure-pile pathways identified by Phase 9's diagnostic work.

### Reproduction

Regenerate the naturalistic-tier xwave snapshot from current
parse-results JSONL (no re-parse needed):

```bash
hatch run python scripts/harvest_exemplars.py xwave-report
```

Re-parse the full 3031-sentence corpus (Waves 1-5; ≈12 min wall
on a parsed machine):

```bash
hatch run python scripts/harvest_exemplars.py parse
```

Output JSONL lives at `data/tgl/exemplars/wave*-parse-results.jsonl`
(gitignored). OOV ranking at `data/tgl/exemplars/oov-frequency.tsv`.

## Phase 10 — Reduplication taxonomy + forest-density engineering

Phase 10 plan-of-record at `.claude/plans/tgllfg-phase-10.md`.
Three buckets: R (reduplication taxonomy, 10.A–10.H), F
(forest-density chart engineering, 10.I–10.K), U (FU extensions
from §18.1.3, optional 10.L–10.N). Closes the construction-class
half of the Phase 9 deferral pile while leaving OCR-degraded
reference grammars and PK91 dissertation prose for Phase 11+
extractor work.

### Phase 10.A TIME-N → FREQ-ADV bare X-X productive cell

Productizes the previously-static `arawaraw` (Phase 9.X.post-3)
and `tauntaon` particles via a new `time_redup_freq` paradigm
cell (`base_pos: NOUN, pos: ADV`, single `redup_root` op,
`lemma_redup_hyphen: true` opt-in). Four TIME-N roots opt in:
`araw`, `gabi`, `oras`, `taon` (the last via the new
`redup_o_raise` per-root sandhi flag for first-copy /o/→/u/
raising — `taon` → `taun-taon`). New `FREQ_VALUE=DISTRIBUTIVE`
value distinguishes the "every X" semantics from existing
OCCASIONAL / HABITUAL / HIGH / SOMETIMES values; flows through
the Phase 5f S-rule `S → S AdvP[FREQUENCY]` unchanged.

Wave-1 audit diff: **88/123 → 88/123 (0 closures, 0
regressions)** — infrastructure sub-PR validates the productive
path covers the two existing wave-1 closures (ANG MANOK sent-38,
PANAHON sent-21) without regression while unlocking productive
derivation for the broader TIME-N inventory. Adding any new
TIME-N opt-in is now a one-line YAML edit; the next four
plausible adds (`umaga`, `hapon`, `linggo`, `buwan`) are
reference-attested in S&O 1972 §40.7 + R&G Conv but absent from
the current audit corpus — held back per `[[feedback_audit_
before_scheduling]]`.

Engineering scaffolding: new `ParadigmCell.lemma_redup_hyphen`
field (analyzer extends `_index_paradigm_via_base_pos` to mirror
`_index_particle_paradigms`'s hyphenated-LEMMA behavior on opt-
in); new `redup_o_raise` per-root sandhi flag (extends the
existing /o/→/u/ raising rule from suffix-attachment time to
the first copy of a `redup_root` op); `_raise_final_o` →
`raise_final_o` public rename. Existing `redup_intens_adj`
(ADJ→ADJ) keeps its `lemma == root.citation` convention (no
opt-in); existing wh-PRON redup keeps `anoano` / `sinosino`
unraised (canonical-form audit deferred — S&O lists `anu-ano` /
`sinu-sino`).

### Phase 10.B PLACE-N → distributive-LOC ADV productive cell

Sibling of 10.A on the morphological side: new
`place_redup_distr` paradigm cell (same shape — `base_pos:
NOUN, pos: ADV`, single `redup_root` op, `lemma_redup_hyphen:
true`). Five PLACE-N roots opt in: `bahay` ("house"), `pinto`
("door"), `bayan` ("town"), `bundok` ("mountain"), `bukid`
("field/countryside"). Generates `bahay-bahay` "house to house",
`pinto-pinto` "door to door", etc. with `ADV_TYPE=LOCATION`.

Wave-1 audit diff: **88/123 → 88/123 (0/0)** — no audit
attestations for any PLACE-N redup surface across all four
waves. Reference grounding: the Phase 10 external-reviewer's
100-form reduplication typology (archived in
`[[project_phase10_a_progress]]`) explicitly attests the five
opt-ins as productive distributive locatives; S&O 1972 / Ramos
1971 / R&G transcriptions don't enumerate the pattern but
treat it as productive with semantic restrictions rather than
a closed lexical class. Per the reviewer's caveat "many roots
would sound odd without contextual motivation", the cell stays
per-root opt-in (not blanket SEM_CLASS=LOCATION wholesale).

Cross-cutting feats introduced + retrofitted: new enum feats
`REDUP=FULL` + `REDUP_SEM=DISTR|FREQ|ITER|ATTEN|INTENS` (the
plan-of-record's morphological discriminators, per reviewer
recommendation). Stamped by both 10.B's `place_redup_distr`
(`REDUP_SEM=DISTR`) and retrofitted onto 10.A's
`time_redup_freq` (`REDUP_SEM=FREQ`). Both share `REDUP=FULL`;
`REDUP_SEM` is the morphology-semantic discriminator orthogonal
to syntactic `ADV_TYPE`. Existing `redup_intens_adj`
(ADJ→ADJ) is NOT yet retrofitted — deferred to Phase 10.E as
part of the ADJ attenuative/intensive family work.

**Scope limit (morphology-only)**: no clause-final
`S → S AdvP[LOCATION]` grammar rule. Per discourse.py §5f-C5
closing comment + Phase 9.W Cluster A/H precedent, clause-final
LOCATION / MANNER AdvPs remain in the Wackernagel-interaction
deferral block. The reviewer endorsed keeping productive redup
machinery in morphology rather than CFG syntax. Grammar-side
attachment is a Phase 10.B follow-on (10.B.post-N or Phase 11+)
gated on audit pressure.

### Phase 10.C NUM → distributive-count ADV productive cell

Third sibling (after 10.A TIME-N + 10.B PLACE-N): new
`num_redup_distr` paradigm cell derives distributive-count
adverbials ("X at a time / one by one") from the cardinal-NUM
roots. All ten cardinals 1-10 opt in (`isa` → `isa-isa` "one
by one", `dalawa` → `dalawa-dalawa` "two at a time", ...,
`sampu` → `sampu-sampu` "by tens") — distributive count is
productive across the full series per S&O 1972 §4 + the
external-reviewer typology.

Routing detail: the cardinals are NUM *roots* in
`data/tgl/numerals.yaml` (the paradigm-engine inputs; bare-NUM
analyses come from the separate `particles.yaml` entries), so
the cell fires via `_index_paradigm_via_base_pos` — the same
NUM-root indexer that drives the existing `tig_distrib`
(`tigisa` "one each") and `approx_redup` (`iisa` "about one")
cells — and POS-flips NUM→ADV into the particles index.
`lemma_redup_hyphen: true` gives the hyphenated LEMMA.

Feats: `ADV_TYPE=MANNER`, `DISTRIB=true` (same binary feat
`tig_distrib` sets), `REDUP=FULL` + `REDUP_SEM=DISTR` (shared
with 10.B). `CARDINAL=false` overrides the inherited NUM-root
`CARDINAL=true` (the derived form is categorially an adverb,
not a cardinal — it must not feed the cardinal-NP-modifier
rule); `CARDINAL_VALUE` is retained for the "by Xs" reading.
No `redup_o_raise` — `tatlo-tatlo` (not `tatlu-tatlo`) per the
reviewer typology.

Wave-1 audit diff: **88/123 → 88/123 (0/0)** — no NUM-redup
attestations in any wave. Morphology-only like 10.B: no
clause-final `S → S AdvP[MANNER]` / `nang` + distributive-ADV
rule (MANNER AdvPs share the LOCATION deferral block).

### Phase 10.D CARD quantitative X-X (card_redup unification + milyon)

Fourth R-bucket sibling, and a consolidation of the pre-10.A
`card_redup` cell (Phase 5n.C.3) into the newer productive redup
approach. Three parts:

Op unification — `card_redup` migrated from the bespoke
`full_redup` op (which always raised the first-copy /o/) onto the
shared `redup_root` op. First-copy /o/→/u/ raising is now the
per-root `redup_o_raise` sandhi flag (the same machinery 10.A
uses for `taon` → `taun-taon`) rather than baked into the op.
Since `card_redup` was `full_redup`'s sole user, the
`full_redup` op and `sandhi.full_reduplicate` (plus their 3 unit
tests) were removed as dead code. Surfaces for `daan`/`libo` are
byte-identical to the pre-10.D output.

milyon coverage — new `milyon` "million" NOUN root
(COLL_VALUE=MILLIONS) joins `daan`/`libo` in the card_redup
series, completing the reviewer typology's daan-daan /
libo-libo / milyon-milyon. As a Spanish loan with a closed final
syllable /-on/, `milyon` does NOT take first-copy raising
(`milyon` → `milyonmilyon`, not `*milyunmilyon`) — it simply
opts out of `redup_o_raise`, which the unified op makes the
default. This is the payoff of the op unification: the no-raise
case is free (no flag) instead of needing a special op variant.

Cross-cutting feats — `REDUP=FULL` + `REDUP_SEM=QUANT`
(quantitative large-number redup, distinct from the DISTR/FREQ
siblings) added to the cell; `REDUP_SEM=QUANT` registered in the
feats-audit enum. No `lemma_redup_hyphen`: `card_redup` is
NOUN→NOUN (no POS-flip), so per the convention that only
POS-flip redup cells hyphenate (cf. `redup_intens_adj`), the
LEMMA stays the bare root (`libo`/`daan`/`milyon`), which also
keeps `MEASURE_HEAD` clean.

The `card_redup` affix_class stays load-bearing — it's the
per-root opt-in gate selecting the three collective-numeral
NOUNs; it can't merge with `time_redup_freq`/`place_redup_distr`
(different root-set → different output). What the redup family
now shares is the op (`redup_root`) and the raising mechanism
(`redup_o_raise`), not the affix_class.

Wave-1 audit diff: **88/123 → 88/123 (0/0)** — the migration is
surface-preserving (daan/libo unchanged; milyon is new and
audit-absent). S&O 1972 §6 attests `daan-daan` / `libu-libo`
(+ linker `libu-libong tao`); `libu-libo` appears 3× in the
existing audit corpus, already closed via the unchanged
`libulibo` surface.

### Phase 10.D.post-1 angaw (native primary "millions")

A canonical-completeness follow-on to 10.D: S&O 1972 **p.224** lists
`daan-daan` / `libu-libo` / `angaw-angaw` as the common
indefinite-large-number reduplications and adds that the loan
`milyon-milyon` "also occurs, but is less common than the forms listed
above." 10.D had shipped only the loan `milyon`, so the native primary
`angaw` was missing — a `dont-pin-canonical-by-absence` gap (10.D chose
`milyon` to illustrate the loan-vs-native `redup_o_raise` contrast).

Adds the native `angaw` "million" NOUN (`COLL_VALUE=MILLIONS`,
`affix_class: [card_redup]`, no `loan` field) → `angawangaw`. It ends in
the glide `-aw` (no stem /o/), so like `daan` it has nothing to raise
(no `redup_o_raise`); `milyon`'s comment is reworded to flag it as the
less-common loan alternative. The card_redup family is now
daan / libo / angaw / milyon.

Audit-absent (S&O-attested completeness, not an audit-closer):
**0 closures, 0 regressions**; wave-1 88/123 unchanged. Tests:
`test_phase10_d_card_quantitative` (+5 → 20).

### Phase 10.E.1 ang-exclamative + bare-ADJ X-X redup

Opens the redup intensive/attenuative family (the ADJ side of the
R bucket) — a morphology cell, a grammar construction, and a
retrofit.

`adj_redup` cell — new `base_pos: ADJ` cell (`redup_root` op) for
bare adjectival full reduplication: `ganda → gandaganda`,
`payat → payatpayat`, `puti → putiputi`. Per the informant ruling
(2026-05-25; recorded in `docs/analysis-choices.md`), bare X-X is
**root-dependent** in degree — moderate for scalar qualities
(`puti-puti` "whitish"), intensive/resultative for damage-state
roots (`sira-sira` "all busted up") — so the cell sets only
`REDUP=FULL` and leaves `REDUP_SEM` **underspecified**; the
construction or root class fixes it. Per-root opt-in on the
gradable scalars ganda / payat / puti / init / pula (audit-attested
ganda + payat plus reference scalars). A new
`_ADDITIVE_ADJ_AFFIX_CLASSES` set in the analyzer keeps a simple
adjective's bare surface (`pula` / `puti`) indexed alongside its
reduplication — `adj_redup` is additive, unlike the prefix-deriving
`ma_adj` / `naka_resultative` whose bare root is not itself an
adjective.

ang-exclamative — the Schachter & Otanes 1972 §4 exclamatory
construction `Ang ganda-ganda mo!` "you're so beautiful!" (rg-int
sent-1068/1069), `Bakit ang payat-payat mo?` "why are you so
thin?" (sent-655/656). A new S-rule family `Ang + [quality head] +
NP[CASE=GEN]`-possessor projecting `PRED='ADJ <SUBJ>'` (the
possessor is the SUBJ) + `EXCLAM=true`. Three head variants:
`ADJ[REDUP=FULL]` — the redup forms, where the `Ang X-X!` frame
forces `REDUP_SEM=INTENS` (informant: the exclamative pulls bare
redup to high degree regardless of the root's elsewhere-moderate
reading); `ADJ[PREDICATIVE]` — simple adjectives (`Ang puti mo!`);
and `QualityN` — a `QualityN → N` wrapper gating
`SEM_CLASS=QUALITY` for the abstract-quality NOUN heads `ganda` /
`payat` (`Ang ganda mo!`). The possessor `NP[CASE=GEN]` subsumes
the clitic GEN-PRON `mo` (existing PRON-GEN shell) and `ni`/`ng`-
phrases. A new clitic-placement detector
`_is_post_ang_quality_pron` keeps the GEN-PRON possessor in situ
(not Wackernagel-hoisted) for the ADJ-headed cases, mirroring the
existing `_is_post_noun_pron` for the NOUN-headed case. New binary
feat `EXCLAM` (BINARY_FEATS 63 → 64).

The `QualityN` wrapper is required because a bare
`N[SEM_CLASS=QUALITY]` daughter can't gate: nouns scan as category
`NOUN` and reach the phrase-level `N` only via the `N → NOUN`
projection, whose category pattern carries no lexical `SEM_CLASS`
(that feature lives in the f-structure, not the c-structure
pattern). The wrapper's constraining equation
`(↓1 SEM_CLASS) =c 'QUALITY'` checks the f-structure instead — the
same idiom as the Phase 5m `TimeAdv` wrapper. This silent-gating
footgun — and the existing dead `N[SEM_CLASS=TIME]` /
`N[WH]` rules it implies — is scheduled for a dedicated
grammar-compiler lint sub-PR (10.F).

`redup_intens_adj` retrofit — the pre-existing ma-X-X cell
(`magandaganda` "rather beautiful") gains `REDUP=FULL` +
`REDUP_SEM=ATTEN` (moderate; the informant classes `ma-X-X` as
"fairly/tolerably X", overlapping but not synonymous with
`medyo` + adj). The legacy `INTENS=MILD` is retained. True
intensification is the linker form (`mabait na mabait`,
Phase 10.E.2).

Closes 4 rg-intermediate `ang`-exclamative exemplars
(sent-655/656/1068/1069), all in wave 2. Wave-1 audit diff:
**88/123 → 88/123 (0/0)** — the closures are wave-2, and the
global clitic-placement + ADJ-indexer changes introduce no wave-1
regression. Tests: `test_phase10_e1_ang_exclamative` (24).

### Phase 10.F grammar-compiler dead-bracket lint + dead-rule repair

An engineering interlude (surfaced by 10.E.1): a category-bracket
gating footgun, its compile-time guard, and the dead rules it found.

The footgun — a rule daughter `Cat[feat=val]` whose `Cat` is a
*derived non-terminal* (reached via a unary projection like
`N → NOUN`) silently never matches when it gates on a lexical-only
feat. The Earley matcher (`cfg/compile.py` `matches`) requires
category equality plus the bracketed feats present on the candidate's
*c-structure category pattern*, but the derived `N` carries no lexical
`SEM_CLASS` / `Q_TYPE` (those live in the f-structure). Such a rule
compiles cleanly and runs but never fires — no error. (Verbs are
immune: the `VERB→V` alias makes `V` the lexical category; nouns can't
be aliased because `N` is a recursive projection — `N → NOUN` would go
cyclic.)

The lint — `find_unsatisfiable_brackets(rules, lexical_categories)`
flags any daughter `Cat[feat]` where `Cat` is neither a lexical
preterminal category nor a category whose rule-LHS supplies the feat.
`compile_grammar` gains an optional `lexical_categories` param that
runs the lint and raises; the build-time guard is
`tests/tgllfg/test_phase10_f_bracket_lint.py`, which derives the
lexical-category set from the loaded lexicon (POS tags after
`_POS_ALIASES`) and asserts zero dead brackets.

Two dead rules repaired — each had a redundant dead bracket alongside
an already-correct constraining equation, so the fix drops the bracket
to the bare category:

- `N[SEM_CLASS=TIME]` → `N` (subordination.py, the Phase 9.W
  pag-N[TIME]-na SubordClause) — gated by the existing
  `(↓2 SEM_CLASS) =c 'TIME'`.
- `S[Q_TYPE=YES_NO]` → `S` (control.py, the ba-reported yes/no-Q
  indirect complement) — gated by the existing `(↓2 Q_TYPE) =c
  'YES_NO'`, mirroring the sibling declarative rule. (The originally
  suspected `N[WH]` was a false alarm — those are `PRON[WH]`, and
  `PRON` is a lexical category.)

Repairing `S[Q_TYPE=YES_NO]` exposed a second issue: the embedded
ba-reported-Q (`Alam ko kung kumain ba siya.` "I know whether he ate")
still failed because `reorder_clitics` hoisted the embedded clause's
clitics (`siya`, `ba`) across the `kung` complementizer into the
matrix cluster. `_enclosing_anchor_for_clitic` (clitics/placement.py)
only recognized `na`-linker inner-clause boundaries; 10.F extends it to
treat a complementizer (`PART` with a `COMP_TYPE` feat) as an
embedded-clause boundary, so post-`kung` clitics anchor to the embedded
verb. The construction now parses with the correct embedded-Q reading
(the COMP carries `Q_TYPE=YES_NO`).

No new feats. Wave-1 audit diff: **88/123 → 88/123 (0/0)**. Re-checked
against all 8 wave parse-results baselines: **0 regressions, +10
closures** — the dead-rule repairs and the complementizer clitic-domain
fix close real embedded-clause / ba-reported-Q / pag-TIME-na
constructions (rc1990 +1, rg-intermediate +3, so1972 +1, kroeger1991
+1, zamar2023 +4). So an engineering interlude, but a net audit gain.
Tests: `test_phase10_f_bracket_lint` (7).

### Phase 10.E.2 ma-X na ma-X linked-intensive adjective

PK91 (Kroeger 1991 §4.5) `ma-X na ma-X` — a gradable `ma-` adjective
doubled across the linker (free `na` after consonant-final `mabait`;
bound `-ng` after vowel-final `maganda`) meaning the true intensive
"very X" (`Mabait na mabait ka.` "you are very kind", PK91 ex-25a). PK91
analyses it as a complex zero-level adjective (A°), diagnosed by clitic
placement: a 2P clitic attaches after the whole complex, never between
the conjuncts (`*Mabait ka=ng mabait`).

A `cfg/nominal.py` rule
`ADJ[PREDICATIVE=true, COMP_DEGREE=INTENSIVE] → ADJ PART[LINK] ADJ`
(NA + NG variants) mirrors the Phase 5h intensifier-particle wrapper
with a doubled ADJ in place of the particle. `(↑) = ↓1` shares the
first conjunct's f-structure; a same-lemma gate `(↑ LEMMA) = ↓3 LEMMA`
forces both conjuncts to share a lemma by unification clash — the
doubling is what yields the intensive, and the gate blocks the
unrelated two-adjective linker construction `mahirap na masarap`
("difficult but delicious", rg-int sent-1372) from misparsing as one.
The constituent carries `COMP_DEGREE=INTENSIVE` (joining the
established intensive-adjective class) plus the Phase-10 redup-taxonomy
tag `REDUP_SEM=INTENS` (informant ruling 2026-05-25: INTENSIVE →
INTENS). No new feat is minted — the early `INTENS_LINKED` sketch is
superseded by reusing the shipped enums. The basic predicative-ADJ-S
rule lifts `REDUP_SEM` to the matrix (parallel to the existing
`INTENS` / `DISTRIB` / `KASING_N` lifts), so the common forms surface
the intensive reading at the clause root.

Clitic placement: `_is_post_doubled_adj_pron` (clitics/placement.py)
keeps a post-complex 2P clitic in situ rather than letting the
Wackernagel pass hoist it between the conjuncts (`Mabait na mabait ka`
→ `*Mabait ka na mabait`) — the same in-situ idiom as the Phase 10.E.1
`_is_post_ang_quality_pron`.

OCR tokenisation: the ay-fronted surface's OCR'd form
`Kayo•y mabait na mabait` (so1972 sent-1099) was blocked because the
`'y` (= `ay`) enclitic apostrophe is rendered as a bullet (U+2022). The
bound-clitic splitters (`split_apostrophe_y` / `split_apostrophe_t`)
now accept `•` / `·` in the apostrophe slot, guarded by the existing
vowel-final-host + bare-`y`/`t`-follower so hyphen-redup
(`dala•dalawa`) and leading bullets (`•Juan`) are untouched.

No new feats. Wave-1 audit diff: **88/123 → 88/123 (0/0)**. Re-checked
against all 8 wave parse-results baselines: **0 regressions, +12
closures** — the doubled-ADJ rule generalises across the gradable `ma-`
adjectives (rc1990 +1, rg-intermediate +3, so1972 +3, kroeger1991 +1,
zamar2023 +4); the so1972 +3 includes the `•y`-OCR closure (sent-1099).
Tests: `test_phase10_e2_linked_intensive` (24).

### Phase 10.E.3 moderative / iterative V-stem reduplication

The third E-bucket sub-pattern: full reduplication of a verb stem to a
casual / iterative predicate — `lakad` → `lakad-lakad` "walk around",
`iyak` → `iyak-iyak` "crying / whiny", `kain` → `kain-kain` "snack".
S&O 1972 §5.16 (moderative).

The spike found the canonical forms **audit-absent** (the corpus is
formal/written), but a native-reviewer ruling established the
construction is genuinely productive colloquially — a
`dont-pin-canonical-by-absence` build, with productivity **semantically
constrained** (motion / activity / affective verbs high; formal verbs
like `dumalo` and weak adjectivals like `ginaw` excluded). The clitic
diagnostic resolves it as lexical (`Lakad-lakad muna tayo` — clitic
after the whole form, a single V°).

A `v_iter_redup` paradigm cell (`base_pos: VERB`, `pos: ADJ` POS-flip,
`redup_root` op) produces an `ADJ[PREDICATIVE, REDUP=FULL,
REDUP_SEM=ITER]` surface (verb root as the hyphenated LEMMA;
`REDUP_SEM=ITER` is the reserved enum value, no new feat). The POS-flip
routes to the adjectives index, so the existing Phase 5g
predicative-ADJ-S rule consumes the bare form — `Iyak-iyak ang bata`
parses with **no new grammar rule**, and the Phase 10.E.2 `REDUP_SEM`
matrix lift surfaces `ITER` at the clause root. Per-root opt-in
(`v_iter_redup`), semantically gated: `lakad` (motion), `kain` / `inom`
(activity), `iyak` / `tawa` (affective). The opt-in is additive — the
roots keep their ordinary voice inflection.

Deferred (named): the **inflected** moderative (`gumala-gala`,
`Naglakad-lakad ako`) needs the engine to inflect a pre-reduplicated
stem — a paradigm-engine follow-on; `/o`/-final roots (`takbo`) pending
an informant sandhi call; `tabi-tabi` / `uliuli` are lexicalized (10.G).

No new feats. Audit-absent (productive-cell completeness per the
reviewer ruling, not an audit-closer): **0 closures, 0 regressions**;
wave-1 88/123 unchanged. Tests: `test_phase10_e3_v_iter_redup` (17).

### Phase 10.E.3.post-1 CASUAL / ITER taxonomy split

A reviewer taxonomy refinement (2026-05-26) split the single
`REDUP_SEM=ITER` tag of the 10.E.3 V-stem cell into two semantic
classes. Both are iterative in practice; the contrast is intensity /
stance: **`CASUAL`** (low-intensity, leisurely, recreational activity —
`lakad` / `kain` / `inom`) vs **`ITER`** (repeated, emotionally /
socially salient behaviour with speaker stance, the *affective* class —
`iyak` / `tawa`; laughter is inherently expressive, so `tawa` is
affective, not casual).

`v_iter_redup` was split into two POS-flip cells differing only in the
`REDUP_SEM` value: `v_casual_redup` (`CASUAL`) and `v_iter_redup`
(`ITER`). The three shipped leisurely-activity roots re-route to
`v_casual_redup`; `iyak` / `tawa` stay `ITER`. New enum value `CASUAL`
(REDUP_SEM is already a registered enum feat → comment-only, no
binary-feat-count change). The reviewer's compositional `{ITER,
ATTENUATED, AFFECTIVE}` decomposition is kept as the documented gloss of
each atom (`CASUAL` = +ITER +ATTEN -AFFECT; `ITER` = +ITER -ATTEN
+AFFECT), not separate parser feats — a representation call recorded in
the plan and `analysis-choices.md`.

No new grammar rule (the 10.E.2 `REDUP_SEM` matrix lift is
value-agnostic). Mechanism + retag only, no new vocabulary (the
existing-root opt-ins and ~16 new roots land in 10.E.4). **0 closures,
0 regressions**; wave-1 88/123 unchanged. Tests:
`test_phase10_e3_v_iter_redup` (now CASUAL/ITER-parameterised + a CASUAL
clause-lift test).

### Phase 10.E.3.post-2 inflected moderative / iterative V-stem redup

The eventive counterpart of the bare 10.E.3 forms (reviewer 2026-05-26):
an inflected first member + the bare root — `lumakad` → `lumakad-lakad`
"walked around", `umiyak` → `umiyak-iyak` "kept crying", `kumain` →
`kumain-kain` "snacked". Only the first member carries voice / aspect;
the construction is AV-primary (non-AV lexically licensed, not
productively generated).

No new op and no new grammar rule. An inline post-pass in
`_index_verb_paradigms` emits, for each basic AV form (`um` / `mag`) of
a root already opted into the bare V-stem redup cells, the doubled
surface `inflected-form + citation` as a VERB carrying the same VOICE /
ASPECT + `REDUP=FULL` and the root's `REDUP_SEM` (CASUAL: lakad / kain /
inom; ITER: iyak / tawa). The doubling reuses the `redup_root` "append
to the inflected first copy" semantics; the existing V-initial AV S
frames consume it, and the hyphen-merge tokenizer collapses
`Lumakad-lakad ang lalaki` → the indexed surface. The opt-in is shared
with the bare cells, so a CASUAL / ITER root automatically gains its
inflected forms, and the voice inventory (`um` vs `mag`) follows the
root's own cells.

Also lands a paired hygiene fix: `_index_verb_paradigms` now skips
POS-flip cells (`if cell.pos: continue`) — the symmetric complement to
the `base_pos == VERB and not cell.pos` skip in
`_index_paradigm_via_base_pos`. Previously the bare-redup,
`naka_resultative`, and `pag_gerund` surfaces were double-indexed: both
their intended ADJ / NOUN entry and a spurious `VOICE=''` VERB. The
latter is now removed (full-wave audit confirms 0 regressions — the
spurious entries were inert).

`REDUP_SEM` rides on the VERB analysis as a predicate-level property; it
is not percolated to the matrix f-structure root (decision A: it is a
property of the verb, not of the clause). The bare-ADJ path surfaces it at the clause because there the ADJ
is itself the predicate.

`lakad` is um-only here, so the produced form is `lumakad-lakad`; the
reviewer's canonical `naglakad-lakad` (mag-) follows once `mag` joins
`lakad`'s affix_class in 10.E.4. No new feats. **0 closures, 0
regressions** (corpus-absent productive-cell completeness). Tests:
`test_phase10_e3_post2_inflected_moderative`.

### Phase 10.E.4 iterative-affective + casual redup vocabulary

Populates the 10.E.3.post-1 redup cells with the reviewer's 2026-05-26
inventory. Six existing VERB roots opt in (`tingin` / `kuwento` /
`takbo` → CASUAL — `takbo` with no `/o/`-raise per reviewer Q4; `sigaw`
/ `ngiti` / `galit` → ITER), and 14 native roots are added with minimal
`[<AV affix>, v_(casual|iter)_redup]` entries:

- **CASUAL**: `gala` (wander).
- **ITER** (affective): `ubo`, `bahing`, `hikbi`, `daing`, `kaway`,
  `kembot` (um-); `daldal`, `reklamo`, `sumbong`, `tampo`, `arte`,
  `drama`, `emote` (mag-).

Each yields the bare redup (`gala-gala`, `arte-arte`) plus, via
10.E.3.post-2, the inflected moderative (`gumala-gala`,
`nagreklamo-reklamo`, the `nag-aarte` IPFV). `lakad` gains `mag` so the
reviewer's canonical `naglakad-lakad` surfaces alongside `lumakad-lakad`.

Scope: modern code-switch (`text`/`chat`/`post`/`selfie`) is out per the
user. The noun-primary `alit` / `bunganga` are deferred to a `noun →
affective-redup` follow-on (10.E.6): `alit`'s `mag-alit` "quarrel"
collides with `magalit` "get angry" in our hyphenless engine (we don't
render the `nag-alit` ≠ `nagalit` distinction), and `bunganga`'s verbal
"rant" sense is unattested (GT gives only the literal "open mouth").

**Full-wave audit: net 0.** `mag`-on-`lakad` closes a real full parse
(wave4 `Naglakad si Pedro nang mabilis.`) and drops one fragment-only
pass (wave4 `Buhat sa Maynila siya maglalakad.` — a fronted source-PP
order that never fully parsed; the V-initial `Maglalakad siya buhat sa
Maynila.` parses fine, so the loss is the removal of an OOV-fragment
crutch once `maglalakad` became a real form, not a capability
regression). All other waves 0/0. Validation is unit tests + the 10.E.5
unattributed corpus. Tests: `test_phase10_e4_affective_vocab`.

### Phase 10.E.5 unattributed construction corpus

A tracked regression home for productive R-bucket (reduplication) forms
the naturalistic audit corpora do not attest. 33 hand-authored sentences
spanning every clause-parseable redup construction class — bare +
inflected casual / iterative V-stem redups (10.E.3 / 10.E.4), time-noun
frequency adverbs (10.A), distributive numerals (10.C), and
scalar-adjective degree redups (10.E.1) — live in
`data/tgl/exemplars/unattributed-constructions.jsonl`.

The exemplars directory is gitignored (licensed-PDF derivatives), so the
corpus is exposed via a `.gitignore` override
(`!data/tgl/exemplars/unattributed*.*`, with `*-parse-results.jsonl`
re-ignored): the source JSONL is tracked — so
`test_phase10_e5_unattributed_corpus` reads it on a fresh clone — while
the derived parse-results stay ignored. `harvest_exemplars.py
unattributed-report` writes `coverage-unattributed.md` (gitignored) at
**33/33 (100%)** by construction.

**Reported separately from the naturalistic ≥80% parse-rate metric** — a
curated grammaticality set, not a representative sample, so it is
deliberately excluded from the `_XWAVE_SOURCES` cumulative. 10.B
place-distributive (`bahay-bahay` as a locative adverb) is
morphology-only (no `AdvP[LOCATION]` attach rule), so it has no
clause-level entry — covered by its own per-sub-PR morph test. **0
closures, 0 regressions** (no parser change). Tests:
`test_phase10_e5_unattributed_corpus`.

### Phase 10.E.6 noun → affective-redup cell

Closes the last 10.E.4 deferral. The two noun-primary roots from the
reviewer's ITER-affective inventory — `alit` "conflict" and `bunganga`
"mouth" — gain their bare affective redup as a predicative ADJ via a new
`noun_affective_redup` cell (`base_pos: NOUN`, `pos: ADJ`, `redup_root`
op, `lemma_redup_hyphen`): `alit-alit` "bickering / at odds",
`bunganga-bunganga` "mouthy / all talk". It is the NOUN-base sibling of
10.E.3's `v_iter_redup`; the existing Phase 5g predicative-ADJ-S rule
consumes the bare form (`Alit-alit sila`) with no new grammar rule, and
the 10.E.2 `REDUP_SEM` lift surfaces ITER at the matrix.

The NOUN→ADJ POS-flip is **non-inflecting** by design — which is what
sidesteps the homophony that held `alit` out of 10.E.4: `alit`'s verbal
`mag-alit` "quarrel" PFV `nagalit` collides with `galit`'s `nagalit`
"got angry" in our hyphenless prefix-concat engine. Because the cell
generates no `um`/`mag` form, no `nagalit` is injected (verified). The
full `alit` "quarrel" verb needs the prefix-before-vowel hyphen
(`nag-alit` ≠ `nagalit`) — a ~436-form orthography/morphology-engine
change, deferred as a named follow-on (see `analysis-choices.md`).

Additive and per-root gated → no existing form changes; full-wave audit
**0 regressions, 0 closures**. Tests:
`test_phase10_e6_noun_affective_redup`.

### Phase 10.G lexicalized redup residue

The reduplicated forms that are synchronically frozen (idiosyncratic
meaning, not productively derived) — the residue the productive R-bucket
cells (10.A–10.E) deliberately do not generate. Added as static lexical
entries with a new `LEXICALIZED=true` binary feat (64→65):

- `halo-halo` — NOUN, the shaved-ice dessert / "mixture" (≠ a productive
  redup of `halo` "mix").
- `sari-sari` — ADJ, "assorted, various" (`sari-saring tindahan`;
  predicative `Sari-sari ang prutas`).
- `uli-uli` — NOUN, "whirlpool" (≠ the iterative adverb `uli-uli` "again
  and again" from `uli`).
- `tabi-tabi` — NOUN, the courtesy formula `tabi-tabi po` ("by your
  leave"). Modeled as a `FRAGMENT_HOST` noun (sibling of `salamat`), so
  the Phase 5n.B L96 fragment-S rule + po-clitic absorption parse
  `Tabi-tabi po.` (and bare `Tabi-tabi.`) with **no new grammar rule** —
  closing the formula in-PR rather than deferring it.

Citations are the merged surfaces (`halohalo` …) the hyphen-merge
tokenizer produces, so both hyphen and merged spellings reach the entry.
`kanya-kanya` (a ledger candidate) is already covered productively by the
Phase 5n.C.3 `kani_redup` cell, so it is not re-added.

Additive lexical entries → no existing parse changes; full-wave audit **0
regressions**. Tests: `test_phase10_g_lexicalized_redup`.

### Phase 10.H reduplication typology close-out

Cumulative close-out of the R-bucket (10.A–10.G + E-series) against the
reviewer's 2026-05-26 typology — every class landed. The `REDUP_SEM` enum
finalizes at seven values (`FREQ` 10.A, `DISTR` 10.B/C, `QUANT` 10.D,
`ATTEN` 10.E.1, `INTENS` 10.E.2, `CASUAL`/`ITER` 10.E.3–E.6) plus the
`LEXICALIZED=true` frozen-residue marker (10.G); all productive cells
share the `redup_root` op. The native iterative-affective inventory lands
across 10.E.3–E.6; `mura` was first added here as a curse VERB, but that
reading was retracted in **10.H.post-1** (unattested — the canonical `mura`
is the scalar ADJ "cheap"; see below). Full
mapping table + named residuals (10.Y prefix-vowel hyphen; `RESULTATIVE`
damage-state; iterative-adv `uli-uli`; `•`-OCR sweep; modern code-switch)
in `analysis-choices.md` § "Phase 10.H". Regression-anchored by the 10.E.5
unattributed corpus + per-sub-PR tests; a capstone test asserts every
`REDUP_SEM` value is reachable. **0 regressions, 0 closures**.
Tests: `test_phase10_h_typology_closeout`.

### Phase 10.H.post-1 mura analysis correction

10.H added `mura` as a curse VERB (`v_iter_redup` → `mura-mura` ITER),
"collision-free" because the scalar adjective was absent — the absence was
the bug. The curse reading is unattested across all eight references; the
scalar ADJ `mura` "cheap" is canonical (S&O 1972 contrasts it with `mahal`
and glosses `mura-mura` "rather cheap"; the informant confirms two frequent
senses — "cheap" ↔ `mahal` and "young / tender / unripe" — and has never met
the curse VERB). The fix drops the VERB and adds one scalar ADJ `mura` (both
senses share a single PRED — no grammatical reflex distinguishes them),
opted into `adj_redup`: `mura-mura` is now `REDUP=FULL`, degree
underspecified (scalar-moderate "rather cheap"), no longer `ITER`. The bare
predicate parses (`Mura ang bahay.`); the redup feeds the 10.E.1 exclamative
(`Ang mura-mura ng bahay!`); bare predicative redup stays deferred. The 10.E.2
linked-intensive (`X na X`) rule is ADJ-generic, so the entry also licenses
`mura na mura` "very cheap" (`REDUP_SEM=INTENS`), the intensive the informant
reports alongside the already-covered `mahal na mahal`.

The corpora do attest the cheap sense — `Mura ba o mahal?`, `Mura lang ito.`,
`Ang mura ng tiket na nabili ko.` (RC1990 / rg-intermediate / rg-conversational
/ Zamar) — but those sentences carry independent structure (the `Ang X ng Y`
exclamative-genitive, relative clauses, `kasi`-subordination) that the lexical
fix alone does not unlock, so **0 regressions, 0 closures**; as across the
R-bucket the value is correctness + the regression-anchored test corpus.
Tests: `test_phase10_h_post1_mura_adj_correction` (curse tests removed from
`test_phase10_h_typology_closeout`).

### Phase 10.Z Zamar 2023 wave-5 harvest (bucket Z)

Fifth corpus source and second native-PDF (after PK91 wave 4):
Sheila Zamar, *Filipino: An Essential Grammar* (Routledge 2023).
New `extract_zamar2023()` in `scripts/harvest_exemplars.py`
wired into the three harvest lists (extract-tuples, parse-config,
`_XWAVE_SOURCES`). Bucket R (10.D–10.H) is temporarily suspended
for this harvest so the wave-5 reduplication attestations can
feed the remaining R-bucket cells.

Extraction handles the pdftotext `-layout` column interleaving:
each physical line is split on column gaps (2+ spaces) and only
the segment that is a Tagalog sentence is kept — the left-margin
chapter sidebar label and the right-column English gloss land in
their own segments and fail the shared sentence-shape /
Tagalog-shape filters. Additional cleanup: en-dash (U+2013)
gloss-morpheme-joiner rejection (the interlinear gloss line
`Wash–gen.you–...`), phonemic `/slash/` rejection, parenthetical
stripping (`(Sa) Kanyang...` → bare), and terminal-punctuation
truncation (drops a same-segment English tail). Front matter
(PDF pages 1-28: endorsements / TOC / chapter-1 phonology) is
skipped; running syntax examples begin on PDF page 29.

**Wave-5 baseline**: **139 / 498 (27.91%)** — buckets are 77
parse-success-1, 62 parse-success-N, 37 zero-parse-no-fragment,
and 322 zero-parse-fragment. Above the PK91 wave-4 baseline
(21.89%), consistent with the cleaner native-PDF source and
contemporary register. The 64.7% zero-parse-fragment share is
the construction-gap pile (the R-bucket and future
construction-class work target it).

**Cross-wave cumulative (waves 1-5, post-10.Z harvest)**:
**922 / 3031 (30.42%)** — the slight dip from the waves-1-4
cumulative (30.91%) reflects wave 5's 27.91% being below the
prior average, not any parse regression (this sub-PR makes zero
grammar/lex/morph changes; wave-1 stays 88/123).

Per-wave breakdown:

| Wave | Source | Closures / Sample | % |
| --- | --- | --- | --- |
| 1 | rg81 transcriptions | 88 / 123 | 71.5% |
| 2 | RC 1990 | 108 / 500 | 21.6% |
| 2 | RG Intermediate | 110 / 500 | 22.0% |
| 2 | Ramos 1971 | 73 / 209 | 34.9% |
| 3 | S&O 1972 | 124 / 500 | 24.8% |
| 3 | RG Conversational | 236 / 500 | 47.2% |
| 4 | Kroeger 1991 | 44 / 201 | 21.9% |
| 5 | Zamar 2023 | 139 / 498 | 27.9% |

Two reduplication finds from the Zamar source feed the suspended
R-bucket when it resumes: `minu-minuto` "every minute" (a
`minuto` opt-in candidate for the 10.A `time_redup_freq`
inventory) and the redup + `-an` "pretending to be" sub-pattern
(`doktor-doktoran`, `baril-barilan`) — a construction not in the
original R-bucket sketch. See `.claude/plans/tgllfg-phase-10.md`
§4.5.4.

### Phase 10.I S → S PP per-rule budget (bucket F opener)

Bucket F (forest-density chart engineering) opens with per-rule
emission budgets: `Rule.budget` → `CompiledRule.budget`, enforced
per-span in `parse/earley.py:_iter_cnodes`. A budgeted rule emits at
most `budget` c-trees per span it labels; because child sub-forests
are materialized eagerly, the cap composes multiplicatively up the
tree, shrinking the forest reaching the solve loop. This replaces the
all-or-nothing global `max_tree_iterations` knob for the
forest-density-deferred sentences (`docs/diagnostics.md` §6.2). The
mechanism is inert for every rule that does not opt in.

A fan-out probe localized ANG MANOK sent-29
(`Pinakain niya ang manok ng isang tasang palay.`) to the recursive
`S → S PP` adjunct rule — one span emits 1736 alternative subtrees,
burying the lone valid V[CAUS=DIRECT] 4-arg parse at forest
position #8684 (past the default 5000 cap, so it was a 0-parse). The
canonical parse attaches `ng isang tasang palay` as the verb's
GEN-theme argument, not via `S → S PP`, so capping that rule at 200
emissions per span prunes the spurious trees and pulls the canonical
parse to #1004 — closing sent-29 within the *unchanged* 5000 cap.
PANAHON
sent-16 (which only regressed when the cap was raised to 10000) is
therefore untouched.

Wave-1 audit diff: **88/123 → 89/123 (+1 closure: ANG MANOK
sent-29, 0 regressions, no new timeouts)**. `test-xslow` (the R&G
combined-essay) passes in 11.48s — the same budget caps the
attachment-ambiguity fan-out that drives that test's documented
cubic scaling.

PANAHON sent-2/3/9 (the colon-list family) are NOT closed here:
sent-2 produces 0 complete trees and sent-3/9 have no valid parse in
a 45000-tree walk — they are *structural* (a missing
colon-appositive-list construction), not forest-density, so per-rule
budgets cannot surface a parse that does not exist. Bucket F's
complementary mechanism (10.J, below) is shipped but disqualified
as default; closures route to the per-sentence sub-PRs
(`10.J.post-1..4`).

### Phase 10.J monotone defining-clash subtree precheck (bucket F)

Bucket F's second mechanism: a parse-set-preserving subtree
precheck that prunes c-trees whose defining equations already
clash at the subtree level. Implementation is
`tgllfg.fstruct.precheck_defining_subtree` (reuses `solve()`'s
defining pass on an isolated `FGraph`) folded into
`parse/earley.py:_iter_cnodes` behind the opt-in
`precheck_defining` flag (default off; threaded through
`parse_text` / `parse_text_with_fragments`). Soundness:
defining-equation unification is monotone, so a subtree clashing
on `atom-mismatch` / `type-mismatch` / `occurs-check` /
`set-membership-clash` / `path-through-non-complex` cannot
un-clash inside any containing tree — pruning is
parse-set-preserving by construction.

Wave-1 audit diff (default off, opt-in inert): **89/123 →
89/123 (0 closures, 0 regressions)** — the
byte-identical-default verification.

Wave-1 audit diff (`precheck_defining=True` at the unchanged
5000 cap): **89/123 → 86/123 (0 closures gained, -3
regressions)** — PANAHON sent-16, sent-25, and sent-35 all
regress parse-success-N → parse-timeout as the per-combo
precheck overhead pushes them past the 10s audit cap; sent-16
is the §6.2 regression guard the no-cap-raise rule specifically
protects. The one PANAHON sentence the precheck *would* close,
sent-9 (100% defining-clash at NOUN; full sentence parses at
~24.6s in a no-timeout end-to-end probe), also exceeds the 10s
audit budget so it lands in parse-timeout too. **Default-on is
disqualified by the audit-timeout budget**; the precheck stays
opt-in for future selective use — a per-rule opt-in analogous
to `Rule.budget`, or a structural-interning memoization that
drops the per-combo cost enough to make default-on viable.
Probes that document the disqualification:
`tmp/probe_10j_*.py` and `tmp/wave1_parse_precheck.py`.

Five commits: (1) `precheck_defining_subtree` predicate +
monotone-clash whitelist + 9 unit tests; (2) `_iter_cnodes`
opt-in hook (default off, byte-identical) + 3 plumbing tests;
(3) per-parse id-keyed cache (scaffolding — low hit rate today
since each combo constructs a fresh `CNode`; forward-compatible
for structural interning) + 5 cache-correctness tests; (4)
`parse_text` / `parse_text_with_fragments` plumbing + 3 smoke
tests; (5) close-out documentation. Total new tests: 20.
PANAHON sent-2/3/9 and sent-39 do not close from 10.J
engineering and route to the per-sentence construction sub-PRs
`10.J.post-1..4`.

### Phase 10.J.post-1 PANAHON sent-2 + sent-9 close-out

Per the user's structure-first directive (2026-05-28):
**structure / construction / grammar solutions FIRST**, forest-
density mitigation as last resort. Four mechanisms shipped:

(a) **AV-NVOL-TR pre-N participial modifier** (`extraction.py`):
`N → V[VOICE=AV, MOOD=NVOL, TR=TR] PART N` parallel to the
Phase 9.X.c52 V[OV/DV/IV] rule. The AV potentive variant inverts
the argument binding — head N saturates V's OBJ (the thing-said),
SUBJ='PRO' (agent absorbed) — so completeness on the lex
`<SUBJ, OBJ>` profile holds without an overt OBJ daughter. Closes
`masasabing panahon` inside an ang-NP (S&O 1972 §6.6).

(b) **PP[PREP_TYPE=RANGE] for `mula X hanggang Y`** (`nominal.py`):
four rules, one per SEM_CLASS in {MONTH, TIME, DAY, YEAR},
parallel to the Phase 9.X.c24 NUM[CARDINAL] range rule but for
temporal endpoints. Bracket-narrowed via constraining equations
(LEMMA=c 'mula' / 'hanggang', SEM_CLASS=c '…'). The companion
**NP[CASE=NOM] → NP[CASE=NOM] PP** attach rule (NOM-only,
narrowed because GEN/DAT broadening regressed the
`test_phase5k_coord_interactions.test_cardinal_plus_adj_plus_coord`
canonical-parse rank under the default tree-iteration cap)
admits the range PP as an NP-internal post-modifier via the
constraining equation `(↓2 PREP_TYPE) =c 'RANGE'`.

(c) **Colon-split pipeline fast path** (`core/pipeline.py`):
when the input contains a sentence-internal `:`, parse each half
independently (using a new `start_symbol` parameter on
`parse_with_annotations` to let the post-half parse against
`NP[CASE=NOM]` / `S` / `N`), then synthesize the matrix
`S → S PUNCT[COLON] X` whose APP set carries the post-half's
f-structure. This is structurally equivalent to the chart-level
9.X.c26 colon rule but with no cross-colon span fan-out (sent-2
closes in 1.2s via the split vs. >12s via the chart-level rule —
well clear of the 10s audit budget).

(d) **Comma+at NP coord pipeline synthesis** (`core/pipeline.py`):
the post-half of a colon-split frequently looks like `NP1, at
NP2` (PANAHON sent-2). A chart rule with this shape was
prototyped but increased chart-state count enough to push the
canonical BUY parse on `Bumili ng dalawang malalaking aklat at
ng tatlong maliliit na lapis si Maria` past the default 5000
tree-iteration cap (`Rule.budget=1` did not help — budget caps
forest emission, not chart-state count). The synthesis lives at
pipeline level, activated only when `start_symbol` begins with
`NP[` and the segment contains the `, at` separator — keeping
the chart unchanged for non-colon sentences.

Full 8-wave audit (baseline run with all changes stashed): wave-1
89/123 → 91/123 (+2 closures — PANAHON sent-2 parse-success-1,
sent-9 parse-success-N). All other waves unchanged (`wave2-rc1990`
109/500, `wave2-rg-intermediate` 113/500, `wave2-ramos1971`
73/209, `wave3-so1972` 127/500, `wave3-rg-conversational`
237/500, `wave4-kroeger1991` 49/216, `wave5-zamar2023` 140/498).
**Cumulative xwave 970 → 972 / 2569 (+2 absolute, 0 regressions,
0 bucket-only changes).** 124 colon-bearing exemplars exist
across all waves (96 in wave3-so1972, 17 in wave3-rg-
conversational, 4 in wave2-rg-intermediate, 4 in wave5-zamar2023,
2 in wave1, 1 in wave2-rc1990); the wave-2/3 OCR-noise /
parentheticals / English block independently of the colon
machinery, so they don't surface as closures in this round.

Per-sentence performance verification: PANAHON sent-2 chart →
split timing **12.2s → 1.2s (10× speedup)**; sent-9 chart → split
**12.8s → 4.1s (3× speedup)**. Both were timing-blocked at the
10s audit SIGALRM under the chart-level 9.X.c26 colon rule and
now close.

The `test-both` gate stays clean at 9259 / 9259 passed in 163.95s.

An interim draft with the un-narrowed range-PP attach (bracket
gate on the bare `PP` daughter) regressed
`wave3-rg-conversational.jsonl/page-64/numbered/sent-262`
(`Nasa gitna ba ang tatay at nanay ni Fred?`) — the canonical
LOC parse slipped past the 5000 tree-iteration cap because every
NP-PP attach prediction triggered prediction of every PP rule
(generic / time-frame / year / range × 4). Advertising
`PREP_TYPE=RANGE` as a chart-side feat on the range-PP rule's
LHS and bracket-gating the attach rule's PP daughter on the
same feat narrowed prediction to my rule only and restored the
parse. The multi-wave audit run is the only diagnostic that
caught it.

### Phase 10.J.post-2 PANAHON sent-39 close-out (bucket F)

Per the same structure-first directive: PANAHON sent-39
(`Dahil sa ganitong pagkakaayos ng panahon, iba ang kamalayang
Pilipino tungkol sa oras.`) was timing-blocked under the
chart-level Phase 9.X.c13 fronted-REASON-PP rule. The 10.I-style
fan-out probe (`tmp/probe_10i_fanout.py PANAHON/sent-39`) ranked
the offenders in order: **`S → PART S`** at span_max=38880,
**`S → NP[CASE=DAT] S`** at 9960, **`S → S PP`** at 8448 (already
budgeted), **`S → PP PUNCT[COMMA] S`** (c13) at 7440. Two
chart-time narrowings + one pipeline-level fast path:

(a) **`S → PART S` narrowed to
`PART[DISCOURSE_POS=SENTENCE_INITIAL]`** (`cfg/discourse.py`).
The constraining equation
`(↓1 DISCOURSE_POS) =c 'SENTENCE_INITIAL'` was solve-time —
chart admitted every PART token at the slot. Lex entries for
sentence-initial connectives (`at` / `kaya` / `samakatuwid` /
`siguro` / `marahil` / …) advertise the feat, so the bracket
gate pushes the check to chart time. The four multi-word
connective rules (`gayon din` / `ganon din` / `bukod dito` /
`una sa lahat`) had their own LHS lifted to the same feat so
they keep feeding the rule; the 9.V.4b comma variant
(`S → PART[…] PUNCT[COMMA] S`) was narrowed analogously.
Eliminates the span_max=38880 contributor — `S → PART S` and
the related `S → NP[DAT] S` (which had ambiguous interactions
through the same chart paths) both fall off the fan-out
top-list after the change.

(b) **Generic PP rule refactored per-PREP_TYPE**
(`cfg/extraction.py`). One rule per value in {BENEFICIARY,
TOPIC, SOURCE, REASON, GOAL, EXCEPTIVE, ROLE, SIMILATIVE} so
the LHS advertises `PREP_TYPE` as a chart-side feat. The c13
fronted-REASON-PP rule's PP daughter now bracket-gates on
`PP[PREP_TYPE=REASON]`, eliminating chart-time prediction of
the non-REASON variants at that slot. Bare-`PP`-expecting
consumers (e.g., `S → S PP`, `S → PP PART[LINK=AY] S`) still
match every variant under graph-constraint matching
(expected-empty matches any candidate).

(c) **Fronted-PP-comma pipeline split** (`core/pipeline.py`).
The chart narrowings shrunk total tree count from ~88K → ~20K
but didn't dislodge the canonical c13 parse from past the
5000 cap — the remaining fan-out is intrinsic NP / S internal
ambiguity (the pre-comma `sa ganitong pagkakaayos ng panahon`
has 48 NP[DAT] parses, the post-comma matrix has 155 S parses,
product 7440 at one span). The pipeline-level
`_try_fronted_pp_comma_split` is the principled non-forest
fix: when input starts with a REASON-PREP lemma (currently
`dahil`) and contains a sentence-internal comma, parse the
pre-comma half as `PP[PREP_TYPE=REASON]` and the post-comma
half as `S`, then synthesize the matrix S mirroring c13's
`(↑) = ↓3`, `(↑ TOPIC) = ↓1`, `↓1 ∈ (↑ ADJ)`. The split runs
**before** the chart attempt — sent-39 closes in 0.9s at
cap=5000 (vs. 22.5s at cap=20000 under the chart-level rule).
The activation pattern is conservative — restricted to `dahil`
for the lemma gate — so unrelated colon-less comma sentences
fall through to the chart unchanged.

Full 8-wave audit: **wave-1 91/123 → 92/123 (+1: PANAHON
sent-39 parse-success-1)**; 0 closures on other waves. **0
parse-success regressions**. Cumulative xwave (8 audit
waves): 940 / 3046 (+1 from the post-1 baseline of 939). The
chart narrowings produce ~30 bucket-only shifts across the
other waves (mostly `zero-parse-fragment → zero-parse-no-
fragment` on wave-2/3 sentences with OCR / English noise —
the removed chart paths were producing spurious fragments
without ever leading to a parse, so the diagnostic-quality
shift is benign). 12 new tests in
`test_phase10_j_post2_sent39.py`. `test-both` gate clean at
9271 / 9271 passed in 147.91s.

### Phase 10.J.post-3 PANAHON sent-3 close-out (bucket F)

Per the same structure-first directive: PANAHON sent-3
(`Ang natitirang limang buwan ay naroong maghati sa init at
ulan.`) was timing-blocked at cap=50000 (60.8s for 1 parse)
under the chart-level Phase 4 §7.4 ay-fronting rule alone. The
fan-out probe (`tmp/probe_10i_fanout.py PANAHON/sent-3`) ranked
the matrix-span culprits in order: **`S → S PP`** at
span_max=38896 (already 10.I-budgeted, still dominant via the
cross-product), **`S → S TimeAdv`** at 29172 (spurious — `buwan`
has SEM_CLASS=TIME but is inside the SUBJ NP), **`S → NP[CASE
=NOM] S_GAP`** at 21164 (Phase 5n.B C21 colloquial no-`ay`
variant, solve-time `(↓1 INDEF) =c 'YES'` over-predicting at
every NP[NOM]+S_GAP position), **`S → S NP[CASE=DAT]`** at
16120, **`S → NP[CASE=NOM] PART[LINK=AY] S_GAP`** (the chart's
canonical ay-fronting rule, also fanning out via the
matrix-span cross-product). Total forest at the un-budgeted
estimate: 271K trees — the canonical parse sat past the cap.

Pipeline-level ay-fronting split — **third instance** of the
post-* split-and-glue pattern (after the post-1 colon-split and
the post-2 fronted-PP-comma split). Activates when the input
contains a free-standing `ay` token (or the bound `'y`
contraction) at a sentence-internal position with non-trivial
halves on each side. Pre-`ay` half parses as `NP[CASE=NOM]`;
post-`ay` half as `S_GAP` (a SUBJ-gapped clause). The matrix S
is synthesized mirroring the chart rule's equations: matrix
inherits the inner S_GAP's f-structure (`(↑) = ↓3`); TOPIC is
the fronted NP (`(↑ TOPIC) = ↓1`); REL-PRO and SUBJ are
re-pointed to the fronted NP so all three share identity
(matching the chart-level `(↓3 REL-PRO) = ↓1` defining
unification + the S_GAP body's internal `(↑ SUBJ) =
(↑ REL-PRO)` reentrancy).

Activation gate: `_looks_ay_fronted(text)` is a cheap surface
check. The split logic uses **only** `ay` (and `'y` contraction
markers) — never `at` (the coord conjunctor "and"). For sent-3
the `at` between `init` and `ulan` stays intact inside the
post-`ay` half and the chart's standard at-coord rule
`N[COORD=AND] → N PART N` handles it normally inside the
sa-PP.

Per-sentence perf: sent-3 **60.8s @ cap=50000 → 0.8s @
cap=5000 (~76× speedup)**.

Full 8-wave audit: **wave-1 92/123 → 93/123 (+1: PANAHON
sent-3 parse-success-1)**; **0 closures, 0 regressions, 0
bucket-only changes on all other waves** (cleanest post-* yet
— the ay-split is a pure pipeline addition that activates only
on inputs matching the `NP ay S_GAP` shape; the chart is
unchanged). Cumulative xwave (8 audit waves): 941 / 3046 (+1
from the post-2 baseline of 940).

12 new tests in `test_phase10_j_post3_sent3.py`:

- `TestSent3Closure` (1): closure + the canonical TOPIC ==
  REL-PRO == SUBJ identity invariant from the chart-level
  Phase 4 §7.4 rule.
- `TestAyDetection` (5): activation heuristic accepts `ay` in
  middle and bound `'y`; rejects leading `ay`, comma-less
  inputs, too-short inputs.
- `TestAySplit` (4): split function partitions correctly on
  free-standing `ay` and bound `'y`; returns `None` when
  absent; verifies `init at ulan` stays in the post-half
  for sent-3.
- `TestNoRegressionOnExistingAyFronting` (2):
  `Ang aso ay tumakbo.` and `Ang aso ay kumain ng isda.` still
  parse correctly with the TOPIC == SUBJ invariant
  (chart-level rule's behavior preserved through the new
  fast path).

`test-both` gate clean at 9283 / 9283 passed in 149.41s.

### Phase 10.J.post-4 chained pipeline-split infra + sent-9 structural tighten (bucket F)

Two scopes in one PR:

1. **Chained pipeline-split infra.** Previously a split's `S`-shaped
   segment (e.g., colon-split's pre-half) was parsed directly against
   the chart via `_parse_segment_as`, which meant a segment with an
   internal `ay` got the chart-level Phase 4 §7.4 rule's identity
   pattern (TOPIC == SUBJ only, with REL-PRO surfacing for
   predicative-V but not for predicative-N) rather than the post-3
   ay-split's identity (TOPIC == REL-PRO == SUBJ unconditionally on
   the split's glue). The post-4 infra adds a `splits_applied:
   frozenset[str]` parameter that flows through
   `parse_text_with_fragments`, each `_try_X_split`, and
   `_parse_segment_as`. Each split guards on `'X' not in
   splits_applied` (preventing infinite recursion) and passes
   `splits_applied | {'X'}` to its `_parse_segment_as` calls. When
   `_parse_segment_as` receives `start_symbol == "S"` with a
   non-empty `splits_applied`, it routes the segment through
   `parse_text_with_fragments` so the un-applied splits can fire on
   it. Non-S start symbols (NP[X], S_GAP, PP[X], N) still go direct
   to chart — the splits' glue functions don't fit at those levels.

   This is a **consistency** fix more than a parse-rate fix: the
   same text `X ay Y` produces the same f-structure regardless of
   whether parsed at top level (post-3 ay-split fires) or inside
   another split's S-shaped segment (was: chart only; now: chained
   ay-split via the post-4 infra). It is also the enabling
   infrastructure for **post-5's approach 2(b)** (chart-level
   `NP → NP PUNCT[COLON] NP` rule — to be empirically evaluated in
   the spike-then-decide sub-PR for the `(X ay Y) : Z` vs
   `X ay (Y : Z)` analysis-B handling).

2. **sent-9 structural tighten (analysis A pin).** The
   `test_panahon_sent9_closes` test in `test_phase10_j_post1_sent2.py`
   was loose (`len(parses) >= 1` only). Tightened to assert
   analysis A's full structure:

   - Matrix S has `COORD=AND` with 2 CONJUNCTS (top-level `at`-coord
     between `Tigang rin ang mga bukirin` and `karaniwang ang inaani
     ay mga prutas at gulay`).
   - Post-colon enumeration sits in the matrix's APP set as a single
     `COORD=AND` NP with 6 CONJUNCTS (mangga, bayabas, santol,
     abokado, melon, pakwan).
   - Inner ay-clause (second S-coord conjunct) has `PRED="BE-N
     <SUBJ>"` (predicative-N) and `TOPIC == SUBJ` identity from
     Phase 4 §7.4. **REL-PRO is not surfaced at the matrix** —
     predicative-N constructions don't surface REL-PRO at all
     (chart OR ay-split path; the post-3 split's glue does set
     REL-PRO unconditionally, but the predicative-N body's
     resolution overwrites it). The chained-pipeline-split infra
     doesn't change this for sent-9's specific shape because the
     `ay` lives inside an S-coord conjunct of the colon-split's
     pre-half, not at its matrix level — chained-ay-split tries to
     fire, parses the pre-`ay` "Tigang rin ang mga bukirin at
     karaniwang ang inaani" as NP[CASE=NOM] (which fails — it's an
     S-coord, not an NP), and falls through to the chart. The pin
     focuses on what the parser actually produces.
   - First S-coord conjunct (`Tigang rin ang mga bukirin`, no
     ay-fronting) has no TOPIC.

   The colon-split fires first (`core/pipeline.py:243`) and
   early-returns, collapsing the `(X ay Y) : Z` vs `X ay (Y : Z)`
   ambiguity in favor of analysis A. Analysis B handling is
   deferred to post-5.

Full 8-wave audit (vs post-3 baseline snapshot at
`tmp/audit-baseline-post3/`): **0 closures, 0 regressions, 0
bucket-only changes on every wave**. wave-1 93/123 unchanged; xwave
941/3046 unchanged across all 8 waves; unattributed-constructions
33/33 unchanged. The cleanest post-* audit result yet — the
chained infra is purely additive in audit outcomes (it changes
internal f-structure shape for affected sentences but doesn't flip
any parse-success bucket).

New tests in `test_phase10_j_post4.py` (9 tests):

- `TestChainedAyFromColonPre` (2): colon-split's pre-half with
  internal `ay` produces TOPIC == REL-PRO == SUBJ identity via the
  chained ay-split (`Ang aso ay tumakbo: ang pusa.`); the chained
  identity matches the top-level ay-split identity exactly.
- `TestSplitsAppliedGuard` (3): each split is skipped when its name
  is in `splits_applied`; propagation through `_parse_segment_as`
  works as designed.
- `TestNonSStartSymbolBypassesChain` (1): NP/S_GAP/PP segments still
  go direct to chart (no chained route at those levels).
- `TestNoRegressionOnExistingSplits` (3): top-level
  colon / ay / dahil splits still fire when `splits_applied` is
  empty (the default).

`test-both` gate clean at 9292 / 9292 passed in 164.85s (+9 new
tests). `test-xslow` (combined-essay) 1 passed in 12.74s. `check`
clean (no ruff or mypy issues).

### Phase 10.J.post-5 analysis-B handling for `X ay Y : Z` — deferred (bucket F)

**Status**: deferred 2026-05-29. The structural-correctness gap
between analysis A (`(X ay Y) : Z` — matrix-level colon-appositive)
and analysis B (`X ay (Y : Z)` — predicate-NP-internal appositive)
**persists**; the parser continues to produce only analysis A for
any `X ay Y : Z` input (the post-1 colon-split at
`core/pipeline.py:243` fires first and early-returns,
structurally collapsing the ambiguity in favor of analysis A).

#### Spike findings

Per the user's spike-then-decide protocol, two approaches were
evaluated empirically before deciding to defer:

**(2a) pipeline-level `_try_ay_with_inner_colon_split`** — a new
split function that explicitly partitions `X ay Y : Z` and parses
each piece independently. Conceptual sketch only (not implemented);
the f-structure schema analysis showed that **without enrichment of
the predicative-N schema** (currently the predicate-N is stored as
just a `N_LEMMA` string, not a nested f-structure with its own
APP slot), 2a would produce f-structures equivalent to baseline
analysis A. The colon-split's `(↑) = ↓1` matrix-equals-pre-half
equation already makes matrix share fs with the pre-half (the
predicative-N ay-clause for cases without an outer wrapper), so
matrix already carries the ay-clause's PRED + the colon's APP —
which is f-structurally analysis B for cases where the colon's
scope IS the ay-clause's predicate. For sent-9 specifically (the
only real corpus case), the `ay` is buried inside an S-coord
conjunct, so 2a's `_split_on_ay` would split at the wrong
boundary; 2a returns None → falls back to colon-split → no
behavior change.

**(2b) chart-level NP/N colon-appositive rules** — three new
chart rules (`NP[CASE=NOM] → NP[CASE=NOM] PUNCT[COLON] NP[CASE=NOM]`,
`N → N PUNCT[COLON] NP[CASE=NOM]`, `N → N PUNCT[COLON] N`) paired
with a pipeline reorder (try chart-first when both `ay` + `:`
anchors are present). Implemented and audited. Results:

- **Wave-1 regressed -1**: `PANAHON/sent-9` flipped from
  `parse-success-N → parse-timeout`. The new chart rules
  increase forest density at sent-9's span; the chart-first
  attempt blows past the 10s SIGALRM cap before falling
  through to the colon-split. **Violates the hard constraint
  wave-1 ≥93/123** (sent-16 §6.2 guard).
- **Wave-3-so1972 +1**: an OCR'd ay+colon shape benefited
  from the new rules.
- **Wave 2/4/5: unchanged.**
- **Unattributed**: 33/33 original entries unchanged (0
  closures, 0 regressions, 0 bucket-only); +10 of 17 new
  constructed exemplars parse.
- **Structural quality of analysis-B output**: matrix
  f-structure has `APP=0` (the APP set on the chart's
  internal N daughter is not lifted to the matrix by the
  existing predicative-N ay equations; only LEMMA is lifted).
  So spike 2b produces a "matrix without APP" — strictly a
  regression vs baseline's matrix-with-APP.
- **Attachment ambiguity**: for multi-conjunct post-colon NPs,
  the chart's ranker prefers a parse where the colon-rule's
  post-colon daughter is the FIRST conjunct only, with the
  rest of the coord wrapping outside (incorrect bracketing).
  Parse[0] is structurally wrong.

#### Empirical context

Corpus survey (all 8 waves) found **only PANAHON sent-9 as a
real-world ay+colon case**; the other 5 ay+colon greps were
OCR noise (mid-word colons like `Ba:7uio`, `sas:iyaw`).

17 constructed exemplars added to
`data/tgl/exemplars/unattributed-constructions.jsonl` to expand
the test surface for future work, covering 4 categories:

- ay+colon with at-coord post-colon (4 exemplars; 3 parse,
  1 OOV-blocked)
- ay+colon with Oxford-comma post-colon (2 exemplars; both
  parse)
- ay+colon with non-Oxford comma-only post-colon (2 exemplars;
  both fail — orthogonal `bare-comma N coord rule` gap, see
  post-10)
- no-ay + colon + various predicate types (8 exemplars;
  4 parse, 4 OOV-or-structural)
- 1 additional ay+colon flavor (single-NP appositive) —
  OOV-blocked

Of 17 new exemplars, **10 parse under analysis A baseline**.

#### Deferral rationale

The structural fix doesn't pay back:

1. **The only real corpus case (sent-9) is unreachable** by either
   spike approach. Chart approach 2b regresses sent-9. Pipeline
   approach 2a gracefully falls through to baseline (no change).
2. **For inaani-style cases (no outer S-coord wrapper)**, baseline
   analysis A produces an f-structure that is **f-structurally
   equivalent to analysis B**, because the colon-split's
   `(↑) = ↓1` shares matrix identity with the pre-half (the
   predicative-N ay-clause). The semantic distinction
   "colon's appositive belongs to the predicate" already holds at
   the f-structure level.
3. The "true analysis B" (predicate-N as nested f-structure with
   its own APP slot) requires schema enrichment — substantially
   bigger scope than the post-5 framing.

#### What survives post-5

- 17 new constructed exemplars in `unattributed-constructions.jsonl`
  as future test targets (covered above).
- This documentation of the structural gap + the audit-validated
  spike findings.
- The 3 non-Oxford comma-only enumeration failures from the new
  exemplars surface a higher-leverage adjacent gap (`bare-comma N
  coord rule`), which becomes **post-10** in the plan ledger.

No code changes shipped from post-5.

### Phase 10.Y orthography-aware prefix-vowel hyphenation (R-bucket residual)

**Status**: shipped 2026-06-03. Closes the **10.E.6 deferral** —
the previously-blocked `alit` "quarrel" VERB now ships, disambiguated
from `galit` "anger" by orthography. Aligns the engine's output, the
tokenizer's `norm` semantics, and several lex citation surfaces with
the canonical Tagalog convention: a closed-syllable prefix
(`mag-` / `nag-` / `pag-` / `maka-` / `naka-` / `paki-` and their
derivatives) emits an orthographic hyphen against a vowel-initial
root (`mag-aral`, `nag-uusap`, `naka-upo`), not the pre-10.Y
plain-concatenated form (`magaral`, `naguusap`, `nakaupo`).

#### Per-family policy

New `src/tgllfg/morph/prefix_policy.py` is the single source of
truth. The closed CC-final prefix set splits into two buckets:

- **`HYPHENATED_ONLY_PREFIXES`** (8 strings):
  `mag` / `nag` / `pag` / `magpa` / `nagpa` / `magsi` / `nagsi` /
  `pakikipag`. Engine emits the hyphenated surface as the **only**
  canonical key; no back-compat hyphenless key. This is the
  disambiguation lever: `mag-alit` (new `alit` VERB) and `magalit`
  (`ma` + `galit` ADJ-predicative) now live under DISTINCT index
  slots.
- **`DUAL_KEYED_PREFIXES`** (11 strings):
  `maka` / `naka` / `paki` / `paka` / `mapa` / `napa` /
  `makipag` / `nakipag` / `magka` / `nagka` / `pagka`. Engine
  emits hyphenated canonical AND retains a hyphen-stripped
  back-compat key (references mixed: K91 prefers `nakaupo`;
  S&O 1972 mixes both).
- **CV-final prefixes** (`ma` / `na` / `pa` / `ka` / `i` / `si`):
  out of scope. Tagalog never hyphenates these (`mainit`,
  `paaralan` are universal).

Index size 7577 → 7815 (+238 entries, 3.1% growth) — less than
the +5.6% originally estimated because `mag`/`nag`/`pag` swaps
are one-for-one (existing hyphenless key → new hyphenated key,
zero delta).

#### Three layers aligned

1. **Engine output** — `prefix` op in `analyzer.py` emits
   `value + "-" + base` when `should_hyphenate(value, base)`
   returns True (CC-final prefix + vowel-init base).
2. **Tokenizer norm** — preserves the internal hyphen for
   CC-final-prefix + vowel-stem tokens (`mag-aral` → `mag-aral`,
   not `magaral`); CV-final unchanged (`ma-aga` → `maaga`).
3. **Multiword pre-pass** — `merge_hyphen_compounds` extended
   with a `_split_cc_prefix` fallback that tries a hyphen-inserted
   variant when the bare `x + y` join doesn't hit the index
   (`Nagarte-arte` triple → `Nag-artearte` matches the new
   canonical key, recovering the inflected-moderative path).

#### Lex citation canonicalizations

Four hand-authored lex entries whose hyphenless citation was a
pre-10.Y tokenizer-norm-strip convenience flipped to the canonical
hyphenated form:

- `magisa` → `mag-isa` (`data/tgl/particles.yaml`, ADV)
- `magasawa` → `mag-asawa` (`data/tgl/nouns.yaml`, NOUN
  "married couple")
- `pagaalaga` → `pag-aalaga` (`data/tgl/nouns.yaml`, NOUN
  "caretaking")
- `pagiyak` → `pag-iyak` (`data/tgl/nouns.yaml`, NOUN "crying")

The Phase 9.X.c31 NOUN-citation hyphen-strip dual-key path
composes cleanly here: it adds hyphenless back-compat aliases for
each hyphenated citation regardless of the per-family policy at
the paradigm-output level (the two mechanisms target different
scopes — citation load vs paradigm output — and compose without
conflict).

#### `alit` VERB ships

New `alit` VERB entry in `data/tgl/verbs.yaml` (mag-class, INTR,
"quarrel, dispute, be in conflict"). The reciprocal/symmetric
mag-V class admits a single GEN co-argument or a plural NOM
pivot; the canonical `Nag-alit sila.` "They quarreled." takes
plural NOM and no overt OBJ. References: S&O 1972 §3.10 (mag-V
symmetric / reciprocal class), K&Z 1989 §2.4 (reciprocal voice),
and the 10.E.6 close-out reviewer note.

#### Empirical scope and audit outcome

- 61 vowel-initial VERB roots / 426 total (14%).
- 28 paradigm cells use `op: prefix` with CC-final values.
- 159 hyphenated `prefix-V` tokens in audit corpus (all
  pre-existing canonical-good; previously worked only via
  tokenizer norm-strip; now work via canonical match).
- 16 hyphenless-input surfaces in audit needed dual-keying.
  All 16 ride the `DUAL_KEYED_PREFIXES` back-compat path; 0
  regression on this family.
- **Audit: 0 net deltas across all 9 waves + unattributed**
  (XWAVE 1937/6071 unchanged). Single regression `Magipit ka
  ng buhok.` (Ramos 1971 dictionary entry-ipit/sent-94) was
  OCR-fixed locally in the gitignored .txt + .jsonl, matching
  the entry's own `/mag-/` morphological notation (the
  hyphenless example sentence was a typesetting artifact).

#### Tests

- `tests/tgllfg/test_phase10_y_prefix_vowel_hyphenation.py`
  (new, 82 cases): policy-module sanity (disjoint families,
  union = CC_FINAL_PREFIXES, predicate truth-table);
  hyphenated-only family canonical surface + OOV-on-hyphenless;
  dual-keyed family both-keys-present; CV unchanged; tokenizer
  norm preserve/strip discrimination; multiword pre-pass
  hyphen-aware fallback; alit/galit disambiguation sentry;
  end-to-end parse smoke.
- `tests/tgllfg/test_phase10_y_alit_smoke.py` (new, 14 cases):
  `alit` VERB indexed under canonical hyphenated surfaces only;
  hyphenless `nagalit` / `magalit` resolve to `galit` only;
  end-to-end parses for `Nag-alit sila.` etc.; `galit` clauses
  unchanged.

9968 → 10064 tests (+96).

### Phase 10.Z.post-N Zamar extractor alt-form pre-split (audit-corpus close-out)

**Status**: shipped 2026-06-03. Closes the deferred 10.Z post-harvest
cleanup gate (plan §4.5.3) — the 2026-05-25 programmatic review of
the freshly-harvested `wave5-zamar2023.jsonl` reported zero artifacts
across four flag categories (paren residue / digit notation /
English near-miss / shape-edge), but the user-review gate was
deferred to just before 10.final. A pre-10.final spot-check of all
498 wave-5 records surfaced two records whose `text_raw` carried a
literal `/` separator inherited from the source's
*alternative-form* presentation convention, missed by all four
prior categories because both halves were sentence-shape +
Tagalog-shape:

- `page-67/sent-1`:
  `Kaaalis lang ng aking nanay./Kakaalis lang ng aking nanay.`
  (aspect-pair — recent-perfective vs imperfective-contemplated).
- `page-193/sent-3`: `Tama ka./ Tama po kayo.` (politeness-pair —
  informal `ka` vs formal `po kayo`).

#### Root cause

`_ZAMAR_TERMINAL_RE = re.compile(r"^(.*?[.?!])(?:\s.*)?$")`
truncates a segment at the first terminal punctuation **only if
followed by whitespace** (the optional `(?:\s.*)?` group consumes
an English-gloss tail joined by a single space). The alt-form
convention writes `./` with no preceding whitespace, defeating
the truncate — the whole joined string passes through every
shared filter as a single "sentence."

#### Fix

New `_ZAMAR_ALT_SPLIT_RE = re.compile(r"(?<=[.?!])/\s?")`
pre-splits each column-gap-delimited segment on
terminal-punctuation + `/` (optional trailing space) **before**
calling `_zamar_clean_segment`. Each half becomes its own
exemplar; the shared sentence-shape / Tagalog-shape filters
then run normally per half.

#### Outcome — wave-5 deltas

- `page-67`: 1 joined-alt record → 2 clean halves (`Kaaalis lang
  ng aking nanay.` + `Kakaalis lang ng aking nanay.`), each
  parses or doesn't parse on its own merits.
- `page-67` *additional* find: a multi-line alt-pair on source
  line 2489 (`Kabibili ko ng bagong telepono pero may problema
  na agad ito./Kakabili ↵ ko ng bagong telepono pero may
  problema na agad ito.`) was previously **dropped entirely**
  because the first physical line ended in `Kakabili` (no
  terminal punctuation, failing the sentence-shape filter) and
  the second physical line started lowercase (failing
  capitalize-start). The new pre-split chops at `./` and
  salvages the first clean half (`Kabibili ko ng bagong
  telepono pero may problema na agad ito.`) — net +1 record
  vs the pre-fix state.
- `page-193`: 1 joined-alt record → 1 clean half (`Tama po
  kayo.`); the 2-token `Tama ka.` half is dropped by the
  shared `_looks_like_tagalog` 3-token floor. Net zero record
  count, cleaner content.

| Wave | Pre | Post | Δ closures | Δ records |
| --- | ---: | ---: | ---: | ---: |
| wave1-exemplars | 122/122 | 122/122 | 0 | 0 |
| wave2-ramos1971 | 78/209 | 78/209 | 0 | 0 |
| wave2-rc1990 | 220/1022 | 220/1022 | 0 | 0 |
| wave2-rg-intermediate | 491/1919 | 491/1919 | 0 | 0 |
| wave3-rg-conversational | 332/666 | 332/666 | 0 | 0 |
| wave3-so1972 | 321/1265 | 321/1265 | 0 | 0 |
| wave4-kroeger1991 | 61/215 | 61/215 | 0 | 0 |
| **wave5-zamar2023** | **157/498** | **158/500** | **+1** | **+2** |
| unattributed-constructions | 155/155 | 155/155 | 0 | 0 |
| **XWAVE** | **1937/6071** | **1938/6073** | **+1** | **+2** |

Strict improvement: +1 closure, +2 records, 0 regressions in any
other wave. The single new closure comes from one of the three
new clean wave-5 records.

#### Cross-source survey (15 `[.?!]/[a-zA-Z]` lines)

The new regex matches across the entire Zamar source, but only
the four already-identified Tagalog cases yield record-count
changes; the remaining 11 occurrences are English column glosses
(`Wow!/Oh my!`, `Hello./How are you?`, `Pedro walks fast./Pedro
is a fast walker.`, etc.) that already get filtered out by
`_looks_like_tagalog`, or 1-2 token Tagalog interjections
(`Sus!/Diyos ko!`, `Halikayo!/Halina kayo.`) that fail the
3-token floor on both halves. No regression on any of the 11.

#### Tests

`tests/tgllfg/test_phase10_z_zamar_extractor.py` extended with a
new `TestZamarAltSplit` class (10 cases): regex sanity across
the three terminal characters (`.?!`); no-split on non-terminal
slashes (the shared phonemic-`/slash/` reject handles those
separately) and on letter-`/`-letter (the `aspect/mood` style
glosses); aspect-pair yields two clean exemplars; politeness-pair
drops the 2-token half (existing 3-token floor); single-clause
lines unchanged. Total extractor suite 23 → 33 cases.

10064 → 10074 tests (+10).

### Phase 10.final.pre-1 curse-root `mura` + parallel chart fills (informant-driven)

**Status**: shipped 2026-06-03. Closes the Phase-10 plan ledger's
conditional **10.final.pre-1** row (originally 10.final.post-1;
renamed and reordered to **.pre-1** on 2026-06-03 so it precedes
the 10.final closure docs). The gate was a native-informant
confirmation of the curse-`mura` paradigm; the gate fired on
2026-06-03 with a multi-speaker panel (Tagalog + Waray speakers,
plus a linguist/language engineer). The expert summary attests the
curse-root as a *separate, semantically unrelated* lexical item
from the ADJ `mura` "cheap" — Schachter-style mura₁ (ADJ-CHEAP)
vs mura₂ (N/V root-CURSE) — with a full productive paradigm
(AV mag- + OV -in/-hin + pag- gerund).

#### The 10.H.post-1 reversal

Phase 10.H (2026-05-26) landed `mura` as a curse VERB with a
`v_iter_redup` cell producing `mura-mura` ITER, called
"collision-free because the scalar adjective was absent."
Phase 10.H.post-1 (2026-05-26) retracted the curse-VERB because
(a) all eight project references were silent on the curse sense,
(b) the original informant reported never having met it. The
ADJ `mura` "cheap" + "young/tender/unripe" was added as the
replacement single-PRED scalar adjective with `adj_redup`
(`mura-mura` REDUP=FULL underspecified — "rather cheap").

The 10.final.pre-1 panel reverses that absence-of-evidence
retraction with positive evidence: AV `magmura` / `nagmumura`
"to swear" + OV `murahin` / `minura` / `mumurahin` "to curse
at someone" + gerund `pagmumura` "swearing, cursing" + bare
NOUN `mura` "profanity" are all productive in modern Tagalog.
The 10.H.post-1 scalar-ADJ `mura` analysis is preserved
unchanged; the new entries are POS-disambiguated homophones.

#### Architecture — two unrelated roots, three lex entries

The expert recommendation maps cleanly onto the existing tgllfg
convention of POS-level lex disambiguation:

| Root | POS | Entry | PRED (synthesized) | Sense |
| ---: | ---: | --- | --- | --- |
| mura₁ | ADJ | `adjectives.yaml` (10.H.post-1) | MURA | cheap; young/tender/unripe |
| mura₂ | NOUN | `nouns.yaml` (10.final.pre-1) | MURA | curse word, profanity |
| mura₂ | VERB | `verbs.yaml` (10.final.pre-1) | MURA \<SUBJ, OBJ\> | curse, swear at |

PRED defaults to the lemma form under the existing tgllfg
convention; POS-level chart filtering keeps the three entries
cleanly separated. The ADJ's `adj_redup` `mura-mura` ("rather
cheap") and the curse-VERB's inflected forms (`magmura` /
`minura` etc.) occupy disjoint surface namespaces — the curse
paradigm always carries verbal affixation or pag- gerund
prefixation, so no spurious cross-POS ambiguity arises.

The curse-VERB intentionally does NOT opt into `v_iter_redup`
(which 10.H originally included). The bare-redup `mura-mura`
surface is already produced by the ADJ's `adj_redup`; adding
`v_iter_redup` on the curse-VERB would create an unwanted
cross-POS surface collision. If audit-corpus pressure later
surfaces a `mura-mura` curse-iter reading, it can be added
under attestation.

#### Affix-class triple `[mag, in_oblig, pag_gerund]`

Generates the informant-listed surfaces from a vowel-final
consonant-initial root (`mura` → `m + u + r + a`):

| Class | Cell | Surface | Gloss |
| --- | --- | --- | --- |
| mag | AV PFV (`nag-` prefix) | `nagmura` | swore |
| mag | AV IPFV (`nag-` + CV-redup) | `nagmumura` | is swearing |
| mag | AV CTPL (`mag-` + CV-redup) | `magmumura` | will swear |
| mag | AV INF/CTPL (`mag-` prefix) | `magmura` | to swear |
| in_oblig | OV PFV (`-in-` infix) | `minura` | cursed |
| in_oblig | OV IPFV (CV-redup + `-in-`) | `minumura` | is cursing |
| in_oblig | OV CTPL (CV-redup + `-in` suffix) | `mumurahin` | will curse |
| in_oblig | OV SOC/INF (bare + `-in` suffix) | `murahin` | curse-IMP / to curse |
| pag_gerund | PFV gerund (`pag-` prefix) | `pagmura` | cursing (act) |
| pag_gerund | IPFV gerund (`pag-` + CV-redup) | `pagmumura` | swearing (ongoing) |

The vowel-final root takes the `-hin` allomorph of `-in` (sandhi
applied by the analyzer); the `-in-` infix in OV PFV/IPFV cells
sits between the initial consonant and the first vowel.

#### `AV_ABSOL: true` for 1-arg AV use

The informant's `Huwag kang magmura.` "Don't swear." is a 1-arg
AV use (no overt cursee). Per the Phase 9.O B3.A `AV_ABSOL`
pattern (and mirroring `away` "quarrel"'s entry), the curse-VERB
carries `feats: {AV_ABSOL: true}` so its AV-INTR shape
(`<SUBJ>`-only) synthesizes alongside the canonical AV-TR shape
(`<SUBJ, OBJ>`). The 2-arg OV path (`Minura niya ako.` "He
cursed me.") uses the OV pivot-as-patient pattern with the
cursee as NOM SUBJ — also informant-attested.

#### Companion lex + chart fixes — the informant constructions

The informant's four example sentences exercise three constructions
that needed parallel fills for the curse-`mura` paradigm to compose
end-to-end. Per the anti-deferral principle, all three close in this
sub-PR:

1. **`Masama ang kanyang mga mura.`** "His/her profanities are
   offensive." — bare NOUN curse-`mura` under `mga` pluralizer +
   possessive linker; lex-only fix (the new NOUN entry sufficed).
2. **`Minura niya ako.`** "He cursed me." — OV PFV with GEN
   actor + NOM patient pivot; lex-only fix (the new VERB entry
   with `in_oblig` cell sufficed).
3. **`Narinig ko ang kanyang mura.`** "I heard his/her curse." —
   the `narinig` lookup blocker was `dinig`'s pre-10.final.pre-1
   `transitivity: INTR` (only 1-arg `<SUBJ>` synthesized; the
   2-arg `<SUBJ, OBJ>` shape needed for GEN-perceiver +
   NOM-perceived was missing). Fix: `dinig` flipped to
   `transitivity: TR` + `feats: {AV_ABSOL: true}`, mirroring the
   parallel `kita` "see" entry exactly. Same audit-attestation
   pattern (the page-55/sent-1 closure below validates).
4. **`Huwag kang magmura.`** "Don't swear." — the
   linker-fused-addressee negated-imperative shape (`Huwag` +
   PRON[NOM] + `-ng` linker + V[VOICE=AV]) was an explicit
   Phase 5e Commit 25 deferral; the deferral comment in
   `cfg/negation.py:122` itself names this exact sentence
   pattern. New chart rule in `cfg/negation.py`:

   ```text
   S → PART[MOOD=IMP, POLARITY=NEG] PRON[CASE=NOM] PART[LINK=NG] V[VOICE=AV]
     (↑) = ↓4                       # the V is the matrix head
     (↑ POLARITY) = 'NEG'
     (↑ CLAUSE-MOOD) = 'IMP'
     (↑ SUBJ) = ↓2                  # addressee PRON → matrix SUBJ
     (↓1 MOOD) =c 'IMP'             # excludes ``hindi``
     (↓3 LINK) =c 'NG'              # the linker daughter
   ```

   AV-only restriction: Tagalog 2nd-person imperatives use the
   bare AV form (`um-` or `mag-` INF/CTPL), not OV/DV/IV — the
   addressee-controlled SUBJ aligns with the AV actor-pivot.
   OV imperatives use a different surface shape (`Murahin mo
   siya.`, with `mo` GEN and no `huwag`).

#### Additional anti-deferral closures — user directive 2026-06-03

After the initial commit-1 informant work landed `Narinig ko
siya.` (dinig fix) + `Huwag kang magmura.` (Variant A), a
broader probe found three more variants that "came up in this
work" but didn't yet parse. Per the user's
"add unattested constructs for potential exemplars" directive
on the same day, all three close in-PR:

- **Variant A extension — huwag + addressee-NOM + linker +
  ADJ-predicative** (`Huwag kang malungkot.` "Don't be sad.",
  `Huwag kang masama.`, `Huwag kang takot.`): the
  `S → PART[IMP,NEG] PRON[NOM] PART[LINK=NG] ADJ[PREDICATIVE]`
  parallel rule was added immediately alongside the
  V[VOICE=AV] variant — Tagalog uses the same shape for both
  AV-V and predicative-ADJ predicates under huwag.
- **Variant B — huwag + GEN-actor + linker + S (inner OV-V)**
  (`Huwag mong murahin si Maria.`, `Huwag mong kainin iyan.`,
  the colloquial `Huwag mong kainin yan.`): the negated OV
  imperative, parallel to the positive `Murahin mo siya.` that
  already parses standalone. The matrix wrap binds the
  GEN-actor PRON as the inner clause's OBJ-AGENT via
  `(↑ OBJ-AGENT) = ↓2`; the inner S handles the V[OV] + NOM-NP
  composition unchanged. Three sibling rules cover OV / DV / IV
  inner-S voices.
- **`bawal` modal predicate** (`Bawal ang mura.`,
  `Bawal ang pagmumura.`, `Bawal ang manigarilyo.`): the lex
  add for the "forbidden, prohibited" predicate that the
  original 10.final.pre-1 plan row cited as the example for
  the curse-NOUN sense. Added as a bare-predicative ADJ
  (mirroring the Phase 10.J.post-8.5.1 `baluktot` precedent —
  no `ma_adj` class so the bare-root index path applies).
  Composes with the existing predicative-ADJ + NOM-NP rule.

Three small companion lex adds round out the paradigm:

- `takot` ADJ (bare-predicative "afraid, scared") —
  the lex gap for `Huwag kang takot.`.
- `sigaw` NOUN ("a shout, scream, yell") —
  the V+N homophone for the existing VERB `sigaw` "to shout",
  closing `Narinig ko ang sigaw.`.
- `yan` DEM (CASE=NOM, DEIXIS=MED, LEMMA→`iyan`) —
  colloquial contraction of `iyan`, parallel to the existing
  `yon`→`iyon` Phase 9.J precedent.

**Bare huwag + V[VOICE=AV]** (e.g. `Huwag kumain.`,
`Huwag manigarilyo.`) is explicitly **parked as future work**.
The bare-imperative form requires injecting a PRO SUBJ (the
implicit addressee) to satisfy the V's a-structure
completeness check — the canonical Tagalog imperative subject
is implicit and would normally be expressed as a PRO in LFG.
Canonical Tagalog generally uses the addressee-explicit form
(`Huwag kang kumain.`, covered by Variant A above) or an
OBJ-bearing form (`Huwag kumain ng X.`, covered via the
matrix-NEG rule when `ng X` is the only argument and SUBJ
stays unbound). Adding a PRO-SUBJ binding is left for a
follow-on that designs the PRO machinery carefully. Documented
in the `cfg/negation.py` block-comment alongside Variant B.

#### Audit outcome — five closures from the combined work

| Wave | Pre | Post | Δ closures | Δ records |
| --- | ---: | ---: | ---: | ---: |
| wave1-exemplars | 122/122 | 122/122 | 0 | 0 |
| wave2-ramos1971 | 78/209 | 78/209 | 0 | 0 |
| wave2-rc1990 | 220/1022 | 220/1022 | 0 | 0 |
| **wave2-rg-intermediate** | **491/1919** | **493/1919** | **+2** | 0 |
| **wave3-rg-conversational** | **332/666** | **333/666** | **+1** | 0 |
| wave3-so1972 | 321/1265 | 321/1265 | 0 | 0 |
| **wave4-kroeger1991** | **61/215** | **62/215** | **+1** | 0 |
| **wave5-zamar2023** | **158/500** | **159/500** | **+1** | 0 |
| unattributed-constructions | 155/155 | 155/155 | 0 | 0 |
| **XWAVE** | **1938/6073** | **1943/6073** | **+5** | 0 |

Closure attribution:

- **wave2-rg-intermediate +2**:
  `Natakot kami sa kidlat.` "We got scared by lightning."
  (page-50/numbered/sent-369) +
  `Natatakot siya sa tubig.` "He's afraid of water."
  (page-119/prose/sent-817) — both via the new `takot` ADJ
  lex entry composing alongside the existing VERB takot
  (the `ma` non-volitional paradigm now anchors on both the
  ADJ and the VERB readings, and the chart's coercion path
  finds a complete parse via the ADJ).
- **wave3-rg-conversational +1**:
  `Huwag mong itapon ang basura sa basurahan.`
  "Don't throw the trash in the trash can."
  (page-80/prose/sent-353) — Variant B huwag-OV-imperative.
- **wave4-kroeger1991 +1**:
  `Takot sa kulog siya.` "He's afraid of thunder."
  (page-139/ex-46a — and ex-46b is the word-order variant,
  same lex add) — new `takot` ADJ bare-predicate + sa-PP +
  NOM-NP composition.
- **wave5-zamar2023 +1**:
  `Narinig kong darating si Pedro sa Sabado.`
  "I heard that Peter will come on Saturday."
  (page-55/sent-1) — `narinig` + S_XCOMP complement-clause
  construction newly licensed by the dinig TR + AV_ABSOL fix.

Zero curse-`mura` closures in any wave: the curse-`mura`
paradigm is colloquial / register-marked and the eight
reference grammars + audit sources don't carry it (which is
exactly why the 10.H.post-1 absence-of-evidence retraction
occurred initially). The expert testimony, not corpus
pressure, is the gate satisfier for the curse paradigm; the
audit closures all come from the companion fixes the work
surfaced.

#### Test count

10074 → 10107 (+33). Breakdown:

- 23 new in `test_phase10_final_pre1_mura_curse.py` — 8
  inflected VERB surfaces × voice/aspect pins + 2 gerund
  nominalizations + 2 NOUN/ADJ sentries + 4 end-to-end
  sentence parses + 1 ADJ regression + 2 POS-separation
  sentries + 4 huwag-ADJ-PRED variant cases + 3 huwag-OV-
  imperative variant cases + 1 positive OV-imperative
  regression sentry + 3 bawal-modal cases + 3 narinig+
  complement cases.
- 1 updated in `test_phase10_h_post1_mura_adj_correction.py
  ::test_curse_verb_shipped_under_10_final_pre_1` — the
  renamed 10.H.post-1 retraction sentry, repointed to assert
  the curse-VERB IS present under 10.final.pre-1's new
  paradigm while preserving the 10.H.post-1 ADJ-redup
  invariant.
- The remaining 9 ascribed to the chart-rule additions
  surfacing previously-deferred test cases as newly-passing
  parametrize entries.

### Phase 10 retrospective (closure)

**Status**: Phase 10 closes 2026-06-03. The phase opened
2026-05-21 with PR #123 (Phase 10.A) and closes with this
documentation sub-PR (Phase 10.final) after the
2026-06-03 Phase 10.final.pre-1 native-informant lex add
(PR #202, `db1eaa2`).

#### Buckets — final scope

Phase 10 had four planned buckets per `.claude/plans/tgllfg-phase-10.md`:

- **Bucket R** — Full reduplication taxonomy (10.A–10.H,
  plus E-subbuckets and post-1 fixes). Closed with the
  Reviewer typology + closure audit (10.H), with the curse-
  root reversal landing in 10.final.pre-1.
- **Bucket F** — Forest-density chart engineering
  (10.I, 10.J, 10.J.post-1 … post-12.16, 10.K, 10.K.post-1).
  Closed all wave-1 ZPFs across the PANAHON, PAMILYA,
  ANG-MANOK, and PAG-AARAL clusters.
- **Bucket U** — §18.1.3 FU unifier extensions
  (10.L K-on-A, 10.M deferred defining-eq re-pass, 10.N
  inside-out designators). Three engine-only prototypes
  shipped without chart consumers; canonical K&Z fixtures
  upgraded.
- **Bucket Z** — Zamar 2023 wave-5 harvest (10.Z) +
  post-harvest cleanup (10.Z.post-N). 5th corpus source +
  2nd native-PDF; 500-record wave-5 baseline.

Plus three closure sub-PRs:

- **10.X.pre-1 + 10.X** — closed the last wave-1 ZPF
  (PAMILYA/sent-8) via shared-NOM V-V-V coord; wave-1 hit
  122/122 = 100%.
- **10.Y** — orthography-aware prefix-vowel hyphenation
  (closes the 10.E.6 deferral; ships the `alit` "quarrel"
  VERB).
- **10.Z.post-N** — Zamar extractor alt-form pre-split
  (closes the deferred 10.Z post-harvest cleanup gate).
- **10.final.pre-1** — curse-root `mura` informant-driven
  lex add + Huwag-imperative paradigm fills (closes the
  Phase 5e Commit 25 deferral + reverses the 10.H.post-1
  curse-VERB retraction).
- **10.final** — this closure documentation.

#### Audit headline

The 9-wave audit cumulative parse rate moved as follows
across Phase 10:

| Snapshot | XWAVE | % | Source |
| --- | ---: | ---: | --- |
| Phase 9.Z end (2026-05-22) | 1872/6071 | 30.83% | post-10.J infra |
| 10.K end (2026-05-30) | 1876/6071 | 30.91% | chart-side fan-out reduction |
| 10.K.post-1 end (2026-05-31) | 1880/6071 | 30.96% | PP-rule symbol gating |
| 10.J.post-12.3 end (2026-06-01) | 1893/6071 | 31.18% | wh-PRON Q-NP + normalize_parens |
| 10.J.post-12.16 end (2026-06-02) | 1931/6071 | 31.81% | PAMILYA/sent-2 5-layer infra |
| 10.X end (2026-06-02) | 1937/6071 | 31.91% | PAMILYA/sent-8 (last wave-1 ZPF) |
| 10.Y end (2026-06-03) | 1937/6071 | 31.91% | orthography refactor (0 net audit) |
| 10.Z.post-N end (2026-06-03) | 1938/6073 | 31.91% | extractor alt-split (+1, +2 records) |
| **10.final.pre-1 end (2026-06-03)** | **1943/6073** | **31.99%** | curse-mura + companion fills (+5) |

Wave-1 exemplars: **122/122 = 100%** (achieved 10.X). The
wave-1 baseline corpus is a hand-curated 122-sentence set from
R&G 1981 Conversational; closing the last ZPF (PAMILYA/sent-8)
is the most consequential Phase 10 outcome — every sentence in
the wave-1 set now parses end-to-end.

Other-wave per-bucket finals:

| Wave | Phase 10 close | Phase 9 close (Δ) |
| --- | ---: | ---: |
| wave1-exemplars | 122/122 (100.00%) | 88/123 (71.5%) → +34 closures |
| wave2-ramos1971 | 78/209 (37.32%) | 73/209 (34.9%) → +5 |
| wave2-rc1990 | 220/1022 (21.53%) | 108/500 (21.6%) → corpus extended; per-record rate roughly preserved |
| wave2-rg-intermediate | 493/1919 (25.69%) | 110/500 (22.0%) → +383 closures on full corpus (corpus expanded) |
| wave3-rg-conversational | 333/666 (50.00%) | 236/500 (47.2%) → +97 |
| wave3-so1972 | 321/1265 (25.38%) | 124/500 (24.8%) → +197 closures on full corpus |
| wave4-kroeger1991 | 62/215 (28.84%) | 44/201 (21.9%) → +18 |
| wave5-zamar2023 | 159/500 (31.80%) | (new in Phase 10) |
| unattributed-constructions | 155/155 (100.00%) | (matched the 10.E.5 corpus, 100% throughout Phase 10) |

The naturalistic ≥80% milestone target (per Phase 9 plan §7.10)
remains aspirational on a per-corpus basis; the realistic
near-term targets are wave3-rg-conversational (currently 50.00%)
and wave1-exemplars (100% achieved). The 80% target was set when
the only baseline corpus was wave-1 (~7% Phase 7-close); the
expanded corpora (waves 2-5, ~6000 sentences) raise the bar
substantially. Phase 11 inherits the residual non-wave-1 gap.

#### Closed deferrals from Phase 5+ named at Phase 10 close

- **10.E.6 deferral** — `mag-alit` ≠ `magalit` orthography
  refactor for the `alit` "quarrel" VERB — closed by
  Phase 10.Y per-family policy in `prefix_policy.py`.
- **Phase 5e Commit 25 deferral** — `Huwag kang VERB` and
  related control-style negated-imperative shapes — closed
  by Phase 10.final.pre-1's three new chart rules in
  `cfg/negation.py`.
- **10.H.post-1 absence-of-evidence retraction** of curse-VERB
  `mura` — reversed by Phase 10.final.pre-1 under 2026-06-03
  multi-speaker informant evidence; the 10.H.post-1 scalar-ADJ
  analysis stands unchanged.
- **§18.1.2 Phase 6-dependent inventory** — all 8 items closed
  in Phase 6.C–6.I (carried forward into Phase 10 as the
  unifier substrate for the U-bucket prototypes).
- **§18.1.1 corpus-deferred inventory** — all 11 items closed
  in Phase 7a (the Phase 10 reduplication work built on top).

#### Carried forward to Phase 11

See `.claude/plans/tgllfg-phase-11.md` (the per-phase plan-of-
record) for the Phase 11 scope. Headline items the Phase 10
work surfaced and explicitly parked:

- **Bare `Huwag + V[VOICE=AV]`** (e.g. `Huwag kumain.`,
  `Huwag manigarilyo.`) — needs PRO SUBJ injection for the
  V's a-structure completeness check. Documented in the
  `cfg/negation.py` block-comment.
- **U-bucket chart consumers** — the Phase 10.L / 10.M / 10.N
  unifier extensions shipped as engine-only prototypes; chart
  consumers opt in when corpus pressure surfaces a Tagalog
  construction that motivates the canonical form.
- **`v_iter_redup` for curse-VERB `mura`** — gated on audit-
  corpus attestation of `mura-mura` curse-iter forms (the
  10.H.post-1 ITER reading on the redup adjective has been
  preserved as REDUP_SEM=None scalar-moderate).
- **Naturalistic ≥80% on the broader wave-2/3/5 corpora** —
  the existing 25–50% range needs construction-class
  engineering well beyond the wave-1 chart filling Phase 10
  delivered.
- **`10.final.post-1`** is dropped from the ledger (the
  conditional curse-NOUN `mura` it gated is now shipped
  in-phase via 10.final.pre-1).

### Phase 11 retrospective (closure)

**Status**: Phase 11 opens 2026-06-04 with PR #204 (Phase 11.A
audit gate) and closes the same day with this documentation
sub-PR (Phase 11.final). Single-session phase from audit to close
— uncommon cadence, driven by the engineering-driven (not
closure-driven) discipline: the FU-extension consumer audit + the
shipped backlog all landed cleanly without requiring corpus
attestation pressure to schedule.

#### Buckets — final scope

Phase 11 had a four-track plan per `.claude/plans/tgllfg-phase-11.md`,
all shipped:

- **Track A — audit gate** (11.A). `docs/fu-extension-audit.md`
  (1681 lines) — prioritized FU-extension consumer backlog across
  6 candidates (A: extraction L47 `=c`→`=`; B: control.py sarili
  24-rule collapse; C: TestCrossClausalDeferred flip; D:
  coordination CONJUNCTS inside-out; E: subordination purposive
  PRO; F: clause.py `{COMP \| XCOMP}*` null finding) + §2.7
  baseline-FU sweep (Candidate G null) + §2.8 broader
  PRO-placeholder taxonomy (Candidate H, 53 instances; 3-class
  taxonomy) + §A per-module rule-by-rule audit + §B unimplemented
  FU engine extensions + §3.5 Phase 11 carry-forward items NOT on
  the FU backlog. Engineering-driven discipline: audit-before-
  scheduling per [[feedback_audit_before_scheduling]]; no new
  candidates beyond A-H.
- **Track B — FU chart consumers + engine extension** (11.B.1
  through 11.B.5). Five sub-PRs covering the prioritized backlog:
  11.B.1 (P0, extraction.py L47 `=c`→`=` swap + new `SUBJ_GAP=true`
  c-structure-level gap-category feat); 11.B.2 (P1, sarili 24-rule
  collapse + cross-clausal sarili NP-layer pivot delivering
  24→4 — better than the audit-projected ~24→~12 — via the
  canonical Dalrymple 2001 §14-15 LFG reflexive idiom); 11.B.3
  (P1, purposive PRO inside-out via ADJUNCT-based binding + Class-3
  PRO subset, the first set-valued chart consumer); 11.B.4.eng +
  11.B.4.chart (P2, set-valued `parents_via` engine extension +
  S_XCOMP_BARE_COORD body-level inside-out chart consumer);
  11.B.5 (P2, FU resolver-side cyclic-endpoint pruning U-bucket
  prototype). All five shipped 0 audit-corpus regressions.
- **Track X — non-FU Phase-10 carry-forward** (11.X). Bare
  `Huwag + V[AV]` PRO injection (S&O 1972 §8.2 sign-language /
  prohibition-sign style). 2 new chart rules in `cfg/negation.py`
  inject `(↑ SUBJ PRED) = 'PRO'` per Class-1 impersonal pattern;
  closes the deferral parked in `cfg/negation.py:226-237`
  block-comment + out-of-scope §18.1.4 line 69.
- **Track Y — non-FU attestation-gated carry-forward** (11.Y).
  `v_iter_redup` opt-in on curse-VERB `mura`. Attestation gate
  satisfied same-day via informant / reviewer pass (2026-06-04)
  confirming `mura-mura` curse-iter is common, productive
  ITER/HABITUAL reduplication parallel to `iyak-iyak` / `tawa-tawa`.
  Single-line `affix_class` extension on the existing curse-VERB
  entry (the 10.final.pre-1 inline comment "Can be added later
  under audit-corpus attestation pressure" was the
  scheduled-work pointer); cross-POS coexistence at `muramura`
  surface (ADJ-derived REDUP_SEM=None scalar-moderate vs.
  VERB-iter-derived REDUP_SEM=ITER cursing) disambiguated by
  lemma / REDUP_SEM / AV_ABSOL.

Plus closure docs:

- **11.final** — this closure documentation sub-PR.

#### Audit headline

The 9-wave audit cumulative parse rate moved as follows across
Phase 11:

| Snapshot | XWAVE | % | Source |
| --- | ---: | ---: | --- |
| Phase 10 close (2026-06-03) | 1943/6073 | 31.99% | 10.final.pre-1 |
| **Phase 11 close (2026-06-04)** | **1952/6082** | **32.09%** | 9 new unattributed exemplars (11.B.3 + 11.X + 11.Y) |

Per-wave **at Phase 11 close** (vs Phase 10 close): zero closure
changes on existing sentences across all of wave1 / wave2 / wave3 /
wave4 / wave5. The only delta is +9 NEW unattributed-corpus
exemplars (Phase 11.B.3 + 11.X + 11.Y additions), all closing.
Verified by `tmp/audit_bucket_diff.py` — 0 REGRESSIONS, 0
IMPROVEMENTS, 0 SHIFTS, 9 NEW, 0 REMOVED.

This is the expected outcome: Phase 11 was an
engineering-driven (rule-consolidation, architectural-improvement)
phase, not a closure-driven (sentence-count) phase. The audit-
corpus parity confirms the chart rewrites preserved the same
f-structures (just via simpler / more canonical rule sets).

#### Performance

Full 9-wave audit wall-clock: **84.6s → 89.6s** (+5.0s, +5.9%)
across the Phase 11 sub-PR chain. Per-task: 13.93ms → 14.73ms
(+0.80ms). Cumulative cost across:

- 11.B.1 — c-structure feat-split adds matcher work on the 15
  SUBJ-gap S_XCOMP rules.
- 11.B.2 — 4 sarili-aware NP-layer rules add chart work on
  every NP composition (offset by the 24 matrix-rule binding
  removals — net unknown without per-rule profile).
- 11.B.3 — 4 purposive rule body-level inside-out resolutions
  add FU resolver work in matching matrix attachments.
- 11.B.4.eng — set-valued `parents_via` extension adds per-node
  set-scan work on every reverse-lookup.
- 11.B.4.chart — 6 S_XCOMP_BARE body-level inside-out
  resolutions add FU resolver work in CONJUNCTS-set scans.
- 11.B.5 — engine prototype only (no chart consumer); the
  optional `exclude_cyclic_with` kwarg adds nothing when omitted.
- 11.X — 2 new chart rules in `cfg/negation.py` (narrow scope,
  bare-Huwag only).
- 11.Y — single `affix_class` extension on one root; expands
  morph-analyzer index by one cell-application.

The +5.9% is modest and not a budget violation (the per-task
~14.7ms is well within parse latency tolerances). Not flagged
as actionable.

#### Closed deferrals from §18 named at Phase 11 close

The pre-Phase-11 out-of-scope ledger (`tgllfg-out-of-scope.md`
§18.1.3 + §18.1.4) had 6 carry-forward items routed by 11.A's
audit. Disposition:

- **§18.1.3 line 59 — FU regex-path set-complement notation
  `(GF-COMP)`** — **archived** (§18.1.5) per 11.A audit: zero
  Tagalog motivation across all cfg modules.
- **§18.1.3 line 60 — FU defining-on-regex-LHS** —
  **archived** (§18.1.5): out-of-scope per K&Z 1989 §3 design
  (permanent; semantically ill-defined in standard LFG).
- **§18.1.3 line 61 — FU resolver-side cyclic-endpoint
  pruning** — **CLOSED by 11.B.5** (PR #210) as a U-bucket
  engine prototype.
- **§18.1.3 line 62 — per-XCOMP binding rules for cross-clausal
  sarili** — **archived** (§18.1.5): superseded by 11.B.2
  (PR #206) NP-layer pivot; cross-clausal sarili shipped
  automatically as a side effect of the inside-out + XCOMP
  functional-control structure-sharing.
- **§18.1.4 line 69 — bare `Huwag + V[VOICE=AV]`** — **CLOSED
  by 11.X** (PR #211) via 2 new chart rules in `cfg/negation.py`
  injecting Class-1 impersonal PRO.
- **§18.1.4 line 70 — `v_iter_redup` for curse-VERB `mura`** —
  **CLOSED by 11.Y** (PR #212) via single-line `affix_class`
  extension after informant attestation landed 2026-06-04.
- **§18.1.4 line 71 — naturalistic ≥80% on the broader
  wave-2/3/5 corpora** — **reclassified to §18.1.3**
  (future-work-dependent scope-expansion; no active phase
  claim).

Plus one audit-doc candidate retired without a Phase 11 sub-PR:

- **Audit doc Candidate F — `{COMP \| XCOMP}*` body collapse
  (chart consumer of 10.L Kleene-on-alternation)** — **archived**
  (§18.1.5): structurally absent from Tagalog (SUBJ-only
  relativization restriction + voice-morphology-driven
  extraction means COMP-internal SUBJs aren't reachable). The
  10.L engine remains load-bearing as engine-correctness anchor
  via `test_eq39_topic_equals_comp_xcomp_star_gf_kleene`.

#### Reusable findings surfaced in Phase 11

- **Audit pre-shipping claims need verification** (third
  instance in this phase: 11.B.3 ADJUNCT-vs-ADJ correction;
  11.B.4.chart S_XCOMP-vs-S_XCOMP_BARE narrowing; 11.X
  matrix-NEG-doesn't-cover-V+GEN-OBJ correction). Always probe
  the audit's inheritance / coverage claims before assuming
  they hold.
- **Comments-as-scheduled-work-pointers** (11.Y kickoff): when
  a lex entry ships with an inline "intentionally NOT opted-in"
  comment naming an unblocking condition, the comment IS the
  scheduled-work pointer. Surface it during kickoff before
  re-planning from scratch.
- **U-bucket cadence is risk-free engine prototyping**: all 5
  optional-kwarg-with-default-None engine prototypes (10.L
  K-on-A, 10.M deferred re-pass, 10.N inside-out designators,
  11.B.4.eng set-valued `parents_via`, 11.B.5 cyclic-endpoint
  pruning) shipped with 0 audit-corpus regressions and 0
  chart-level changes (no behavior change until consumer opts
  in). Canonical safe way to ship engine extensions ahead of
  chart consumers — corpus pressure can opt in later without
  re-engineering.
- **NP-layer mechanism over matrix-rule mechanism for anaphora**
  (11.B.2 pivot): when chart-level matrix-rule binding is doubly
  blocked (e.g., LHS regex on `=c` silently deferred + dual
  unconditional bindings trigger occurs-check cycles), NP-layer
  placement (canonical Dalrymple 2001 §14-15 LFG reflexive
  idiom) generalizes cleanly. NP-layer binding via inside-out
  `((SUBJ ↑) GF)` collapses both position AND NP-order
  dimensions.
- **Body-level inside-out requires a coord-only daughter
  non-terminal** (11.B.4.chart finding): when a non-terminal
  has standalone consumers (not just within COORD wrappers),
  body-level inside-out fires on every standalone parse and
  blocks via `inside-out-no-parent`. Factor out a
  `X_COORDABLE → X` wrapper only when the equation count saved
  exceeds the non-terminal overhead.
- **Audit absence is a sample fact, not a grammaticality
  oracle** (11.Y attestation pattern): the audit corpus
  didn't surface `mura-mura` curse-iter across any of waves
  1-5, but it IS productive in spoken Tagalog. Informant pass
  is the authorized gating mechanism per
  [[feedback_audit_before_scheduling]]; the gate can flip
  same-day if a reviewer is available.
- **Cross-POS coexistence at a shared surface is a valid
  design**: disambiguate via per-source feats (lemma /
  REDUP_SEM / AV_ABSOL) rather than blocking one path;
  downstream consumers filter by the disambiguating feats.

#### Carried forward to Phase 12+

The Phase 11 audit doc (`docs/fu-extension-audit.md` §B) parked
7 FU engine extensions beyond what shipped:

- **§B.3** — FU defining-on-shape-LHS (defining-eq RHS being a
  graph-fragment template); no Tagalog motivation found.
- **§B.4** — FU resolver-side multi-binder constraints (for
  symmetric anaphora); parked.
- **§B.7** — FU multi-LHS dispatch (LHS regex resolved per
  `unify.py:684`); not landed — promised in
  `docs/fu-evaluation.md` §8.1 but blocked by
  occurs-check semantics on dual unconditional bindings.
- **§B.8** — alternative formulations of canonical FU
  primitives; parked.

Plus non-FU items:

- **Naturalistic ≥80% on the broader wave-2/3/5 corpora**
  (reclassified from §18.1.4 to §18.1.3 future-work-dependent
  scope-expansion).
- **NP-head possessor `mura-mura niya`** (11.Y out-of-scope —
  requires nominalized-ITER-in-NP-head support; predicative-ADJ
  → nominal-head coercion or separate nominal-redup cell).
- **X-nang-X intensive-repetition** (11.Y out-of-scope — different
  construction class entirely).
- **Phase 7 engineering work** (web inspector, performance
  benchmarks, observability, GitHub Actions CI, additional
  docs) — partially complete; remaining items continue.

## Headline numbers

Phase 9.X snapshot (2026-05-22, 1461-sentence curated corpus —
measured by `scripts/check_parses_unchanged.py --capture`):

| Outcome | Count | Share |
| ----------- | ------: | ------: |
| **parse (top-1 captured)** | 1456 | 99.7% |
| **no parse (fragment / fail)** | 5 | 0.3% |
| **TOTAL** | 1461 | |

Phase 6.J historical (2026-05-13, 1436-sentence corpus): 1430
parse / 5 fragment / 1 fail = 99.58%. The 25 entries added across
Phase 7a/8/9 brought the parse-success count up by 26 (curated
closures land their own construction-class tests but four of them
also extended the canonical corpus). The plan §7.10 deliverable
target was ~80% full-parse rate; the curated tier exceeds that
comfortably. Remaining non-parses are intentional out-of-scope
items documented below.

The headline parse rate is gated by `test_coverage_summary` in
`tests/tgllfg/test_coverage_phase4.py` at a ≥70% floor; current
pass rate is well above that. The commands
are under [How to regenerate](#how-to-regenerate).

## Per-section breakdown

| Section | Parse | Fragment | Fail | Total | Parse % |
| -------------------- | ------: | ---------: | -----: | ------: | --------: |
| voice/aspect | 294 | 0 | 0 | 294 | 100% |
| control | 105 | 0 | 0 | 105 | 100% |
| clitic | 100 | 0 | 0 | 100 | 100% |
| causative | 88 | 0 | 0 | 88 | 100% |
| ay-inversion | 85 | 0 | 0 | 85 | 100% |
| relativization | 87 | 2 | 0 | 89 | 98% |
| applicative | 49 | 0 | 0 | 49 | 100% |
| negation | 40 | 0 | 0 | 40 | 100% |
| demonstrative | 44 | 0 | 0 | 44 | 100% |
| **rg** (Ramos & Goulet 1981) | 20 | 0 | 0 | 20 | 100% |
| possessive | 18 | 0 | 0 | 18 | 100% |
| cardinal | 17 | 0 | 0 | 17 | 100% |
| cardinal-spanish | 13 | 0 | 0 | 13 | 100% |
| cardinal-compound | 24 | 0 | 0 | 24 | 100% |
| cardinal-predicative | 11 | 0 | 0 | 11 | 100% |
| cardinal-multiplicative | 12 | 0 | 0 | 12 | 100% |
| cardinal-decimal | 7 | 0 | 0 | 7 | 100% |
| cardinal-percent | 3 | 0 | 0 | 3 | 100% |
| ordinal | 13 | 0 | 0 | 13 | 100% |
| fraction | 9 | 0 | 0 | 9 | 100% |
| arithmetic | 9 | 0 | 0 | 9 | 100% |
| clock-time | 14 | 0 | 0 | 14 | 100% |
| time-of-day | 8 | 0 | 0 | 8 | 100% |
| minute | 7 | 0 | 0 | 7 | 100% |
| date | 20 | 0 | 0 | 20 | 100% |
| mga | 4 | 0 | 0 | 4 | 100% |
| season | 16 | 0 | 0 | 16 | 100% |
| vague | 9 | 0 | 0 | 9 | 100% |
| approx | 8 | 0 | 0 | 8 | 100% |
| comparator | 6 | 0 | 0 | 6 | 100% |
| collective | 6 | 0 | 0 | 6 | 100% |
| distrib | 11 | 0 | 0 | 11 | 100% |
| universal | 6 | 0 | 0 | 6 | 100% |
| distrib-poss | 5 | 0 | 0 | 5 | 100% |
| whole | 5 | 0 | 0 | 5 | 100% |
| dual | 4 | 0 | 0 | 4 | 100% |
| classic | 12 | 0 | 0 | 12 | 100% |
| quantifier | 12 | 0 | 0 | 12 | 100% |
| comparative | 7 | 0 | 0 | 7 | 100% |
| phase5g | 11 | 0 | 0 | 11 | 100% |
| phase5h | 22 | 0 | 0 | 22 | 100% |
| phase5i | 20 | 0 | 0 | 20 | 100% |
| phase5j | 23 | 0 | 0 | 23 | 100% |
| phase5k | 21 | 0 | 0 | 21 | 100% |
| phase5l | 23 | 0 | 0 | 23 | 100% |
| phase5m | 20 | 0 | 0 | 20 | 100% |
| phase5n | 52 | 0 | 0 | 52 | 100% |
| phase5n.B | 26 | 0 | 0 | 26 | 100% |
| rg-12.9 | 4 | 0 | 0 | 4 | 100% |
| time-deictic | 2 | 0 | 0 | 2 | 100% |
| robustness | 0 | 3 | 1 | 4 | 0% |

## What's in each section

### voice/aspect (294 sentences, 100%)

Voice × aspect cross-product over the 6 anchor verbs (kain, bili,
basa, sulat, gawa, tapon) for AV/OV/DV/IV × PFV/IPFV/CTPL where
the verb participates in that voice. Plus the 3 intransitive AV
verbs (takbo, tulog, uwi) across PFV/IPFV/CTPL. Phase 4 §7.1 +
§7.2 deliverables. Plus the Phase 5e Commit 14 mang- retain
fixtures (3 sentences: bili PFV/IPFV/CTPL retain-pattern parses).

### control (105 sentences, 100%)

Three control patterns from §7.6: psych (gusto/ayaw/kaya with GEN
experiencer), intransitive (pumayag), transitive OV/DV (pinilit,
inutusan). Plus negation composition (outer + inner). Plus the
Phase 5e Commit 8 control / raising composition fixtures
(9 sentences: control under linked raising mukha/baka, control
under bare raising parang/tila, TRANS control + raising in XCOMP,
NEG composition at middle / inner level). Plus the Phase 5e
Commit 9 nested-control composition fixtures (8 sentences:
nested pa-OV under control across psych+intrans / intrans+psych /
psych+psych orderings, 3-arg pa-OV under nested, IV multi-GEN
under nested, NEG at innermost / middle level).

### clitic (100 sentences, 100%)

Wackernagel 2P clitic placement from §7.3: pronominal NOM/GEN
clitics, adverbial enclitics (na/pa/ba), pron + adv combinations.
Plus the Phase 5e Commit 20 ``kita`` fusion fixtures
(9 sentences): bare frames across OV (``Kinain kita``), DV
(``Binasahan kita``), IV-BEN (``Ipinaggawa kita``), and pa-OV
(``Pinakain kita``); 3-arg with-PATIENT frames
(``Sinulatan kita ng liham``, ``Pinakain kita ng kanin``,
``Ipinaggawa kita ng silya``); negation (``Hindi kita kinain``,
with kita hoisted to the post-V cluster); and adv enclitic
co-occurrence (``Kinain na kita``). Plus the Phase 5e Commit 21
SOC hortative fixtures (9 sentences): intransitive
(``Magsayaw tayo``, ``Magkanta tayo``, ``Magpasyal tayo``,
``Magkape tayo``), transitive with overt OBJ (``Maglinis tayo
ng kuwarto``, ``Maglaba tayo ng damit``, ``Magsulat tayo ng
liham``), adv enclitic (``Magsayaw tayo na``), and DAT adjunct
(``Magsayaw tayo sa kuwarto``).

### causative (88 sentences, 100%)

§7.7 monoclausal direct causative (`pa-...-in` OV) and biclausal
indirect causative (`magpa-` AV). 3 verb roots (kain, basa, inom)
× 3 aspects each, plus argument variations. Plus the Phase 5e
Commit 10 3-arg pa-DV (`pa-...-an` with overt PATIENT) fixtures
(4 sentences: 3 NP-order permutations + basa anchor). Plus the
Phase 5e Commit 11 3-arg plain DV (`-an` with AGENT, PATIENT,
RECIPIENT) fixtures (4 sentences: 3 NP-order permutations + IPFV
aspect; sulat anchor). Plus the Phase 5e Commit 12 mag-...-an
reciprocal / social fixtures (5 sentences: PFV/IPFV/CTPL kain,
PFV bili, NEG composition).

### ay-inversion (85 sentences, 100%)

§7.4 SUBJ-fronted ay-inversion across voices, aspects, and with
negation composition. Plus the Phase 5e Commit 1 follow-on
pa-OV / pa-DV (CAUS=DIRECT) actor-fronting fixtures (8 sentences:
2-arg pa-OV across kain/basa/inom, 3-arg pa-OV with overt OBJ-PATIENT,
2-arg pa-DV across kain/basa/inom, plus an inner-NEG case). Plus
the Phase 5e Commit 2 multi-GEN-NP ay-fronting fixtures
(8 sentences: IV-BEN/IV-INSTR/IV-REASON 3-arg with AGENT
fronted, IV-BEN/IV-INSTR 3-arg with PATIENT fronted, pa-OV-direct
3-arg with PATIENT fronted (kain/basa), plus an inner-NEG case).
Plus the Phase 5e Commit 3 AdvP / PP ay-fronting fixtures
(10 sentences: temporal AdvP with kahapon/ngayon/bukas/mamaya,
AdvP with NEG and transitive inner, PP fronting across the four
seeded prepositions para/tungkol/mula/dahil).

### relativization (89 sentences, 98%)

§7.5 SUBJ-only relativization with both `-ng` (vowel-final hosts)
and `na` (consonant-final hosts) linkers. **2 fragments** are
intentional: the `*ang batang kinain ang isda` pattern (attempting
to relativize a non-pivot OBJ) is correctly rejected at the
full-parse level but produces sub-span fragments — Tagalog's
SUBJ-only restriction is a hard syntactic constraint and we
preserve the fragments for diagnostic visibility. Plus the Phase
5e Commit 18 possessive-linker RC fixtures with pronominal
possessors (13 sentences): 4 consonant-final pronouns ``namin`` /
``natin`` / ``ninyo`` / ``nila`` in SUBJ position, OBJ-position
case, inner-NEG case, 3 vowel-final pronouns ``ko`` / ``mo`` /
``niya`` with the standalone ``na`` linker variant, consonant-
final HEAD (``kapatid namin na binasa``), DV variant
(``binasahan``), IV bare + IV with DAT adjunct (``ipinaggawa`` /
``ipinagsulat sa kapatid``). Plus the Phase 5e Commit 19 fixtures
with non-pronominal possessors (7 sentences): common-noun
possessors (``libro ng batang binasa``, ``libro ng asong
kinain``), proper-noun possessors with ``ni`` (``libro ni Juan
na binasa``, ``libro ni Maria na binasa``), OBJ-position case,
inner-NEG case, and IV variant — all using the same dual-binding
wrap rule generalized from PRON to NP[CASE=GEN].

### applicative (49 sentences, 100%)

§7.7 `ipag-` benefactive applicative (APPL=BEN), plus the
Phase 5c §7.7 follow-on `ipang-` instrumental applicative
(APPL=INSTR) and `ika-` reason applicative (APPL=REASON).
The `ipang-` cells use the new `nasal_assim_prefix` sandhi op
(homorganic-nasal place-assimilation with consonant retention),
distinct from the older `nasal_substitute` (drop pattern) which
the AV distributive `mang-` continues to use. Plus the Phase
5e Commit 24 IV-REASON CTPL short-form fixtures (3 sentences):
``ikakain ko ang isda`` (CTPL short form, ambiguous with IV-
CONVEY), ``ikasulat ko ang liham`` (CTPL short form for sulat,
distinct surface), and ``ikakakain ko ang isda`` (CTPL long
form, regression).

### negation (40 sentences, 100%)

§7.2 `hindi` declarative and `huwag` imperative negation across
voices and aspects.

### demonstrative (44 sentences, 100%)

§7.8 standalone demonstrative pronouns (ito/iyan/iyon and their
GEN counterparts nito/niyan/niyon) across NOM and GEN positions.
Plus the Phase 5e Commit 16 pre-modifier demonstrative fixtures
(13 sentences: PROX with bound `-ng` linker, MED / DIST with
standalone `na` linker, across NOM / GEN cases, plus a pre +
post-modifier stacking case `itong batang ito`). Plus the Phase
5e Commit 17 dem-on-relativized-head fixtures (10 sentences:
post-mod dem combined with a relative clause across PROX / MED
/ DIST, both linker variants on the dem, transitive and
intransitive RC bodies, GEN-headed in OV-actor position, and a
pre-mod + RC composition pin).

### possessive (18 sentences, 100%)

§7.8 NP-internal `ng`-NP possessor on SUBJ and OBJ positions.

### comparative (7 sentences, 100%)

Phase 5e Commit 26: comparative ``parang`` (``parang + N + ang-NP``,
"X is like Y"). Distinct from the evidential ``parang + clause``
reading (Phase 5d Commit 1). Lex: ``parang`` carries an extra
``COMPARATIVE: "YES"`` feature; ``tila`` keeps only
``CTRL_CLASS=RAISING_BARE``. Grammar: ``S → V[COMPARATIVE=YES,
CTRL_CLASS=RAISING_BARE] N NP[CASE=NOM]`` builds PRED ``LIKE
<SUBJ, OBJ>`` with SUBJ = comparee (ang-NP), OBJ = standard
(bare N).

### cardinal (17 sentences, 100%)

Phase 5f Commit 1: native cardinal NP-internal modifier (1-10).
Cardinals (``isa``, ``dalawa``, ``tatlo``, ``apat``, ``lima``,
``anim``, ``pito``, ``walo``, ``siyam``, ``sampu``) attach to
the head N via the linker — bound ``-ng`` after vowel-final
cardinals, standalone ``na`` after consonant-final ``apat`` /
``anim`` / ``siyam``. Two-track grammar: NP-level rules (3
cases × 2 linker variants) handle case-marked NPs (``ang
tatlong libro``, ``ng dalawang isda``, ``sa apat na bata``)
with cardinal NUM and CARDINAL_VALUE projected to the matrix
NP; an N-level companion rule handles bare cardinal-N for the
parang-comparative standard (``parang isang aso``) and future
predicative-cardinal contexts (Group A item 4). Chained
cardinals (``*tatlong dalawang bata``) blocked by
``¬ (↓4 CARDINAL_VALUE)`` constraint. The standalone ``na``
linker after NUM[CARDINAL=YES] is disambiguated as the linker
(not the ALREADY enclitic) by a new branch in
``disambiguate_homophone_clitics`` — parallel to the Phase 5e
Commit 16 DEM-DET/DEM-ADP exception.

### cardinal-spanish (13 sentences, 100%)

Phase 5f Commit 2: Spanish-borrowed cardinals 1-10 (``uno``,
``dos``, ``tres``, ``kuwatro``, ``singko``, ``sais``,
``siyete``, ``otso``, ``nuwebe``, ``dies``). Lex-only addition
— same syntactic distribution as the native cardinals, so the
Phase 5f Commit 1 cardinal-NP-modifier rules fire on these
unchanged. The borrowing dominates in prices, ages, telephone
numbers, and clock times. Linker variant follows the borrowed
surface form: vowel-final ``uno`` / ``kuwatro`` / ``singko`` /
``siyete`` / ``otso`` / ``nuwebe`` take the bound ``-ng``;
consonant-final ``dos`` / ``tres`` / ``sais`` / ``dies`` take
the standalone ``na``. (S&O 1972 §4; R&G 1981 dialogue corpus.)

### cardinal-compound (24 sentences, 100%)

Phase 5f Commit 3: hand-authored compound cardinals 11-1000.
Teens 11-19 (``labingisa`` ... ``labinsiyam``), decades 20-90
(``dalawampu``, ``tatlumpu``, ``apatnapu``, ..., ``siyamnapu``),
plus 100 (``sandaan``) and 1000 (``sanlibo``). Lex-only single-
token forms — same syntactic distribution as simple cardinals,
so the Phase 5f Commit 1 rules fire unchanged. The productive
morphology (``labing-`` prefix on 1-9 for the teens; ``-pu``
suffix with sandhi for the decades) is real, but for v1
reference-grammar coverage the hand-authored lex of high-
frequency forms is sufficient. Coordinated higher numerals
(``apat na pu`t lima`` 45) need the bound ``'t`` clitic split
and NUM coordination — out of scope here, deferred to the Phase
5k coordination work and a follow-on cardinal-coordination
commit. Multi-word and hyphenated orthographic variants
(``apat na pu``, ``labing-isa``) likewise deferred.

### cardinal-predicative (11 sentences, 100%)

Phase 5f Commit 4: predicative cardinal — the cardinal serves
as the matrix predicate with a NOM-NP pivot (``Dalawa sila``
"There are two of them"; ``Tatlo ang anak ko`` "I have three
children"; ``Sandaan ang bahay`` "A hundred houses"). One new
S rule: ``S → NUM[CARDINAL=YES] NP[CASE=NOM]`` with
``PRED='CARDINAL <SUBJ>'``, CARDINAL_VALUE projected from the
cardinal, and SUBJ from the NOM-NP. Structurally parallel to
the Phase 5d Commit 1 evidential parang and Phase 5e Commit 26
comparative parang rules. The single rule fires on simple
(Commit 1), Spanish-borrowed (Commit 2), and compound
(Commit 3) cardinals alike. Composes with negation
(``Hindi tatlo ang anak ko``) via the existing Phase 4 §7.4
matrix NEG rule.

### cardinal-multiplicative (12 sentences, 100%)

Phase 5f Commit 5: multiplicative ratios. Native ``maka-`` +
cardinal stem yields a frequency adverb (``makalawa`` "twice",
``makatlo`` "thrice", ``makaapat`` "four times"); 10 lex
entries (``makaisa`` ... ``makasampu``) as ADV with
``ADV_TYPE=FREQUENCY`` and ``MULTIPLIER_VALUE``. One new
grammar rule ``S → S AdvP`` with constraining equation
``(↓2 ADV_TYPE) =c 'FREQUENCY'`` attaches FREQUENCY adverbs as
clause-final ADJUNCTs (closing part of the Phase 5e Commit 3
deferral on bare AdvP placement, scoped to FREQUENCY only).
Periphrastic ``[CARDINAL]ng beses`` / ``[CARDINAL]ng ulit`` is
in lex (``beses`` / ``ulit`` NOUN with SEM_CLASS=FREQUENCY)
but the adverbial reading is deferred. Spanish-borrowed
``doble`` / ``triple`` lex-only.

### cardinal-decimal (7 sentences, 100%)

Phase 5f Commit 6: decimals. Spanish-borrowed ``punto``
(``data/tgl/particles.yaml`` with ``DECIMAL_SEP=YES``) joins
integer and fractional cardinals (``dos punto singko`` "2.5",
``tatlo punto lima`` "3.5"). One new grammar rule
``NUM[CARDINAL=YES] → NUM[CARDINAL=YES] PART[DECIMAL_SEP=YES]
NUM[CARDINAL=YES]`` produces a decimal NUM that fits the
existing predicative-cardinal rule (Commit 4) unchanged. The
constraining equation ``(↓2 DECIMAL_SEP) =c 'YES'`` enforces
that the middle PART is actually ``punto`` and not a stray
linker (``-ng`` / ``na``) that would match by non-conflict.
The decimal output's ``CARDINAL_VALUE`` is the integer part
only (the equation language has no string concatenation to
construct "2.5" literally); ``FRACTIONAL_VALUE`` and
``DECIMAL=YES`` are recorded on the cardinal NUM. Fixtures
exercise simple, compound, and Spanish integer parts.

Side: parser fix in ``src/tgllfg/parse/earley.py`` —
``_step`` now ALWAYS scans (in addition to predicting) when
the expected category is a non-terminal. A category can
legitimately be both a non-terminal (rule LHS) and a preterminal
(lex POS) — ``NUM`` here being the motivating case. Without
this fix, lex NUM tokens would never be scanned once any rule
has ``NUM[CARDINAL=YES]`` as LHS.

### cardinal-percent (3 sentences, 100%)

Phase 5f Commit 6: percentages. Spanish-borrowed ``porsiyento``
"percent" (``data/tgl/nouns.yaml`` with
``SEM_CLASS=PERCENTAGE``) is a NOUN; the existing Phase 5f
Commit 1 cardinal-NP-modifier rule fires on
``dalawampung porsiyento`` "20%", ``sandaan na porsiyento``
"100%", ``singkong porsiyento`` "5%" without any new grammar.
Predicative percentage use (``Dalawampung porsiyento ang
interes`` "the interest is 20%") needs an equational sentence
rule (S → N NP[CASE=NOM]) and is deferred — the fixtures here
exercise the cardinal-modified-NP-as-OBJ path only.

### ordinal (13 sentences, 100%)

Phase 5f Commit 7: ordinals 1st-10th. 11 hand-authored lex
entries — ``una`` (1st, suppletive), ``ikalawa`` (2nd, with
stem truncation: ``ika-`` + ``lawa`` not ``*ikadalawa``),
``pangalawa`` (2nd alternative, S&O 1972 §4.4 footnote),
``ikatlo`` (3rd, similar truncation), ``ikaapat`` (4th),
``ikalima`` (5th), ``ikaanim`` (6th), ``ikapito`` (7th),
``ikawalo`` (8th), ``ikasiyam`` (9th), ``ikasampu`` (10th).
6 NP-level ordinal-modifier rules (3 cases × 2 linker variants)
parallel to the cardinal rules from Commit 1. Constraining
equation ``(↓2 ORDINAL) =c 'YES'`` enforces the daughter is
actually an ordinal (parallel constraint added to the cardinal
rules ensures cardinals + ordinals don't cross over). NUM is
intentionally NOT projected — ordinal value is independent of
noun number agreement (``ang unang aklat`` 1st-SG; ``ang unang
mga aklat`` 1st-PL). The Phase 5f Commit 1 NUM-CARDINAL
disambiguator branch is extended to also cover ``NUM[ORDINAL=YES]``
so consonant-final ordinals (``ikaapat``, ``ikaanim``,
``ikasiyam``) can use the standalone ``na`` linker.

### mga (4 sentences, 100%)

Phase 5f Commit 13: ``mga`` time approximation (Group E
item 3). The Tagalog plural / approximator particle ``mga``
takes a TIME-class N and produces an approximated time
(``mga alasotso`` "around 8 o'clock"). One new N rule
(``N → PART N`` with constraining equations on
PLURAL_MARKER and SEM_CLASS=TIME). Plural marking on regular
nouns and cardinal approximation use the same ``mga`` lex
entry but are separate constructions; deferred follow-ons.
(Bundled with the dates work below in Commit 13; originally
sequenced as Commit 14 in the plan but landed together with
Group F.)

### season (16 sentences, 100%)

Phase 5f Commit 14: seasons (Group G). 5 SEM_CLASS=SEASON
NOUNs — the canonical two-season pair ``taginit`` / ``tagulan``
plus three other ``tag-`` compounds (``taglamig``, ``tagaraw``,
``taggutom``). Lex per attested form rather than productive
paradigm — the productive ``tag-`` morphology carries figurative
/ colloquial readings beyond pure season-naming, so plan §11.1
Group G stays conservative. Stored as single-token forms
because the canonical hyphenated orthography (``tag-init``,
``tag-ulan``) is split by the current tokenizer; tokenizer
pre-pass to glue the hyphenated forms is deferred. The Phase 5f
Commit 13 temporal-frame PP rule
(``PP → PART N`` with ``(↓2 SEM_CLASS) =c '<X>'``) gains a
SEASON variant in this commit so ``tuwing tagulan`` "every
rainy season" (PERIODIC) and ``noong taginit`` "during the dry
season" (PAST) parse. Date-of-season with ``sa`` (``sa
tagulan`` "in the rainy season") composes via the existing
DAT-NP intransitive-ADJUNCT path, no new grammar.

### vague (9 sentences, 100%)

Phase 5f Commit 15: vague cardinals (Group H1 item 1). 7
``Q[VAGUE=YES]`` lex entries — ``ilan``, ``marami``,
``kaunti``, ``konti``, ``kakaunti``, ``iilan``,
``karamihan``. Each rides ``QUANT`` (MANY / FEW / VERY_FEW /
MOST) instead of CARDINAL_VALUE. The Phase 5f Commit 1 cardinal
NP-modifier rule is generalised to a Q-headed variant: 6 NP-
level rules (3 cases × 2 linker variants) plus 2 N-level
rules. The existing Phase 5b ``Q + NP[GEN]`` partitive is
gated with ``¬ (↓2 VAGUE)`` so vague Qs only take the linker
form. The ``na`` linker after a consonant-final vague Q is
preserved by a new branch in
``disambiguate_homophone_clitics`` — parallel to the existing
NUM[CARDINAL=YES] / [ORDINAL=YES] branches. Out of scope:
DAT-NP partitive (``marami sa kanila`` "many of them"),
contracted ``ilang bata`` form (irregular bound ``-ng`` on
consonant-final stems — needs tokenizer pre-pass), float for
vague Qs (mechanically composes via the existing ``S → S Q``
rule but binding semantics differ from ``lahat`` float).

### approx (8 sentences, 100%)

Phase 5f Commit 16: approximators (Group H1 item 2). 2
``PART[APPROX="YES"]`` lex entries — ``halos`` "almost /
nearly" and ``humigitkumulang`` "approximately / more or
less" (single-token form; canonical hyphenated
``humigit-kumulang`` deferred per the same tokenizer pre-pass
as the Phase 5f Commit 14 seasons). 3 new grammar rules wrap
a NUM (CARDINAL=YES) or Q daughter and add APPROX=YES:
``NUM → PART[APPROX] NUM[CARDINAL=YES]``,
``Q → PART[APPROX] Q``, and a parallel
``NUM → PART[PLURAL_MARKER] NUM[CARDINAL=YES]`` extending
the Phase 5f Commit 13 ``mga`` time-approximation rule from
TIME NPs to cardinal NUMs (``mga sampu`` "around ten"). The
matrix-NP cardinal-modifier rule (Commit 1), partitive (Phase
5b), and vague-Q-modifier rule (Commit 15) consume the wrapped
NUM / Q unchanged. Out of scope: hyphenated
``humigit-kumulang``, ``malapit sa NUM`` "close to N" multi-
word approximator with PP complement, APPROX projection to
the matrix NP (same NP-from-N projection limitation as
cardinal-modifier features).

### comparator (6 sentences, 100%)

Phase 5f Commit 17: numeric comparatives (Group H1 item 3).
Four idiomatic phrase patterns wrap a NUM[CARDINAL=YES]
standard via the DAT marker ``sa`` and modify a NUM head with
COMP feature: ``higit sa N`` (more than, GT), ``kulang sa N``
(less than, LT), ``hindi bababa sa N`` (no less than, GE),
``hindi hihigit sa N`` (no more than, LE). 4 new
``PART[COMP_PHRASE=...]`` lex entries (``higit``, ``kulang``,
``bababa``, ``hihigit``); the latter two are polysemous with
existing verb-form analyses (CTPL of roots ``baba`` / ``higit``)
— the morph analyzer returns both, the parser picks the
analysis that yields a successful parse. 4 new grammar frame
rules (2 solo + 2 negated) wrap the NUM standard; output is
NUM (preserving CARDINAL=YES, CARDINAL_VALUE), so the matrix-NP
cardinal-modifier rule (Commit 1) consumes them unchanged.
Out of scope: gradable / scalar ``mas`` (Phase 5h),
comparators on Q heads (FRACTION / PERCENTAGE / MULTIPLIER
daughters), COMP percolation to the matrix NP (same NP-from-N
projection limitation as APPROX).

### collective (6 sentences, 100%)

Phase 5f Commit 18: collective numerals (Group H2 item 4).
4 ``NOUN[MEASURE="YES"]`` lex entries — Spanish-borrowed
``pares`` "pair" and ``dosena`` "dozen", plus reduplicated
native ``daandaan`` "hundreds" (canonical ``daan-daan``;
single-token form per the Phase 5f Commit 14 / 16 hyphenation
precedent) and ``libulibo`` "thousands" (canonical
``libu-libo``). The GEN-complement form (``isang pares ng
sapatos`` "one pair of shoes") composes via existing rules —
Phase 5f Commit 1 cardinal NP-modifier + Phase 4 §7.8 NP-
internal possessive — without new grammar. The LINKER-
complement form (``isang dosenang itlog`` "one dozen eggs")
adds a new measure-N rule ``N → N[MEASURE=YES] PART[LINK] N``
gated on MEASURE=YES; output preserves PRED + LEMMA from the
measured-N daughter and rides MEASURE_HEAD with the measure
NOUN's lemma. Out of scope: hyphenated orthography (needs
tokenizer pre-pass), productive ``card_redup`` morph class
for higher-order multiples, MEASURE percolation to the matrix
NP (same NP-from-N projection limitation).

### distrib (11 sentences, 100%)

Phase 5f Commit 19: distributive ``tig-`` (Group H2 item 5).
10 ``NUM[CARDINAL=YES, DISTRIB="YES"]`` lex entries —
``tigisa`` "one each" through ``tigsampu`` "ten each",
covering cardinals 1-10 (canonical orthography ``tig-isa``
etc.; single-token form per the precedent set in Phase 5f
Commits 14 / 16 / 18). Each carries CARDINAL=YES, DISTRIB=
YES, CARDINAL_VALUE matching the base stem, and NUM=PL. No
new grammar — the existing Phase 5f Commit 1 cardinal
NP-modifier rule consumes the distributive NUMs unchanged
via the ``(↓2 CARDINAL) =c 'YES'`` constraint; the
disambiguator branch for ``na`` after NUM[CARDINAL=YES]
(also Commit 1) handles consonant-final distributives
(tigapat / tiganim / tigsiyam). The Phase 5f Commit 4
predicative-cardinal rule absorbs ``Tigisa sila.`` style
sentences too. Productive ``tig_distrib`` morph class closed by
Phase 5n.C.3 Commit 3 (§18 L31): new ``data/tgl/numerals.yaml``
(10 NUM Roots) + a ``tig_distrib`` paradigm cell with
``base_pos: NUM`` and the ``[prefix tig]`` op; replaces the 10
hand-coded ``tig*`` particles. Still out of scope: higher-
cardinal + Spanish-borrowed base coverage (would need
additional NUM Roots), distributive predicate construction
(``Tigisang aklat sila`` "they each have one book" needs a new
S frame rule with linker-attached complement N), DISTRIB
percolation to the matrix NP (same NP-from-N projection
limitation).

### universal (6 sentences, 100%)

Phase 5f Commit 20: universal ``bawat`` / ``kada`` (Group H2
item 6). 2 ``Q[UNIV="YES", QUANT=EVERY]`` lex entries —
native ``bawat`` and Spanish-borrowed colloquial ``kada``. 4
new grammar rules: 3 case-marked variants
(``NP[CASE=X] → DET/ADP[CASE=X] Q[UNIV=YES] N``) covering
NOM / GEN / DAT, plus 1 bare-NOM variant
(``NP[CASE=NOM] → Q[UNIV=YES] N``) for surfaces where bawat
itself functions as the determiner-equivalent (``Bawat bata
ay kumakain.`` "Every child eats."). The existing Phase 5b
``Q + NP[GEN]`` partitive rules gain ``¬ (↓2 UNIV)`` so
universals only take the bare-N form. With this commit, Phase
5f has now covered all three Q-distributions: partitive
(``lahat`` / ``iba``; Phase 5b), vague-Q-modifier with linker
(Phase 5f Commit 15), and universal (this commit). Out of
scope: ``bawat isa`` (Q + NUM), Q over a non-N head, floated
universals.

### distrib-poss (5 sentences, 100%)

Phase 5f Commit 21: distributive-possessive ``kani-kaniya`` /
``kanya-kanya`` (Group H3 item 7). 2 ``Q[DISTRIB_POSS="YES",
QUANT=EACH_OWN]`` lex entries — reduplicated possessive Q
heads with distributive force; canonical hyphenated
orthography ``kani-kaniya`` / ``kanya-kanya`` (single-token
form per the precedent set in Phase 5f Commits 14 / 16 / 18 /
19). 7 new grammar rules: 6 case-marked variants
(``NP[CASE=X] → DET/ADP[CASE=X] Q[DISTRIB_POSS=YES]
PART[LINK] N`` for 3 cases × 2 linker variants) plus 1 bare-
NOM variant (``Kanyakanyang aklat ay binili nila.``). Existing
Phase 5b ``Q + NP[GEN]`` partitive rules gain
``¬ (↓2 DISTRIB_POSS)`` so distributive-possessives only take
the linker-N form. Out of scope: standalone use
(``Kanya-kanya na lang.``), generic preposed-possessor
construction (``kanyang aklat`` "his/her book") which is
structurally distinct (PRON[DAT] + LINK + N).

### whole (5 sentences, 100%)

Phase 5f Commit 22: wholes ``buo`` / ``buong`` (Group H3
item 8). 1 ``Q[WHOLE="YES", QUANT=WHOLE]`` lex entry —
``buo`` (citation form, vowel-final; the bound ``-ng`` linker
form ``buong`` fires automatically via split_linker_ng once
``buo`` is a known surface). 8 new grammar rules: 6 case-
marked variants (``NP[CASE=X] → DET/ADP[CASE=X] Q[WHOLE=YES]
PART[LINK] N``) covering NOM / GEN / DAT × NA / NG, plus 2
bare-NOM variants (``Buong pamilya ay kumakain.``). Existing
Phase 5b ``Q + NP[GEN]`` partitive rules gain
``¬ (↓2 WHOLE)`` so wholes only take the linker-N form. Out
of scope: predicative use (``Buo ang bata.``), floated
``buo``, ADJ-vs-Q reanalysis (Phase 5g may revisit).

### dual (4 sentences, 100%)

Phase 5f Commit 23: dual ``pareho`` / ``kapwa`` (Group H3
item 9; closes Phase 5f). 2 ``Q[DUAL="YES", QUANT=BOTH]`` lex
entries — native ``pareho`` ("both / alike") and formal
``kapwa`` ("both"). NO new grammar rules — both consume the
existing Phase 4 §7.8 ``S → S Q`` float rule unchanged for
clause-final use (``Kumain sila pareho.`` "they both ate";
``Kumain ang bata kapwa.`` similar). Existing Phase 5b
``Q + NP[GEN]`` partitive rules gain ``¬ (↓2 DUAL)`` so
duals only float. Out of scope: clause-initial form
(``Pareho silang kumain.`` — same surface-meaning but
structurally distinct, needs new S frame rule); equative-
predicate reading of ``pareho`` (Phase 5h scope).

### date (20 sentences, 100%)

Phase 5f Commit 13: dates (Group F). 12 Spanish month NOUNs
(SEM_CLASS=MONTH) + 7 day-of-week NOUNs (SEM_CLASS=DAY) +
``tuwing`` (PERIODIC) and ``noong`` (PAST) PARTs. New PP rule
``PP → PART N`` (3 SEM_CLASS variants for DAY/TIME/MONTH) and
new clause-final S rule ``S → S PP`` with TIME_FRAME
existential constraint (closes part of the Phase 5e Commit 3
deferral on bare PP placement, scoped to TIME_FRAME PPs only).
Date-of-week with ``sa`` (``sa Lunes`` "on Monday") uses the
existing DAT-NP rule. Date formula (``ang ikalimang araw ng
Enero``) composes from existing rules — ordinal-NP-modifier
(Commit 7) on ``araw`` + Phase 4 §7.8 NP-internal possessive
on ``ng Enero``. Day-month abbreviated form (``Mayo 5``) and
elided-N date formula (``ikalima ng Enero``) deferred —
require digit tokenizer / ordinal-as-N rule.

### minute (7 sentences, 100%)

Phase 5f Commit 12: minute composition (Group E item 4).
Spanish-borrowed ``y`` (forward, "and") and ``menos``
(backward, "minus") PARTs feed 4 new N grammar rules:
``alasotso y singko`` "8:05" (cardinal minute), ``alasotso
y medya`` "8:30" (fractional minute), ``alasotso menos
singko`` "7:55" (backward cardinal). Side change: ``N → NOUN``
rule updated to use full sharing (``(↑) = ↓1``) so SEM_CLASS
percolates from NOUN to N — needed by the minute-composition
rule's ``(↓1 SEM_CLASS) =c 'TIME'`` constraint. ``alasotso y
kuwarto`` (8:15) is deferred — kuwarto's clock-fraction
polysemy needs analyzer support for multiple lex entries per
(lemma, pos) tuple, currently the analyzer collapses them.

### time-of-day (8 sentences, 100%)

Phase 5f Commit 11: time-of-day modifiers + native time
deictics (Group E items 2 + 5). 5 lex entries — 3 NOUN
(``umaga`` morning, ``tanghali`` noon, ``hapon`` afternoon)
with SEM_CLASS=TIME, plus 2 ADV (``kanina`` "earlier today",
``kamakalawa`` "day before yesterday") with ADV_TYPE=TIME and
DEIXIS_TIME=PAST. Time-of-day modifiers compose via the
existing Phase 4 §7.8 NP-internal possessive rule
(``alasotso ng umaga`` "8 in the morning" parses with
``umaga`` as syntactic POSS of ``alasotso``); time-of-day
NOUNs also work as direct DAT adjuncts (``Pumunta ako sa
umaga``). Native time deictics work in ay-fronting position
(``Kanina ay pumunta ako``) but bare clause-final placement
of TIME ADVs is still deferred per the Phase 5e Commit 3
restriction (the Phase 5f Commit 5 sentential-AdvP rule is
FREQUENCY-only). No new grammar required for this commit.

### clock-time (14 sentences, 100%)

Phase 5f Commit 10: Spanish-borrowed clock-time NOUNs 1-12
(Group E item 1). 12 single-token lex entries — ``alauna`` (1
o'clock, ``ala-`` vowel-initial form), ``alasdos`` ...
``alasdose`` (everything else uses ``alas-``). Each NOUN with
``SEM_CLASS=TIME`` and ``TIME_VALUE``. Used as DAT-NP for
time adjuncts (``Pumunta ako sa alasotso`` "I went at 8
o'clock") via the existing intransitive-AV ADJUNCT routing —
no new grammar required. Hyphenated orthography (``ala-una``
/ ``alas-otso``) requires a tokenizer pre-pass; deferred
follow-on. Other Group E items (time-of-day modifiers, minute
composition, native time deictics, ``mga`` approximation) are
follow-on commits within Group EFG.

### arithmetic (9 sentences, 100%)

Phase 5f Commit 9: word-form arithmetic predicates (Group D).
4 PART operators (``dagdag`` PLUS, ``bawas`` MINUS, ``beses``
TIMES, ``hati`` DIVIDE) plus 4 S rules. Plus / minus / times
share a 5-daughter shape (``X op Y ay Z``); division has 6
daughters because ``hati`` takes a ``sa``-marked divisor
(``hati sa Y`` "divided by Y"). F-structure: PRED='ARITHMETIC'
(no argument list — arithmetic doesn't have a conventional
SUBJ); OP, OPERAND_1, OPERAND_2, RESULT carried as features.
Constraining equation ``(↓2 OP) =c '<OP>'`` per rule enforces
the right operator. ``beses`` PART (TIMES) coexists with the
existing ``beses`` NOUN (FREQUENCY, Phase 5f Commit 5) — both
readings fire in their respective contexts.

### fraction (9 sentences, 100%)

Phase 5f Commit 8: fractions. 4 NOUN entries — ``kalahati``
"half" (native, SEM_CLASS=FRACTION), ``kapat`` "quarter"
(native, FRACTION), ``medya`` "half" (Spanish-borrowed,
canonical in clock-time register, bidirectional synonym of
``kalahati``), ``bahagi`` "part" (PART, head of productive
``[ORDINAL]ng bahagi`` fraction pattern). Compositional
fractions parse via existing rules — no new grammar:

- ``[CARDINAL]ng kalahati / kapat`` (``dalawang kalahati``
  2/2, ``apat na kapat`` 4/4, ``tatlong kapat`` 3/4) uses the
  Phase 5f Commit 1 cardinal-NP-modifier rule.
- ``[ORDINAL]ng bahagi`` (``ikatlong bahagi`` 1/3,
  ``ikaapat na bahagi`` 1/4) uses the Phase 5f Commit 7
  ordinal-NP-modifier rule.

Mixed numbers (``dalawa't kalahati`` 2½) need the bound ``'t``
clitic split + NUM coordination — deferred to Phase 5k.

### classic (12 sentences, 100%)

Hand-authored canonical examples drawn from the linguistic
literature (Schachter & Otanes 1972; Kroeger 1993). Sources are
recorded per-sentence in the corpus YAML.

### rg — Ramos & Goulet 1981 (20 sentences, 100%)

Real-world example sentences mined from the OCR'd companion
.txt of *Intermediate Tagalog: Developing Cultural Awareness
Through Language* (Teresita V. Ramos & Rosalina Morales Goulet,
University Press of Hawaii, 1981) under
``data/tgl/references/``. Filtering kept only sentences whose
vocabulary is fully covered by the seed lexicon and that the
Phase 4 grammar parses successfully. This satisfies the §7.10
plan-text "drawn from a Tagalog reference grammar"; expanding
to harder real-world coverage (vocabulary outside the seed,
constructions outside §7.1-§7.9) is a Phase 5+ enrichment.

Sentences span a representative slice of constructions: AV/OV
inflection across PFV/IPFV/CTPL aspects; questions with
adverbial enclitics (``na``, ``ba``); negation; ay-inversion;
NVOL morphology (``naka-`` / ``ka-``-form ``nakita``,
``nauhaw``). Page-level cross-reference is deferred — the OCR
loses page boundaries and reconstructing them from the PDF's
physical layout is its own task.

### quantifier (12 sentences, 100%)

§7.8 floated quantifier `lahat` / `iba` across intransitive and
transitive clauses.

### phase5g — adjectival modification (11 sentences, 100%)

Phase 5g (roadmap §12.1). Eleven fixtures pinning the rule
slate from Commits 2 / 3 / 5 / 6:

- **Predicative-adj clause** (Commit 3) — ``Maganda ang bata.``
  ``S → ADJ[PREDICATIVE=YES] NP[CASE=NOM]`` with PRED template
  ``ADJ <SUBJ>``, ADJ_LEMMA preserved on the matrix S.
- **NP-internal pre-N modifier** (Commit 2) —
  ``Kumain ang magandang bata.`` (vowel-final adj + bound -ng);
  ``Kumain ang mabilis na bata.`` (consonant-final adj +
  standalone na). Right-recursive: an adj-modified N is itself
  N, so the cardinal-modifier and dem rules chain through it
  unchanged.
- **NP-internal post-N modifier** (Commit 2) —
  ``Kumain ang batang maganda.`` (vowel-final N head);
  ``Kumain ang aklat na maganda.`` (consonant-final N head).
- **Multi-modifier composition** (Commit 2) —
  ``Kumain ang mabilis na magandang bata.`` "the quick
  beautiful child".
- **Manner-adverb** (Commit 5) —
  ``Mabilis na tumakbo ang bata.`` "the child ran quickly";
  ``Magandang kumain ang bata.`` "the child ate beautifully".
  S-level rule ``S → ADJ PART[LINK=NA/NG] S`` adds the
  manner adjective to the matrix's ADJ adjunct set.
- **Pre-modifier dem on adj-mod head** (Commit 6) —
  ``Kumain itong magandang bata.`` "ate this beautiful child".
  No new rule — the Phase 5e Commit 16 dem rule consumes the
  Phase 5g adj-modified N transparently.
- **Composition with existing infrastructure** —
  ``Hindi maganda ang bata.`` (negation × predicative-adj);
  ``Maganda na ang bata.`` (predicative-adj × ALREADY 2P
  clitic).

The disambiguator's ADJ + ``na`` + content-word linker branch
(``_adj_na_right_context_is_linker_target``) admits NOUN / N /
ADJ / VERB / DEM-DET as right-context targets across these
constructions; predicative-adj clauses with the ALREADY clitic
(right context PRON or plain DET DEM=NO) preserve both readings
and the placement pass treats ``na`` as the clitic.

Out of scope for Phase 5g (deferred): ay-inversion of adj-pred
clauses (``Ang bata ay maganda.``); reduplicated intensives
(``maganda-ganda`` "rather beautiful") — **closed Phase
5n.C.3 Commit 7 (INTENS=MILD; productive across ~45 ma_adj
roots via ``redup_root`` op)**;
``napaka-`` / ``mas`` / ``pinaka-`` derivations (Phase 5h);
colour terms (``puti`` / ``itim`` / ``pula`` — bare adjectives
that don't take ``ma-``); ``ka-`` exclamative (``Kaganda!``).

### rg-12.9 — Ramos & Goulet 1981 §12.9 integration benchmark (4 sentences, 100%)

Roadmap §12.9 names the R&G "Ang Manok" combined sentence as a
multi-phase integration benchmark. Phase 5g unblocks the
adjectival subset — 4 of the 7 simples plus a modifier-form
substitute:

- ``Matanda siya.`` "She is old." — predicative-adj (R&G
  simple 2).
- ``Maliit ang bahay.`` "The house is small." — predicative-adj
  (simple 4).
- ``Mataas ang bundok.`` "The mountain is high." —
  predicative-adj (simple 6).
- ``Tumakbo ang lalaking matanda.`` "The old man ran." —
  post-N adj modifier; substitutes for the OOV
  ``mamang matanda`` "old man" subphrase from the combined
  sentence (``mama`` "man" not in seed lex).

The remaining three R&G simples need Phase 5j existentials
(``May``, ``Nasa``) and additional lex (``mama``, ``mag-isa``,
``tuktok``, ``bukid``) to land. The combined sentence becomes
parsable end-to-end at the close of Phase 5j.

### phase5h — comparison and degree (22 sentences, 100%)

Phase 5h (roadmap §12.1). Twenty-two fixtures pinning the rule
slate from Commits 1-7:

- **Productive degree-marking morphology** (Commits 1-2) —
  ``pinaka-`` superlative, ``napaka-`` intensive, ``kasing-`` /
  ``sing-`` equative cells in ``data/tgl/adj_paradigms.yaml``.
  All four cells share the Phase 5g ``ma_adj`` opt-in, so every
  Phase 5g ADJ root unlocks four new derivations:
  ``pinakamaganda`` "most beautiful", ``napakaganda`` "very
  beautiful", ``kasingganda`` / ``singganda`` "as beautiful (as)".
- **Bare-citation indexer** (Commit 2) — analyzer extension for
  non-productive ADJ roots (``affix_class: []``). Three new
  lex entries: ``pareho`` "same/alike" (polysemous with the
  Phase 5f Commit 23 ``Q[QUANT=BOTH, DUAL=YES]`` floated-Q
  reading), ``magkapareho`` "alike" (formal), ``magkaiba``
  "different" (contrastive).
- **Comparative-ADJ wrapper** (Commit 3) —
  ``ADJ → PART[COMP_DEGREE=COMPARATIVE] ADJ``. ``Mas matalino
  siya.`` parses via the wrapped ADJ + the Phase 5g predicative-
  adj rule. Unification clash on already-degree-marked ADJs
  rejects ``*mas pinakamaganda``. Closes the latent
  hindi-negation rule leak (``halos`` / ``tuwing`` / ``mas`` no
  longer absorb the ``PART[POLARITY=NEG]`` slot via non-conflict
  matching).
- **Comparison-complement** (Commit 4) —
  ``S → S PART[COMP_PHRASE=KAYSA] NP[CASE=DAT]``. ``Mas matalino
  siya kaysa kay Maria.`` adjoins the kaysa-NP to the matrix's
  ADJUNCT set with ``ROLE: STANDARD``.
- **Particle-intensifier wrappers** (Commit 5) —
  ``ADJ → PART[INTENSIFIER=YES] PART[LINK=NA|NG] ADJ`` plus a
  zero-linker variant for ``medyo``. Five new PARTs: ``sobra``
  (EXCESSIVE), ``medyo`` (MODERATE), ``talaga`` (EMPHATIC),
  ``lubos`` (COMPLETE), ``masyado`` (EXCESSIVE). Disambiguator
  extension keeps ``na`` as the linker after PART[INTENSIFIER=YES]
  rather than letting reorder_clitics hoist it.
- **Equative two-NP frames** (Commit 6) — three S-level rules
  for ``kasing-X NP[NOM] NP[GEN]`` / ``kasing-X NP[GEN]
  NP[NOM]`` / ``kasing-X NP[NOM] NP[NOM]``. Standard rides on
  ADJUNCT with ``ROLE: EQUATIVE_STANDARD`` (distinct from
  Commit 4's ``ROLE: STANDARD``).
- **Comparative-Q wrapper** (Commit 7) —
  ``Q → PART[COMP_DEGREE=COMPARATIVE] Q[VAGUE=YES]``. ``mas
  maraming aklat`` rides into the Phase 5f Commit 15 vague-Q
  NP-modifier rule. Cardinals (``CARDINAL: YES``) excluded by
  the rule's ``Q[VAGUE=YES]`` filter — ``*mas tatlong aklat`` is
  correctly ungrammatical.
- **Composition with negation** (Commit 8) —
  ``Hindi masyadong mainit ang tubig.`` "not very hot" is the
  canonical Tagalog construction. The Phase 4 hindi-negation rule
  (tightened in Commit 3 with ``(↓1 POLARITY) =c 'NEG'``) wraps
  every Phase 5h S-output unchanged.

The rule additions live in ``cfg/nominal.py`` (ADJ / Q wrappers,
intensifier variants), ``cfg/clause.py`` (kaysa, equative
two-NP), and ``cfg/negation.py`` (the constraint tightening on
the hindi rule). Disambiguator extension lives in
``clitics/placement.py``: helper renamed
``_adj_na_right_context_is_linker_target`` →
``_na_right_context_is_linker_target`` (right-context-only
check; left-context constraint supplied per caller); new branch
admits ``PART[INTENSIFIER=YES] + na + ADJ``.

Out of scope for Phase 5h (deferred — see ``§18``):
ay-inversion of comparative ADJ (``Ang bata ay mas matalino``);
reduplicated intensives (``maganda-ganda`` "rather beautiful") —
**closed Phase 5n.C.3 Commit 7 (INTENS=MILD via productive
``redup_intens_adj`` cell)**; archaic ``kasing-`` adjective-stem
reduplication (``kasing-da-dali``) — **closed Phase 5n.C.3
Commit 8 (productive ``kasing_redup_adj`` cell with
``[cv_redup, prefix kasing]``; f-structure-identical to modern
``kasing-`` per GT verification)**; ``pinaka-`` on Q heads (``pinakamadalas``
"most often"); formal ``nang higit`` comparison; predicative-Q
clause (``Mas marami ang aklat.`` "There are more books");
predicative-N clause (``Mas maraming aklat ako.`` "I have more
books"); DAT-standard equative variant (``Kasingganda kay Maria
si Ana``).

### phase5i — interrogatives (20 sentences, 100%)

Phase 5i (roadmap §12.1). Twenty fixtures pinning the rule
slate from Commits 1-9 — every Tagalog question construction
covered by the phase: cleft, in-situ, adverbial fronting, yes/no,
tag, indirect, predicative-Q, DAT-pivot, DAT-fronting.

- **Wh-word lex inventory** (Commit 1) — pronominal wh
  (``sino`` / ``ano`` / ``kanino`` / ``alin``) in
  ``data/tgl/pronouns.yaml`` with case feats; adverbial wh
  (``saan`` / ``kailan`` / ``bakit`` / ``paano`` / ``papaano``)
  in ``particles.yaml`` with ADV_TYPE; quantitative
  (``magkano``) and selectional (``aling``) Q-WH heads;
  ``ilan`` polysemy (vague Q[QUANT=FEW] vs WH Q[QUANT=HOW_MANY]);
  ``kung`` complementizer (COMP_TYPE=INTERROG); ``di`` tag
  particle (NEG_TAG=YES); ``ba`` QUESTION feature converted
  from boolean to string ``"YES"`` for category-pattern
  matching.
- **Cleft-style PRON wh-fronting** (Commit 2) —
  ``S → PRON[WH=YES, CASE=NOM] NP[CASE=NOM]``. ``Sino ang
  kumain?`` parses as a verbless cleft with the wh-PRON as
  the matrix predicate (PRED=``WH <SUBJ>``, Q_TYPE=WH,
  WH_LEMMA=sino). The NOM-NP is a headless RC. Mirrors the
  Phase 5e parang and Phase 5f predicative-cardinal
  literal-PRED conventions.
- **In-situ wh-PRON shells** (Commit 3) —
  ``NP[CASE=GEN] → ADP[CASE=GEN] PRON[WH=YES]`` and the DAT
  variant. ``Kumain ka ng ano?`` "You ate what?" — the wh-PRON
  fills the OBJ slot via the existing NP shells, with no
  matrix Q_TYPE lift (consumers detect Q-ness by f-structure
  inspection).
- **Adverbial-wh fronting** (Commit 4) — ``S → ADV[WH=YES] S``.
  ``Saan ka pumunta?`` "Where did you go?" — the wh-ADV
  adjoins to the matrix S's ADJUNCT set with the
  ADV_TYPE-derived ROLE (LOCATION / TIME / REASON / MANNER);
  the inner S is the residue verbal clause.
- **Yes/no Q matrix lift** (Commit 5) — split the existing
  Phase 4 §7.3 2P-clitic absorption rule into two: a generic
  rule (with ``¬ (↓2 QUESTION)`` constraint) and a ba-only
  rule that lifts ``Q_TYPE='YES_NO'`` onto the matrix. The
  split avoided the empty Q_TYPE that
  ``(↑ Q_TYPE) = ↓2 Q_TYPE`` left on non-ba clitic
  absorptions before issue #267.
- **Aling pre-N selector + wh-N cleft** (Commit 6) — drop
  standalone ``aling`` Q lex entry so ``split_linker_ng``
  splits ``aling`` → ``alin`` + ``-ng``; add wh-Q + N
  companion rule (``N → Q[VAGUE=YES, WH=YES] PART[LINK] N``)
  lifting WH=YES onto the matrix N; add wh-N cleft
  (``S → N[WH=YES] NP[CASE=NOM]``). ``Aling bata ang kumain?``
  parses as a wh-N-headed cleft with WH_LEMMA=alin.
- **Tag question ``di ba?``** (Commit 7) — single combined
  rule ``S → S PART[NEG_TAG=YES] PART[QUESTION=YES,
  CLITIC_CLASS=2P]``. ``Maganda ang bata, di ba?`` parses
  with Q_TYPE=TAG (mutually exclusive with the matrix-Q_TYPE
  values WH and YES_NO).
- **Indirect-Q embedding** (Commit 8) — ``alam`` "know" added
  as CTRL_CLASS=KNOW pseudo-verb (parallel to gusto/ayaw/kaya's
  PSYCH but with closed COMP not open XCOMP).
  ``S_INTERROG_COMP → PART[COMP_TYPE=INTERROG] S[Q_TYPE=WH]``;
  matrix wrap ``S → V[CTRL_CLASS=KNOW] NP[CASE=GEN]
  S_INTERROG_COMP``. ``Hindi ko alam kung sino ang kumain.``
  parses with PRED=``KNOW <SUBJ, COMP>``, COMP.Q_TYPE=WH.
- **kanino / magkano / ilan-WH integration** (Commit 9) —
  predicative-Q cleft (``S → Q[WH=YES] NP[CASE=NOM]``) for
  amount / count wh-Qs; DAT-pivot cleft (``S → PRON[WH=YES,
  CASE=DAT] NP[CASE=NOM]``) for kanino "whose"; DAT-wh
  fronting (``S → PRON[WH=YES, CASE=DAT] S``) for kanino over
  a residue clause. ``Magkano ang isda?`` / ``Ilan ang aklat?``
  / ``Kanino ang aklat?`` / ``Kanino ka pumunta?`` all parse
  with Q_TYPE=WH + corresponding WH_LEMMA.

The rule additions live in ``cfg/clause.py`` (most of the new
clausal rules), ``cfg/control.py`` (S_INTERROG_COMP non-terminal
\+ matrix wrap for indirect-Q), ``cfg/clitic.py`` (split 2P
absorption), and ``cfg/nominal.py`` (wh-Q + N companion + DAT
in-situ shells). Lex additions in ``data/tgl/pronouns.yaml``,
``data/tgl/particles.yaml``, and a new ``alam`` lex entry in
``data/tgl/particles.yaml`` + corresponding ``LexicalEntry`` in
``src/tgllfg/core/lexicon.py``.

Q_TYPE matrix taxonomy — three mutually-exclusive matrix flag
values:

- ``WH`` — from cleft (PRON or N), adverbial fronting, DAT
  cleft, predicative-Q cleft.
- ``YES_NO`` — from the ba-only 2P-clitic absorption split-rule.
- ``TAG`` — from the sentence-final ``di ba`` tag rule.

Out of scope for Phase 5i (mixed status — most have since
closed; remaining items in ``§18``):
alternative-Q (``Tao ka o multo?``); wh-as-indefinites
(``walang ano man`` "nothing" — closed Phase 5n);
long-distance wh-extraction (**closed in Phase 6.D**, §18.1.2
L47); ``paano`` as prefix (``paanong + V``); reduplicated
wh-plural (``ano-ano`` / ``kanino-kanino`` — closed Phase
5n.C.3 L49); in-situ Q_TYPE matrix lift; ``sa kanino`` DAT-
marker cleft; non-wh predicative-Q (``Marami ang aklat.`` —
closed Phase 5n.B L43); bare-form colloquial indirect-Q
(``kung sino kumain`` without ``ang`` — closed Phase 5n.B);
yes/no indirect-Q (``kung kumain ang aso`` — closed Phase
5n.B L54); other KNOW-class predicates (``akala`` /
``isip`` / ``naririnig``); declarative-COMP factive embedding
(``Alam kong kumain ang aso``); ay-inversion of wh-Q; free
relative ``kung sino`` / ``kung ano`` as DPs (**closed in
Phase 6.E**, §18.1.2 L93).

### phase5j — existentials and modals (23 sentences, 100%)

Phase 5j (roadmap §12.1). Twenty-three fixtures pinning the
rule slate from Commits 1-9 — every Tagalog existential / HAVE
/ locative-existential / modal construction covered by the
phase. Two Commit 9 fixtures (R&G simples #5 and #7) are
co-located with the rest of the phase5j corpus block.

- **Existential / locative-existential lex inventory + supporting
  NOUN lex** (Commit 1) — ``may`` / ``mayroon`` (positive
  existential, PART[EXISTENTIAL=YES, POLARITY=POS]) / ``wala``
  (negative existential, POLARITY=NEG) / ``nasa`` (locative-
  existential, PART[LOC_EXISTENTIAL=YES]) in
  ``data/tgl/particles.yaml``; ``labas`` / ``tuktok`` / ``bukid``
  in ``data/tgl/nouns.yaml`` for the locative-PP and R&G
  simple #7 ground.
- **Positive existential clause** (Commit 2) — three rules in
  ``cfg/clause.py``: bare-N base ``S → PART[EXISTENTIAL=YES,
  POLARITY=POS] N``; linker variant for vowel-final ``mayroon``
  \+ bound ``-ng``; and the EXISTENTIAL-gated clause-final
  DAT-NP ADJUNCT lift ``S → S NP[CASE=DAT]`` (with
  ``(↓1 CLAUSE_TYPE) =c 'EXISTENTIAL'``) for
  locative-PP composition. F-structure carries
  ``PRED='EXIST <SUBJ>'``, CLAUSE_TYPE=EXISTENTIAL, POLARITY=POS;
  bare-N daughter (NOT NP[CASE=NOM]) because Tagalog
  existentials take indefinite bare nominals (``*May ang aklat``
  is ungrammatical).
- **Negative existential clause** (Commit 3) — bare-N + linker
  variants of the wala existential. ``wala`` is vowel-final
  and always takes bound ``-ng`` before its complement; the
  Commit 2 EXISTENTIAL-gated DAT-lift composes with negative
  matrices unchanged, so ``Walang tao sa labas`` parses
  without a new locative rule.
- **Locative existential `nasa`** (Commit 4) — base form
  ``S → PART[LOC_EXISTENTIAL=YES] N NP[CASE=NOM]`` and
  possessor-of-ground variant
  ``S → PART[LOC_EXISTENTIAL=YES] N NP[CASE=GEN] NP[CASE=NOM]``.
  ``PRED='LOC <SUBJ>'``; SUBJ is the NOM-NP figure; LOCATION is
  the bare-N (or N + GEN-NP possessor) ground;
  CLAUSE_TYPE=LOC_EXISTENTIAL. **Unblocks R&G "Ang Manok"
  simples #5 and #7** (per roadmap §12.6 integration
  benchmark).
- **HAVE construction** (Commit 5) — four rules covering
  positive / negative × postposed-possessor / internal-clitic-
  possessor patterns. Tagalog has no separate HAVE verb;
  HAVE = existential predicate + possessor-NP that binds to
  the existence-asserted N's POSSESSOR feature via
  ``(↑ SUBJ POSSESSOR) = ↓X``. ``(↑ HAVE) = 'YES'`` lifts the
  HAVE-reading flag on the matrix. Internal-clitic rules
  constrain the possessor daughter to PRON (avoiding cross-
  fire with NP-internal POSS rules on full-NP-with-internal-
  linker patterns).
- **Modal lex inventory + LexicalEntry** (Commit 6) — six new
  VERB[MODAL=YES, CTRL_CLASS=MODAL] entries in
  ``particles.yaml`` (dapat / puwede / pwede / puede / maaari
  / kailangan); one NOUN entry in ``nouns.yaml`` (kailangan
  polysemy partner); four LexicalEntry rows with per-modal
  PRED templates (DAPAT / PUWEDE / MAAARI / KAILANGAN
  ``<SUBJ, XCOMP>``) and ``_INTRANS_CONTROL`` intrinsic
  classification. Documented temporary regression on
  ``Hindi ka dapat kumain.`` (no-linker form: 1 → 0 parses,
  silent-drop reading vanishes; canonical
  with-linker form ``Hindi ka dapat na kumain.`` parses
  post-Commit-7).
- **Modal control wrap + orthographic-variant collapse**
  (Commit 7) — four control rules (NOM-actor / GEN-experiencer
  × NA / NG linker) with the standard
  ``(↑ SUBJ) = (↑ XCOMP REL-PRO)`` subject-control binding.
  ``(↓1 CTRL_CLASS) =c 'MODAL'`` filter prevents cross-firing
  on PSYCH / KNOW / RAISING. **Variant-collapse refactor**:
  changed ``MorphAnalysis.lemma`` for particles to use
  ``feats.get("LEMMA", surface)`` so orthographic variants
  (``puwede`` / ``pwede`` / ``puede``) route through a single
  canonical LexicalEntry — no entry duplication.
- **Negation × modal interactions + kailangan polysemy
  disambiguation** (Commit 8) — Phase 4 §7.2 hindi-wrap
  composes with the modal control wrap unchanged;
  POLARITY=NEG lifts onto the modal-headed matrix. The
  same surface ``kailangan`` indexes as both VERB[MODAL]
  (drives the modal control wrap) and NOUN (drives ``ang
  kailangan ko`` "what I need" inside an NP); rule context
  disambiguates.

The rule additions live in ``cfg/clause.py`` (existential /
HAVE / locative-existential rules) and ``cfg/control.py``
(modal control wrap). Lex additions in ``data/tgl/particles.yaml``
and ``data/tgl/nouns.yaml``; LexicalEntries in
``src/tgllfg/core/lexicon.py``. The orthographic-variant
collapse mechanic at ``src/tgllfg/morph/analyzer.py``'s
particles indexing branch.

Clause-type matrix taxonomy — two mutually-exclusive matrix
flag values introduced by Phase 5j:

- ``EXISTENTIAL`` — from the may / mayroon / wala existential
  rules (Commits 2 / 3) and HAVE rules (Commit 5).
- ``LOC_EXISTENTIAL`` — from the nasa locative-existential
  rules (Commit 4).

Out of scope for Phase 5j (deferred — see ``§18``):
``mag-isa`` "alone" ADV (tokenizer hyphen-split issue);
``nakatira`` resultative ``naka-`` paradigm; ``mama`` lex;
R&G "Ang Manok" simples #1 / #3 (block on the three above);
``maaari`` polysemous noun reading; existential as relative-
clause head; modal-stacking; ``hindi puwede`` standalone;
Phase 4 §7.2 hindi-wrap × non-``ka`` NOM-clitic (``Hindi ako/
siya kumain.`` 0-parse — pre-existing issue surfaced during
Commit 8 testing); modal + sa-PP ADJUNCT in embedded XCOMP;
modal with full-NP SUBJ; OV embedded V under modal (blocks
on independent ``kainin`` morph-paradigm gap); colloquial
no-linker modal form ``Hindi ka dapat kumain.``.

### phase5k — coordination (21 sentences, 100%)

Phase 5k (roadmap §12.1). Twenty-one fixtures pinning the rule
slate from Commits 2-9 — every Tagalog NP-level / clausal /
asymmetric coord construction covered by the phase. The new
``cfg/coordination.py`` module groups all coord rules; the
``cfg/`` split now has eight per-area modules.

- **Coordinator + punctuation lex inventory** (Commit 1) —
  ``at`` / ``o`` / ``pero`` / ``ngunit`` / ``subalit`` / ``kaya``
  PART (alongside the existing PSYCH-VERB ``kaya``) + ``,``
  PUNCT[PUNCT_CLASS=COMMA] + ``kundi`` / ``pati`` / ``lamang``
  PARTs in ``data/tgl/particles.yaml``. The Phase 5i tag-Q rule
  (``cfg/clause.py``) was correspondingly split into a
  comma-marked 4-daughter form and the original 3-daughter
  form, since the comma now requires structural consumption
  rather than silent-drop.
- **Apostrophe-t pre-pass** (Commit 2) — new
  ``split_apostrophe_t`` in ``src/tgllfg/text/clitics.py``
  collapses post-vowel ``[X, ', t]`` into a synthetic ``at``
  token. Routes ``Maria't Juan`` → ``Maria at Juan`` (and
  ``isa't kalahati``, ``apat na pu't lima``, etc.) through the
  Commit 1 ``at`` PART lex.
- **Binary NP coordination** (Commit 3) — six rules in
  ``cfg/coordination.py``: ``NP[CASE=X] → NP[CASE=X]
  PART[COORD=Y] NP[CASE=X]`` for X ∈ {NOM, GEN, DAT}, Y ∈
  {AND, OR}. Coord matrix is a fresh f-structure (no ``(↑) =
  ↓N`` lift); both conjuncts are members of the matrix's
  CONJUNCTS set via ``↓N ∈ (↑ CONJUNCTS)``. Additive ``at``
  forces NUM=PL; disjunctive ``o`` percolates NUM from the
  first conjunct.
- **Multi-conjunct NP coordination (3-flat)** (Commit 4) — six
  rules covering Oxford-comma (``Maria, Juan, at Pedro`` —
  6-daughter form) and non-Oxford (``Maria, Juan at Pedro`` —
  5-daughter form) for each case. Three-conjunct flat
  CONJUNCTS set. 4-conjunct was added in Phase 5n.A; 5+
  conjuncts unblocked **in Phase 6.C** by the strict matcher
  (§18.1.2 L85+) and stress-verified at 8/9/10 conjuncts in
  Phase 6.H (PR #44 ``3349e2f``).
- **Binary clausal coordination + comma-variants** (Commit 5
  \+ 7) — four AND/OR clausal coord rules (no-comma + comma
  forms) in cfg/coordination.py. Each conjunct retains its
  own PRED / SUBJ / voice / aspect; matrix coord-S has no PRED
  (canonical LFG analysis). LMT robustness fix in
  ``lmt/legacy.py`` returns an empty AStructure for PRED-less
  matrices.
- **Adversative clausal coord** (Commit 6) — adds COORD=BUT to
  the parametrized clausal-coord builder. Three lex surfaces
  (``pero`` / ``ngunit`` / ``subalit``) all carry COORD=BUT;
  one rule covers all three. Same shape as AND/OR clausal
  coord.
- **Consequence clausal coord + kaya naman** (Commit 7) — adds
  COORD=SO to the parametrized builder + two ``kaya naman``
  rules (no-comma + comma) lifting DISCOURSE_EMPH=YES on the
  matrix. ``naman`` lex'd as PART[ADV=ALSO] (non-clitic) so
  it stays in place between ``kaya`` and the second clause.
  ``kaya`` polysemy resolved without cross-fire: the
  PART[COORD=SO] rule fires only when sandwiched between two
  S clauses; the existing PSYCH-VERB ``kaya`` reading
  (``Kaya kong kumain``) is untouched.
- **Asymmetric NP coord + negation × clausal coord**
  (Commit 8) — three new asymmetric NP-coord rules for each
  case: ``NP[CASE=X] → NP[CASE=X] PUNCT[COMMA] PART[POLARITY=
  NEG] NP[CASE=X]``. Matrix carries COORD=BUT_NOT (distinct
  from BUT used for symmetric pero/ngunit/subalit); second
  conjunct is the negated alternative. Negation × clausal
  coord composes via the existing Phase 4 §7.2 hindi-wrap
  with local-scoping reading (no new rule).
- **N-level binary coord + interaction tests** (Commit 9) — two
  new N-level binary coord rules (``N → N PART[COORD=Y] N`` for
  Y ∈ {AND, OR}) to enable coord × HAVE composition (the
  Phase 5j HAVE rule daughter is bare-N, not NP[CASE=X]).
  Interaction tests verify coord composes cleanly with
  cardinals (Phase 5f), ADJ-mod (Phase 5g), predicative-ADJ
  (Phase 5g), and SUBJ × verb voice/aspect.

The rule additions live in ``cfg/coordination.py`` (new
module — 7 sub-blocks: NP-binary / NP-multi-conjunct /
clausal-binary / kaya-naman / NP-asymmetric / N-level-binary).
``cfg/grammar.py`` registers the module after control and
before discourse, growing the per-area split to eight
modules. Lex additions in ``data/tgl/particles.yaml`` (Commits
1, 7); ``naman`` non-clitic PART entry. The
``split_apostrophe_t`` text-pass at ``src/tgllfg/text/clitics.py``
(Commit 2) wired first in the pre-pass chain. The Phase 5i
tag-Q rule (``cfg/clause.py``) split into 4-daughter (with
comma) + 3-daughter (no comma) variants in Commit 1. LMT
``apply_lmt`` (``lmt/legacy.py``) extended in Commit 5 to
gracefully handle PRED-less coord matrices.

COORD matrix taxonomy — five mutually-exclusive values
introduced by Phase 5k:

- ``AND`` — additive (``at``).
- ``OR`` — disjunctive (``o``).
- ``BUT`` — symmetric adversative (``pero`` / ``ngunit`` /
  ``subalit``).
- ``SO`` — consequence (``kaya``, plus two-word ``kaya naman``
  with DISCOURSE_EMPH=YES).
- ``BUT_NOT`` — asymmetric (``X, hindi Y`` rejection).

Out of scope for Phase 5k (deferred — see ``§18``):
correlative coord ``hindi lang … kundi pati``; ``o kaya``
multi-word disjunction; gapping (shared-V partial-clause
coord) — **closed Phase 5n.C.2 (GAPPING=YES + reentrant
PRED across CONJUNCTS; 4 rules in cfg/coordination.py
covering AV/DV 2-conj, DV ditrans, AV 3-conj)**;
cross-conjunct negation scoping (``Hindi [X at Y]
V``) — **closed Phase 5n.C.1 (NEG_SCOPE=WIDE)**;
coordinated cardinals (``apat na pu't lima`` 45 — 't
pre-pass landed but NUM-coordination grammar rule remains a
Phase 5f follow-on); ``bukod sa`` / ``maliban sa``
exceptive expressions; distributive coord readings —
**closed Phase 5n.C.1 (DISTRIB=YES; covers Q + N, Q + NUM,
intransitive verb, transitive verb, ± DAT ADJUNCT)**;
``at saka`` / ``at nang`` multi-word variants; standalone
NP-coord without verbal head (``Si Maria, hindi si Juan.``)
— **closed Phase 5n.C.1 (CLAUSE_TYPE=FRAGMENT, synthetic
``PRED='NP-FRAG <SUBJ>'``)**; no-comma asymmetric
coord (the comma is structurally required); 4+-conjunct flat
NP coord (right-recursive ``NP_COMMA_LIST`` deferred);
disjunctive 3-conjunct flat (``Maria, Juan, o Pedro``); HAVE
mayroon-with-linker (``Mayroong aklat si Maria.`` — pre-
existing Phase 5j gap, not Commit 9 scope).

### phase5l — subordination (23 sentences, 100%)

Phase 5l (roadmap §12.1). Twenty-three fixtures covering the
rule slate from Commits 2-14 — conditional / concessive /
counterfactual / temporal (5 types) / purpose / reason
SubordClauses, the ay-fronted subord topic, subord nesting
and interactions with Phase 5k coord, and the correlative
``hindi lang … kundi pati`` construction. The new
``cfg/subordination.py`` module groups every SubordClause
builder + matrix-attachment rule; ``cfg/coordination.py`` was
extended in Commit 14 with three correlative-coord rules.
The ``cfg/`` split now has nine per-area modules.

The five **non-control** SUBORD_TYPE families landed:

- ``COND`` — conditional (``kung`` / ``kapag`` / ``pag`` /
  ``sakali``).
- ``CONC`` — concessive (``kahit`` / ``bagaman``).
- ``TEMP_BEFORE`` / ``TEMP_AFTER`` / ``TEMP_WHILE`` /
  ``TEMP_UNTIL`` / ``TEMP_SINCE`` — temporal (``bago`` /
  ``pagkatapos`` / ``habang`` / ``hanggang`` / ``mula nang``).
- ``PURP`` — purpose (``para`` / ``upang``).
- ``REAS`` — reason (``dahil`` clausal).

Plus ``COUNTERFACTUAL=YES`` lift from the ``sana`` 2P enclitic
(not a SubordClause — clitic-feat percolation onto the host S).

Out of scope for Phase 5l (deferred — see ``§18``):

- **OV-with-na-S complement rule** for indirect speech
  (``Sinabi niya na pumunta si Maria.``). The Phase 4 na-linker
  was assumed to admit a finite-S complement of report-class
  verbs; recon revealed no such rule exists. SAY_CLASS=YES lex
  tagging on ``sabi`` is in place (Commit 10) for follow-on
  use.
- **ASK-class reported-Q parsing**
  (``Tinanong niya kung sino ang kumain.``). The Phase 5i
  ``S_INTERROG_COMP`` rule requires ``CTRL_CLASS=KNOW`` on the
  matrix V; ``tanong`` carries ``CTRL_CLASS=NONE``. The
  sentence currently parses via the Phase 5l COND-adjunct
  path — a structurally valid but semantically wrong analysis
  pinned in Commit 11. ASK_CLASS=YES lex tagging is in place
  for follow-on use.
- **SAY_CLASS / ASK_CLASS paradigm-engine propagation gap** —
  some inflected cells project the feat onto the analysis,
  others don't (``sinabi`` carries it; ``sabi`` and
  ``sabihin`` don't). Investigating and unifying the
  propagation is a follow-on item.
- **COND vs reported-Q disambiguation when matrix is an ASK
  / KNOW verb** — today's COND-adjunct path can fire on
  ``Tinanong niya kung X`` and produce a misanalysis. Tighter
  gating (``COND attachment forbidden when matrix V has
  ASK_CLASS / KNOW and inner clause has Q_TYPE=WH``) is a
  follow-on item.
- **Free relative ``kung sino`` / ``kung ano`` as DPs** —
  **closed in Phase 6.E** (PR #41 ``731ad29``, §18.1.2 L93).
  Three new NP wrap rules in ``cfg/extraction.py`` consume
  ``S_INTERROG_COMP[Q_TYPE=WH]`` as NP[CASE=X] arguments with
  ``FREE_REL=true`` head marker.
- **``bagamat`` / ``'pag`` orthographic contractions** —
  defer until corpus pressure surfaces.
- **Subord nesting beyond depth 2** — depth-3+ may parse
  by accident under unbounded recursion; explicit stress
  tests deferred.

### phase5m — discourse / register / indefinites (20 sentences, 100%)

Phase 5m (roadmap §12.1). Twenty fixtures sampling each construction
family delivered in Commits 2-11. The phase is dominated by lex
additions and small grammar deltas — only seven new rules across
``cfg/discourse.py``, ``cfg/clause.py``, ``cfg/clitic.py``, and
``cfg/nominal.py`` (no new module).

**Politeness 2P clitics** (``po`` / ``ho``) absorb via Rule D in
``cfg/clitic.py`` — the fourth absorption path alongside Rule A
(generic), Rule B (``ba`` Q_TYPE lift), Rule C (``sana``
COUNTERFACTUAL lift). ``REGISTER=POLITE`` / ``COLLOQUIAL_POLITE``
lifts to the matrix S; Rule A gains ``¬ (↓2 REGISTER)`` for mutual
exclusion.

**Politeness fragment-answer interjections** (``opo`` / ``oho``)
parse via a new rule ``S → PRON`` in ``cfg/clause.py`` gated on
``INTERJ=YES, ANSWER=AFFIRM`` with a CLAUSE_TYPE=FRAGMENT_ANSWER
overlay.

**Modal / mood particles** (``siguro`` / ``marahil``) and
**single-word discourse connectives** (``samakatuwid`` /
``gayunpaman``) feed a single new rule ``S → PART S`` in
``cfg/discourse.py`` gated on
``DISCOURSE_POS=SENTENCE_INITIAL``. The rule covers both EPISTEMIC
and DISCOURSE families uniformly. **Multi-word discourse
connectives** (``bukod dito``) compose via a multi-word lexicalized
rule that emits a virtual PART with DISCOURSE_POS=SENTENCE_INITIAL
so the same sentence-initial slot consumes them.

**Frequency adverbs** (``madalas`` / ``palagi`` / ``lagi`` /
``minsan`` / ``paminsan-minsan``) lex into Phase 5f's existing
``S → S AdvP[FREQUENCY]`` rule with the new ``FREQ_VALUE`` feat.
``paminsan-minsan`` is a hyphenated reduplicated form; the
parse-pipeline merger collapses ``X-Y`` to ``XY`` for analyzer
lookup (Phase 5f Commit 14 ``tag-init`` precedent), with the
LEMMA preserving the canonical hyphenated user-visible form.

**Reflexive ``sarili``** lex'd as NOUN[SEM_CLASS=REFLEXIVE]; no
new grammar — composes as ``D + N + GEN-PRON`` via existing Phase
4 NP grammar. SEM_CLASS stays on the morph layer, available to
grammar rules but NOT propagated to f-structure (consistent with
Phase 5f ``beses`` / ``ulit``). Anaphora binding (``sarili
NIYA`` → matrix antecedent) deferred to Phase 6.

**Emphatic ``mismo``** (post-N) attaches via a new
``NP → NP PART`` rule in ``cfg/nominal.py`` gated on
``EMPHATIC=YES, LEMMA=mismo`` (the LEMMA constraint excludes
``nga`` and other emphatics).

**Indefinite ``kahit`` + wh** productive composition via two new
rules in ``cfg/nominal.py``:

- ``PRON → PART[LEMMA=kahit] PRON[WH=YES]``
- ``ADV  → PART[LEMMA=kahit] ADV[WH=YES]``

producing INDEF=YES on the matrix PRON / ADV. Disambiguation
with Phase 5l concessive ``kahit S`` is by daughter category.

**Negative-indefinite ``walang sinuman``** parses via a new
``walang PRON[INDEF=NEG_INDEF]`` rule in ``cfg/clause.py``
mirroring the existing Phase 5j ``walang N`` rule.

Out of scope for Phase 5m (deferred — see ``§18``):

- **Fragment-host ``Salamat po.`` / ``Oo po.`` / ``Hindi po.``**
  — no Phase 4 fragment-answer matrix-S infrastructure for
  one-word noun fragments hosting a 2P clitic. Phase 5n debt.
- **``Oo.`` / ``Hindi.`` standalone-answer clauses** — ``oo``
  unlex'd; ``hindi`` is PART[POLARITY=NEG] not PRON[INTERJ=YES].
  Phase 5n debt.
- **Clause-medial ``siguro`` / ``marahil``** (``Pumupunta siguro
  siya``) — sentence-initial-only analysis adopted; Phase 5n
  may add a polysemous 2P-clitic entry if corpus pressure
  surfaces.
- **``kahit saan`` / ``kahit kailan``** as clause-level
  adjuncts — IndefADV produces ADV[INDEF=YES, ADV_TYPE=
  LOCATION/TIME] but no clause-final LOCATION/TIME ADV adjunct
  rule exists today (Phase 5f Commit 5 covers FREQUENCY only).
  Phase 5n debt.
- **Pre-V kahit-X SUBJ** (``Kahit sino kumain.``) — needs an
  indef-PRON-as-fronted-topic rule; closure path mirrors Phase
  5l SubordClause-topic. Phase 5n debt.
- **``Walang sinumang dumating.``** — sinuman + bound -ng
  linker + V[finite] relative-clause complement; needs PRON-
  headed RC infrastructure. Phase 5n debt.
- **``Walang ano man.``** — productive ``wh-PRON + man`` indef-
  builder + ``anuman`` lexicalized contracted form. Phase 5n
  debt.
- **``Gayon din`` / ``Ganon din``** discourse connectives —
  ``din`` is a 2P clitic and ``reorder_clitics`` moves it to
  clause-final position before grammar parsing, breaking the
  multi-word rule's adjacency requirement. The 3 grammar rules
  are landed; closure is a pre-clitic-reorder phrase-recognition
  pass. Phase 5n debt.
- **Anaphora resolution / binding for ``sarili``** — **closed
  in Phase 6.F** (PR #42 ``67ab020``, §18.1.2 L104). 24
  binding-rule variants in ``cfg/control.py`` mirror the
  transitive ``voice_specs`` loop with actor-binder bindings
  per Kroeger 1993 §2.3. ``SUBJ.ANTECEDENT`` /
  ``OBJ.ANTECEDENT`` reentrancy via Phase 6.B's binding-
  equation context.
- **Productive redup of ``paminsan-minsan``** — **closed in
  Phase 6.I** (PR #45 ``a1469af``, §18.1.2 L105). Productive
  derivation via the new ``adv_redup`` paradigm cell + the
  ``_index_particle_paradigms`` analyzer dispatch; the
  static lex entry was removed and ``minsan`` carries
  ``affix_class: [adv_redup]``.

### phase5n — debt-clearing (52 sentences, 100%)

Phase 5n.A (roadmap §12.1 / plan-of-record §3). 52 fixtures
spanning 17 closed §18 deferrals delivered across 32 commits.
This phase has no thematic unity beyond "close the §18.1 backlog
that accumulated across phases 5d-5m"; the fixtures are
organized by §18 entry rather than by construction family.

**Lexical-paradigm closures** (Commits 1, 4, 5, 6, 17, 25):

- L35 — Be-X-root verbal-paradigm pruning. 9 ADJ migrated from
  ``verbs.yaml`` to ``adjectives.yaml`` with ``ma_adj`` paradigm;
  4 verbs slimmed to ``[um]``-only (no corpus fixtures — lex
  only).
- L74 — orthographic-variant LEMMA-collapse extended from PARTs
  (Phase 5j Commit 7) to pronouns / nouns / verbs / adjectives.
- L60 — ``mag-isa`` ADV depictive ``Pumunta siyang magisa.``
- L61 — ``naka-`` resultative ADJ paradigm.
  ``Nakatira ang lalaki.`` / ``Nakaupo si Maria.``
- L79 — coordinated cardinals ``Dalawa at tatlo ang aklat.``
- L27 — ``pang-`` purpose nominals (6 NOUN entries:
  ``pambili``, ``pamasahe``, ``pangharang``, ``pangkain``,
  ``pangsuot``, ``pansulat``).
- L94 + L107 — ``bagamat`` / ``'pag`` orthographic contractions
  via the LEMMA-collapse mechanic.

**Modal / control closures** (Commits 11, 12, 13, 14):

- L67 — modal stacking ``Dapat akong puwedeng kumain.`` (nested-
  MODAL S_XCOMP rule).
- L68 — ``Hindi puwede.`` standalone (modal-as-predicate with
  PRO fillers for SUBJ / XCOMP).
- L70 — modal + sa-PP ADJUNCT in XCOMP (2-daughter S_XCOMP
  variant).
- L72 — OV bare-modal ``Maaari mong kainin ang isda.`` (bare-OV
  cell with MOOD=SOC).

**Coordination closures** (Commits 16, 18, 19, 19a, 20):

- L76 + L82 — multi-word coord combiners ``o kaya``, ``at
  saka``, ``at nang``.
- L80 — exceptive PP ``Kumain si Maria bukod sa Juan.``
  (clause-final ``bukod sa`` / ``maliban sa``).
- L85 — 4-conjunct flat NP coord
  ``Kumain si Maria, si Juan, si Pedro at si Ana.`` (Oxford and
  non-Oxford forms across NOM/GEN/DAT). 5+-conjunct flat coord
  (L85+) carried to Phase 5n.A Commit 19a as recursive
  ``NP_LONG_LIST_<case>`` infrastructure; **5+-conjunct unlocked
  in Phase 6.C** under the graph-constraint matcher (stress
  fixtures for 6 / 7-conjunct in
  ``tests/tgllfg/test_phase5n_4conj_coord.py``).
- L86 — disjunctive 3-conjunct flat NP coord
  ``Kumain si Maria, si Juan, o si Pedro.``

**HAVE / discourse closures** (Commits 21, 22, 23, 24):

- L87 — HAVE-mayroon-with-linker
  ``Mayroong aklat si Maria.`` (positive postposed +
  internal-clitic-with-leading-linker variants).
- L88 — free-standing ``naman`` 2P enclitic
  ``Kumain naman ako.`` (parallel to ``din``/``rin`` ADV=ALSO
  clitic; coexists with non-clitic ``naman`` from Phase 5k
  ``kaya naman`` rule).
- L94 + L107 — orthographic ``bagamat``/``'pag`` (above).
- L95 — subord nesting depth-3+ explicit fixtures
  ``Kung kumain ako bago pumunta siya, hindi pumunta ako.``

**Indirect-speech / reported-Q closures** (Commits 26-29):

- L89 — OV-with-na-S indirect-speech
  ``Sinabi niya na pumunta si Maria.`` (Commit 26 corpus +
  Commit 27 rule). The rule gates on ``SAY_CLASS=YES`` on the
  matrix V; the said-thing is a finite-S filling the OV verb's
  SUBJ slot. Companion fix: ``disambiguate_homophone_clitics``
  added an ``is_say_class_pron_seq`` branch so ``na`` between
  SAY-V + GEN-PRON + V stays as the linker (not the ALREADY
  clitic).
- L90 + L92 — ASK-class reported-Q
  ``Tinanong niya kung sino ang kumain.`` (Commit 28 corpus +
  Commit 29 rule). Two new rules cover OV pivot (asked-thing as
  SUBJ) and AV pivot (asked-thing as OBJ). The kita-fusion rules
  gained ``(↓2 KITA) =c 'YES'`` constraints that closed a
  non-conflict-matcher leak (kita rule was firing on any GEN-
  PRON), which load-bearingly suppressed the Phase 5l COND-
  adjunct misanalysis path for these surfaces.

Out of scope for Phase 5n.A (carried to Phase 5n.B / 5n.C / Phase
6 — see plan-of-record §3.5 / project memory):

- **5+-conjunct flat NP coord** (``Kumain si Maria, si Juan, si
  Pedro, si Ana at si Lola.``) — carried via the Phase 5n.A
  Commit 19a recursive ``NP_LONG_LIST_<case>`` infrastructure;
  closed in Phase 6.C (PR #TBD, 2026-05-12) under the graph-
  constraint matcher, which prunes the non-conflict chart
  pollution at predict time.
- L29 DV PFV gap + L77 gapping closed by Phase 5n.C.2
  (PR #TBD, 2026-05-10): L29 via 8 high-frequency DV PFV
  fixtures + ``verbs.yaml`` ``an_oblig`` additions for
  ``bigay`` / ``tanong`` / ``usap``; L77 via PRED-sharing
  gapping rules in ``cfg/coordination.py`` (4 rules: AV/DV
  2-conjunct, DV ditrans, AV 3-conjunct with Oxford comma)
  producing matrix ``COORD=AND`` + ``GAPPING=YES`` +
  reentrant PRED across ``CONJUNCTS``. L78 / L83 / L81
  closed by Phase 5n.C.1 (NEG_SCOPE=WIDE, CLAUSE_TYPE=FRAGMENT,
  DISTRIB=YES matrix markers respectively).
- **Phase 5h / 5i / 5m completions** — Phase 5n.B per
  plan-of-record §4.

### robustness (4 sentences, partial)

§7.9 robustness — these are **intentional partial / failure
cases** to verify the fragment-extraction pipeline:

- `Kumain ng aso ang.` → 1+ fragments (incomplete NP after `ang`).
- `Kumain xyzqwerty ng aso.` → fragments (garbage word stripped,
  but residue lacks NOM-NP for full parse).
- `Aso ang isda.` → fragment (NP-NP predicative-N construction;
  flipped from `fail` to `fragment` post-Phase-5i Commit 6 wh-N
  cleft rule, which broadened N-prediction at clause-initial
  position. The Earley chart records completed N states for
  ``aso`` (via the bare-N path) and NP[CASE=NOM] for ``ang isda``;
  fragment extraction returns these. The full predicative-N
  parse is still deferred — see §18).
- `Kumain ng.` → fail (`ng` without N → no completed NP states).

### phase5n.B — debt-clearing continuation (26 sentences, 100%)

Phase 5n.B (PR #32, 2026-05-10) closes the second half of the §18.1
deferral backlog. 26 commits closing 25 §18.1 inventory items
(L30, L39-L46, L50-L56, L58, L59, L96-L103) plus an engineering
commit (C11.5) introducing the `slow` pytest marker / T2 bucket /
`test-both` parallel script. The remaining §18 entries (L77, L78,
L83 + 5+-conjunct flat coord L85+) carry forward to
Phase 5n.C / 6.C as planned (L77/L78/L83 closed in 5n.C.1/.2;
L85+ closed in Phase 6.C).

The 26 corpus fixtures cover one representative surface per
inventory-item closure:

- **Predicatives + comparatives** (Commits 1-6): Predicative-Q
  (`Marami ang aklat.`); Predicative-N (`Doktor ako.`);
  ay-fronting of comparative-ADJ (`Si Maria ay mas matalino.`);
  pinaka- on Q (`Pinakamarami ang aklat.`); formal nang higit
  (`Nang higit malaki ang bahay.`); DAT-equative
  (`Kasingganda kay Maria si Ana.`).
- **Wh + cleft + indirect-Q** (Commits 7-15): Alternative-Q
  (`Kumain ka ba o pumunta siya?`); in-situ Q_TYPE
  (`Kumain ka ng ano?`); sa-DAT NP cleft
  (`Sa kanino ang aklat?`); bare-form indirect-Q
  (`Alam ko kung sino kumain.`); yes/no indirect-Q
  (`Alam ko kung kumain ang aso.`); KNOW-class predicates
  (`Akala ko kung sino ang kumain.`); declarative-COMP factive
  embedding (`Alam kong kumain ang aso.`); Magkano + DAT-NP
  ADJUNCT (`Magkano ito sa kanya?`); Kanino predicative
  possessor over N (`Kanino kaibigan ito?`).
- **Phase 5m completions** (Commits 16-23): fragment-host NOUN
  (`Salamat po.`); standalone Hindi/Oo answer-clauses
  (`Hindi.` / `Oo po.`); siguro/marahil clause-medial
  (`Pumupunta siguro siya.`); kahit saan/kailan ADJUNCTs
  (`Pupunta ako kahit saan.`); kahit-X SUBJ ay-fronted
  (`Kahit sino ay kumain.`); PRON-headed RC for negative
  indefinites (`Walang sinumang dumating.`); productive
  negative-indef (`Walang anuman.` / `Walang ano man.`);
  gayon din placement-engine exception
  (`Gayon din kumain ako.`).
- **Misc** (Commit 24): narrative-opener idiom
  (`Nang isang beses, may isang manok.`).

Phase 5n.B's structural innovations:

- **Placement-engine exception pattern**: four new exceptions
  in `src/tgllfg/clitics/placement.py` keep specific clitics
  adjacent to their host in cases where the standard 2P-clitic
  reorder would break a multi-word construction:
  `_is_neg_part` skip in verbless-anchor finder (C17),
  `_is_sentence_initial_particle` for siguro / marahil (C18),
  `_is_post_wh_pron_man` for the productive wh + man indef
  builder (C22), and `_is_post_discourse_head_din` for gayon
  din / ganon din (C23). The pattern proved a structurally
  cleaner alternative to the originally-planned pre-merge
  passes (`text/multiword.py` style) — it gates the reorder
  rather than pre-merging tokens, keeping the existing grammar
  rules unchanged.

- **PRON-headed RC** (C21): generalises the Phase 4 §7.5
  N-headed relativization rule to PRONs, gated on
  `INDEF=NEG_INDEF` to keep the rule narrow to negative
  indefinites (`sinuman` / `anuman`). Drops the REL-PRO
  PRED/CASE defining-equation copies that the N-headed rule
  uses, to avoid an empty-FStructure leak when the head
  PRON's PRED is undefined. (Issue #266 restored the copies,
  and #267 removed the leak.)

- **C11.5 engineering**: the engineering commit between C11
  and C12 introduced `@pytest.mark.slow`, `hatch run test-slow`,
  and `hatch run test-both` (parallel T1+T2). 19 outlier tests
  ≥5s call duration moved to T2; `test_coverage_summary`
  rewritten as a fast tag-counter (no re-parsing); test-fast
  wall-time floor dropped from ~70s to ~60s.

## What's intentionally **not** covered

The corpus reflects the implementation's documented out-of-scope
list (see `docs/analysis-choices.md`):

- **Long-distance relativization** through XCOMP — **closed in
  Phase 6.D** (PR #40 ``4721fc5``, §18.1.2 L47). New
  S_XCOMP-bodied RC wrap rules in ``cfg/extraction.py`` with
  K&Z 1989 §3 eq. 39 constraining-form FU binding
  ``(↓3 REL-PRO) =c (↓3 XCOMP* SUBJ)``. Tested at depths 2–4
  in ``tests/tgllfg/test_phase6_ldd_relativization.py`` (19
  tests). Cross-clausal COMP traversal awaits corpus pressure
  (COMP-pivot is different f-structure shape than XCOMP-
  controlled).
- **Resumptive pronouns in RCs.** Reclassified to genuinely
  v1-out-of-scope in Phase 5e Commit 7 — Tagalog uses voice
  alternation, not resumptive pronouns, as the canonical
  strategy for non-SUBJ relativization (Kroeger 1993 §5; S&O
  1972 §5.16). The construction is not corpus-attested in a
  stable form; revisit if a resumptive-rich corpus emerges.
  See plan §18 and the analysis-choices.md "Phase 5e Commit 7"
  entry.
- **``magpa-...-an`` distributive.** Reclassified in Phase 5e
  Commit 13 (originally a Group D speculative entry). The
  attested AV-distributive marker in Tagalog is the existing
  ``mang-`` AV affix class (already implemented). ``magsi-``
  is also attested as a collective-distributive (S&O 1972
  §5.27) but not exercised by the corpus. See plan §18 and
  the analysis-choices.md "Phase 5e Commit 13" entry.
- **Other ``ipang-`` senses (purpose nominals).** Reclassified
  in Phase 5e Commit 15 (originally a Group D entry).
  ``pang-`` derives purpose nominals (``pambili`` "for
  buying", ``pansulat`` "writing instrument") from verbal
  roots — but these are nouns, not verbs, and the seed corpus
  doesn't exercise them. The verbal ``ipang-`` IV-INSTR
  applicative is already covered by Phase 5c §7.7 Commit 4;
  noun-deriving uses remain deferred. See plan §18 and the
  analysis-choices.md "Phase 5e Commit 15" entry.
- **Non-AV RECPFV (recent-perfective for OV / DV / IV).**
  Reclassified in Phase 5e Commit 23 (originally a Group G
  candidate). The Handbook of Tagalog Verbs (Ramos & Schachter)
  lists Recent Perfective only under AF / A2F (both AV-shaped)
  for every entry; never under OF / DF / IF / BF / LF / RF.
  The AF-RECPFV surface ``kaka-V-base`` IS used in
  syntactically OV-like contexts (``Kakakain ko ang isda``),
  but morphologically it stays AV — the existing AV-RECPFV
  cells already cover the surface. See plan §18 and the
  analysis-choices.md "Phase 5e Commit 23" entry.
- **DV PFV paradigm coverage gap (TBD).** Surfaced during
  Phase 5e Commit 18 review. The §7.1 DV PFV paradigm has
  full analyzer coverage only for ``binasahan`` (DV PFV of
  ``basa``); other DV PFVs (``binigyan`` of ``bigay``,
  ``binilhan`` of ``bili``, ``kinanan`` of ``kain``, …)
  analyse as ``_UNK``. The grammar admits these forms in
  multiple constructions (Phase 5e Commit 18 dual-binding,
  3-arg DV, DV under control, DV in standard relativization)
  but speakers only have ``binasahan`` to exercise them.
  Lifting requires expanding ``data/tgl/paradigms.yaml`` (the
  DV ``-an`` PFV cell) or hand-authored lex entries; the
  scope crosses many constructions so it's tracked as a
  paradigm-engineering follow-up rather than a single-
  construction lift. See plan §18 entry "DV PFV paradigm
  coverage gap".

### Recently lifted (still listed for archaeological context)

- **Other ``ipang-`` senses (reclassification)** — Phase 5e
  Commit 15 documentation-only commit. Originally listed as a
  Phase 5e Group D candidate ("additional senses can land as
  separate lex entries"). Investigation showed ``pang-``
  purpose nominals (``pambili``, ``pansulat``, ``pangkain``)
  are noun-deriving forms, not verbal voice / applicative
  variants. The verbal ``ipang-`` IV-INSTR use is already
  handled by Phase 5c §7.7 Commit 4; noun-deriving uses are
  reclassified to plan §18 v1-out-of-scope (lex-only path or
  productive-derivation path both deferred until corpus
  pressure surfaces specific tokens). No grammar / lex /
  morph / corpus changes.
- **AV mang- retain readings** — lifted in Phase 5e Commit 14.
  Schachter & Otanes 1972 §5.27 + Ramos 1971 paradigm tables
  document a retain-pattern variant of the ``mang-``
  distributive AV alongside the default drop pattern. The
  retain pattern keeps the base's first consonant and adds a
  homorganic nasal (the same ``nasal_assim_prefix`` op
  introduced for Phase 5c §7.7 ipang- IV-INSTR / ika-
  IV-REASON applicatives). New ``mang_retain`` affix class
  with PFV / IPFV / CTPL paradigm cells; per-base flagging via
  ``affix_class: [mang_retain]`` in verbs.yaml. Currently only
  ``bili`` carries the flag — ``nambili`` / ``nambibili`` /
  ``mambibili`` parse alongside the existing ``namili`` /
  ``namimili`` / ``mamimili`` drop forms; both routes to the
  same ``BUY <SUBJ>`` lex PRED. Other roots (tahi, patay)
  could opt in via affix-class registration.
- **``magpa-...-an`` distributive (reclassification)** —
  Phase 5e Commit 13 documentation-only commit. Originally
  listed as a Phase 5e Group D candidate ("distributive
  causative variant"); investigation showed it has no clear
  attestation in S&O 1972, Ramos 1971, or R&B 1986. Tagalog
  AV-distributive is the existing ``mang-`` affix class (already
  implemented); ``magsi-`` is a separate attested collective-
  distributive form not exercised by the corpus. Reclassified
  to plan §18 v1-out-of-scope. No grammar / lex / morph / corpus
  changes.
- **mag-...-an reciprocal / social** — lifted in Phase 5e
  Commit 12. The plan §10.1 Group D originally flagged
  ``ka-...-an`` as the "reciprocal causative", but
  investigation against S&O 1972 + Ramos 1971 + R&B 1986
  confirmed that the well-attested reciprocal pattern is
  ``mag-...-an`` (``ka-...-an`` is more typically a
  noun-deriving pattern). New ``mag_an`` affix class with
  PFV/IPFV/CTPL paradigm cells; lex entries ``EAT-TOGETHER``
  for kain reciprocal and ``BUY-EXCHANGE`` for bili reciprocal,
  with discriminator ``MOOD=SOC`` (lifting the Phase 4 §7.2
  SOC-as-inventory-only deferral). The plain AV-intr lex
  entry's lack of MOOD constraint produces a known ambiguity
  (``Nagkainan sila`` admits both ``EAT <SUBJ>`` and
  ``EAT-TOGETHER <SUBJ>`` readings); tests assert the
  reciprocal reading is among the n-best.
- **3-arg plain DV (CAUS=NONE) ditransitives** — lifted in
  Phase 5e Commit 11. Mirrors the multi-GEN-NP shape from
  Phase 5b (pa-OV) and Phase 5e Commit 10 (pa-DV) but for
  plain non-causative DV. New intrinsic profile
  ``_DV_TR_AGENT_PATIENT_RECIPIENT_THREE_ARG``, new sulat DV
  3-arg BASE entry with PRED ``WRITE-TO <SUBJ, OBJ-AGENT,
  OBJ-PATIENT>``, three new top-level multi-GEN-NP grammar
  rules for ``V[VOICE=DV, CAUS=NONE]``. ``Sinulatan ng nanay
  ng liham ang anak`` "Mother wrote a letter to the child" and
  the two NP-order permutations parse. Other DV anchor verbs
  (kain, basa, inom) typically use pa-DV for 3-arg readings;
  the plain-DV 3-arg pattern is sulat-only for now.
- **3-arg pa-DV (with overt PATIENT)** — lifted in Phase 5e
  Commit 10. Mirrors the Phase 5b 3-arg pa-OV-direct shape but
  with the pa-DV pivot (LOCATION) at SUBJ instead of CAUSEE.
  New intrinsic profile ``_DV_CAUS_DIRECT_THREE_ARG``, three
  new BASE entries (kain / basa / inom), three new top-level
  multi-GEN-NP grammar rules, two new ``S_XCOMP`` rules for
  3-arg pa-DV under control, plus extensions to
  ``S_GAP_OBJ_CAUSER`` (3-arg pa-DV CAUSER-fronting) and
  ``S_GAP_OBJ_PATIENT`` (3-arg pa-DV PATIENT-fronting).
  ``Pinakainan ng nanay ng kanin ang bata`` "Mother fed rice
  to the child"; ``Gusto kong pakakainan ang bata ng kanin``
  "I want to feed rice to the child"; ``Ng nanay ay
  pinakainan ang bata ng kanin`` etc.
- **Nested-control composition with multi-arg embedded clauses**
  — pinned in Phase 5e Commit 9. Two compositions that were
  structurally available via Phase 5c §7.6 Commit 3 (nested
  S_XCOMP rules) plus Phase 5d Commits 8 / 9 (pa-OV and IV
  multi-GEN at S_XCOMP level) but had no explicit test
  coverage: (a) **nested pa-OV under control** (3-level chain
  with the innermost being a pa-OV CAUS=DIRECT clause; the
  controller chains through SUBJ slots to the embedded
  ``OBJ-CAUSER``); (b) **IV multi-GEN under nested control**
  (3-level chain with 3-arg IV-BEN innermost; controller
  chains to ``OBJ-AGENT`` while ``OBJ-PATIENT`` stays overt as
  a GEN-NP). Both verified with explicit Python-id assertions
  on the cross-level f-node identity. Test-only commit.
- **Control / raising composition pinning** — pinned in
  Phase 5e Commit 8. Two compositions that were structurally
  available via Phase 5c §7.6 Commit 5 (raising at S level)
  plus Phase 5d Commit 7 (raising at S_XCOMP level) but had
  no explicit test coverage: (a) **control under raising**
  (``Mukhang gusto ng batang kumain``) where a raising matrix
  embeds a control clause as its inner S, and (b) **TRANS
  control + raising** (``Pinilit ng nanay ang batang mukhang
  umuwi``) where a TRANS control verb's XCOMP is itself a
  raising-S_XCOMP. Both compositions verified with explicit
  Python-id assertions on shared SUBJ slots; negation composes
  at any level. Test-only commit (no grammar / lex changes).
- **Resumptive pronouns in RCs (reclassification)** — Phase 5e
  Commit 7 documentation-only commit. Originally listed as a
  Phase 5e Group B candidate (rare in modern Tagalog);
  investigation showed Tagalog uses voice alternation, not
  resumptive pronouns, as the canonical non-SUBJ
  relativization strategy. Reclassified to plan §18
  v1-out-of-scope. No grammar / lex / morph changes.
- **`na` linker disambiguation after PRON** — lifted in
  Phase 5e Commit 6. The placement-pass disambiguator
  (``disambiguate_homophone_clitics``) gains a third
  left-context exception: when a PRON preceded by a NOUN
  (NP-internal possessor) is followed by a VERB (or a
  PART[POLARITY=NEG] then VERB), the post-PRON ``na`` stays as
  the linker rather than being moved to clause-end as the 2P
  aspectual clitic. A small look-ahead helper
  ``_next_content_is_verb`` skips negation tokens. This lifts
  Phase 5d Commit 10's deferral for sentences like ``Tumakbo
  ang bata ko na kumain`` "My child who ate ran." (Hand-
  authored AV-intransitive verbs only — the bare-V completeness
  trip on TR-only synthesizer-fallback verbs like ``nakita`` is
  the same engineering follow-up flagged in Commit 5.)
- **Headless / free relatives** — lifted in Phase 5e Commit 5.
  Three additive grammar rules
  (``NP[CASE=NOM] → DET[CASE=NOM, DEM=NO] S_GAP``, GEN/DAT
  variants with ADP) plus PRED='PRO' on the headless head and
  REL-PRO PRED='PRO' inheriting CASE. The DEM=NO constraint
  prevents cross-firing with the standalone-demonstrative rule
  (Phase 4 §7.8). What works: AV-INTR-RC
  (``Tumakbo ang tumakbo``), AV-tr-RC with overt OBJ
  (``Tumakbo ang kumain ng isda``), OV-tr-RC patient-pivot
  (``Tumakbo ang kinain ng aso``), headless RC in OBJ position
  (``Nakita ko ang tumakbo``), inner-NEG composition. Bare
  AV-tr headless without overt OBJ requires a hand-authored
  intransitive BASE entry (lifted in #283) — the synthesizer emitted
  only ``<SUBJ, OBJ>`` for TR-marked AV verbs, deferred as a
  separate engineering follow-up.
- **Multi-pronoun RC composition** — lifted in Phase 5e Commit 4.
  Test-only commit pinning the composition of a matrix-cluster
  PRON and an embedded RC-actor PRON in one sentence
  (``Nakita ko ang batang kinain niya``). Phase 5d Commit 10's
  ``_is_post_embedded_v_pron`` Wackernagel exception already
  handled per-token placement; this commit adds explicit
  assertions that both PRONs end up in distinct f-structure
  slots, the matrix and RC PRED values are distinct, and inner
  negation under either clause composes. Pronouns identified
  by structural position plus CASE / NUM (PERS rides as int and
  is dropped by the lex-equation derivation; exposing PERS as
  string is a follow-up).
- **AdvP / PP ay-fronting** — lifted in Phase 5e Commit 3. Two
  new POS values seeded in particles.yaml (``ADV`` for temporal
  adverbs kahapon/ngayon/bukas/mamaya; ``PREP`` for compound
  preposition heads para/tungkol/mula/dahil), two new
  non-terminals (``AdvP → ADV`` and ``PP → PREP NP[CASE=DAT]``),
  and two new ay-fronting wrap rules
  (``S → AdvP PART[LINK=AY] S``, ``S → PP PART[LINK=AY] S``)
  that put the fronted phrase into both ``TOPIC`` and ``ADJ``.
  The analyzer auto-adds ``LEMMA`` to ADV / PREP feats so the
  head-lemma percolates to the matrix TOPIC. Non-fronted
  AdvP / PP placement (clause-final or unmarked sentential
  adjunct) and multi-word AdvPs (``kahapon ng umaga``) remain
  deferred — the bare-form case is more frequent than the
  ay-fronted form and is a real residual gap, kept as a separate
  commit for review-scope reasons.
- **Multi-GEN-NP ay-fronting** — lifted in Phase 5e Commit 2.
  Phase 5b 3-arg multi-GEN frames have two GEN-NPs typed as
  ``OBJ-AGENT`` + ``OBJ-PATIENT`` (IV) or ``OBJ-CAUSER`` +
  ``OBJ-PATIENT`` (pa-OV-direct) positionally; fronting one of
  them needs the other GEN-NP's binding to be voice-conditioned
  rather than positional. Phase 5e Commit 2 adds two pieces:
  (a) ``S_GAP_OBJ_AGENT`` 3-arg IV variants for AGENT-fronting
  with retained OBJ-PATIENT; (b) a new ``S_GAP_OBJ_PATIENT``
  non-terminal for PATIENT-fronting (retained OBJ-AGENT under
  IV, retained OBJ-CAUSER under pa-OV-direct). Both NP orders
  per voice family. The 3-arg pa-OV CAUSER-fronting case was
  already handled by Phase 5e Commit 1's ``S_GAP_OBJ_CAUSER``
  3-arg rules. DV 3-arg multi-GEN ay-fronting still deferred
  (blocked on the DV multi-GEN rules themselves; Group D item).
- **pa-OV / pa-DV (CAUS=DIRECT) actor-fronting** — lifted in
  Phase 5e Commit 1. New gap-category ``S_GAP_OBJ_CAUSER``
  parallels Phase 5d Commit 5's ``S_GAP_OBJ_AGENT`` but routes
  REL-PRO to the typed ``OBJ-CAUSER`` slot instead of
  ``OBJ-AGENT``. Frames cover 2-arg pa-OV (with optional DAT
  adjunct), 3-arg pa-OV in both NP orders (overt OBJ-PATIENT
  retained), and 2-arg pa-DV. The wrap rule
  ``S → NP[CASE=GEN] PART[LINK=AY] S_GAP_OBJ_CAUSER`` shares
  the GEN-fronted shape with ``S_GAP_OBJ_AGENT``; CAUS feature
  on the inner V (DIRECT vs NONE) picks the right gap-category
  with no cross-firing. 3-arg pa-DV actor-fronting still
  deferred (lex profile is 2-arg only).
- **Pronominal RC-actor (in-place Wackernagel)** — lifted in
  Phase 5d Commit 10. Standard relativization with a pronominal
  actor in the RC (`Tumakbo ang batang kinain ko`) historically
  failed because the §7.3 Wackernagel pass hoisted `ko` from its
  RC-actor position into the matrix V's post-V cluster. New
  helper `_is_post_embedded_v_pron` keeps a PRON in place when it
  follows a non-first VERB (= an embedded V), distinguishing it
  from regular post-matrix-V cluster placement (preceding V IS
  the first V). OV / DV / IV-RC produce a unique RC reading;
  AV-RC produces two readings (RC-with-OBJ and head-possessor)
  preserved as competing parses. `na` linker disambiguation after
  PRON still deferred (`bata ko na nakita` style).
- **IV applicative multi-GEN under control** — lifted in Phase 5d
  Commit 9. Two changes to `S_XCOMP` IV rules: (a) drop the
  APPL=CONVEY filter on the existing 2-arg rule so IV-BEN /
  IV-INSTR / IV-REASON / IV-CONVEY all fire (the controllee is
  uniformly OBJ-AGENT under Phase 5b OBJ-θ-in-grammar);
  (b) add 3-arg variants `V[VOICE=IV] NP[CASE=NOM] NP[CASE=GEN]`
  in both NP orders for multi-GEN-NP applicatives under control.
  Phase 5b's 3-arg multi-GEN composes with the matrix control
  wrap rule's `(↑ SUBJ) = (↑ XCOMP REL-PRO)` to make the matrix
  controller bind the embedded OBJ-AGENT (the gap). IV-REASON
  CTPL paradigm gap still deferred (CTPL form analyses as
  IV-CONVEY; tests use PFV).
- **pa-OV / pa-DV (CAUS=DIRECT) under control** — lifted in
  Phase 5d Commit 8. Four new `S_XCOMP` rules route REL-PRO to
  the typed `OBJ-CAUSER` slot (the actor in monoclausal direct
  causatives) instead of `OBJ-AGENT`. Covers PSYCH / INTRANS /
  TRANS control with both 2-arg and 3-arg pa-OV (NOM-GEN and
  GEN-NOM orders), plus 2-arg pa-DV. Embedded form is the CTPL
  aspect (`pakakainin`, `pakakainan`) per Phase 4 §7.7 paradigms.
  3-arg pa-DV under control still deferred (lex profile is 2-arg
  only).
- **Raising chains + raising under control** — lifted in Phase 5d
  Commit 7. Raising chains (mukha-baka, parang-tila, etc.) already
  composed at the `S` level via the existing recursive raising
  rules; this commit pins the behaviour with explicit tests.
  Raising under control adds `S_XCOMP`-level raising variants so a
  control verb's complement can be a raising matrix
  (`Gusto kong mukhang kumakain`); the chain composes naturally to
  4-level XCOMP nesting (`Gusto kong mukhang bakang kumakain`)
  with all SUBJ slots structurally identical.
- **Possessive-linker RC variant** (`aklat kong binasa`) — lifted
  in Phase 5d Commit 6. The pronominal actor of a non-AV RC is
  hoisted out and surfaces as a possessor of the head NP, joined
  by the bound `-ng` linker. Three additive pieces: a Wackernagel
  pre-linker check (`_is_pre_linker_pron`) keeps the split PRON
  adjacent to its `-ng`; new gap-category `S_GAP_NA` for
  SUBJ-gapped non-AV V with no overt GEN-actor; new wrap rule
  `NP → NP PRON[GEN] PART[LINK=NG] S_GAP_NA` with dual-binding
  equations making POSS and the RC's OBJ-AGENT the same
  f-structure (id-identity). Vowel-final pronouns only (ko / mo /
  niya); consonant-final pronouns with standalone `na` linker
  remain deferred.
- **Non-pivot ay-fronting** (OBJ-θ in any voice + DAT-marked
  obliques) — lifted in Phase 5d Commit 5. Three new gap-category
  non-terminals (`S_GAP_OBJ`, `S_GAP_OBJ_AGENT`, `S_GAP_OBL`)
  parallel `S_GAP` with their own REL-PRO bindings; three new
  wrap rules per fronted case (GEN-AV, GEN-non-AV, DAT). The
  inner V's voice / features select the right gap-category
  alongside the fronted NP's case marker. AdvP / PP fronting
  remains deferred (no AdvP / PP categorial inventory yet); IV
  applicatives admitted without APPL constraint so CONVEY /
  INSTR / REASON all support actor-fronting.

- **OV / DV / IV control complements** with non-SUBJ gap — lifted
  in Phase 5c §7.6 follow-on. The embedded actor's typed GF
  (`OBJ-AGENT`) is now the gap-binding target for non-AV embedded
  clauses; psych and transitive control compose with OV / DV / IV
  embedded.
- **Long-distance (nested) control** through chained XCOMPs —
  lifted in Phase 5c §7.6 follow-on Commit 3. Six new S_XCOMP
  rules let a control verb be the head of an embedded clause;
  finite-depth chains compose without functional uncertainty.
  Long-distance *relativization* (the entry above) genuinely
  needs functional uncertainty and remains deferred.
- **`ipang-` instrumental and `ika-` reason applicatives** —
  lifted in Phase 5c §7.7 follow-on Commit 4. New
  `nasal_assim_prefix` sandhi op handles homorganic-nasal place-
  assimilation with consonant retention (`pang-` + `bili` →
  `pambili`, distinct from the existing drop pattern of
  `nasal_substitute`). 6 new IV cells (3 INSTR, 3 REASON) +
  4 lex entries; new `REASON` role in the Role enum.
- **Raising verbs** (`mukha` "seem", `baka` "might") — lifted in
  Phase 5c §7.6 follow-on Commit 5. PRED-template format
  extended with non-thematic args (``SEEM <XCOMP> SUBJ``); new
  ``CTRL_CLASS=RAISING`` lex entries; matrix wrap rule
  ``S → V[CTRL_CLASS=RAISING] PART[LINK] S`` with structure-
  shared SUBJ. Noun homonymy (``mukha`` "face", ``baka`` "cow")
  resolves via syntactic-position constraints — no pre-parse
  disambiguation needed.
- **Multi-OBL semantic disambiguation** — lifted in Phase 5c §8
  follow-on Commit 6. Each NP's f-structure now carries its
  head-noun ``LEMMA`` (percolated via N / NP rules); the
  classifier consults small lemma → semantic-class tables
  (PLACE, ANIMATE) and prefers semantic match over positional
  for multi-OBL cases. ``sa bata sa eskwela`` and ``sa eskwela
  sa bata`` produce the same f-structure (bata → OBL-RECIP,
  eskwela → OBL-LOC). Positional remains the fallback for
  same-class or unknown-lemma sa-NPs.
- **Bare-raising verbs** (``parang`` "seems like", ``tila``
  "apparently") — lifted in Phase 5d Commit 1. New
  ``CTRL_CLASS=RAISING_BARE`` value distinguishes them from
  the linker-taking ``mukha`` / ``baka``; new wrap rule
  ``S → V[CTRL_CLASS=RAISING_BARE] S`` admits the no-linker
  form. The CTRL_CLASS split prevents cross-firing on
  ``mukhang`` / ``bakang`` sentences via the parser's
  non-conflict feature matcher. ``yata`` continues as a
  Wackernagel 2P clitic, not a raising verb.
- **`pa-...-an` DV causative** — lifted in Phase 5d Commit 2.
  Three new DV cells under affix-class ``pa_an`` (parallel to
  the existing ``pa_in`` OV cells with ``-an`` suffix) plus
  lex entries for ``kain`` / ``inom`` / ``basa``. The
  voice_specs entry for plain DV gained an explicit CAUS=NONE
  constraint; a new DV CAUS=DIRECT entry routes the
  GEN-CAUSER to ``OBJ-CAUSER``. PRED template:
  ``CAUSE-EAT-AT <SUBJ, OBJ-CAUSER>`` etc. (LOCATION /
  recipient is the pivot).
- **Post-modifier demonstrative with linker** (``ang batang
  ito``) — lifted in Phase 5d Commit 3. Six new grammar rules
  (3 cases × 2 linker variants) admit ``NP[CASE=X]
  → NP[CASE=X] PART[LINK] DET/ADP[CASE=X, DEM=YES]`` with
  case agreement enforced at the parser level. The matrix
  shares the head NP's f-structure via ``(↑) = ↓1`` and
  copies the demonstrative's DEIXIS via
  ``(↑ DEIXIS) = ↓3 DEIXIS``.
- **Pre-modifier demonstrative with linker** (``itong bata``)
  — lifted in Phase 5e Commit 16. Six new grammar rules
  (3 cases × 2 linker variants) admit ``NP[CASE=X]
  → DET/ADP[CASE=X, DEM=YES] PART[LINK] N``. The dem
  replaces the case marker (rather than coexisting with one),
  so the matrix shares the dem's f-structure via ``(↑) = ↓1``
  (CASE / MARKER / DEIXIS percolate) and projects PRED + LEMMA
  from N. PROX dems take the bound ``-ng`` linker; MED / DIST
  take the standalone ``na`` linker. A fifth left-context
  exception in ``disambiguate_homophone_clitics`` keeps the
  MED / DIST ``na`` as a linker rather than the aspectual
  ``ALREADY`` 2P enclitic. (The disambiguator branch was
  buggy as shipped — see Phase 5e Commit 17 below.)
- **Demonstrative on a relativized head** (``ang batang ito
  na kumain``) — lifted in Phase 5e Commit 17. No new grammar
  rules; the existing Phase 5d Commit 3 post-mod-dem rule and
  Phase 4 §7.5 RC rule already compose, but the Phase 5e
  Commit 16 disambiguator branch (above) compared boolean
  ``DEM`` against the string ``"YES"`` and never fired,
  letting the clitic-pass move the standalone ``na`` to
  clause-final and breaking the surface order. Phase 5e
  Commit 17 fixes the comparison to ``DEM is True``;
  dem-on-RC parses correctly across all three deixis values
  with both linker variants. The Phase 5e Commit 16 MED /
  DIST cases now use the proper pre-mod-dem rule rather than
  the bare-NP fallback they had been silently riding on.
- **Multi-GEN-NP IV-INSTR / IV-REASON 3-arg frames** —
  lifted in Phase 5d Commit 4. Lex-only commit: four new
  3-arg lex entries (bili / tahi IV-INSTR; kain / sulat
  IV-REASON) plus two intrinsic profiles. The Phase 5b
  multi-GEN-NP grammar rules (voice-restricted to IV
  without APPL constraint) already admit these constructions;
  only lex was missing.
- **Pronominal possessive** (`ang libro ko`, `ng aklat niya`,
  etc.) — lifted in Phase 5c §7.8 follow-on. Context-aware
  Wackernagel placement keeps a PRON-clitic in place when it
  follows a NOUN; the existing NP-internal possessive rule then
  binds it as `POSS`.
- **Multi-GEN-NP applicative / causative frames** — lifted
  incrementally in Phase 5b §7.7 follow-on for IV-BEN and
  pa-OV-direct frames; remaining variants still deferred.
- **Pre-NP partitive quantifier** (`lahat ng bata`) — lifted in
  Phase 5b §7.8 follow-on (flat 3-child rule, no QP non-terminal).

## Wave 6: Domigpe & Domingo 2012

Jiedson Domigpe and Nenita Domingo, *Elementary Tagalog Workbook* (Tuttle
2012), harvested in December 2026 by `extract_domigpe2012()` in
`scripts/harvest_exemplars.py`. It adds 1,484 distinct sentences of simple,
present-day Tagalog: 915 model answers from the answer key (`key` in the
locator) and 569 from the exercise pages (`body`). Locators give PDF pages,
which are the printed page plus 2.

- Exercises whose sentences are incomplete or deliberately wrong (editing,
  fill-in, multiple choice) are left out, going by their instructions.
- Text-layer errors were checked against the page images and corrected. The
  book's own misprints are kept in `text_raw` and corrected in
  `text_normalized`, which is what the audit parses.

| Sentences | Parsed | Rate |
| --- | --- | --- |
| Answer key | 202 / 915 | 22.1% |
| Exercise pages | 116 / 569 | 20.4% |
| Wave 6 | 318 / 1,484 | 21.4% |
| Waves 1-5 and unattributed | 1,994 / 6,086 | 32.8% |
| All | 2,312 / 7,570 | 30.5% |

The overall rate falls because of the new sentences; no existing result
changed. Most of the failures contain a word that the lexicon lacks.

## Wave 1: song transcriptions

In December 2026, wave 1 gained 89 distinct sentences from four songs by the
artist Vanessa, transcribed by hand from the subtitles of the published videos
(source `vanessa/transcriptions`, `extract_vanessa_transcriptions()`). A
repeated chorus counts once.

| Source | Parsed | Rate |
| --- | --- | --- |
| `rg81/transcriptions` | 122 / 122 | 100% |
| `vanessa/transcriptions` | 4 / 89 | 4.5% |
| Wave 1 | 126 / 211 | 59.7% |

Song lyrics use poetic word order, dropped words and literary vocabulary, and
most of the failures contain a word that the lexicon lacks. Wave 1 is therefore
no longer at 100%; the `rg81` transcriptions still are.

## Unknown names (#282)

Since December 2026, a capitalized word that the lexicon lacks is guessed to be a name
([ADR-0029](../../docs/adr/0029-guess-names-from-capitals.md)). The percentages in the
sections above are from before that change.

| Sentences | Before | After |
| --- | --- | --- |
| Wave 6 | 318 / 1,484 (21.4%) | 438 / 1,484 (29.5%) |
| All | 2,316 / 7,659 (30.2%) | 2,621 / 7,659 (34.2%) |

It closed 316 sentences and lost 11. The lost ones had parsed only because the unknown
name was skipped, and they also fail with a name from the lexicon:

| Lost sentence | What the grammar lacks |
| --- | --- |
| `Tumira ako sa kalye Merced.` | A common noun with a name after it |
| `Bumili ka ng selyo Joaquin.`, `Ikaw Jamie, ano ang kukunin mo?` | A form of address without a comma before it |
| `Maglakad ka papuntang Taft at may mga dyip doon.` | *papunta* (#286) |
| `Sumakay ka ng dyip papuntang Dakota Harrison.` | *papunta* (#286) |
| `Hindi sa Ala Moana bumili si David ng motorsiklo.` | A place before the verb without *ay* |
| `Pinuntahan nina Jun at Rudy ang parkeng nasa ibabaw ng bundok.` (twice) | *pinuntahan* with an actor and a place |
| `Naging mabuti ang relasyon nina Andrew at Faye.` | *relasyon* is not in the lexicon |
| `Martha ang pangalan ng nanay ko at Greg naman ang pangalan ng tatay ko.` | *naman* after a noun predicate |
| `Ayaw bani Claritang kumain ng marami si Bill?` | A misprint (*bani* for *ba ni*) |

Of the 398 sentences with a name that parsed both before and after, 21 have a different top
parse:

- In 17, the name is now complete: *mary jane* instead of *mary*, *gng. santos* instead of
  *santos*.
- In 2, the subject is now right. `Naglinis ng bahay si Sally kahapon.` had *kahapon* as its
  subject, and `Siya ang Iola nina Boy.` had *nina*.
- In 2, a misprint is taken for a name (*Married* for *Marie*, *Parangsi* for *Parang si*).

One long sentence without a parse (`Gusto kong magkuwento sa iyo ...`) takes about as long
as the audit's 10-second limit with or without the change, and now counts as a timeout. The
pinned forest sizes did not grow.

## Actor voice without an object (#283)

Since December 2026, a transitive verb in actor voice parses without an object
([ADR-0030](../../docs/adr/0030-actor-voice-without-an-object.md)).

| Sentences | Before | After |
| --- | --- | --- |
| Wave 6 | 438 / 1,484 (29.5%) | 469 / 1,484 (31.6%) |
| All | 2,621 / 7,659 (34.2%) | 2,769 / 7,659 (36.2%) |

It closed 149 sentences and lost one, `Sinabi ni Rosie na bumili si Jimmy ng alak.` That
one had parsed as "Rosie, who bought, said Jimmy of the wine". The grammar lacks reported
speech after *ni* and a name; `Sinabi niya na ...` parses.

More changes were needed to keep objects from being misread:

- The object can follow a *sa* phrase with a pronoun, a demonstrative or a person:
  `Nag-abot siya sa akin ng sulat.` With a verb of giving or getting (`GIVE_CLASS`), it can
  follow any noun: `Nagbigay siya sa bata ng libro.` Otherwise the *ng* phrase is the
  noun's owner (`sa Unibersidad ng Pilipinas`).
- When two verbs could take the object, the nearer one does: in
  `Kumain ang naglinis ng bahay.` the house was cleaned, not eaten.
- A pronoun before *ang* stays in place when a particle follows it:
  `Sila rin ang sasayaw ng pandanggo.` now has *pandanggo* as the object.
- Two verbs can share a subject when the first has an object:
  `Kumain siya ng isda at uminom ng tubig.`
- *Nakaayos*, *nakabalot*, *nakabukas*, *nakahanda*, *nakakabit*, *nakalagay*,
  *nakapatong*, *nakasara* and *nakatago* are states.

*Bigay* gained frames without a place or a recipient (`Nagbigay siya ng libro.`), and the
*magpa-* forms of *basa* and *inom* gained frames without an infinitive.

Of the sentences that parsed before and after, 10 have a new top parse:

- In 3, *mag-aaral* is the verb "will study" instead of the noun "student".
- In 4, the pronoun before *ang* is the predicate.
- In 2, a phrase goes with the nearer word: *bahay* is what B thought of buying in
  `Bakit nakaisip si B na bumili ng bahay?`, and *ko* goes with *tatay* in
  `Aba, ikaw ang magtanong sa tatay ko.`
- `Kumain kayo ng kendi at matatamis.` now has *kendi* as the object. *Matatamis* is still
  read as a verb.

In 98 sentences only one parse is left where there were several, mostly because the *ng*
phrase no longer attaches to a pronoun or a name. In 37 sentences the single parse gained
company. Most have a noun with a *ng* phrase after it, which can be its owner (`Nabasag ang
ulo ng babae.`), or a noun that is also a verb form (*magsasaka* "farmer", "will farm").

## Everyday nouns and adjectives (#284)

Since December 2026, the lexicon has the everyday nouns and adjectives that at least three
failing wave 6 sentences needed.

| Sentences | Before | After |
| --- | --- | --- |
| Wave 6 | 469 / 1,484 (31.6%) | 611 / 1,484 (41.2%) |
| All | 2,769 / 7,659 (36.2%) | 2,961 / 7,659 (38.7%) |

It closed 193 sentences and lost one, `Sa harap ba nino nakaupo si Rudy?` That one had
parsed only because *harap* and *nino* "whose" were skipped. *Nino* is not in the lexicon.

Besides the words:

- *Init*, *lamig*, *asim*, *laki*, *bait*, *taas*, *sarap*, *tamis* and *alat* head an
  exclamation: `Ang init nito!`
- A *napaka-* adjective takes a *ng* phrase as its subject: `Napakasariwa ng isda.` (S&O
  §4.12). An *ang* phrase there still parses, though S&O reject it.
- Adjectives without *ma-* can opt in to *napaka-* and *pinaka-* (`affix_class: bare_adj`):
  *napakasariwa*, *pinakaluma*. *Sira* doesn't: S&O exclude adjectives like it.
- *Sira-sira* "completely broken" is a predicate too, and a pronoun can follow a doubled
  adjective with a hyphen: `Bising-bisi sila.`
- *Malapit sa* after a clause says where it happens: `Nadulas ako malapit sa pinto.`
- *Anu-ano* and *sinu-sino* are the plurals of *ano* and *sino*, as are the spellings
  *ano-ano* and *sino-sino*.
- One OCR error in the wave 3 data is corrected (`Asin at sili ang kailangan ko.`).
- *May-ari* "owner" needs its hyphen, because *mayari* is a verb form, "be finished".

## Common verb forms (#285)

Audit wave 6 uses many verbs built on everyday nouns and loans, and several irregular
forms, that were unknown.

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 611 / 1,484 (41.2%) | 670 / 1,484 (45.1%) |
| All | 2,961 / 7,659 (38.7%) | 3,069 / 7,659 (40.1%) |

- *Magka-* with a noun means "have" or "get": `Nagkakasipon ang bata tuwing taglamig.` What
  one comes to have with *magkaroon* is its object: `Nagkaroon ng pera si Ana.`
- *Mag-* on a noun or loan: *magbus*, *maghapunan*, *magbakasyon*, *magpraktis*.
- *Mag-* on an English verb, which repeats its first syllable by sound: `Nagha-hiking sila.`
  *Nagdya-jogging* and *nagjo-jogging* are both accepted.
- *Paki-* keeps the voice of the plain form: *pakikuha* like *kunin*, *pakibigay* like
  *ibigay*. More roots opt in.
- *Ipinagdiriwang* "being celebrated" and *ipinanganak* "was born" have the thing celebrated
  and the child as subject.
- `Nakagat ako ng aso.` says that I was bitten: *ako* is the subject and *ng aso* the actor.
- *Puntahan*, *bilhin*, *dalhin*, *iprito*, *ilarawan*, *manood* and *panoorin* are
  recognized, with the rest of their paradigms.

Four sentences no longer parse, such as `Sa Sabado nag-iimbita si Myrna kay Celina.` They had
parsed only because the unknown verb was skipped. With a known verb the same patterns already
failed: a time phrase first with no comma, *anong oras*, and *saan at kailan*.

## Place words (#286)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 670 / 1,484 (45.1%) | 701 / 1,484 (47.2%) |
| All | 3,069 / 7,659 (40.1%) | 3,118 / 7,659 (40.7%) |

- *Nandito*, *nandiyan* and *nandoon* are recognized, and are now the lemmas of their
  variants *narito*, *nariyan* and *naroon*.
  `Nandito ako sa labas.` adds the place as an adjunct, before or after the subject.
- *Taga-* makes a noun, "person from X" (S&O §3.7), from any name, *saan*, or a word such
  as *rito*. The place is its `ORIGIN`: `Taga-Maynila siya.`, `Taga saan siya?`, `Nagrereklamo
  sa ginaw ang isang taga-Pilipinas.` The capital marks the name, so an occupation such as
  *taga-luto* "cook" is not read this way.
- *Papunta* and *patungo* head a phrase of direction, with *sa* or with the linker: `Sumakay
  siya ng bus papunta sa Maynila.`, `papuntang Maynila`. Both words were skipped before, so
  the result had only the *sa* phrase.

No sentence was lost. Of the sentences that already parsed, 18 have a new top parse, because
*papunta*, *patungo*, *nandoon* or *taga* is no longer skipped.

`Taga-Europa at Hapon sila.` parses, but the result doesn't contain the places: that is so
for any two predicate nouns joined by *at* (`Guro at doktor sila.`).

## *Ba* in questions with a question word (#302)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 701 / 1,484 (47.2%) | 703 / 1,484 (47.4%) |
| All | 3,118 / 7,659 (40.7%) | 3,141 / 7,659 (41.0%) |

- `Sino ba siya?` has the analysis of `Sino siya?` plus the clitic, and stays a
  wh-question.
- `Saan ang mesa?`, `Nasaan siya?` and `Kailan ang miting?` are now marked as wh-questions
  (`Q_TYPE=WH`, `WH_LEMMA`), with or without *ba*. So `Hindi alam ng bata kung nasaan ang
  nanay niya.` no longer has an embedded yes/no question.
- `Bakit, kilala mo ba si Kuya Felix?` "Why, do you know Kuya Felix?" is a yes/no question.

No sentence was lost. Of the sentences that already parsed, 104 have a new top parse: 101
only gain or correct the question marking, 2 have an embedded *nasaan* question, and `Gaano
ba ang kailangan mo?` now has the top parse it has without *ba*.

A sentence with *kung* and *ba* can gain an analysis, because the parser doesn't know which
clause *ba* was said in: `Alam mo ba kung sino ang kumain?` has two.

These 22 sentences (23 rows) now parse:

- `Ano ba ang petsa kahapon?`
- `Bakit, kilala mo ba si Kuya Felix?`
- `Bakit ho, taga-Batangas rin ba kayo?`
- `Sino ba siya?`
- `Saan ka ba pupunta?`
- `Ano ba ang ispesyal ngayon?`
- `Bakit ba laging nasa telepono ka?`
- `Bakit ka nga ba nagalit?`
- `Ano ba ang isinusuot ng tao sa Amerika?`
- `Anong araw ba iyon?`
- `Alin ba ang bus natin?`
- `Kanino ba ito?`
- `Ano ba ang 1.aman nito?`
- `Ano po ba ang kailangan ninyo?`
- `Sino ka ba?`
- `Ano ba siya?Duktor?`
- `Parasa ano ba ito?`
- `Ano ba ang panahon ngayon?`
- `Bakit ba siya umuwi?`
- `Karla, saan ba tayo pupunta sa bakasyon?`
- `Ano ka ba!`
- `Ano ba ang binili mo sa pamilihan?`

## *Ng* objects and questions with *gusto*, *ayaw* and *kailangan* (#287)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 703 / 1,484 (47.4%) | 716 / 1,484 (48.2%) |
| All | 3,141 / 7,659 (41.0%) | 3,176 / 7,659 (41.5%) |

- `Gusto ko ng isda.`, `Ayaw niya ng pansit.` and `Kailangan ni Maria ng libro.` parse, with
  the person as SUBJ and the *ng* phrase as OBJ.
- `Ano ang gusto mo?`, `Sino ang gusto ni Maria?` and `Ano ang gusto mong laro?` parse, and so
  do relative clauses such as *ang batang gusto ko*. *Kilala* and *mahal* work the same way.

No sentence was lost. Of the sentences that already parsed, 7 have a new top parse and one a
second parse, all with *ang kailangan ko* (`Ano ang kailangan nila?`, `Gaano ba ang kailangan
mo?`). It now has the analysis of *ang gusto ko*. The reading with the noun *kailangan* "need"
is kept.

Two kinds of sentence have an ambiguity that depends on what the words mean:

- `Sino ang ayaw ng isda?` is read only as "whom does the fish dislike".
- `Gusto ng bata ng libro ng guro.` has two parses, and the first is "the book's child wants a
  teacher".

These 31 sentences (35 rows) now parse:

- `Ituro mo ang gusto mo.`
- `Ano ang gusto mo?`
- `Alin ang ayaw mo?`
- `Gusto ko nga ng mainit na panahon.`
- `Anong pagkaing Filipino ang kilala ng Amerikano?`
- `'Yon ang gusto ko.`
- `Kailangan ko ng kasama.`
- `Ano ang gusto mo: kape o tsaa?`
- `Anu-anong aning-dagat ang gusto ng Filipino?`
- `Ano ang gusto ni Ben?`
- `Ano ang gusto ni Andoy?`
- `Gusto ko ng Porsche.`
- `Ayaw niya ng dinuguan at balut.`
- `Sinong tao ang gusto mo?`
- `Anong laro ang ayaw mo?`
- `Gusto ni Ben ng alak.`
- `Ano pa ang gusto ni Bill?`
- `Gusto ko ng litson.`
- `Gusto ko ng musika at ayaw ko ng basketbol.`
- `Gusto ko ng mga libro at ayaw ko ng musika.`
- `Gusto ko ng musika at ayaw ko ng mga isports.`
- `Ayaw niya ng mga maikling damit.`
- `Kailangan ko rin po ng manok.`
- `Gusto ni Brian ng mansanas.`
- `Ayaw niya ng pansit.`
- `Ayaw ni Mike ng balut.`
- `Gusto ko ng ibang bag.`
- `Ano ang gusto mong laro?`
- `Ayaw ni Karl ng Pilipinong pagkain.`
- `Ayaw niya ng mga isports.`
- `Gusto po nila ng mga isports.`

## Objects and places after *huwag* with a pronoun (#288)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 716 / 1,484 (48.2%) | 725 / 1,484 (48.9%) |
| All | 3,176 / 7,659 (41.5%) | 3,190 / 7,659 (41.7%) |

- `Huwag kang kumain ng isda.`, `Huwag kang kumain sa bahay.` and `Huwag mo itong kainin.`
  parse, with the pronoun as SUBJ, or as OBJ-AGENT in object voice.
- `Lumabas ka ng bahay.` and `Hindi makaalis ng bahay si Maria.` have the *ng* phrase as the
  place left. It used to be the owner of *ka*.
- *Maglabas* and *ilabas* "take out" are now transitive (`Naglabas siya ng pera.`).

No sentence was lost. Of the sentences that already parsed, 34 have a new top parse:

- In 28, a pronoun, a demonstrative, a name or a headless relative no longer has an
  impossible owner, because such parses now come after others that are ranked equal. In
  `Hindi ka nakita ng kaibigan mo.` the friend no longer owns *ka*. `Magpupunta si Stephen
  sa bahay ng kaibigan niya sa Linggo.` still has a wrong one: *niya* owns *Stephen* instead
  of *kaibigan*.
- In `Lumabas ka ng bahay.`, *bahay* is the place left.
- In `Huwag mong itapon ang basura sa basurahan.` the bin is where to throw, not where the
  trash is. The other reading is kept.
- In 4, only internal verb features changed (`Kahit malayo, huwag kang matakot.`).

64 nouns for people (*asawa*, *kaibigan*, *nanay*) are now marked `SEM_CLASS: PERSON`, so that
`Umalis kami ng asawa ko.` stays "my spouse and I left". The mark shows in the f-structure of
every sentence with such a noun. It also corrects `Kumain ang bata ng isda ng nanay.`, where
the fish used to own the child.

`Huwag kayong kumain ng kendi at matatamis.` still has no parse. The grammar has only a wrong
reading for it, "don't eat candy and will be sweet", which is rejected.

These 14 sentences now parse:

- `Ilabas mo ang piano.`
- `Bakit hindi makaalis ng bahay si A?`
- `Huwag na ninyo kaming isama.`
- `Huwag nga kayong magsayaw ng pandanggo.`
- `Huwag na tayong lumakad sa parke.`
- `Huwag kayong kumain ng balat ng lechon.`
- `Huwag po kayong uminom ng malamig na tubig.`
- `Huwag kang lumabas ng bahay.`
- `Huwag kang maglaro ng isports.`
- `Huwag kang kumain ng taba ng baboy at baka.`
- `Huwag kang uminom ng alak.`
- `Huwag kang kumain ng matatamis na pagkain.`
- `Huwag kang maglaro sa labas.`
- `Huwag kang uminom ng sopdrink.`

## Places after the subject with *wala* (#289)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 725 / 1,484 (48.9%) | 727 / 1,484 (49.0%) |
| All | 3,190 / 7,659 (41.7%) | 3,192 / 7,659 (41.7%) |

- `Wala siya sa bahay.`, `Wala ba siya sa bahay?` and `Wala ang bata sa bahay.` have the
  analysis of `Wala sa bahay ang bata.`: `BE-LOC` with the place as LOC.
- `Wala siya.` and `Wala ang bata.` mean "is not here". LOC is an understood place, with
  only `PRED: PRO`.
- A time is not the place: in `Wala ka sa Sabado.` it is in ADJUNCT, and the place is
  understood.
- `Wala akong isda sa bahay.` still means not having something.
- *Wala* no longer negates a clause that isn't about a place, and no longer contrasts two
  subjects. `Wala kahapon ang bata.` was read as "the child is not yesterday", and
  `Dumating si Juan, wala si Maria.` as "Juan, not Maria, arrived". Both have no parse now.

After a noun, a second reading has the *sa* phrase inside the noun phrase: "the child at home
is not here". It ranks after the first one.

These 5 sentences now parse:

- `Wala ako sa aklatan.`
- `Wala siya sa opisina.`
- `Wala pa siya.`
- `Siguro tinatawagan ka pero wala ka sa bahay.`
- `Ano ang gagawin ko kung wala ka?`

Two sentences (three rows) no longer parse. Both had only wrong parses:

- `Hindi kumpleto kung wala ka.` was read as "you are not complete if there is none". Now
  *ka* belongs to *wala*, and the main clause needs an adjective without a subject (#292).
- `(6) B: Bakit wala ka sa bahay noong Sabado?` was read as "you are B". Without the speaker
  label it now parses correctly.

No sentence that parsed before and still parses has a new top parse.

## Contracted questions with *sinong* and *anong* (#290)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 727 / 1,484 (49.0%) | 737 / 1,484 (49.7%) |
| All | 3,192 / 7,659 (41.7%) | 3,203 / 7,659 (41.8%) |

- `Sinong kumain?` and `Sino'ng kumain?` have the analysis of `Sino ang kumain?`. The same
  goes for *ano*, for *sinu-sino* and *anu-ano*, and after a particle (`Sino bang kumain?`).
- No grammar rule changed. The words around the `-ng` decide if it is *ang* or the linker,
  and where they leave it open the parser tries both.
- Before a verb or a word like *hindi* and *nasa* it is *ang*.
- Before a noun it is the linker if the clause has an *ang* phrase later: in
  `Sinong bata ang kumain?` it means "which child". Otherwise it is *ang*: `Anong pangalan
  mo?` is "What is your name?", and `Sinong bata?` is "Who is the child?".
- It is only the linker after a preposition (`Sa anong paraan?`), in *kahit anong isda* "any
  fish", and in an exclamation (`Anong ganda ng bahay!`). None of these have a parse yet.

These 11 sentences now parse, the last one from wave 2:

- `Anong nangyayari?`
- `Anong bibilhin ko para kay Jared?`
- `Ano'ng gusto nila?`
- `E ikaw, anong balita sa iyo?`
- `Sino'ng gusto mo?`
- `Sino'ng humiram ng relo ko?`
- `Sinong bibisitahin nila bukas?`
- `Sinong bumili ng damit para sa iyo?`
- `Sinong magdadala ng pagkain?`
- `Sinong magtuturo sa kanya ng Tagalog?`
- `At kung hindi ako umalis (, ano'ng gagawin mo)?`

The other contracted questions of this kind have no parse in their full form either, mostly
because of unknown words. No sentence was lost, no top parse changed, and no forest in the
benchmark grew.

## Common time expressions (#291)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 737 / 1,484 (49.7%) | 783 / 1,484 (52.8%) |
| All | 3,203 / 7,659 (41.8%) | 3,263 / 7,659 (42.6%) |

- A time can come before the verb without *ay* or a comma: `Kahapon siya kumain.`, `Alas otso
  ng gabi siya kumain.`, `Noong Lunes ko kinain ang isda.` The analysis is the same as with
  the time at the end. The pronoun follows the whole first phrase, also in a second clause:
  `Umalis si Ana at kahapon ko kinain ang isda.`
- `Anong oras kumain ang bata?` parses like `Kailan kumain ang bata?`, with *anong oras* as a
  modifier of the clause. *Oras*, *araw*, *buwan* and *taon* now have `SEM_CLASS=PERIOD`.
- The part of the day belongs to the time, as `TIME_N`: `nang alas otso ng gabi`, `mamayang
  gabi`, `kaninang umaga`, `ngayong Sabado`.
- `noong isang linggo` and `tuwing Sabado at Linggo` are time phrases.
- A place can follow the time: `Kumain ako kahapon sa bahay.`
- *Nang* before a clock time never links it to a noun. `Kumain ang bata nang alas otso.` was
  read as "the eight-o'clock child ate".
- *Na* before a pronoun after a time is "already": `Anong oras na siya kumain?` was read as
  "what is he, who ate".
- A bare clock time no longer joins a clause. So `Alas otso at umalis siya.` ("it was eight
  and he left") has no parse now. The reading made `Pumapasok ako nang alas otso at umuuwi
  ako kahapon.` mean "I go in when it is eight and I go home".

These 59 sentences now parse:

- `Aaraw daw mamayang hapon.`
- `Alas dose diyes siya pumunta sa klinika.`
- `Alas kuwatro y medya siya umuwi sa bahay.`
- `Alas nuwebe kinse natulog si Ben.`
- `Alas nuwebe ng gabi siya umuuwi.`
- `Alas nuwebe ng umaga siya pumapasok sa klase sa Matematika.`
- `Alas otso ng gabi siya nagpupunta sa gym.`
- `Ano'ng oras natulog si Benjie?`
- `Ano'ng oras pumapasok si Jerry sa opisina?`
- `Ano'ng oras siya pumunta sa klinika?`
- `Ano'ng oras umuuwi si Jerry sa bahay?`
- `Anong oras gumigising si Lucy araw-araw?`
- `Anong oras ka pupunta sa doktor bukas?`
- `Anong oras mo ininom ang gamot mo?`
- `Anong oras pumunta sina Ben sa klinika?`
- `Anong oras siya nag-aalmusal?`
- `Anong oras siya nagpupunta sa gym?`
- `Anong oras siya nagtatanghalian?`
- `Anong oras siya natutulog?`
- `Anong oras siya pumapasok sa klase sa Matematika?`
- `Anong oras siya umuuwi?`
- `Babasahin ko ang libro mamayang gabi.`
- `Bukas din ng gabi. sasayaw sila.`
- `Bukas ka na umalis.`
- `Bukas ng alas otso ng gabi daw siya aalis.`
- `Bukas ng gabi siya aalis.`
- `Bukasng gabi nang alas otso siya aalis.`
- `Dapat kang matulog nang alas nuwebe ng gabi.`
- `Gusto kong pumunta sa doktor ngayong hapon.`
- `Hindi ako nagkatrangkaso noong isang taon.`
- `Hindi ako pumupunta sa pamilihan tuwing Sabado at Linggo?`
- `Hindi kahapon bumili si David ng motorsiklo.`
- `Ikaw, ano ang mga ginagawa mo ngayong mga araw?`
- `Magbabasa ako ng libro mamayang gabi.`
- `Magdadala ka ba ng pagkain sa bahay mamayang hapon?`
- `Magluluto ako ng adobo mamayang hapon.`
- `Magtagpo tayo bukas sa paaralan.`
- `Magtitinda si Maria ng mga damit ngayong tag-init.`
- `Manonood kami ng sine mamayang gabi.`
- `May bagyo sa Cebu noong isang linggo.`
- `May nobya ba si Rico noong nakaraang taon?`
- `Nadulas ang batang babae sa kusina kaninang umaga.`
- `Nag-aalmusal siya nang alas otso ng umaga.`
- `Nag-aaral sila ngayon sa aklatan.`
- `Nagkalagnat si Liza noong isang buwan.`
- `Nagkaroon din ako ng lagnat at sipon noong isang linggo.`
- `Nagkatrangkaso ako noong isang taon.`
- `Nagkatrangkaso ka ba noong isang taon?`
- `Nagsusulat siya tuwing Miyerkules at Sabado.`
- `Nagtatrabaho ako ngayon dito sa Shoe Mart.`
- `Nakagat ako ng aso niya kaninang umaga.`
- `Nakatira ako ngayon sa Maynila.`
- `Ngayon lang ako nakasakay sa Cadillac.`
- `Noong isang taon sumakay kami sa eroplano papunta sa Palawan.`
- `Pumapasok ako nang alas siyete ng umaga at umuuwi ako nang alas singko.`
- `Pumupunta ako sa pamilihan tuwing Sabado at Linggo.`
- `Siguro aalis kami nang mga alas singko ng hapon.`
- `Umuuwi siya nang alas nuwebe ng gabi.`
- `Wala rin naman 'yan noong araw.`

Three of them are not right yet:

- `Bukasng gabi nang alas otso siya aalis.` has a misprint for *bukas ng*. The parser skips
  the unknown word and reads "it is evening when he leaves at eight".
- `May nobya ba si Rico noong nakaraang taon?` and `Alas nuwebe kinse natulog si Ben.` parse
  without *nakaraang* and *kinse*, which are not in the lexicon.

In `Hindi kahapon bumili si David ng motorsiklo.` the negation covered the whole clause. Now
the f-structure says that *kahapon* is what is denied (#334).

No sentence was lost. Thirteen have a new top parse, all better:

- Eight had the clock time or its part of the day on a noun: in `Nagpupunta siya sa gym nang
  alas otso ng gabi.` they belonged to the gym. The others are `Araw-araw, gumigising si Lucy
  nang alas sais ng umaga.`, `Gumigising ang batang babae nang alas sais ng umaga
  araw-araw.`, `Natulog si Ben nang alas nuwebe kinse.`, `Pumapasok ang kaibigan ko sa
  eskwela nang alas siyete ng umaga.`, `Pumapasok siya sa klase sa Matematika nang alas
  nuwebe ng umaga.`, `Pumunta siya sa klinika nang alas dose diyes.` and `Umuwi siya sa bahay
  nang alas kuwatro y medya.`
- Two had the part of the day as the owner of "what they do": `Ano ang ginagawa nila sa alas
  sais ng umaga?` and `Ano ang ginagawa nila sa alas siyete ng hapon?`
- Two had it as the owner of the predicate: `Alas onse ng umaga ang klase niya sa Ingles.` and
  `Alas dos ng hapon ang klase niya sa Microbiology.`
- `Pang-ilang klase mo ito ngayong araw?` had *ngayong araw* inside the subject.

No forest in the benchmark grew. `Tuwing araw ng mga Ina, …` had no parse and still has none,
but takes ten seconds to fail instead of a fraction of one: the parser now tries it as a time
before a clause, and rejects each of those analyses.

## Adjectives without a subject (#292)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 783 / 1,484 (52.8%) | 807 / 1,484 (54.4%) |
| All | 3,263 / 7,659 (42.6%) | 3,297 / 7,659 (43.0%) |

- An adjective for the surroundings or the time (`SEM_CLASS=AMBIENT`) makes a clause without a
  subject, with the analysis of `Lumindol kahapon.`: `Mainit dito.`, `Mainit sa Maynila.`,
  `Mainit na mainit dito.`, `Pinakamalamig dito.`, `Mas mainit sa bahay kaysa sa labas.`
- *Na* and *pa* are enough by themselves: `Mainit na.`, `Mainit pa.` So these fragments now
  parse, also with *hindi*, *ba* or a degree word. `Mainit.`, `Mabait na.` and `Gutom na.`
  still don't.
- `Mabait ngayon.` no longer parses as "it is kind now": the older rule for an adjective and a
  time now has the same limit.
- `Kinain niya ang isda dahil mainit pa.` has no parse. The only one would say "because it was
  hot", and not that the fish was. The same goes for `Masarap ang kape at mainit pa.`, `Kumain
  siya nang tahimik sa bahay.` and `Mainit kay Maria.`
- *Dito* can come right after *hindi* with a weather predicate: `Hindi dito umuulan tuwing
  Marso.` Since #334 *hindi* denies *dito* there, and not the rain.
- *Na* after an adjective is "already" before a time or *dito*: `Mainit na ngayon.`
- *Dito ngayon* is a place and a time. It was read as one phrase.
- *Gutom*, *handa*, *busog* and *uhaw* are adjectives as they stand: `Gutom na ako.`, `Handa na
  ba kayo?` After *ang* they stay nouns: `Nasaan ang handa mo?`
- New words: the adjectives *maaraw*, *magulo*, *mahangin*, *maliwanag* and *maulap*, and the
  nouns *taglagas*, *tagsibol* and *tanawin*.

These 34 sentences now parse:

- `Alas singko pa lang, madilim na.`
- `Busog na busog ako.`
- `Busog na siya.`
- `Busog pa naman ako.`
- `Handa na po ba kayo?`
- `Hindi ba maulan doon?`
- `Hindi dito mahanging-mahangin sa tabing-dagat.`
- `Hindi dito maulan sa taglagas.`
- `Hindi dito pinakamalamig tuwing Disyembre.`
- `Hindi dito umuulan tuwing Marso.`
- `Hindi mainit na mainit dito sa tag-init.`
- `Hindi maulap ngayon sa labas ng bahay ko.`
- `Hindi napakaganda ng tanawin sa bayan o siyudad ko.`
- `Kung tag-init, gabi na, maliwanag pa.`
- `Maganda ang tanawin at matulungin ang mga tao.`
- `Magandang-maganda ang tanawin at dagat dito.`
- `Magandang-maganda ang tanawin dito at talagang palakaibigan ang mga tao.`
- `Magkasingganda ang mga tanawin sa Tagaytay at Baguio.`
- `Magulo si Abraham, di ba?`
- `Mahanging-mahangin sa tabing-dagat dito.`
- `Mainit ba sa kuwarto?`
- `Mainit na mainit dito sa tag-init.`
- `Mas madilim sa kuwarto ko kaysa sa labas ng bahay.`
- `Mas mainit pa sa Pilipinas.`
- `Mas mainit sa Pilipinas kaysa sa Hapon.`
- `Mas tahimik dito sa gabi kaysa sa umaga.`
- `Mas tahimik dito sa umaga kaysa sa gabi.`
- `Maulan dito sa taglagas.`
- `Maulap ngayon sa labas ng bahay ko.`
- `Nagkakasipon ako tuwing tagsibol.`
- `Napakaganda ng tanawin sa bayan o siyudad ko.`
- `Pag wala ang pusa, magulo ang daga.`
- `Pinakamalamig dito tuwing Disyembre.`
- `Uhaw na uhaw siya.`

Three of them are not quite right:

- `Mas mainit pa sa Pilipinas.` is read as "it's even hotter in the Philippines". It can also
  mean "even hotter than the Philippines", which has no rule without *kaysa*.
- In `Alas singko pa lang, madilim na.` and `Kung tag-init, gabi na, maliwanag pa.`, the *na* and
  *pa* of the first part are on the last clause, as with verbs.

No sentence was lost. Seventeen have a new top parse:

- In eleven, only the class of the adjective is new: `Gusto ko nga ng mainit na panahon.`,
  `Gusto kong uminom ng mainit na tsaa kung may sakit ako.`, `Huwag po kayong uminom ng malamig
  na tubig.`, `Ibig ni Daniel na umuwi nang maaga si Erika.`, `Karaniwan nang gumigising nang
  maagang-maaga ang mga Pilipino …`, `Kumain na tayo para makarating ako sa istasyon nang
  maaga.`, `Matulog ka nang maaga.`, `Naligo siya ng mainit na tubig.`, `Naniwala si Helga na
  maagang matatapos ang Winter.`, `Nasaan ang tahimik na bata?` and `Siya ba ang maingay na bata?`
- `Gutom nga siya.` and `Gutom pa ba si Bill?` have the adjective, not the noun "hunger". In
  `Gutom na nagbalik ang lalaki.` the man returned hungry. It was read as "the man is hunger".
- `Nasaan ang magugulong bata?` and `Nasa hardin po ang mga magugulong bata.` no longer skip
  *magugulo*.
- In `Nagdrayb siya nang mabilis kanina para maiwasan niya ang trapik.`, *mabilis* says how he
  drove. It was read as "when it was fast a while ago".

No forest in the benchmark grew.

## Asking and telling age (#293)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 807 / 1,484 (54.4%) | 817 / 1,484 (55.1%) |
| All | 3,297 / 7,659 (43.0%) | 3,310 / 7,659 (43.2%) |

- *Na* between a number phrase and its subject is "already": `Ilang taon na ang bata?`,
  `Dalawang taon na siya.`, `Lima na ang bata.`, `Limang taong gulang na ang bata.` It was taken
  for the linker of `apat na bata`. The same goes for *marami*, *ilan* and *magkano*.
- *Na* stays in its own clause: `Limang taon na siya at kumain ang bata.`, `Kumain na siya at
  lima na ang bata.` So does a pronoun as the subject of the number: `Lima siya at kumain ang
  bata.`
- *Na* after a pronoun is "that" before such a clause: `Sinabi niya na limang taon na ang bata.`
- The number is now part of the analysis. `Dalawang taon ang bata.` has `CARDINAL_VALUE=2`, and
  *limampu't walo* has its parts, 50 and 8. Before, the clause only said "year".
- A question with *ilan* and a noun has the noun as `N_LEMMA`, beside the question word. So does
  one with *alin*, *ano*, *sino* or *taga saan*.
- In a sentence with a question mark, *ilan* as the predicate is "how many" before "a few":
  `Ilang taon ka na?`, `Ilan ang kapatid mo?`
- `Tatlo ang bata.` has the same analysis as before.
- These still have no parse, because the only one would be wrong: `Dalawang taon na akong
  nagtatrabaho.` (the number says how long), `Isang daang taon na ang bahay.` and `Dalawang taon
  at limang buwan na ang bata.` (no rule combines the numbers).
- `Dalawang oras na siya kumain.` no longer parses as "he is two hours".

These 13 sentences now parse:

- `Ilang taon na ang kaibigan mo?`
- `Ilang taon na ang kapatid mo?`
- `Ilang taon na ang lolo mo?`
- `Ilang taon na ang nanay mo?`
- `Ilang taon na ang pinsan mo?`
- `Ilang taon na ang tatay mo?`
- `Ilang taon na ba si Zaldy?`
- `Ilang taon na ba siya?`
- `Ilang taon na si Perla?`
- `Limampu't lima na ang tatay ko.`
- `Limampu't lima na ang tatay ng kaibigan ko.`
- `Limampu't walong taon na ang tatay ko.`
- `Tatlumpung taon na ako at taga-Hapon ako.`

No sentence was lost. 64 have a new top parse:

- In 30, *ilan* is now a question word, as in `Ilan ang anak mo?` and `Ilang araw ang bakasyon
  mo?`
- In 34, only the number or the noun of the predicate is new, as in `Apat na buwan ang bat.a.`,
  `Anong petsa ang kaarawan mo?`, `Taga saan si Mario?` and `Ang regalo ay tatlong libro:
  tagalog, ingles at espanyol.`

No forest in the benchmark grew.

## Names without a lexicon entry (#294)

| Corpus | Before | After |
| ------ | ------ | ----- |
| Wave 6 | 817 / 1,484 (55.1%) | 818 / 1,484 (55.1%) |
| All | 3,310 / 7,659 (43.2%) | 3,312 / 7,659 (43.2%) |

97 of the 112 plain names have left the lexicon, because a capital is enough to recognize them
([ADR-0029](../../docs/adr/0029-guess-names-from-capitals.md)). *Bill*, *nene* "little girl"
and *perla* "pearl" are now listed as ordinary nouns. These 12 stay, because each has a
sentence in the corpus that needs its entry. They have a file of their own, `names.yaml`, and
a database table, `proper_name`:

| Why | Names |
| --- | --- |
| Starts a sentence: `Juan ang pangalan ko.` | *Bob*, *Juan*, *Karla*, *Maynila*, *Mike*, *Nettie*, *Rudy*, *Santos* |
| Has a linker: `Gusto ni Pedrong matulog at kumain.` | *Maria*, *Pedro* |
| Is in all-capitals text: `KILALA MO BA SI STEVE?` | *Amerika*, *Steve* |

What no longer works for the 97:

- Lower-case or all-capitals text: `kumain si ana.`, `KUMAIN SI ANA.` That includes *don* and
  *rosa* as ordinary nouns, which the corpus doesn't have.
- The start of a sentence, for a name of one word: `Ana ang pangalan ko.`
- A linker: `Gusto ni Anang matulog.`
- A search in the lexicon finds *juan*, but not *ana*.

Four words in the corpus that aren't nouns are also names:

- *Nina* was a name in `Kinain nina Maria at Ana ang isda.` as well. Now *nina* is only the
  marker, and *Nina* is a name wherever a capital inside a sentence shows one, except before
  another capital (`Bahay Nina Juan`).
- *Bobo*, *Lalo* and *Po* had no analysis as names. Now a capitalized word is a name right after
  *si*, *ni*, *kay*, *sina*, *nina* or *kina*, as in `Kumain si Lalo.` Days, months and the like
  are not, nor is a word that a linker ties to the name after it (`si Mahal na Ana`).

Three sentences now parse:

- `Napakagaling magluto ni Po.` It has the same analysis as with *Juan*: *Po* is what gets
  cooked, not the cook.
- `Saan natuto si Ang Tagalog?` A misprint, in which *Ang Tagalog* is taken for a name.
- `Mary is the Iyan ang panganay namin.` The English words are skipped.

One was lost: `Naghanap ang ninang regalo inaanak niya.` It is garbled, and had parsed with
*ninang* "godmother" as *Nina* and a linker.

Of the 275 new top parses, 267 differ only in `GUESS=NAME`. Seven also list the members of a
coordination or the phrases of a clause in another order, as in `Nagdaan sina Michael at Ruel
kanina.` In `Bunso ba si Nene?`, *Nene* now has `SEM_CLASS=PERSON`.

No forest in the benchmark grew.

## Proofreading waves 2 and 3 (#314)

Every sentence of the five scanned books was read a second time from the page images
(Tesseract), and the two readings were compared. The sentences that differ (1,372), and those
with stray symbols or unknown words (1,174), are the candidates. The 1,372 were judged by eye
against the page. For the others both readings agree, so only odd words were looked up.

| Source | Before | After | Corrected | Left out |
| ------ | ------ | ----- | --------- | -------- |
| Ramos 1971 | 102 / 209 (48.8%) | 107 / 206 (51.9%) | 33 | 3 |
| Ramos & Cena 1990 | 337 / 1,022 (33.0%) | 397 / 981 (40.5%) | 242 | 41 |
| Ramos & Goulet, *Intermediate* | 670 / 1,919 (34.9%) | 697 / 1,902 (36.6%) | 177 | 17 |
| Ramos & Goulet, *Conversational* | 395 / 666 (59.3%) | 444 / 648 (68.5%) | 138 | 18 |
| Schachter & Otanes 1972 | 383 / 1,265 (30.3%) | 384 / 902 (42.6%) | 387 | 73 + 290 repeated |
| Waves 2 and 3 | 1,887 / 5,081 (37.1%) | 2,029 / 4,639 (43.7%) | 977 | 152 + 290 repeated |
| All | 3,312 / 7,659 (43.2%) | 3,454 / 7,217 (47.9%) | 977 | 152 + 290 repeated |

The parser didn't change, and no sentence with an unchanged text has a different parse. The
decisions are in `data/tgl/exemplars/proofreading.jsonl`, and a new harvest applies them.

- **Corrected:** mostly misread letters (*mahuZi*, *mahuli*) and joined words (*niJack*,
  *ni Jack*). Labels and exercise numbers were removed, and sentences that had been cut at a
  line break or after *Mr.* were completed.
- **Misprints in the books** (*Bumila*, *gagwin*): twelve sentences keep them in `text_raw` and
  are corrected in `text_normalized`.
- **Left out:** 62 are patterns with alternatives in braces, of which the harvest had only one
  line: `Umalis { } hindi niya nakita ang prinsipal.` The others are mostly English text,
  blanks to fill in, halves of matching exercises, and sentences that the book gives as wrong.
  One more has a star that had been read as a quotation mark, so it is now marked as
  ungrammatical.
- **Needs curating:** five rows (`tgllfg audit curating`), where the page is clear but looks like
  a misprint, as in `Tatalog na siya sa tulay.`

In a random sample of 199 sentences that weren't candidates, no word was misread, but eight
(4.0%) had other faults: a wrong capital, a label, a cut end, a missing blank, missing braces,
a stray space and two exercise numbers. All sentences were then searched for these. A second sample of 204
from the sentences without a decision had one fault, a tail of the sentence before it (0.5%).
A reviewer then read nearly all of the 3,200 that this sample came from, and found about 25 more
faults, most of them misprints and sentences that an exercise gives as wrong. Those are fixed.

The PDF of S&O has 100 pages twice: 502 to 601 repeat 402 to 501. The harvest now skips the
second copy, which held 290 sentences, 86 of them parsed. They still count for the numbers in
the locators, so that the later ones stay the same.

274 more sentences parse, 18 of those that were left out had parsed, and 28 no longer parse.
These 28 had parsed only because the parser skips unknown words, or
because the damage made another sentence. 16 of the 28 have a word that is missing from the
lexicon: *plano*, *iwan*, *and*, *seguro*, *ipahiwatig*, *laman*, *kamera*, *ipagpagawa*,
*magiging*, *papayagan* (two), *parti*, *pasyente*, *mismong*, *nagagalak* and *Malao't madali*.
The other 12 need grammar that is missing:

| Gap | Sentences |
| --- | --- |
| Two clauses joined by a comma | `Dumarating na ang mga bisita, maglilinis ka pa ng bahay!` |
| A place or two times before the verb | `Bukas ng gabi nang alas otso siya aalis.` |
| A *sa* phrase before the subject | `Kung makikita ko siya, sasabihin ko sa kanya ang nangyari.` |
| A clause without a subject | `Pinitas niya ang mangga bago mahinog.` |
| A clause about a noun | `Isinulat ko ang balita na dumating si Jim kay Ben.` |
| A clause about what was tasted | `Nalasahan ni Marcial na maasim ang sinigang.` |
| A tag question | `Ang lungkot ng panahon, ano?` |
| Three joined verbs after *gusto* | `Gusto ni Pedrong matulog, kumain, at magpasyal.` |
| *Paborito* with an owner | `Isda ang paborito niya.` |
| *Para sa* as the predicate | `Para sa ano ba ito?` |
| *Nasa may* | `Nasa may gitna ng silid ang mesa.` |
| Doubled *tig-* | `Tigi-tigisang kendi ang mga bata.` |

## Words that audit waves 2 and 3 lacked (#318)

Proofreading (#314) had left 1,185 word forms that the books use and the lexicon lacked, and
about 470 more that begin a sentence. Now 1,171 of the 1,185 are analyzed, and 429 words that
begin a sentence. The lexicon has 1,253 new entries for that (420 verbs, 589 nouns, 171
adjectives and 73 plain words), 34 new verb affix classes, and rules for doubled words and
contractions.

| Source | Before | After |
| ------ | ------ | ----- |
| Wave 1 | 127 / 211 (60.2%) | 132 / 211 (62.6%) |
| Ramos 1971 | 107 / 206 (51.9%) | 194 / 206 (94.2%) |
| Ramos & Cena 1990 | 397 / 981 (40.5%) | 662 / 981 (67.5%) |
| Ramos & Goulet, *Intermediate* | 697 / 1,902 (36.6%) | 1,201 / 1,902 (63.1%) |
| Ramos & Goulet, *Conversational* | 444 / 648 (68.5%) | 527 / 648 (81.3%) |
| Schachter & Otanes 1972 | 384 / 902 (42.6%) | 615 / 902 (68.2%) |
| Kroeger 1991 | 80 / 215 (37.2%) | 86 / 215 (40.0%) |
| Zamar 2023 | 232 / 500 (46.4%) | 285 / 500 (57.0%) |
| Domigpe & Domingo 2012 | 818 / 1,484 (55.1%) | 904 / 1,484 (60.9%) |
| Unattributed | 168 / 168 | 168 / 168 |
| All | 3,454 / 7,217 (47.9%) | 4,774 / 7,217 (66.1%) |

### Verbs with a clause

*Nalasahan ni Marcial na maasim ang sinigang* "Marcial tasted that the *sinigang* was sour" was
read as "Marcial, who is sour, tasted the *sinigang*". Only *sabi* and words like *alam* took such
a clause, *sinabi* only after a pronoun. Now 36 verb entries do (`SAY_CLASS`): verbs of perceiving
and reporting (R&C 1990, pp. 158-159), and verbs of knowing, hoping and promising from the audit
sentences.

- **Function:** the clause has the function of the thing said or perceived. That is the subject
  outside the actor voice, and the object in it. A verb without an object, such as *naniwala*
  "believed", has it as its `COMP`.
- **Form:** *na*, *-ng* (*Napansin mong huli ka na naman*), or *kung* with a question. A *sa*
  phrase for the person who is told may stand on either side of the speaker.
- **Ranking:** the clause comes before "Marcial, who is sour". After a common noun it does so only
  if it has a verb, or after *sabi*: *Nakita ng anak na babae ang pusa* is about a daughter. After
  *-ng* on a noun it never does: *Nakita ng batang umalis si Maria* is about the child who left.
- ***Na* and pronouns:** they stay in the clause, also if it has no verb or begins with its
  subject: *Sinabi niya na maganda siya*, *Sinabi niya na siya ang umalis*. *Na* before a pronoun
  is "already" after verbs such as *gusto* and *alam* as well: *Gusto na niyang umuwi*.

*Malao't madali* "sooner or later" is a fixed phrase (R&C 1990, p. 144).

### Nouns that are also verbs

*Ang laruan mo* is "your toy", but also "what you will play with". After *ang*, *ng* and *sa* the noun
now comes first if the lexicon has one: *Maganda ang usapan nila*, *Umakyat ka sa itaas ng bahay*.

### Changed parses

1,317 more sentences parse (each text counted once), 36 no longer do, and 136 have another top parse.
Those 136 are now about a word that was skipped or misread before, or have one of the new clauses,
or a noun where there was a verb.

34 of the lost sentences had parsed only because the parser skips a word that it doesn't know, or
takes it for a name or something else. They need grammar that is missing, and each gap is in the
backlog:

- ***Malimit*, *matagal*, *magdamag* before a verb:**
  `Malimit bumili ng sili si Igmidio sa palengke.`, `Malimit linisin ang bahay ni Martha.`,
  `Matagal ibili si Mario ng sapatos.`, `Magdamag kumanta ang mga bata, kaya minamalat sila.`
- ***Kasi* after a clause:** `Napangiti si Ramon, kasi naalala niya si Nancy.`,
  `Nanlaki ang mga mata ni Nancy, kasi hindi siya makapaniwala.`
- **Particle and pronoun after *baka*, *gaano*, *lagi*:** `Baka magkahiyaan pa kayo.`,
  `Baka maniwala na ako.`, `Gaano katagal ka na sa Amerika?`, `Lagi ka raw napapanaginipan.`
- **A place before the verb or predicate:** `Sa maliit na bahay sa probinsya siya pupunta.`,
  `Bakit sa Pilipinas nanggaling ang mga damit ni B?`,
  `Sa opisina siya amo, pero sa bahay siya alipin.`
- ***Balak* or *aabangan* before a verb after *ano ang*:** `Ano ang balak gawin ni Belen?`,
  `Ano ang aabangang panoorin ni A at ni B?`
- ***Kahit na hindi* with a pronoun:**
  `Maputi na ang buhok ni Gloria kahit na hindi pa siya katandaan.`
- **Two or three joined predicates:** `Galante at laging may dalang pasalubong.`,
  `Mahaba ito, matulis at dilaw ang kulay.`
- **Predicate noun with a *sa* phrase, or without its subject:** `Panghukay sa lupa ito.`,
  `Hindi kayabangan kung totoo ang sinasabi mo.`, `Pag tinapay lang, hindi ako nabubusog.`
- **Noun or adjective next to a noun or time word:** `Sino ang bumibili ng damit pambinyag?`,
  `Hubog kandila ang mga daliri mo.`, `Ano ba ang ispesyal ngayon?`
- ***At* after an opener:** `Teka muna't iinom muna ako ng kape.`,
  `Milagro at sumama sa atin si Fernando.`, `Dili nga ba't titser siya?`
- **Tag question, or a second question of one word:** `Nars si Fe, hindi ba?`,
  `Ano ba siya? Duktor?`
- ***Ayon kanino*, *depende saan*:** `Ayon daw kanino darating siya bukas?`,
  `Depende saan ang uri ng libangan sa Amerika?`
- **A verb of feeling with another verb:** `Nangingimi silang hingan ng tulong si G. Perez.`
- **Exclamations:** `Susmaryosep na bata ito!`, `Awa' ko sa iyo'y gagala-gala ka.`

The other two are `Bumili ka ng pinaupong manok sa Aristocrat.` and the same with *nga*. They had
parsed without *pinaupo*.

Known wrong parses:

- *Ko* as an object: `Nakakapagluto ang nanay ko.`
- A *ng* phrase as the owner of a pronoun, in about 30 sentences: `Pagpuputulan mo ng sanga ang kahoy.`,
  `Nakinig kami ng talumpati.`
- The last *na* of two clauses goes to the first: `Sinabi niya na umalis na siya.`
- *Taga-* as the thing asked about: `Ano ang inirereklamo ng bisitang taga-Pilipinas?`
- The *sa* phrase after *may* as the one who acts: `Parang may humahabol sa isang binata.`
- *Hayaan* with a verb: `Hayaan mong bumili ng kendi ang bata.`

A parsed equation is now kept for the next tree that has it. That cuts the time for the whole
corpus by a third, to less than before #318.

### Words that are still unknown

*Imbis*, *muntik*, *manawari* and *dili* are in the lexicon, but no rule uses them yet, so none of
their sentences parses.

| Words | Why |
| --- | --- |
| *bisiting*, *eye*, *going*, *lift*, *year* | English |
| *mag'baby-sitter*, *mag-'jogging*, *nagdya-'jogging* | an affix on an English word in quotation marks |
| *ipang-iskwela*, *ipapapagpaliban*, *pinapangingisdaan* | several affixes in a combination that no other word has |
| *pakain*, *palinis* | only in *Pakain sila nang pakain ng kendi*, which needs a rule |
| *tatayu-tayu*, *binaggit*, *pag-inulit*, *tatalog* | look like misprints (marked for curating) |
| *pahiram*, *painom*, *paupo*, *paluto*, *pabili*, *bili*, *bigay* | requests without an ending need a rule |
| *aanhin*, *nag-ano*, *nang-ano*, *mag-iilang* | verbs made from question words need a rule |
| *kaalis*, *kapagiging* | "has just" with *pa lang* needs a rule |
| *kadinig-dinig*, *kamukat-mukat*, *kalabas-labas* | "I just happened to ..." needs a rule |
| *kasabi-sabi*, *katanung-tanong* | the same |
| *pinamulahan*, *pinang-uupisina* | the affixes put the wrong person in the subject, or the root is only a noun |
| *magalmusal*, *magaruga* | Ramos's spelling without a hyphen |
| *nagpa-face lift*, *nagpaplastik surgery*, *naka-perm* | an affix on an English phrase |
| *fourth year*, *scouts*, *open market* | English |

## Words that audit waves 1, 4, 5 and 6 lacked (#319)

After #318, the other audit waves still had 511 word forms that the lexicon lacked. All of them are
now analyzed, or corrected in the text if they were misprints. Words that only begin a sentence were
added too, except names and English words. The lexicon has 473 more entries (94 verbs, 258 nouns, 67
adjectives, 42 plain words and 12 fixed phrases) and seven new affix classes.

| Source | Before | After |
| ------ | ------ | ----- |
| Wave 1 | 132 / 211 (62.6%) | 146 / 211 (69.2%) |
| Ramos 1971 | 194 / 206 (94.2%) | 194 / 206 (94.2%) |
| Ramos & Cena 1990 | 662 / 981 (67.5%) | 662 / 981 (67.5%) |
| Ramos & Goulet, *Intermediate* | 1,201 / 1,902 (63.1%) | 1,208 / 1,902 (63.5%) |
| Ramos & Goulet, *Conversational* | 527 / 648 (81.3%) | 529 / 648 (81.6%) |
| Schachter & Otanes 1972 | 615 / 902 (68.2%) | 615 / 902 (68.2%) |
| Kroeger 1991 | 86 / 215 (40.0%) | 137 / 215 (63.7%) |
| Zamar 2023 | 285 / 500 (57.0%) | 410 / 500 (82.0%) |
| Domigpe & Domingo 2012 | 904 / 1,484 (60.9%) | 1,078 / 1,484 (72.6%) |
| Unattributed | 168 / 168 | 168 / 168 |
| All | 4,774 / 7,217 (66.1%) | 5,147 / 7,217 (71.3%) |

- **Clock times:** the minutes are in the f-structure: *alas nuwebe kinse* "9:15", *alas dos y medya*
  "2:30". `SPANISH` tells *kinse* from *labinlima*, which can't be minutes.
- **Dates and numbers:** *ikadalawampu't lima*, and *mahigit* "more than" beside *higit sa*. The
  feature for "more than" is now `NUM_COMP`, because `COMP` is also a clause.
- **Doubled words:** *pa-* with a doubled root (*palakad-lakad* "pacing around"). A doubled root may
  keep its *o*: *tulong-tulong* beside *tulung-tulong*.
- **Contractions:** *p'ano*, *ganu'n*, *'yung*, *'wag*.
- ***Eh*** can open a sentence, and *e* is another spelling. *Eh di* is "so then", but before a pronoun
  its *di* is "not": *E di siya umalis* "So he didn't leave".
- **Titles:** a capitalized word after *Dr.* and the like is a name, also if it is a verb form:
  *Dr. Magpayo*.
- ***Matabang*** is "bland" in *Matabang ang pakwan*, but "fat" before what it describes:
  *matabang bata*.
- **Kroeger 1991 (wave 4):** the thesis writes the linker apart and uses old spellings. The harvester
  now restores them in `text_normalized`: *mo ng kumain* is *mong kumain*, and *linutu* is *linuto*.
  That changed 80 sentences.

### Parses that changed in waves 1, 4, 5 and 6

Counting each text once, 379 more sentences parse, 14 no longer do, and 71 have another top parse. Most
of the 71 had skipped or misread a word that is now known. In 16 the text itself changed (wave 4), and
ten only gain their *eh*.

The 14 had parsed only because the parser skipped or misread a word, or the missing linker had hidden a
gap. They need grammar that is missing, and each gap is in the backlog:

- ***Pagka-* clause for the time (8):** `Pagkaluto ni Maria, dumating ang kaibigan niya.`,
  `Pagkagradweyt ng ate ko, pumunta siya sa Amerika.`, `Pagkaligo ng bata, pakainin mo na siya.`,
  `Pagkadating niya sa bahay, bibigyan ko siya ng mga bulaklak.`, `Pagkalinis ni Maria ng kuwarto
  niya, naligo siya.`, and the ones with *pagkakain*, *pagkasayaw* and *pagkagaling*
- **Joined verbs before a shared *ang* phrase or pronoun:** `Linuto at kinain ko ang isda.`,
  `Nag-aahit at nagsisipilyo ako tuwing umaga.`
- **Predicate noun with an adjective and an owner, or with *na mga*:** `Matandang kapatid ko siya.`,
  `Mapagmahal na mga magulang sina Edison at Shereal.`
- ***Kasama* after a clause:** `Nag-aaral ako sa kapihan kasama ng aking kaibigan.`
- **A command after *na*:** `Ipinapaalala na huwag kang mawawalan ng pag-ibig.`

One more sentence runs out of time, because *lipad* "flight" is no longer skipped: `Bukas na ang lipad
namin papunta sa Timog Korea pero …`. It didn't parse before either.

Known wrong parses:

- *Bili* as a request is read as the noun: `Bili ka ng isda.`
- *Na* goes to the clause with *nang*: `Kumain na ang bata nang dumating si Ana.` The right parse is
  second.
- An adjective with a predicate noun is missing from the top parse: `Pinakamaliit na unggoy ang Tarsier.`

## Corrected verb entries (#328)

The entries that #272, #285, #318 and #319 added were compared with dictionaries afterwards. This corrects
what was wrong in `verbs.yaml`. All audit sentences keep their top parse, so the counts stay at 5,147 of
7,217 (71.3%).

- **Glosses:** *magtapat* and *ipagtapat* "confess, tell the truth" are now an entry apart from *tapat*
  "be in front of, match". *Pasakyan* "give a ride to" is apart from *sakay* "ride".
- **No *-h-* after a final glottal stop:** *aruga*, *baha*, *bunggo*, *duro*, *gambala*, *gisi*, *hasa*,
  *kaila*, *likha*, *nguya*, *pawi*, *piga*, *punla*, *suyo* and *tagpo* now give `arugain`, `bahain` and so on.
- **R for *d*:** `kayurin`, `piniran`.
- **Short forms:** `masdan` and `pinasakyan`. `Kitlin` and `sarhan` are accepted beside `kitilin` and
  `sarahan`, which are also in use.
- ***Tagpuan*, *tinagpuan*:** *tagpo* had a class that makes forms only for transitive verbs.

For 72 affix classes, no form had been found in the audit sentences or the references. There is a source for
62 of them after all:

- **Tagalog Wikipedia or Tatoeba (52)**
- **Schachter & Otanes 1972 (2):** *mangwalta*, *kuwaltahan*
- **The audit sentences (1):** *magdadram*, from the spelling *dram*
- **Wiktionary (5):** *bulatlatin*, *magsusi*, *ngumatngat*, *sumita*, *tumelepono*
- **tagalog.com and tagalog-dictionary.com (2):** *bumaltak*, *maglulon*

The other 10 are removed:

- **Actor voice with *mag-*:** *approve*, *diretso*, *hersisyo*, *kansel*, *kontest*, *telepono*
- **Actor voice with *-um-*:** *lamas*
- **Ability with *maka-*:** *imbita*, *patawad*
- ***Haranahan*:** the dictionaries define `haranahin`, which replaces it

## Clauses with *gusto*, *ayaw* and similar words (#330)

Questions, relative clauses and other patterns with *gusto*, *ayaw*, *nais*, *ibig*, *kaya*, *kailangan* and
*dapat*, and with verbs of ordering, forcing, agreeing and avoiding. They follow Schachter & Otanes 1972 §4.21 and
Kroeger 1991 ch. 6, on top of #287.

| Source | Before | After |
| ------ | ------ | ----- |
| Wave 1 | 146 / 211 (69.2%) | 146 / 211 (69.2%) |
| Ramos 1971 | 194 / 206 (94.2%) | 194 / 206 (94.2%) |
| Ramos & Cena 1990 | 662 / 981 (67.5%) | 672 / 981 (68.5%) |
| Ramos & Goulet, *Intermediate* | 1,208 / 1,902 (63.5%) | 1,229 / 1,902 (64.6%) |
| Ramos & Goulet, *Conversational* | 529 / 648 (81.6%) | 536 / 648 (82.7%) |
| Schachter & Otanes 1972 | 615 / 902 (68.2%) | 617 / 902 (68.4%) |
| Kroeger 1991 | 137 / 215 (63.7%) | 156 / 215 (72.6%) |
| Zamar 2023 | 410 / 500 (82.0%) | 412 / 500 (82.4%) |
| Domigpe & Domingo 2012 | 1,078 / 1,484 (72.6%) | 1,092 / 1,484 (73.6%) |
| Unattributed | 168 / 168 | 168 / 168 |
| All | 5,147 / 7,217 (71.3%) | 5,222 / 7,217 (72.4%) |

- **Questions about what is wanted:** `Ano ang gustong gawin ni Miriam?`, `Sino ang gustong magpasyal sa
  karnabal?`, `Ano ang gusto ni B na gawin ni A?`, `Ano ba ang dapat kong gawin?` The same clauses describe a noun
  (`maraming mga dagat na puwedeng puntahan`) and follow *may*, *mayroon*, *wala* and *marami*. ADR-0031 has the
  reasoning.
- **Someone else acts:** in `Gusto ni Marco na uminom ng gamot si Susan.`, Susan takes the medicine. It was read as
  "Marco, who took medicine, wants Susan".
- **Phrases:** `Gustong-gusto niya sa Pilipinas.`, `Ayoko na sa iyo.`, `Ibig niya ng mayamang lalaki.`
- ***Ayaw* with the person as the *ang* phrase:** `Ayaw ng mansanas si Juan.` The lexicon says which nouns are
  people. 56 more nouns are marked, such as *presidente* and *magsasaka*.
- **The person after the action:** `Ayaw pumunta ng bata sa doktor.`, `Gustong paluin ni Linda si Jessica.`
- **Pronouns before the action:** `Dapat ko siyang makausap.`, `Dapat kang gantihan ng amo mo.`
- **Ordering, forcing, agreeing, avoiding:** `Inutusan ng tiya niya ang pamangking babae.`, `Pumayag ba si Ed?`,
  `Iniwasan kong tumingin kay Lorna.` Each can have a second verb or not.
- ***Makausap*, *makilala*, *makasama*:** the *ang* phrase is the person talked to, met or accompanied.

No sentence was lost. Counting each text once, 74 more parse, 21 have the same first parse but others below it,
and 193 have a new first parse:

- **129** only have `SEM_CLASS=PERSON` on a noun.
- **64** have another analysis. Most say who wants, acts or is met where they didn't before, or no longer treat a
  wanted clause as a description of a person (`Gusto kong tawagan ni Maria si Juan.`) or *kailangang* as an adverb
  (`Kailangang uminom ka ng gamot.`). In some only a name or feature changed (`Iwasan ang paninigaw at pamamalo.`
  has the verb's new name, `AVOID`).

Six of the 1,461 pinned parses changed too, all for the better: in `Ng kanin ay pinakain ng nanay ang bata.` the
mother feeds the child rice, and the rice no longer feeds the child a mother.

Known wrong parses:

- *Asahan* "expect" with the pronoun of the second verb: `Inasahan siya ni Lindang mahalikan ng pangulo.` is first
  read as "Linda, whom the president would kiss". `Inasahan ni Lindang mahalikan siya ng pangulo.` is right.
- If the lexicon doesn't say that a noun is a person, *ayaw* is read as in the *mansanas* sentence first:
  `Ayaw ng gobyerno si Juan.` The other reading is second.
- What is given can be who gives, if neither noun is a person: `Gustong bigyan ng pera ng gobyerno ang bata.`

## Subordinate clauses and reported speech (#332)

Clauses of time, reason, condition and purpose, joined clauses, reported speech, and verbs whose actor also acts in
the next clause. They follow Schachter & Otanes 1972 §3.28, §6.14 to §6.18 and §7.19, Kroeger 1991 ch. 4 and 6, and
Ramos & Cena 1990, which gains most.

| Source | Before | After |
| ------ | ------ | ----- |
| Wave 1 | 146 / 211 (69.2%) | 151 / 211 (71.6%) |
| Ramos 1971 | 194 / 206 (94.2%) | 194 / 206 (94.2%) |
| Ramos & Cena 1990 | 672 / 981 (68.5%) | 809 / 981 (82.5%) |
| Ramos & Goulet, *Intermediate* | 1,229 / 1,902 (64.6%) | 1,287 / 1,902 (67.7%) |
| Ramos & Goulet, *Conversational* | 536 / 648 (82.7%) | 545 / 648 (84.1%) |
| Schachter & Otanes 1972 | 617 / 902 (68.4%) | 675 / 902 (74.8%) |
| Kroeger 1991 | 156 / 215 (72.6%) | 163 / 215 (75.8%) |
| Zamar 2023 | 412 / 500 (82.4%) | 441 / 500 (88.2%) |
| Domigpe & Domingo 2012 | 1,092 / 1,484 (73.6%) | 1,172 / 1,484 (79.0%) |
| Unattributed | 168 / 168 | 168 / 168 |
| All | 5,222 / 7,217 (72.4%) | 5,605 / 7,217 (77.7%) |

- **One reading at a time:** a sentence with a *kapag* clause no longer holds two readings of it at once.
- **Words that open a clause:** *noong*, *tuwing*, *kasi*, *gayong*, *sakaling*, *palibhasa'y*, *imbes na* and
  others, and forms such as *pagdating niya* and *pagkagising ko*. `Pagkatapos kumain ni Ana, umalis siya.`
- **Who acts, when the clause doesn't say it:** `Umalis siya para bumili ng kotse.`, `Hinalikan ni David si Linda at
  umalis.` David is the one who left. Where the sentence doesn't settle it, there is no parse.
- **Clauses side by side:** `Kumanta si Ana, sumayaw si Ben at natulog si Carla.` Each keeps its own particles.
- **Reported speech and thought:** `Sabi niya, umalis si Ana.`, `Ang sinabi ni Ben ay umalis si Ana.`,
  `Narinig ko ang balita na umalis si Juan.`
- **One person in two clauses:** `Natatakot akong umalis.`, `Sinubukan niya akong hulihin.`, `Hayaan mong bumili ng
  kendi ang bata.`, `Inasahan siya ni Mariang mahalikan ng pangulo.` ADR-0032 has the reasoning for the first two.
- **Set words:** *muntik na*, *manawari*, *dili*, *kadinig-dinig ko*.
- ***Wala nang* "no more" and *mayroon nang*, before a noun:** `Wala nang tubig sa pitsel.`

Counting each text once, 376 more parse, 4 are lost, 34 have the same first parse but others below it, and 381 have a
new first parse:

- **230** only have a new feature on a word, such as `CONTENT` on *sagot* or `CMD_ROOT` on *trabaho*.
- **70** have a particle in its own clause now, or an opening word that isn't read as a particle.
- **81** have another analysis. Most say who acts, or no longer read a clause as a description: `Natatakot si Pedrong
  tanungin ng pulis.` was about "Pedro, who is questioned". In `Papalabas na si Pedro nang umulan.` Pedro no longer
  rains.

The four lost sentences had wrong parses:

- `Ano ang ginagawa ng tao para mangayayat?` What he does got thin, and not the person.
- `Kakakain lang niya sa restawran nang pumasok ako.` The restaurant came in.
- `Kumain kayo ng kendi at matatamis.` *Matatamis* was "will be sweet".
- `Tanghali na kasi siya nagising.` The parse left out *nagising*.

47 of the 1,461 pinned parses changed. Most only have a new feature. In `Kumain ka ba o pumunta siya?`, *ba* has moved
to the clause that it is in, and *kahit sino* "anyone" no longer makes a sentence a question.

`Ibibigay ko sa iyo pagdating sa bahay.`, from the issue, has no parse on purpose: it doesn't say what is given, and
nothing tells who arrives.

Known wrong parses:

- A particle in a reported or relative clause is read with the main verb: `Sinabi ni Ana na kumain na si Ben.`
- `Umuwi si Ana at niluto ang isda.` doesn't say that Ana cooked, only that somebody did.
- `Bago ang kotse, luma ang bahay.` is read as "before the car".

## Places and times before the verb, and place words (#334)

Times and places before the clause, between the verb and its phrases, and as the predicate. Place words, words such
as *palagi* and *bigla*, clock times, and lengths of time. They follow Schachter & Otanes 1972 §2.15, §4.17, §6.8 to
§6.10, §7.2 and §7.19, Kroeger 1991 ch. 5, and Zamar 2023.

| Source | Before | After |
| ------ | ------ | ----- |
| Wave 1 | 151 / 211 (71.6%) | 154 / 211 (73.0%) |
| Ramos 1971 | 194 / 206 (94.2%) | 194 / 206 (94.2%) |
| Ramos & Cena 1990 | 809 / 981 (82.5%) | 838 / 981 (85.4%) |
| Ramos & Goulet, *Intermediate* | 1,287 / 1,902 (67.7%) | 1,315 / 1,902 (69.1%) |
| Ramos & Goulet, *Conversational* | 545 / 648 (84.1%) | 559 / 648 (86.3%) |
| Schachter & Otanes 1972 | 675 / 902 (74.8%) | 714 / 902 (79.2%) |
| Kroeger 1991 | 163 / 215 (75.8%) | 192 / 215 (89.3%) |
| Zamar 2023 | 441 / 500 (88.2%) | 453 / 500 (90.6%) |
| Domigpe & Domingo 2012 | 1,172 / 1,484 (79.0%) | 1,196 / 1,484 (80.6%) |
| Unattributed | 168 / 168 | 168 / 168 |
| All | 5,605 / 7,217 (77.7%) | 5,783 / 7,217 (80.1%) |

- **Between the verb and its phrases:** `Kumain kahapon ang bata.` had lost its verb. `Ibinigay niya sa bata ang
  pera.`, `Binigyan ako kahapon ni Ana ng pera.`, `Ano ang binili mo kahapon sa palengke?`
- **Before the clause:** the time, place, person or reason is the `FOCUS`, or the `TOPIC` with *ay* or a comma. The
  pronouns follow the whole phrase: `Bukas ng gabi nang alas otso siya aalis.`, but not `Bukas siya ng gabi aalis.`
- ***Hindi* before such a phrase** denies the phrase: `Hindi kahapon umalis si Ana kundi noong Lunes.`
- **As the predicate:** `Tuwing Hunyo ang piyesta.`, `Alas dos na.`, `Ang bata ay wala sa bahay.`, `Galing siya sa
  Maynila.`, `Hindi raw siya para kay Gomez.`
- **Place words:** *nasa may*, *kabila*, *taga-* with a common noun, and *papunta sa* after a trip.
- **How often, how suddenly, how long:** `Biglang umalis ang bisita.`, `Magdamag kumanta ang mga bata.`, `Tatlong
  oras nang kumakain si Ana.`, `Umalis siya tatlong araw pagkatapos ng klase.`

Counting each text once, 170 more parse, none is lost, 74 have the same first parse but others below it, and 940 have a
new first parse:

- **820** only have a new feature on a noun (`PLACE`, `EVENT`, `TRIP`), or an adverb in `ADJ` instead of `ADJUNCT`.
- **4** had no verb in the f-structure: `Nagdadasal ngayon ang buong baryo.`
- **22** say what comes first (`FOCUS`), and in six of these *hindi* denies only that.
- **39** have a phrase with the word next to it: the owner in `Marami ang regalo sa ilalim ng krismas tri.`, the time in
  `Ano ang ginawa mo kahapon?`
- **14** have a *sa* phrase with the verb instead of the one who acts: `Ibinigay ng titser sa istudyante ang premyo.`
- **12** no longer say that somebody is a length of time, or "is long": `Matagal na akong nakikinig sa programang ito.`
- **8** have *ibili* "buy for somebody", with what is bought. **5** have *galing* "from" instead of "skill". The other
  **16** are single cases. In `Ito bang ganitong pag-uusap ay …` the parse no longer leaves out *ganito*.

Four of these are still wrong: `Hindi Amerikano ang binilhan ni David ng motorsiklo.` and two like it have David, and no
longer the American, as the motorcycle's owner, because *bilhan* lacks what is bought. In `Umiyak siya para ibili siya ng
laruan.` the one who cries buys the toy.

41 of the 1,461 pinned parses changed. 18 only have a new feature, and 23 have the same f-structure from another tree.

These examples from the issue have no parse on purpose:

- `Bukas siya ng gabi aalis.` and `Bukas siya ng gabi nang alas otso aalis.` have a pronoun inside the time (Kroeger 1991
  ch. 5 (22b)).
- `Alas otso at umalis siya.` A bare clock time isn't a clause. With *na* or *pa* it is: `Alas otso na at umalis siya.`
  (Schachter & Otanes 1972 §7.21).

350 sentences take 3.7 s instead of 4.5 s, and the median is 3 ms instead of 6. 25 sentences reach the limit of 5,000
trees, one more than before: `Pagkanood namin ng sine kahapon, bigla na lang tumawag sa amin ang kaibigan namin na si
Maricel at nagpasundo siya sa amin sa bahay nila.` It had 36 trees and no parse, because no rule took *bigla* before a
verb. Now each of its clauses has several readings, and they multiply. It still has no parse.

These 170 sentences now parse:

- `(Inaaya sa iskarsyon ang isang Amerikano.)`
- `(Tinatanong ang kaibigan tungkol sa umiiyak na bata.)`
- `Aawitin nila sa inyo ang kundiman.`
- `Aba, dito ka pa sa amin dumayo.`
- `Ala una na ba?`
- `Alas dose na ba?`
- `Alas dose y medya na ba?`
- `Alas kuwatro na ba?`
- `Alas sais na ba?`
- `Alas singko na ba?`
- `Alas-singko na ngayon sa L.A.`
- `Alas-tres na pala.`
- `Ang naroon ang para sa iyo.`
- `Ano ang binanggit sa kanya ng kaklase niya?`
- `Ano ang nangyayari tuwing kabilugan ng buwan?`
- `Anong panahon ang wala sa Pilipinas?`
- `Bakit madalas na may kasama ang mga Pilipino?`
- `Bakit raw malungkot ang madalas maglipat?`
- `Bakit sa Pilipinas nag-aaral si Steve?`
- `Bakit sa Pilipinas nanggaling ang mga damit ni B?`
- `Balikan mo sa opisina ang sulat.`
- `Bigla nilang pinasok ang silid.`
- `Bigla niyang binuksan ang pintuan.`
- `Biglang binuksan ni Fred ang pintuan.`
- `Biglang pinasok nila ang silid.`
- `Biglang tinamaan si Daniel sa dibdib at napaupo siya.`
- `Biglang umalis ang bisita.`
- `Binisita sa palasyo ni Juan ang hari.`
- `Binuksan ni Fred ang pintuan nang bigla.`
- `Bisi kami ngayon sa trabaho.`
- `Biyernes ngayon: ngumiti ka naman.`
- `Buhat sa Maynila siya maglalakad.`
- `Buhat siya sa Maynila.`
- `Bukas ng gabi nang alas otso siya aalis.`
- `Dahil sa iyo ako nahuli.`
- `Dinala sa ospital ang taong nasagasaan.`
- `Disyembre na, pero maulan pa rin.`
- `Dito ka na matulog.`
- `Dito kakain ang kuya mo.`
- `Dito magtatayo ng bahay si Juan.`
- `Dito pa ako dumayong kumain.`
- `Dito sa hardin ni Lola nakakakita ako ng kapayapaan ng isipan.`
- `Dito siya magtatayo ng bahay.`
- `Doon, kumuha ng mga x-rays ang mga doktor at sinabi na kailangan niyang magsuot ng cast nang isang buwan.`
- `Dumalaw siya sa kanila nang paminsan-minsan.`
- `Gabi na naman.`
- `Galing dati si Ben sa Maynila.`
- `Galing sa Amerika ang pakete.`
- `Galing sa Estados Unidos ito, hindi ba?`
- `Galing sa Maynila si Ben dati.`
- `Galing sa Maynila siya.`
- `Galing siya sa Maynila.`
- `Galing yata siya sa tambakan.`
- `Galit kahapon si Nenette kay Lito.`
- `Galit kay Lito si Nenette kahapon.`
- `Guro ako ngayon sa elementarya.`
- `Gusto kong manood ng sine sa susunod na Linggo.`
- `Halika, doon ka na sa amin maghapunan.`
- `Hatinggabi na pala.`
- `Hindi ko alam kung umiinom ka ngayon ng gamot pero bumili ako kagabi ng gamot para sa iyo.`
- `Hindi para kay Nora bumili si David ng motorsiklo.`
- `Hindi raw siya para kay Gomez.`
- `Hindi sa Ala Moana bumili si David ng motorsiklo.`
- `Hinintay nila siya nang tatlong oras kagabi.`
- `Hiniram niya kay Myrna ang mga libro kahapon.`
- `Huwag kang tumawid sa kabila.`
- `Iabot mo naman kay Lisa ang adobo.`
- `Ibaon sa limot ang pait ng kahapon.`
- `Ibigay mo sa kaniya ang kape.`
- `Ibinigay niya sa akin ang lapis.`
- `Ibinigay sa pangulo ni Juan ang liham.`
- `Ilang oras na silang natutulog nang kumatok ang mga pulis.`
- `Ilang oras pa kailangang maghintay ang mama?`
- `Ilang taon na akong nagbabasa ng diyaryong iyan.`
- `Inantok na bigla si Ester, pagkatapos niyang uminom ng gatas.`
- `Iniabot niya sa bata ang kaniyang sariling larawan.`
- `Itinuturo niya sa akin ang Tagalog tuwing Sabado at Linggo.`
- `Kaha-kahapon lang ay nandito siya.`
- `Kani-kanina lamang, masaya siya.`
- `Kasinglaki noon ang kotse niya.`
- `Kay Maria siya sumulat.`
- `Kinukunsulta akong lagi ni Fred sa negosyo niya.`
- `Kumain ba siya noong makalawa?`
- `Kumain ba siya sa kapeterya noong makalawa?`
- `Kung makikita ko siya, sasabihin ko sa kanya ang nangyari.`
- `Lagi ka raw napapanaginipan.`
- `Lagi na lang ikaw ang nagbabayad.`
- `Lumalakas ang ekonomiya datapwat hindi natin ito direktang nakikita.`
- `Madalas kong naririnig iyon.`
- `Madalas na naririnig ko iyon.`
- `Madali daw basagin ang porselana.`
- `Magastos ibili ng bigas sa groseri ang pamilya.`
- `Magdamag ka na namang nanood ng TV.`
- `Magdamag kumanta ang mga bata, kaya minamalat sila.`
- `Maghapon sa trabaho si Amado, kaya pagod siya.`
- `Maghapon sa trabaho si Amado, kaya pagod.`
- `Maghapon sa trabaho si Mando, kaya pagod siya.`
- `Magkakatrabaho na ang kuya ko sa susunod na buwan.`
- `Magsu-swimming ako nang isang oras.`
- `Magugol ibili ng bigas sa groseri ang pamilya.`
- `Malimit bumili ng sili si Igmidio sa palengke.`
- `Malimit linisin ang bahay ni Martha.`
- `Matagal ibili si Mario ng sapatos.`
- `Matagal na nga akong nakakulong sa bahay.`
- `May parke sa kabila ng kalye.`
- `Medyo mahal ngayon ang mga karne eh.`
- `Na-approve ang tungkol sa strike.`
- `Nabasag ang kay John.`
- `Nag-hiking sina Kris at Justin sa Olongapo noong nakaraang dalawang taon.`
- `Naghintay kami nang dalawang oras.`
- `Nagtatrabaho ako sa Maynila noong panahon ng World War II.`
- `Naku, sa Pilipinas pa galing ang mga damit ko.`
- `Nalusaw ang para kay Madonna.`
- `Narinig ko ang sabi-sabi na mag-aasawa uli si Gilda.`
- `Narinig ko na mag-aasawa uli si Gilda.`
- `Nasa kabila ng lawa ang bayan ng aking lolo.`
- `Nasa may Baguio ang gusali.`
- `Nasa may gitna ng silid ang mesa.`
- `Nasa may simbahan ang babae.`
- `Natapos niya agad ang eksamen dahil hindi ito mahirap.`
- `Natawa siya nang sabihin ko sa kaniya ang nangyari.`
- `Noong isang taon, pumunta sina Tim at ang nobya niya sa Boracay.`
- `Noong Lunes ako nasa Maynila.`
- `Noong minsan, huli ka rin.`
- `Noong Sabado o noong Linggo namin nakita si Rosa.`
- `Noong unang panahon, mayroong isang diwata na naninirahan sa tuktok ng bundok.`
- `Oo nga, alas singko pa lang madilim na.`
- `Pagkatapos ng parada, dinadala ang mga lechon sa mga bahay ng may-ari at dito nagkakaroon ng mas marami pang selebrasyon.`
- `Para kangino bumili si David ng motorsiklo?`
- `Para kanino mo binili ang laruan?`
- `Pinabuksan ko kay Pedro ang kahon.`
- `Pinag-awayan nila ang tungkol sa pera.`
- `Pinag-usapan nina Rudy ang tungkol sa giyera.`
- `Pinag-usapan sa klase ang bintang na espiya siya.`
- `Pinapaglanguyan nila sa bisita ang bagong languyan.`
- `Sa akin nila ibinigay ang premyo.`
- `Sa aling parti ka ba pupunta?`
- `Sa ano iniuugnay ni A ang pagtaba ni B?`
- `Sa ano mo ibabalot ang regalo?`
- `Sa anong mga paraan pinuri ni A ang kotse ni B?`
- `Sa babae nagbigay ng libro ang lalaki.`
- `Sa dulo ng hakbang, hindi ka nag-iisa.`
- `Sa dulo ng hakbang, ikaw ay tatanglaw.`
- `Sa gitna mismo ng siyudad siya nakatira.`
- `Sa harap ba nino nakaupo si Rudy?`
- `Sa ibabaw ng kama mo ilagay ang mga damit.`
- `Sa Ingles nga raw magaling ka.`
- `Sa kantong ito umaalis ang bus.`
- `Sa Leon Guinto at sa Pedro Gil bababa si Celina.`
- `Sa maliit na bahay sa probinsya siya pupunta.`
- `Sa opisina mo huwag basahin ang diyario.`
- `Sa opisina siya amo, pero sa bahay siya alipin.`
- `Sa palagay ba ninyo nagbati si Amy at si B?`
- `Sa pamamagitan ng sandok siya kumuha ng sabaw.`
- `Sa Sabado nag-iimbita si Myrna kay Celina.`
- `Sagutin sa Tagalog ang mga papuri sa itaas.`
- `Sinalubong ni George ang nakailag na sundalong maliksi.`
- `Sumulat kahapon ng liham kay Maria si Juan.`
- `Sumulat ng liham kahapon kay Maria si Juan.`
- `Sumulat ng liham kay Maria kahapon si Juan.`
- `Tanghali na kasi siya nagising.`
- `Tatlong taon na siyang nagsusulat para sa publikasyong iyon.`
- `Taun-taon nagbabakasyon kami sa probinsiya ng lola ko sa Bataan sa Pilipinas.`
- `Tuwing alas diyes ng umaga, nagkakape ako sa kapeterya.`
- `Tuwing ikadalawampu't lima ng Disyembre ang araw ng Pasko.`
- `Tuwing ikalabindalawa ng Hunyo ang Araw ng Kalayaan sa Pilipinas.`
- `Tuwing Lunes ng umaga, pumapasok ako sa eskwelahan hanggang hapon.`
- `Umalis na bigla ang bisita.`
- `Uminom pa uli siya ng alak, sa halip na mag-almusal.`
- `Umuulan sa Pilipinas tuwing Hunyo hanggang Setyembre.`

## How to regenerate

Run these in `tlbe/`. The audit, `audit unseen` and a test suite each use every core, so run them one
after the other.

```sh
# The audit corpus, by source, with strict coverage
uv run tgllfg audit run

# The unseen sentences: prints counts only
uv run tgllfg audit unseen

# The curated corpus: the expected outcome of each sentence, and that at least 70% parse
uv run poe test-fast tests/tgllfg/test_coverage_phase4.py
```

To extend the curated corpus, add sentences to `tests/tgllfg/data/coverage_corpus.yaml` by hand. Don't
run `scripts/generate_coverage_corpus.py`, which made the first version. It is out of date, and
overwrites the file: 640 of the 1,461 sentences would be lost.
