<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Source tree (abridged)

```text
tlbe/
  src/tgllfg/
    cfg/          c-structure rules by area; grammar.py = entry, compile.py = rule compiler
    core/         pipeline.py (parse_text), feats.py (BINARY_FEATS), lexicon loaders
    lex/          Postgres-backed lexicon
    morph/        morphological analyzer
    parse/        chart parser
    fstruct/      f-structure, unifier, functional uncertainty
    lmt/          Lexical Mapping Theory
    clitics/      clitic placement
    audit/ bench/ corpus audit; perf benchmark
    api/ cli/     FastAPI service; `tgllfg` CLI
  data/tgl/       YAML lexicon; exemplars/ (audit corpus); correctness/ (judged and unseen sentences);
                  references/ (gitignored)
  docs/           architecture, grammar, linguistic analyses, feat definitions
  tests/tgllfg/   per-feature test modules
  scripts/        audit, harvest and corpus-generation scripts
tlfe/src/         views/ (c-/f-/a-structure …), api/ (hooks over generated client/)
review/           app in which fluent speakers check the readings; a uv project of its own
  src/tgllfg_review/  web.py (pages), store.py (the only database code), cli.py (`tgllfg-review`)
  Dockerfile, DEPLOY.md  its image, and how to run it on Google Cloud
docs/             project instructions indexed by .claude/CLAUDE.md; adr/ (decisions); agents/ (skill config)
deploy/           config for the compose.yaml dev stack
openapi.json      committed API contract
.claude/plans/    plans (gitignored)
```
