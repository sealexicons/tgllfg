<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Binary feats audit (Phase 5n.C.4 Commit 2)

<!-- markdownlint-disable-file MD013 -->
<!-- table rows are intentionally long-description; wrapping
     hurts readability for what is essentially a glossary -->

This audit underpins the YES/NO → bool sentinel migration that lands
across Phase 5n.C.4 commits C3-C8. It identifies which f-structure
feats are *truly binary* (and therefore migration targets) versus
*enum-valued* (and therefore must be preserved as strings).

## Methodology

A scan over `data/tgl/*.yaml`, `src/tgllfg/**/*.py`, and
`tests/**/*.py` collected the value-set of every all-caps feat name
that takes at least one of `{YES, NO, true, True, false, False}`.
Each feat was then categorized:

* **binary** — the observed value-set is a subset of
  `{YES, NO, true, false}`. These are migration targets.
* **enum-with-binary** — the value-set includes one of the binary
  literals *and* other non-binary values (e.g., `INDEF` takes both
  `YES` and `NEG_INDEF`). These need manual inspection.
* **enum** — non-binary values only (e.g., `Q_TYPE` takes `YES_NO`,
  `WH`, `TAG`, etc.; the literal `YES` never appears as a standalone
  value). Preserved.

False positives from the audit regex were filtered by hand
inspection: comment text containing capitalized words followed by
`:` or `=` can match the pattern (e.g., `WH: polysemy` from a
`# wh-Q polysemy ...` comment), and prefix-matching artifacts
(`RESULT` matched a value `result` from prose) are dropped.

## The 55 binary feats — migration targets

Subsequent phases extended the inventory: 9.O.3 (+1), 9.O.4 (+1),
9.O.5 (+1), 9.X.c11 (+1), 9.X.c19 (+1), 9.X.c22 (+1), 9.X.c49 (+1),
9.X.post-2 (+1), 10.E.1 (+1), 10.G (+1), 10.J.post-8.5.2 (+1),
10.J.post-8.5.5 (+1), 10.J.post-12.2 (+2), 10.K.2 (+1),
10.J.post-12.6 (+2), 11.B.1 (+1), #283 (+1), #284 (+1), #288
(+1), #318 (+1), #319 (+1), #332 (+9), #334 (+4)
→ 93 total. Each extension is documented inline below.

Every entry below is migrated from string-sentinel `YES`/`NO` to
Python `True`/`False`. Grammar rule patterns use the `[X]` shorthand
for `[X=true]` (LFG-canonical) and explicit `[X=false]` for the
negative.

> **Feat glosses are the source of truth in
> [`definitions.md`](definitions.md)** — the
> `test_every_binary_feat_documented` gate enforces that it covers every
> binary feat. This table is the binary-vs-enum **classification** for the
> YES/NO → bool migration; the `role` column is a brief snapshot.

