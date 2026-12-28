<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Argument frames in YAML

The files in `data/tgl/lexicon/` have the hand-written argument frames of
verbs. This document describes them. A verb without a frame for its voice
gets one made by `_synthesize_verb_entries` in `src/tgllfg/core/lexicon.py`.

The frames are part of the lexicon, so they come from the same backend as
the roots. With the `db` backend that is the table `lex_entry`
([lexicon.md](lexicon.md#argument-frames)). Other docs call them the BASE
entries, after the Python dictionary that they were in at first.

The intrinsic profiles stay in Python. They are Bresnan and Kanerva's
classifications, which aren't specific to Tagalog, and the YAML refers to
them by name.

## File layout

```text
data/tgl/lexicon/
  intransitive_av.yaml   AV entries without an object
  plain_transitive.yaml  AV and OV transitive entries
  applicative.yaml       DV and IV entries
  causative.yaml         pa- and magpa- causatives
  control.yaml           control and raising verbs
```

The loader reads the files in this order, and the frames of each file in
the order they are in. All the frames whose `morph_constraints` match an
analysis are used.

## Record schema

A YAML file is a top-level **list** of LexicalEntry records.

```yaml
- lemma: kain
  voice: AV
  pred: "EAT <SUBJ>"
  a_structure: [ACTOR]
  gf_defaults:
    ACTOR: SUBJ
  transitive: false
  intrinsic: AV_INTR_ACTOR
```

### Required fields

| field | type | notes |
| --- | --- | --- |
| `lemma` | string | The bare root (`kain`, `bili`, `sigaw`). |
| `pred` | string | LFG PRED template. `EAT <SUBJ, OBJ>`. |
| `a_structure` | list[string] | Theta-role order. `[AGENT, PATIENT]`. |
| `gf_defaults` | map[string, string] | Role → GF default. `{AGENT: SUBJ, PATIENT: OBJ}`. |

### Optional fields

| field | type | default | notes |
| --- | --- | --- | --- |
| `voice` | enum | none | `AV`, `OV`, `DV`, `IV`, `BV`, `LV`. See note D below. |
| `transitive` | bool | `true` | When `false`, `morph_constraints` omits `TR`. |
| `intrinsic` | symbolic name | none | Reference to a Python intrinsic-profile constant. |
| `intrinsic_classification` | map[role, [±r, ±o]] | empty | Inline alternative; see note A below. |
| `extra_constraints` | map[string, string] | empty | Adds keys to auto-filled `morph_constraints`; see note B below. |
| `morph_constraints` | map[string, string] | none | Full override of auto-fill; see note C below. |

**Note A — `intrinsic_classification`:** inline alternative for one-off
shapes when no named profile fits. Tuples are `["+", "+"]` (`[+r, +o]`),
`["-", "-"]`, `["~", "~"]` (`(None, None)` — unspecified). At most
one of `intrinsic` / `intrinsic_classification` may be set.

**Note B — `extra_constraints`:** mag-…-an reciprocals use
`MOOD: SOC`; pa- causatives use `CAUS: DIRECT`; applicatives use
`APPL: BEN` / `APPL: INSTR` / `APPL: REASON`. Keys override the
auto-filled defaults below.

**Note C — `morph_constraints` (full override):** when present,
replaces the auto-fill entirely — the loader emits exactly the
keys listed here (plus the `VOICE` field when `voice` is
present, which must agree). Used by BEN / INSTR / REASON
applicative entries that intentionally under-specify
`CAUS` / `TR` for a looser analyzer match, and by pseudo-verb
control entries (gusto / ayaw / kaya / …) that carry no
morphological voice. Mutually exclusive with `extra_constraints`.

**Note D — `voice` is conditionally required.** Required when
`morph_constraints` is **absent** (the auto-fill path needs it).
Optional (and often omitted) when `morph_constraints` is
**present** — pseudo-verb control entries author the morph-
constraints directly with only `CTRL_CLASS` and have no
morphological voice to declare.

### Auto-filled `morph_constraints`

Without a `morph_constraints` field, the constraints are:

* `VOICE` = the `voice` field.
* `CAUS` = `NONE` by default; overridden by `extra_constraints`.
* `APPL` = `CONVEY` if `voice == "IV"` else `NONE`; overridden by
  `extra_constraints`.
* `TR` = `"TR"` if `transitive` (the default); omitted otherwise.
* Any keys in `extra_constraints` override or extend the above.

This keeps the YAML records terse.

## Intrinsic profile references

Phase 5 §8 LMT intrinsic profiles are language-universal Bresnan–
Kanerva `[±r, ±o]` patterns. The full set lives in
`src/tgllfg/core/lexicon.py` as module-level constants. YAML records
reference them by **symbolic name** (the constant's name minus the
leading underscore):

| YAML `intrinsic` value | Python constant | Description |
| --- | --- | --- |
| `AV_TR_AGENT_PATIENT` | `_AV_TR_AGENT_PATIENT` | AV transitive: AGENT pivot, PATIENT typed OBJ. |
| `AV_TR_AGENT_THEME` | `_AV_TR_AGENT_THEME` | AV transitive: AGENT pivot, THEME typed OBJ. |
| `OV_TR_AGENT_PATIENT` | `_OV_TR_AGENT_PATIENT` | OV transitive: PATIENT pivot, AGENT typed OBJ-AGENT. |
| `OV_TR_AGENT_THEME` | `_OV_TR_AGENT_THEME` | OV transitive: THEME pivot, AGENT typed OBJ-AGENT. |
| `DV_TR_AGENT_RECIPIENT` | `_DV_TR_AGENT_RECIPIENT` | DV transitive: RECIPIENT pivot. |
| `DV_TR_AGENT_PATIENT_RECIPIENT_THREE_ARG` | same | 3-arg DV ditransitive. |
| `IV_TR_AGENT_CONVEYED` | `_IV_TR_AGENT_CONVEYED` | IV transitive: CONVEYED pivot. |
| `IV_BEN_AGENT_BENEFICIARY` | `_IV_BEN_AGENT_BENEFICIARY` | IV benefactive. |
| `IV_BEN_AGENT_PATIENT_BENEFICIARY` | same | 3-arg IV benefactive. |
| `IV_INSTR_AGENT_INSTRUMENT` | `_IV_INSTR_AGENT_INSTRUMENT` | IV instrumental. |
| `IV_INSTR_AGENT_PATIENT_INSTRUMENT` | same | 3-arg IV instrumental. |
| `IV_REASON_AGENT_REASON` | `_IV_REASON_AGENT_REASON` | IV reason / cause. |
| `IV_REASON_AGENT_PATIENT_REASON` | same | 3-arg IV reason. |
| `AV_INTR_ACTOR` | `_AV_INTR_ACTOR` | AV intransitive, ACTOR pivot. |
| `AV_INTR_AGENT` | `_AV_INTR_AGENT` | AV intransitive, AGENT pivot. |
| `AV_INTR_ACTOR_LOCATION` | `_AV_INTR_ACTOR_LOCATION` | AV motion verb with sa-LOC. |
| `OV_CAUS_DIRECT` | `_OV_CAUS_DIRECT` | pa- OV direct causative. |
| `OV_CAUS_DIRECT_THREE_ARG` | same | 3-arg pa- OV causative. |
| `DV_CAUS_DIRECT` | `_DV_CAUS_DIRECT` | pa-…-an DV causative. |
| `DV_CAUS_DIRECT_THREE_ARG` | same | 3-arg pa-DV causative. |
| `AV_CAUS_INDIRECT` | `_AV_CAUS_INDIRECT` | magpa- indirect (biclausal) causative. |
| `PSYCH_CONTROL` | `_PSYCH_CONTROL` | Psych predicate control verb. |
| `PSYCH_OBJECT` | `_PSYCH_OBJECT` | Psych predicate with a *ng* object (*Gusto ko ng isda*). |
| `PSYCH_GOAL` | `_PSYCH_GOAL` | Psych predicate with a *sa* phrase (*Gusto ko sa bahay*). |
| `INTRANS_CONTROL` | `_INTRANS_CONTROL` | Intransitive control verb. |
| `OV_TRANS_CONTROL` | `_OV_TRANS_CONTROL` | Transitive control verb (OV). |
| `DV_TRANS_CONTROL` | `_DV_TRANS_CONTROL` | Transitive control verb (DV). |

The loader looks up `intrinsic` by name in the lexicon module
(`getattr(lexicon, f"_{name}", None)`); an unknown name is a load-time
error pointing at the YAML record's file path and index.

## Worked examples

### Simple AV-intransitive + AV-transitive + OV-transitive

Three of the frames of `kain` "eat":

```yaml
- lemma: kain
  voice: AV
  pred: "EAT <SUBJ>"
  a_structure: [ACTOR]
  gf_defaults: {ACTOR: SUBJ}
  transitive: false
  intrinsic: AV_INTR_ACTOR

- lemma: kain
  voice: AV
  pred: "EAT <SUBJ, OBJ>"
  a_structure: [AGENT, PATIENT]
  gf_defaults: {AGENT: SUBJ, PATIENT: OBJ}
  intrinsic: AV_TR_AGENT_PATIENT

- lemma: kain
  voice: OV
  pred: "EAT <SUBJ, OBJ-AGENT>"
  a_structure: [AGENT, PATIENT]
  gf_defaults: {PATIENT: SUBJ, AGENT: OBJ-AGENT}
  intrinsic: OV_TR_AGENT_PATIENT
```

### mag-…-an reciprocal with extra `MOOD: SOC`

```yaml
- lemma: kain
  voice: AV
  pred: "EAT-TOGETHER <SUBJ>"
  a_structure: [ACTOR]
  gf_defaults: {ACTOR: SUBJ}
  transitive: false
  extra_constraints:
    MOOD: SOC
  intrinsic: AV_INTR_ACTOR
```

### pa- causative with explicit `CAUS: DIRECT`

```yaml
- lemma: kain
  voice: OV
  pred: "FEED <SUBJ, OBJ-CAUSER>"
  a_structure: [CAUSER, CAUSEE]
  gf_defaults: {CAUSEE: SUBJ, CAUSER: OBJ-CAUSER}
  extra_constraints:
    CAUS: DIRECT
  intrinsic: OV_CAUS_DIRECT
```

### IV benefactive with explicit `APPL: BEN`

```yaml
- lemma: bili
  voice: IV
  pred: "BUY <SUBJ, OBJ-AGENT>"
  a_structure: [AGENT, BENEFICIARY]
  gf_defaults: {BENEFICIARY: SUBJ, AGENT: OBJ-AGENT}
  extra_constraints:
    APPL: BEN
  intrinsic: IV_BEN_AGENT_BENEFICIARY
```

### Explicit `morph_constraints` override (looser match)

The BEN / INSTR / REASON applicatives have minimal `morph_constraints = {VOICE: IV, APPL: BEN}`
— deliberately under-specified so the analyzer matches any CAUS
and any TR value:

```yaml
- lemma: bili
  voice: IV
  pred: "BUY-FOR <SUBJ, OBJ-AGENT>"
  a_structure: [AGENT, BENEFICIARY]
  gf_defaults: {BENEFICIARY: SUBJ, AGENT: OBJ-AGENT}
  morph_constraints:
    APPL: BEN
  intrinsic: IV_BEN_AGENT_BENEFICIARY
```

The loader emits `{VOICE: IV, APPL: BEN}` exactly — no auto-fill.
Mutually exclusive with `extra_constraints`.

### Pseudo-verb control entry (no `voice`)

Control verbs like `gusto` "want" have no morphological voice —
they're uninflected pseudo-verbs. The YAML record omits `voice`
entirely and authors `morph_constraints` directly with only the
`CTRL_CLASS` distinguisher:

```yaml
- lemma: gusto
  pred: "WANT <SUBJ, XCOMP>"
  a_structure: [EXPERIENCER, COMPLEMENT]
  gf_defaults: {EXPERIENCER: SUBJ, COMPLEMENT: XCOMP}
  morph_constraints:
    CTRL_CLASS: PSYCH
  intrinsic: PSYCH_CONTROL
```

The loader emits exactly `{CTRL_CLASS: PSYCH}` — no auto-filled
VOICE / CAUS / APPL / TR keys, matching the analyzer's
expectation for psych pseudo-verbs.

### Inline intrinsic for a one-off shape

When no named profile fits (rare):

```yaml
- lemma: someverb
  voice: AV
  pred: "FOO <SUBJ>"
  a_structure: [EXPERIENCER]
  gf_defaults: {EXPERIENCER: SUBJ}
  transitive: false
  intrinsic_classification:
    EXPERIENCER: ["-", "-"]
```

## Loader

`load_frames` in `src/tgllfg/core/lexicon_loader.py` returns a `Frame` for
each record: the `LexicalEntry` that the parser uses, and what the YAML
says to get it. `load_lex_entries` returns only the entries, by lemma.

A record is rejected, with its file and index, if:

* a required field is missing, or a field is unknown;
* `voice` isn't one of the values above;
* it has both `intrinsic` and `intrinsic_classification`, or both
  `extra_constraints` and `morph_constraints`;
* `intrinsic` isn't the name of a profile;
* the keys of `gf_defaults` aren't exactly the roles in `a_structure`.

## Forward-looking notes

* **Per-sense feats integration.** Phase 5n.C.4 introduced
  `lemma_sense.feats` on the DB side. A future enhancement could
  let YAML records key on `(lemma, sense_index)` so that polysemous
  entries (`kuwarto` ROOM vs. FRACTION) get sense-specific lex
  entries.
* **`Particle.affix_class` (Phase 6.I)** — a parallel addition to
  the particle-side YAML schema (`data/tgl/particles.yaml`),
  outside this LexEntry schema's scope but worth recording here
  for cross-reference. Phase 6.I added an optional `affix_class:
  list[str]` field on particle records to enable productive
  paradigm dispatch (Phase 5n.C.3 Commit 5 `Pronoun.affix_class`
  precedent). Empty by default; non-empty entries match paradigm
  cells whose `base_pos` equals the particle's `pos` and whose
  `affix_class` is in the list. Used in 6.I by the `minsan` entry
  (`affix_class: [adv_redup]`) to opt into the `pa-X-X`
  ADV-FREQUENCY reduplication paradigm cell. The static
  `paminsanminsan` lex entry was removed; the productive analyzer
  output is byte-for-byte identical to the pre-removal static
  analysis. See `data/tgl/paradigms.yaml` for the `adv_redup` cell
  shape and `src/tgllfg/morph/analyzer.py:_index_particle_paradigms`
  for the dispatch.
