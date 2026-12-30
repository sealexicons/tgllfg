<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Plans and references

- **Plans** (`.claude/plans/`) are personal working notes, not project
  artifacts. Root: `tgllfg-evolution.md`, with `tgllfg-roadmap.md`; per-phase
  plans-of-record: `tgllfg-phase-<n>.md`. No phase is currently open; Phase 100
  (production deployment, `tgllfg-phase-100.md`) is future work.
- **Tagalog reference works** (`tlbe/data/tgl/references/`) are licensed PDFs.
  Cite the hand-transcribed excerpts in `transcriptions/` in preference to OCR.
  `kaikki/` has the Tagalog part of Wiktionary as data
  (<https://kaikki.org/dictionary/Tagalog/>), for meanings and current spellings.
- **Audit corpus** (`tlbe/data/tgl/exemplars/`) is tracked under fair use, so
  every exemplar needs a citation; derived `*-parse-results.jsonl` stay
  gitignored. Audit with `tgllfg audit`.
  - Don't edit a `wave*.jsonl` file by hand: the next harvest
    (`scripts/harvest_exemplars.py extract`) would undo it. Record the
    correction in `proofreading.jsonl`, whose fields are explained in that
    script, and harvest again.
  - A doubtful reading gets a `curate` mark there. `tgllfg audit curating`
    lists these.
- **Judged sample** (`tlbe/data/tgl/correctness/`): correct readings of audit sentences.
  Read `tlbe/docs/measuring-correctness.md` before changing one. `tgllfg audit correctness`
  prints the figures.
- **Unseen sentences** (`unseen*.jsonl` in the same folder) measure how the parser does on new text.
  Don't open or search these files, don't parse one of the sentences by itself, and don't fix a gap
  because of one. Leave them out when you search Tatoeba or Global Voices for examples.
  `tgllfg audit unseen` prints counts only.
- **Architecture decisions** → `docs/adr/` (index: `docs/adr/README.md`). Read the
  relevant one before changing a design; add an ADR when you make such a decision.
- **Linguistic decisions** → `tlbe/docs/analysis-choices.md` and
  `diagnostics.md`; **audit coverage history** → `tlbe/docs/coverage.md`;
  **pipeline, REST API and dev stack** → `tlbe/docs/architecture.md`.
- `tlbe/docs/grammar.md` is generated; `test_grammar_doc_sync` keeps it in sync.
