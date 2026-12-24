<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Diagnostics

Linguistic diagnostics that drive the analytical decisions
recorded in `docs/analysis-choices.md`. That doc records the
*decisions*; this one records the *evidence* — the example
sentences that pass or fail, the references cited, and the
parser's current handling.

This is a v0 draft (Phase 5f prep). It covers four areas where
diagnostics are load-bearing for current or imminent analytical
choices: subjecthood, objecthood, `sa`-NP argumenthood, and
control vs raising. As Phase 5g–5m add adjectives, comparison,
existentials, and indefinites, this doc grows section by section.

## References

- **Kroeger 1993** — Paul Kroeger, *Phrase Structure and
  Grammatical Relations in Tagalog*. CSLI Publications.
  Chapters 2–3 are the source for subjecthood / objecthood
  diagnostics; chapter 5 for relativization.
- **S&O 1972** — Paul Schachter and Fe Otanes, *Tagalog
  Reference Grammar*. University of California Press.
- **R&B 1986** — Teresita Ramos and Maria Lourdes Bautista,
  *Handbook of Tagalog Verbs*. University of Hawaii Press.
- **R&G 1981** — Teresita Ramos and Rosalina Goulet,
  *Intermediate Tagalog: Developing Cultural Awareness Through
  Language*. University Press of Hawaii.

## 1. Subjecthood

The pivot of a Tagalog clause — the NP marked with `ang` /
`si` (NOM case) — passes every standard subjecthood diagnostic.
The non-pivot `ng`-agent of a non-AV clause passes none of
them. This is the core evidence behind the project's case → GF
mapping: NOM → SUBJ, regardless of voice. (See
`analysis-choices.md` §1 for the decision and §66 for the
summary; this section gives the example sentences.)

### 1.1 Reflexive binding (Kroeger 1993 §2.2)

The reflexive `sarili niya` "his/her self" is bound by the
SUBJ — the `ang`-NP — across all voices. The non-pivot
`ng`-NP cannot bind a reflexive even when it is the agent.

- AV: `Nakita ng bata ang sarili niya sa salamin.`
  "The child saw himself in the mirror." Binder = `ang sarili
  niya` (SUBJ); the `ng bata` is OBJ-AGENT. The reading is
  available because the SUBJ is `sarili`, which corefers with
  the OBJ-AGENT possessor `niya`.
- OV: `Sinaktan ng bata ang sarili niya.` "The child hurt
  himself." Same pattern; the reflexive is the SUBJ pivot, the
  agent is the `ng`-NP.

The diagnostic is that the binder slot is always the pivot,
not the `ng`-NP — confirmed by the ungrammaticality of
constructions where the `ng`-NP is intended as the binder and
the `ang`-NP is the bound element.

**Parser status (post-Phase 6.F).** Reflexive binding is
**enforced** by the parser as of Phase 6.F (PR #42 ``67ab020``,
§18.1.2 L104). 24 binding-rule variants in ``cfg/control.py``
mirror the transitive ``voice_specs`` loop and add binding
equations of the form ``(↑ SUBJ ANTECEDENT) = (↑ <obj_target>)``
(or the reverse direction, depending on where the ``sarili``
surfaces). LEMMA-gated via ``=c 'sarili'``. Per Kroeger 1993
§2.3 actor-binder theory — Tagalog reflexives are bound by the
matrix actor, not the grammatical pivot. Cross-clausal binding
(sarili in XCOMP body, binder at matrix level) does not fire
under 6.F's matrix-rule equations and is deferred as Phase 7+
unifier extension (inside-out FU designators per Dalrymple 2001
ch. 14, or per-XCOMP binding rules).

### 1.2 Quantifier float (`lahat`)

The floated quantifier `lahat` "all" attaches to the SUBJ
across voices. Phase 4 §7.8 implements this as a wrap rule;
test coverage is in `tests/tgllfg/test_quantifier_float.py`.