| feat | role |
| --- | --- |
| `ACTOR_GAP` | category-level marker: variant of `S_XCOMP` whose gap is the actor of a verb with another *ang* phrase (#332) |
| `APPROX` | NP is an approximator (e.g., `mga`) |
| `ASK_CLASS` | verb is in the "ask"-class for indirect Q complementizer |
| `AV_ABSOL` | root allows object voice with an unsaid argument, or a *ng* actor alone (ADR-0030) |
| `CARDINAL` | NUM is a cardinal numeral |
| `CF` | clause is counterfactual (subj of `sakali` / `kahit pa`) |
| `CLOCK_MARKER` | PART is the clock-time hour marker (`alas`) |
| `COLLABORATIVE` | ADV is collaborative-manner (`tulung-tulong`) — Phase 10.J.post-8.5.5 |
| `COMPARATIVE` | ADJ is comparative-marked (`mas`) |
| `COPULA` | V is a copular verb (`maging` / `naging`; gates `V[COPULA] N/ADJ NP[NOM]` clause rule, Phase 9.X.post-2) |
| `CORREL` | particle is correlative (`pa` / `pa-rin` paired use) |
| `COUNTERFACTUAL` | post-pass conditional inference |
| `DECIMAL` | NUM is decimal-form |
| `DECIMAL_SEP` | particle is a decimal separator (point/comma) |
| `DEM` | particle/PRON is demonstrative (`ito` / `iyan` / ...) |
| `DEPICTIVE` | secondary predicate is depictive-licensed |
| `DIGIT_FORM` | NUM surfaces as digit form (`1` vs `isa`) |
| `DISCOURSE_EMPH` | discourse-emphasis marker |
| `DISPOSITION` | dispositional / habitual ADJ (`mahiyain`, `matakutin`) — Phase 10.J.post-8.5.2 |
| `DISTRIB` | NUM/Q is distributive (`tig-`) |
| `DISTRIB_POSS` | distributive possessive (`kanya-kanya`) |
| `DUAL` | dual marker (`pareho`, `dalawa`) |
| `ELLIPSIS` | clause has elided / contextually-recoverable subject (`Wala pa.`; 9.X.c22 bare wala) |
| `EMPHATIC` | clause carries emphasis |
| `EQUATIVE` | ADJ is equative (`kasingganda`) |
| `EVENT` | noun for a feast, a disaster, a meeting or another event (*Pasko*, *bagyo*, *klase*), or for its beginning or end (*simula*, *katapusan*): it can say when, as in *noong eleksyon* (#334) |
| `EXCLAM` | `ang`-exclamative predication (`Ang ganda-ganda mo!`) — Phase 10.E.1 |
| `EXISTENTIAL` | clause is existential (`may`, `mayroon`) |
| `EXIST_NEG_PREMOD` | matrix marker on the post-12.2 negative-existential pre-N modifier rule (Phase 10.J.post-12.2) |
| `EXTRACTED` | NP-of-extraction marker |
| `FOCUS_NEG` | Ni-focus-negation construction marker (Phase 8.V) |
| `FRAGMENT_HOST` | clause licenses NP-fragment answers |
| `FREE_REL` | NP is a free-relative kung-S head (Phase 6.E) |
| `GAPPING` | matrix carries a gapping conjunction |
| `GEN_SUBJ` | *napaka-* adjective; the subject after it is a *ng* phrase |
| `GIVE_CLASS` | verb of giving or getting; its object may follow the *sa* phrase |
| `HAVE` | possessive predicate marker |
| `HUMAN` | NP/PRON is human-class |
| `IDIOM_NEG_INDEF` | NP is the ``wh + pa + man`` idiomatic NEG_INDEF surface (``ano pa man`` "whatever"; ``sino pa man`` "whoever"); marker stays on the matrix NP (no INDEF binding, so NP-coord composes cleanly) — Phase 10.J.post-12.16 |
| `IMPERSONAL` | predicate licenses bare-S with synth PRO SUBJ (weather `umulan`; atmospheric ADJs `mainit`; 9.X.c49) |
| `INCIPIENT` | adjective says that something is about to be done (*pauwi*) |
| `INTENSIFIER` | particle is an intensifier (`talagang`) |
| `INTERACTION` | verb is a `makipag-` social/participation derivation (S&O 1972 §5.27; "engage in / interact with"; *distinct* from `RECP` true reciprocal `mag-...-an` "do X to each other" — Phase 10.J.post-12.12) |
| `INTERJ` | element is an interjection |
| `KA_PRED` | N is a ka-N companion-predicate (`kasama` / `kasabay`; 9.X.c19; gates ka-N S_GAP rule) |
| `KASING_N` | ADJ surface derives from a NOUN via `kasing-` (Phase 8.L) |
| `KITA` | special clitic pronoun `kita` |
| `LEAVE_CLASS` | verb of leaving; a *ng* phrase is the place left |
| `LENGTH` | time that says how long, and not when (*tatlong oras*, *buong araw*; #334) |
| `LEXICALIZED` | surface is a frozen / lexicalized reduplication, not productively derived (Phase 10.G) |
| `LOC_EXISTENTIAL` | locative existential reading |
| `MAGISA` | "alone" emphatic predicate |
| `MEASURE` | NP is a measure phrase |
| `MENTION` | quoted span is a metalinguistic mention (mention-vs-use distinction; pairs with `QUOTED` — Phase 10.J.post-12.6) |
| `MGA_INTERNAL` | N is marked by `mga` via the N-level rule (9.X.c11; simple-NP-rule disambiguation tag) |
| `MIRATIVE` | particle is mirative |
| `MODAL` | clause carries a modal head |
| `MODAL_STANDALONE` | modal is non-complement-taking standalone |
| `NAMAN` | non-clitic `naman` chart-symbol gate for the topic-contrast NP-attachment rule (Phase 10.K commit 2) |
| `N_CORE` | base-N marker; c-structure anti-reapply on the post-12.2 modifier rule (Phase 10.J.post-12.2) |
| `N_RC` | N is an N-level-RC head (Phase 6.G; tag for the simple-NP-rule disambiguation) |
| `NEG_TAG` | clause is a negative tag-Q |
| `ORDINAL` | NUM is ordinal (`pang-`) |
| `ORTHOGRAPHIC_TERMINATOR` | sentence-final punctuation |
| `PANG_DERIVED` | NOUN is `pang-` derived |
| `PLACE` | noun for a place or a part of one (*bukid*, *bahay*, *harap*): it can follow *taga-* and *sa may* (#334) |
| `PLURAL_MARKER` | particle is plural marker (`mga`) |
| `POLITE_MARKER` | clause-level marker on the polite-register lift (Phase 9.O.5) |
| `PREDICATIVE` | ADJ is in predicative position |
| `QUESTION` | particle is a question marker (`ba`) |
| `QUOTED` | element surfaces inside balanced quote brackets (single or double, ASCII or curly) — orthographic; pairs with `MENTION` for semantic mention-vs-use (Phase 10.J.post-12.6) |
| `RAISES` | verb of expecting or saying something of somebody, the *ang* phrase of its clause (*Inasahan ko siyang umalis*) (#332) |
| `RECP` | verb is true reciprocal `mag-...-an` voice ("do X to each other"; *distinct* from `INTERACTION` `makipag-` "engage in / interact with") |
| `REMARK` | word comments on the fact after *at* (*mabuti at umalis siya*) (#332) |
| `CONTENT` | noun that a clause can spell out (*ang balita na umalis siya*) (#332) |
| `RESULTATIVE` | ADJ is resultative |
| `OTHER_ACTOR` | someone else can act in the clause after this verb (*Pumayag siyang umalis si Juan*) (#332) |
| `CMD_ROOT` | noun whose root is also a command by itself (*uwi*, *bili*) (#332) |
| `FEELING` | adjective for what only a person or an animal feels (*gutom*, *pagod*), or verb of feeling (*matakot*) (#332) |
| `PERSON_OBJ` | verb for what is done to people (*hulihin*, *tawagin*) (#332) |
| `THING_OBJ` | verb for what isn't done to people (*kumain*, *magluto*) (#332) |
| `TRIP` | noun for a trip or what one needs for it (*biyahe*, *tiket*): a *papunta sa* phrase behind it belongs to it (#334) |
| `SAY_CLASS` | verb of saying, thinking or perceiving: takes a clause |
| `SEQUENCE` | clause is in a temporal sequence |
| `SPANISH` | NUM is a Spanish number (`singko`), which can be minutes (#319) |
| `STATIVE_PRED` | predicate is stative / non-actor-changing (Phase 9.O.3) |
| `SUBJ_GAP` | category-level marker: SUBJ-gap variant of `S_XCOMP` (Phase 11.B.1 — gap-category split; L47 RC wrap consumes `S_XCOMP[SUBJ_GAP=true]`) |
| `SYMBOLIC` | particle is symbolic (mathematical operator) |
| `UNCERTAIN` | particle carries uncertainty (`siguro`, `marahil`) |
| `UNIV` | universal Q (`bawat`, `lahat`) |
| `VAGUE` | Q is vague (`ilang`) |
| `WH` | element is wh-marked |
| `WHOLE` | NP-of-the-whole reading |

## Enum feats — preserved as strings

These feats carry one of multiple enum values and must **not** be
migrated. The migration tooling rejects shorthand `[X]` on these
feats and preserves any quoted `"YES"` occurrences as enum strings.

| feat | sample values | notes |
| --- | --- | --- |
| `INDEF` | `YES`, `NEG_INDEF` | see note A below |
| `PRED` | `EAT`, `BE-N`, `YES`, `EXIST`, …(20+) | see note B below |
| `Q_TYPE` | `YES_NO`, `WH`, `TAG` | Q-type enum. `YES_NO` is one value, not "boolean YES_NO". |
| `NUM` | `SG`, `PL`, `DU` | grammatical number |
| `CASE` | `NOM`, `GEN`, `DAT` | grammatical case |
| `ASPECT` | `PFV`, `IPFV`, `PROSP`, `IRR` | grammatical aspect |
| `MOOD` | `IND`, `IMP`, `SUB`, `SOC` | grammatical mood |
| `VOICE` | `AV`, `OV`, `DV`, `IV`, `BV`, `LV` | LFG voice / LMT applicative |
| `CARDINAL_VALUE` | `"1"` / `"2"` / ... | numeric string payload |
| `QUOT_ROLE` | `OPEN`, `CLOSE` | enum tag on quote-bracket particles (Phase 10.J.post-12.6); paired with `QUOT_TYPE` to disambiguate ASCII `'`/`"` openers vs closers |
| `QUOT_TYPE` | `SINGLE`, `DOUBLE` | enum tag on tokens / f-structures derived from a quoted span (Phase 10.J.post-12.6); orthographic only |
| `REGISTER` | `POLITE`, `COLLOQUIAL_POLITE`, `LITERARY` | register tag |

**Note A — `INDEF`:** `YES` here is a generic-indefinite *enum tag*,
not a boolean. Future refactor candidate: rename `YES` → `PLAIN` for
clarity, but out of scope for this migration.

**Note B — `PRED`:** LFG predicate names. `PRED: "YES"` on the
affirmative-answer PRONs (`oo`, `opo`, `oho`) is the literal English
predicate "yes", not a boolean.

## False positives filtered out

* `RESULT` — regex artifact; the real feat is `RESULTATIVE`.
* `WH: polysemy` — comment-word artifact; `WH` is binary.

## Migration mechanics (forward reference)

* **C3** — grammar compiler accepts `true`/`false` bool literals in
  category patterns and constraining equations. Adds the `[X]`
  shorthand for `X` in `BINARY_FEATS`; rejects shorthand on enum
  feats. Keeps `YES`/`NO` as temporary aliases.
* **C4** — `src/` analyzer/placement/pipeline switches to `True` /
  `False` Python bools.
* **C5** — `cfg/*.py` rule strings migrate (`PART[X=YES]` →
  `PART[X]`, `=c 'YES'` → `=c true`).
* **C6** — YAML data sweep (~465 occurrences). Scripted, gated by
  `BINARY_FEATS`; mismatches halt the script.
* **C7** — tests sweep (~286 occurrences). Scripted with hand
  audit.
* **C8** — `YES`/`NO` aliases removed from the compiler. Bool-only
  contract.

The machine-readable counterpart of this audit lives at
`src/tgllfg/core/feats.py`.