- AV: `Lahat sila kumain.` "All of them ate." (`sila` SUBJ;
  `lahat` floats off it.)
- OV: `Lahat ng isda kinain ng bata.` Ungrammatical for the
  intended reading "the child ate all of the fish" — `lahat`
  cannot float off the `ng`-OBJ-AGENT. The grammatical form
  uses the partitive `lahat ng isda` as an NP-internal
  modifier.

### 1.3 Relativization (Kroeger 1993 ch. 5)

Only the SUBJ can be relativized in canonical AV / non-AV
clauses (the famous SUBJ-only constraint). The relativization
gap sits at the pivot position; voice morphology selects which
thematic role the pivot is.

- `ang batang kumain ng isda` "the child who ate fish" —
  AV, gap at SUBJ (the eater).
- `ang isdang kinain ng bata` "the fish that the child ate" —
  OV, gap at SUBJ (the eaten).
- `*ang batang kinain ng isda` would mean "the child that the
  fish ate" (intending `bata` as the OV agent) — ungrammatical
  for the intended reading because `bata` would be the
  `ng`-NP, not the pivot.

Phase 6.D (PR #40 ``4721fc5``, §18.1.2 L47) lifts the
SUBJ-only restriction across nested XCOMP via FU. The
S_XCOMP-bodied RC wrap rules in ``cfg/extraction.py`` admit
relativization through control chains of arbitrary depth via
the constraining-form binding ``(↓3 REL-PRO) =c (↓3 XCOMP*
SUBJ)`` (K&Z 1989 §3 eq. 39 adapted to Tagalog XCOMP body).
The SUBJ-only constraint stays in force at the bottom of the
path (the gap site is always at the inner SUBJ). Cross-clausal
COMP traversal is **not** in 6.D scope — COMP carries its own
SUBJ pivot, not control-shared; corpus-pressure follow-on.

## 2. Objecthood: OBJ vs OBJ-θ vs OBL

The non-AV `ng`-agent is **OBJ-AGENT** (a typed OBJ), not
OBL-AG. See `analysis-choices.md` §1 for the rejection of
OBL-AG. The diagnostics here distinguish core arguments
(OBJ / OBJ-θ) from adjuncts.

### 2.1 The `ng`-agent is a core argument

The `ng`-agent of a non-AV clause cannot be omitted without
shifting the reading (it becomes an unspecified pro), and it
participates in voice alternation — the same role surfaces as
`ang` (SUBJ) in AV and as `ng` (OBJ-AGENT) in non-AV.

Compare:

- OV: `Kinain ng bata ang isda.` "The child ate the fish."
  Drop `ng bata` → `Kinain ang isda.` "The fish was eaten /
  someone ate the fish." The agent is silent but still
  present (an unspecified-actor reading), not absent.
- AV: `Kumain ang bata ng isda.` Same thematic structure;
  voice morphology promotes `bata` to SUBJ.

The pivot-alternation test is the cleanest: if an NP can be
the SUBJ in some voice of the same lex frame, it is a core
argument in every voice.

### 2.2 Word order

Core arguments hold fixed slots in the post-verbal cluster
(immediately after the verb in the canonical order; see Phase
4 §7.8). True obliques scramble more freely.

- `Kinain ng bata ang isda sa kusina.` — canonical V-OBJ-SUBJ-
  ADJUNCT.
- `Kinain ng bata sa kusina ang isda.` — marked but acceptable
  (locative scrambled forward).
- `*Kinain sa kusina ng bata ang isda.` — degraded: scrambling
  the locative ahead of the OBJ-AGENT is harder than scrambling
  it past the SUBJ.

Word-order rigidity is a weaker diagnostic than voice
alternation but corroborates it.

## 3. `sa`-NP: argument vs adjunct

The most fragile classification in the grammar. `sa` covers
locative, goal, recipient, beneficiary-ish, and possessor-ish
functions, and the same surface form may be either a core
argument (OBJ-θ under DV) or an adjunct (locative under AV /
OV / IV) depending on the lex frame and voice. The LMT
classifier (`src/tgllfg/lmt/classify.py`) defaults `sa`-NPs to
ADJUNCT and promotes them to typed obliques based on voice
morphology + lex SEM_CLASS. This is conservative — over-
attribution to ADJUNCT, no false rejection — and Phase 5j /
5l will tighten it with lex-frame-driven classification.

### 3.1 `sa`-NP as OBJ-θ (recipient / goal under DV)

The `sa`-NP of a DV clause is the recipient / goal **and** the
canonical pivot — i.e., it can also surface as the `ang`-NP
under DV voice morphology.

- DV (recipient as `sa`-NP): `Nagbigay ako ng libro sa bata.`
  "I gave a book to the child."
- DV (recipient as SUBJ): `Binigyan ko ng libro ang bata.`
  Same role, same lex frame; voice morphology promotes the
  recipient to pivot.

Because `bata` can be the SUBJ in some voice of `bigay`,
`sa bata` in the non-DV form is OBJ-θ (recipient), not
ADJUNCT. The lex frame of `bigay` "give" subcategorizes for
a recipient slot; the `sa`-NP fills it.

### 3.2 `sa`-NP as ADJUNCT (locative under AV / OV)

When the `sa`-NP is a true locative — a free modifier the lex
frame does not subcategorize for — it is an ADJUNCT. The
pivot-alternation test fails:

- `Kumain ang bata sa kusina.` "The child ate in the kitchen."
  `sa kusina` is freely droppable: `Kumain ang bata.` is
  fully grammatical with no semantic loss.
- There is no DV form `*Kainin sa kusina ang isda` for "eat
  the fish in the kitchen" — the locative is not a core
  argument of `kain` "eat" and cannot be promoted to pivot.

### 3.3 The classifier's role and Phase 5j/5l direction

The current classifier uses (a) voice morphology and (b) the
`sa`-NP's `SEM_CLASS` feature (`PLACE`, `ANIMATE`, …) to
default-classify. Phase 5j / 5l should add lex-frame-driven
classification: verbs like `bigay`, `bili`, `pakita` carry an
explicit `<RECIPIENT>` slot in their lex frame, and the
classifier promotes the `sa`-NP to OBJ-θ when that slot is
present.

A negative-fixture discipline applies: AV clauses with
`sa`-recipients should not parse with the recipient as ADJUNCT
when the lex frame demands OBJ-θ. Add `*` fixtures showing
the under-classification when the new lex-frame logic lands.

## 4. Control vs raising

Both subject-control (verbs like `gusto` "want") and raising
(verbs like `tila` "seem") yield surface `V V NP` with the
upper V's apparent subject being the lower V's subject. The
linguistically meaningful distinction is **whether the upper
verb assigns a thematic role to its surface subject**.

### 4.1 Subject-control: thematic role on the upper verb

The control verb assigns a thematic role to its SUBJ; the
SUBJ is also the SUBJ of the embedded XCOMP (Phase 5c §7.6
control / linker-XCOMP machinery).

- `Gusto kong kumain ng isda.` "I want to eat the fish."
  `ko` is the experiencer of `gusto` AND the agent of
  `kumain`. Both roles are thematic; structure-sharing is
  between two thematically-active SUBJ slots.

Diagnostic: replace the SUBJ with a non-thematic placeholder.
For control verbs this should be ungrammatical or strongly
marked. Tagalog has no productive expletive subjects, so the
diagnostic runs through the SUBJ-less form: `Gusto-ng
umulan` "wanting to rain" is at best marginal — `gusto`
demands an experiencer SUBJ. (Phase 5c §7.6 test corpus
confirms via the control test fixtures.)

### 4.2 Raising: no thematic role on the upper verb

The raising verb does not assign a thematic role to its SUBJ;
the SUBJ is purely a syntactic placeholder for the embedded
clause's SUBJ (Phase 5d Commit 7).

- `Tila siya kumain ng isda.` "He seems to have eaten the
  fish." `siya` is the agent of `kumain`; `tila` does not
  assign a role to `siya`. The semantic content of `tila` is
  the proposition.

Diagnostic: weather / propositional subjects survive raising.
`Tila-ng umulan` "it seems to be raining" is fully
grammatical — the SUBJ slot of `tila` is theta-empty.

### 4.3 Idiom-chunk preservation (deferred)

The classic English diagnostic is idiom-chunk preservation:
`the cat is out of the bag` (idiom) survives raising
(`the cat seems to be out of the bag`) but not control
(`*the cat wants to be out of the bag`). Phase 5d Commit 7
deferred this for Tagalog because the idiom inventory in
standard reference grammars is too small to give a clean test
bed. Mark as TBD; revisit when corpus-driven idiom inventory
exists.

## 5. Open / future diagnostics

Diagnostics that are not yet enforced by the parser but should
be added as the relevant phases land. Each entry is a hook
for a future implementation commit.

- **Pivot-alternation test for `sa`-NP** (Phase 5j / 5l).
  Parse the AV form and the DV form of the same lex frame;
  compare the GF assignment of the `sa`-NP. Currently a
  manual check; should become an automated diagnostic helper
  in `tests/tgllfg/diagnostics/`.
- **Reflexive binding** — **closed in Phase 6.F** (PR #42
  ``67ab020``, §18.1.2 L104). The ``sarili`` reflexive is now
  bound to the matrix actor via 24 binding-rule variants in
  ``cfg/control.py`` (Kroeger 1993 §2.3). See §1.1 for the
  current parser status. Cross-clausal binding remains
  deferred (Phase 7+ inside-out FU).
- **Floated-quantifier number agreement** — **closed in
  Phase 6.H** (PR #44 ``3349e2f``, §18.1.2 L33). The Phase 4
  §7.8 base float rule splits into three variants (bare Q
  unconstrained NUM / Q[DUAL] with ``=c 'PL'`` / Q[DUAL] with
  ``¬ NUM``) and the Phase 5f Commit 23 clause-initial dual-Q
  rules each gain ``(↑ SUBJ NUM) =c 'PL'``. ``lahat`` (not
  DUAL) remains unconstrained on NUM since Tagalog NPs without
  ``mga`` are number-neutral.
- **Adjective class — paradigm-absence diagnostic** (Phase 5g).
  The analytical commitment in plan §12.1 is `POS=ADJ +
  [PREDICATIVE+]`. The diagnostic for the commitment is the
  morphological-paradigm absence: if `ma-` adjectives were
  stative VERBs they would inflect for aspect
  (`*pumagmaganda`), voice (`*magagaganda`), and mood
  (`*magpamaganda`) — they don't. Add a negative-fixture test
  in Phase 5g asserting these forms do not parse as VERB
  analyses.
- **Existential clause-typing** (Phase 5j). Plan §12.4
  commits `may` / `wala` / `nasa` to a separate
  `S_EXISTENTIAL` clause-type family rather than the V-headed
  S frame. The diagnostic: existentials lack voice morphology
  (`*nag-may`, `*may-in`, `*may-an`) — they cannot enter the
  voice paradigm. Add a negative-fixture test in Phase 5j.
- **Idiom-chunk preservation for raising** (deferred until
  corpus-driven idiom inventory). See §4.3.

## 6. Phase 9 audit-driven diagnostic patterns

Phase 9's naturalistic-tier closure drive surfaced several
diagnostic / process patterns worth keeping for Phase 10+
reference.

### 6.1 Per-commit wave-1 audit-diff workflow

Standard pre-merge discipline for any sub-PR touching lex /
grammar / morphology: in addition to the standard
`hatch run test-both` (~155-170s wall), run a wave-1-only
audit-diff (~30s wall) before merging. Established by
`[[feedback_wave1_audit_before_pr]]` after the 9.X.post-1
sent-41 regression — a discrete `naging` VERB[COPULA,PFV]
entry shadowed the prior UNK→synth-VERB fallback that fed the
AV-INTR rule, producing zero-parse on `Naging tamad ito.`
that `hatch run test-both` did not catch. The wave-1 corpus
(123 sentences) catches construction-class regressions that
the curated test suite doesn't.

Reusable wrappers live at `./tmp/wave1_parse.py` and
`./tmp/wave1_diff.py`. Workflow:

```bash
# Pre-change baseline (once per branch start):
hatch run python ./tmp/wave1_parse.py > ./tmp/wave1_pre.jsonl
# After each commit:
hatch run python ./tmp/wave1_parse.py > ./tmp/wave1_post.jsonl
hatch run python ./tmp/wave1_diff.py ./tmp/wave1_pre.jsonl \
    ./tmp/wave1_post.jsonl
# Output: +N closures / -N regressions per locator
```

Applies to: any sub-PR adding lex entries, grammar rules,
paradigm cells, or morph analyzer changes. Does NOT apply to
docs-only commits or test-fixture-only commits.

### 6.2 Forest-density vs per-item-timeout tradeoff

Phase 9 surfaced the architectural tension that closing one
sentence by raising chart budgets can regress another that
depends on the budget staying low. Concrete case: ANG MANOK
sent-29 (`Pinakain niya ang manok ng isang tasang palay.`)
needs `max_tree_iterations` raised from 5000 to 10000 to find
its canonical V[CAUS=DIRECT] 4-arg parse; raising the default
closes sent-29 but regresses PANAHON sent-16 (closed in
9.X.c50 — pre-PR latency 7.66s; at cap=10000 latency 14.81s,
exceeds the audit's 10s per-item timeout). The 9.X.post-3
sub-PR shipped 3 forest-density guards (MEASURE/MEASURE_HEAD
propagation through cardinal-NP-modifier; the constraint
`¬ (↓3 MEASURE)` on the N-level cardinal rule; the constraint
`¬ (↓2 MEASURE)` on the NP-internal possessive) that reduced
over-generation but didn't close sent-29 within the default
budget.

The diagnostic: when a sentence parses at higher
`max_tree_iterations` but not the default, run the rest of
the wave-1 audit at the candidate cap to verify no
regressions. If any cap-raise regresses a closed sentence,
the gap is chart-side architectural (deeper chart
disambiguation, per-rule budgets, smarter pruning) and
deferred to Phase 10.I+ scope.

**Resolution (Phase 10.I).** Per-rule emission budgets
(`Rule.budget` → `CompiledRule.budget`, enforced per-span in
`parse/earley.py:_iter_cnodes`) replace the all-or-nothing
global knob. A fan-out probe localized sent-29's explosion to
the recursive `S → S PP` adjunct rule — one span emits 1736
alternative subtrees, burying the lone valid parse at forest
position #8684. The canonical parse attaches `ng isang tasang
palay` as the verb's GEN-theme argument (not via `S → S PP`),
so capping that rule's per-span fan-out at 200
(`cfg/discourse.py`) prunes the spurious trees and pulls the
canonical parse to #1004 — closing sent-29 within the
*unchanged* default 5000 cap. Because the global cap is not
raised, PANAHON sent-16 is untouched and the tradeoff is
dissolved rather than balanced. (The earlier 9.X.post-3
MEASURE guards were not the dominant driver — budgeting them
moved sent-29's parse by < 60 trees; the recursive adjunct
rule was.)

PANAHON sent-2/3/9 (the colon-list family) are NOT closed by
budgets: sent-2 produces 0 complete trees and sent-3/9 have no
valid parse in a 45000-tree walk — they are structural (a
missing colon-appositive-list construction), not forest-
density, so per-rule budgets cannot surface a parse that does
not exist.

**Mechanism (Phase 10.J).** Bucket F also shipped a
parse-set-preserving subtree precheck
(`fstruct.precheck_defining_subtree`, folded into
`parse/earley.py:_iter_cnodes` behind the opt-in
`precheck_defining` flag, default off, exposed through
`parse_text` / `parse_text_with_fragments`). For each candidate
combo the precheck runs `solve()`'s defining pass on an
isolated graph; combos whose subtree already contains a
blocking MONOTONE defining-equation clash (`atom-mismatch` /
`type-mismatch` / `occurs-check` / `set-membership-clash` /
`path-through-non-complex`) are pruned before they enter the
cartesian product. The prune is sound by construction —
defining-equation unification is monotone, so a clashing
subtree cannot un-clash inside any containing tree.

Empirically the mechanism is **disqualified as a default**.
A full wave-1 audit run at `precheck_defining=True` under the
unchanged 5000 cap returned 86/123 vs the 89/123 baseline —
**net -3, zero closures gained**. All three losses are PANAHON
sentences (sent-16, sent-25, sent-35) regressing from
parse-success-N to parse-timeout because the per-combo
precheck overhead pushes them past the 10s audit cap;
corpus-wide the parse-timeout bucket jumped 1 → 12. sent-16
specifically is the §6.2 regression guard. sent-9 (the one
PANAHON sentence the precheck *would* close, 0 → 1 parse at
~24.6s in a no-timeout end-to-end probe) also exceeds the 10s
audit budget, so the closure window is empty. The mechanism
stays opt-in for future selective use — a per-rule opt-in
analogous to `Rule.budget`, or a structural-interning
memoization that drops the per-combo cost enough to make
default-on viable. Probes that document the disqualification:
`./tmp/probe_10j_*.py` + `./tmp/wave1_parse_precheck.py`.

PANAHON sent-2/3/9 (and sent-39) therefore do not close from
bucket-F engineering and route to the per-sentence
construction sub-PRs (`10.J.post-1..4`) for their respective
closure paths.

### 6.3 Construction vs paradigm: opt-in audit-attestation

Phase 9 introduced 5 per-root opt-in affix_classes (`paki`,
`ma_soc`, `pag_gerund`, `pa_direct`, `i_loc`). Each fires
only on roots that explicitly include the class in their
`affix_class: [...]` field. Productive generalization to all
VERB / ADJ roots is parked pending corpus pressure
(audit-attestation-gated per the
`[[feedback_audit_before_scheduling]]` convention).

The diagnostic question for whether to generalize: does the
audit corpus contain ≥5 non-attested roots whose surface
forms would be closed by enabling the class globally? If
not, keep per-root opt-in. If yes, check what else the general
rule would generate, and generalize only if that is sound: the
bare *ma-* class `ma_inf` passed the count and stays opt-in
(ADR-0021). Phase 9.X.pre-4 applied the count to all 5
introduced classes.

### 6.4 Sample-shift in seeded xwave-report

`scripts/harvest_exemplars.py cmd_parse` uses a shared RNG
(seed=42) across waves 2-3 with `sample_cap=500`. When a
corpus's source JSONL changes size (e.g., a B2 extractor
cleanup removes 50 noise lines), the seeded sample shifts —
some sentences drop out, others get drawn in. This produces
sample-shift noise in the seeded xwave-report's parse-rate
numbers that is NOT a real grammar regression.

The diagnostic: when reporting parse-rate deltas across B2
extractor-cleanup PRs, prefer full-corpus measurements
(compute manually) over the seeded xwave-report numbers. The
seeded numbers are appropriate for B3/B5 construction-class
sub-PRs where the underlying corpus is stable. Phase 9.K and
9.L explicitly noted this limitation in their PR
descriptions.
