<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# tgllfg — Claude Code project notes

Prototype LFG parser for Tagalog, in a `tlbe/` (backend) + `tlfe/` (frontend)
monorepo. Python ≥ 3.14, **uv-managed env + poe task runner** (hatchling stays
the build backend), pytest-xdist, optional Postgres testcontainer. Dual-licensed
MIT OR Apache-2.0. **Phase 13 — REST API + local dev stack** is complete
(async FastAPI under `tlbe/src/tgllfg/api/` — `/api/v1` routes, committed
`openapi.json` contract, env-gated OTel + Keycloak auth; `tgllfg serve` /
`openapi` / `bench`; two Dockerfiles + a top-level `compose.yaml` with
`auth` / `observability` profiles). **Phase 14 — the `tlfe` web inspector** is complete (Vite + React 19 + TS +
Tailwind + Radix; a TanStack-Query + axios data layer over the
`@hey-api/openapi-ts`-generated client; the c-structure tree and f-structure
AVM cross-highlighted by the φ correspondence the `/parse` endpoint returns,
plus a-structure / diagnostics / JSON views; served behind non-root nginx via
`Dockerfile.tlfe`). **Phase 15 — production deployment** (prod compose,
helm/k8s, arm64 image, redis-backed grammar cache) is the next effort.

This file is the load-on-every-session brief for working in this repo. Personal
preferences live in auto-memory; this file is project-wide.

## Build, test, lint

**All commands run from `tlbe/`** (the backend root) through **uv + poe** —
never invoke `pytest` or `ruff` directly. The poe aliases pass `-n auto` for
xdist parallelism; raw pytest is single-threaded and ~5× slower. One-time
setup: `uv sync` (creates `tlbe/.venv` from `uv.lock`). From the repo root,
prefix with `uv --directory tlbe run …` instead of `cd tlbe`.

| Need                                | Command (from `tlbe/`)     | Notes                                       |
| ----------------------------------- | -------------------------- | ------------------------------------------- |
| Pre-commit gate (Python changes)    | `uv run poe test-gate`     | test-both, then test-postgres (serial)      |
| Gate core (no DB / lex change)      | `uv run poe test-both`     | T1 + T2 in parallel; ~190s wall             |
| Iteration loop (most tests)         | `uv run poe test-fast`     | excludes `slow`, `xslow`, `postgres`; ~125s |
| Iteration loop (T2 / slow only)     | `uv run poe test-slow`     | `slow` marker only; ~15s                    |
| Combinatorial regression check      | `uv run poe test-xslow`    | on-demand only; ~300s for one test          |
| Postgres-backed only                | `uv run poe test-postgres` | needs Docker; serial (no `-n auto`)         |
| Lint + type check                   | `uv run poe check`         | ruff + mypy + pyright + yamllint            |
| Perf regression gate                | `uv run poe bench`         | forest-size count gate (+ soft time warn)   |
| Markdown lint (docs / `README.md`)  | `markdownlint <files>`     | `/opt/homebrew/bin/markdownlint`, not npx   |

Any task also runs without poe — `uv run pytest -m '…' -n auto`,
`uv run ruff check .` — poe just names the composite gates (`test-gate`,
`test-both`, `check`). hatchling remains the build backend (`uv build`).

The `xslow` bucket is reserved for tests whose single-test call duration
exceeds 60s (currently one: the R&G combined-essay parse, which scales
roughly cubically with rule count due to attachment ambiguity). It's
excluded from `test-fast` / `test-slow` / `test-both` and only runs via
`test-xslow`. Run it before cutting a phase PR; for per-commit iteration
the standard gates are enough.

Bash timeouts: 180000ms is enough for `test-fast` / `test-slow` /
`test-postgres` / `check`; 300000ms for `test-both` (typical wall ~190s
on the uv env) and 420000ms for `test-gate` (test-both + the serial
postgres leg, ~210s wall); bump to 600000ms for `test-xslow`. Don't pad
to the ceiling for the standard gates.

Capture-first idiom for failing runs:
`uv run poe test-fast 2>&1 | tee ./tmp/pytest.log | tail -200`. Tee then tail —
never the reverse, or you lose the full log.

Docs-only diffs: skip pytest and `uv run poe check`; run `markdownlint` only.
The repo has `.markdownlint.json` (line length 120, fenced code blocks,
sibling-only duplicate headings).

## Directory map

```text
tlbe/             Tagalog LFG BackEnd — the parser + `tgllfg` CLI
  pyproject.toml  uv + poe config; hatchling build backend
  uv.lock         locked deps (run `uv sync`)
  alembic/ alembic.ini   Postgres migrations
  src/tgllfg/
    cfg/          c-structure CFG modules, split by area
                  (clause / nominal / coordination / subordination / clitic /
                  control / discourse / extraction / negation; grammar.py is
                  the entry point, compile.py is the rule compiler)
    core/         pipeline.py (parse_text), feats.py (BINARY_FEATS registry),
                  lexicon loaders, common.py utilities
    lex/          Postgres-backed lex models, repo, loader, alembic seed
    morph/        morphological analyzer (paradigms, affix indexing)
    parse/        chart parser
    fstruct/      f-structure + unifier (atomic-unify primitive, FU evaluator)
    lmt/          Lexical Mapping Theory (post-parse validation, PRED pruning)
    audit/        corpus-audit run / diff / baseline (Phase 12.F; backs
                  the `tgllfg audit` CLI + the `scripts/audit_corpus.py` shim)
    api/          async FastAPI service (Phase 13): app factory + lifespan,
                  /api/v1 routes (parse / lex / audit), deps (DI), settings,
                  auth (Keycloak JWT verify), telemetry (OTel), openapi gen
    bench/        parser perf benchmark (Phase 13.J): fixed inputs + baseline
                  + deterministic forest-size regression gate (`tgllfg bench`)
    clitics/ text/ renderers/ cli/ examples/
  data/tgl/       YAML lexicon: nouns / verbs / adjectives / numerals /
                  particles / pronouns / clitics / paradigms / affixes /
                  adj_paradigms / sandhi / voice_aliases; lexicon/ subdir for
                  per-entry files; exemplars/ tracked (Phase 12.F — fair use,
                  cited); references/ gitignored (licensed PDFs)
  docs/           architecture (pipeline + topology), grammar (generated rule
                  reference), analysis-choices, diagnostics, definitions,
                  lexicon, lmt, coverage (naturalistic-tier audit history),
                  feats-binary-audit, lex-yaml-schema, fu-evaluation,
                  refactor-grammar-and-roots, root-yaml-metadata
  tests/tgllfg/   Per-feature test modules; share fixtures from conftest.py
  scripts/        harvest_exemplars.py, audit_corpus.py, audit_diff.py,
                  generate_coverage_corpus.py, check_parses_unchanged.py

tlfe/             Tagalog LFG FrontEnd — web inspector (Phase 12.D scaffold;
                  built out Phase 14). Vite 8 + React 19 + TS + Tailwind 4 +
                  Radix; npm scripts run from tlfe/ (lint / typecheck / build /
                  test — see tlfe/README.md)
    package.json  npm config; eslint.config.js / vite.config.ts /
                  tsconfig*.json / .prettierrc.json alongside
    src/          main.tsx + App.tsx (inspector shell) + views/ (c-/f-/cf-/
                  a-structure, diagnostics, JSON) + api/ (TanStack-Query
                  hooks over the generated api/client/) + index.css
                  (Tailwind); Vitest specs sit beside each module
                  (*.test.tsx), shared setup in test/setup.ts

(top level)       Dev stack (Phase 13.G/H/I): Dockerfile.tlbe /
                  Dockerfile.tlfe, compose.yaml (profiles: default / auth /
                  observability), deploy/ (keycloak realm, postgres init,
                  alloy + LGTM configs), .env.template, openapi.json
                  (committed API contract), docs/agents/ (config for the
                  mattpocock-skills engineering skills). Plus .claude/ (this
                  CLAUDE.md + plans), README.md (monorepo), LICENSE-MIT, LICENSE-APACHE,
                  .markdownlint.json, .gitignore (cross-cutting; Python
                  ignores in tlbe/.gitignore, JS in tlfe/.gitignore). Scratch
                  is per-tree, no crossover: tlbe/tmp/ for backend (Python)
                  work, tlfe/tmp/ for frontend; the bare tmp/ pattern ignores
                  any at any depth.
```

## Plans and references

- **Plans live in `.claude/plans/`** (gitignored — personal working notes, not
  project artifacts). Root: `tgllfg-evolution.md`. Per-phase plans-of-record:
  `tgllfg-phase-<n>.md`. Cross-cutting: `tgllfg-roadmap.md`,
  `tgllfg-completed.md`, `tgllfg-out-of-scope.md`,
  `tgllfg-testing-and-risks.md`, `tgllfg-harvest-audit.md`.
- **Tagalog reference works live in `tlbe/data/tgl/references/`** (gitignored
  — licensed PDFs). Hand-transcribed excerpts at
  `tlbe/data/tgl/references/transcriptions/` — cite preferentially over OCR.
- **Audit harvest output**: `tlbe/data/tgl/exemplars/` — tracked as of
  Phase 12.F (fair use + per-exemplar citation); the source corpus ships
  with the repo (derived `*-parse-results.jsonl` stay gitignored).
  Generated by `scripts/harvest_exemplars.py`; audited by `tgllfg audit`.

## Coding conventions

- **SPDX header on every new tracked source file.** Every git-tracked
  `*.{css,html,ini,js,jsx,md,py,toml,ts,tsx,yaml,yml}` file carries the
  two-line header `Copyright (c) 2025-2026 G & R Associates LLC` /
  `SPDX-License-Identifier: MIT OR Apache-2.0` at the top. Comment
  syntax: `#` for `.py / .toml / .yaml / .ini`; `//` for
  `.js / .jsx / .ts / .tsx`; `/* … */` for `.css`; `<!-- … -->` for
  `.md / .html`. Shebangs on `scripts/*.py` stay on line 1; the header
  follows immediately after. JSON config (`tlfe/package.json`,
  `tsconfig*.json`, `.prettierrc.json`) is exempt — JSON has no comment
  syntax, so `tlfe/package.json`'s `license` field carries the SPDX
  expression instead. Empty `__init__.py` files (no exports)
  stay empty — the header convention applies only to files with
  content. The corpus generator
  (`scripts/generate_coverage_corpus.py`) emits the header on
  regeneration so `tests/tgllfg/data/coverage_corpus.yaml` stays
  headed after re-running.
- **No `from __future__ import annotations`.** Python ≥ 3.14 ships
  PEP 649 lazy annotations as the default; the future import is
  redundant and removed across the tree.
- **`__init__.py` for exports only.** Module code goes in `module/common.py` or
  `module/utils.py` and is re-exported from `__init__.py`. Don't accumulate
  logic in `__init__.py`.
- **Binary feats must be registered.** Atoms used in `[X=true]` category
  patterns must first appear in `BINARY_FEATS` in
  `src/tgllfg/core/feats.py`. Failing to register surfaces as a `ValueError`
  at compile time. Add a glossary entry in `docs/definitions.md` — the
  **source of truth** for feat definitions (the
  `test_every_binary_feat_documented` gate fails if a binary feat is
  undocumented there) — and update `docs/feats-binary-audit.md` (the
  binary-vs-enum classification, which links back to definitions.md) and
  the count in `tests/tgllfg/test_phase5n_c4_feats_audit.py` whenever the
  set changes.
- **Terse feature names.** Use compact atoms like `NEG_SCOPE`, not
  `POLARITY-WIDE-SCOPE`. Underscore-separated, ≤ 2 segments, terse values.
- **Orthographic variants point at a canonical lemma** via the `LEMMA`
  feature — don't duplicate `LexicalEntries`.
- **No half-finished implementations.** Don't introduce abstractions for
  hypothetical future requirements. Don't add backwards-compatibility shims
  for code that hasn't shipped yet.

## Phase + PR workflow

- **Each phase / sub-PR merges to `main` via its own PR.** Default is
  **merge-commit, not squash** — sub-PR history is part of the phase
  narrative.
- **PR descriptions omit the "Generated with Claude Code" footer.**
- **Wave nomenclature is split**: implementation plan uses `Wave A / B / C /
  …` (alphabetic). Audit work uses `Wave 1 / 2 / 3` (numeric). Don't conflate
  in branch names.
- **Audit-before-scheduling**: sentences-closed-per-PR is the gating metric
  for construction-class sub-PRs. If the audit shows 0 direct closures, the
  candidate goes to the backlog (`.claude/plans/tgllfg-out-of-scope.md`
  §18.1.3), not the current phase.
- **Anti-deferral**: close pinned variants in-PR or as a named in-Phase
  follow-on. Don't quietly leave variants out of scope without a written
  successor item.
- **Post-PR cleanup is routine** — after a PR merges, switch to `main`, pull,
  and delete the local + remote branches without asking.
- **Commit messages**: long-body by default, with the pre-commit gate's
  "N passed in Xs" timing included as evidence it ran clean — `test-both`,
  or `test-gate` (test-both + test-postgres) when the change touches the
  lex / DB slice.

## Process gotchas to avoid

- **Don't background `uv run poe test-*` / `uv run poe check`** — they're
  foreground gate commands. Tail-piping them hides the exit code.
- **No `$((expr))` arithmetic or `${PIPESTATUS[*]}` expansion in Bash
  one-liners** — both trip the permission prompt. pytest already prints its
  duration; trust the summary line.
- **No heredoc-wrapped `uv run` / `poe` invocations** — write Python
  diagnostics to a `./tmp/probe_*.py` scratch file or use
  `uv run python -c "…"`.
- **Pipe pytest output into `grep` / `tee` on the first run** — never re-run
  pytest just to grep the failure list.
- **`./tmp` ops are pre-authorized.** Read / write / execute / remove
  `./tmp/*` files freely (probes, logs, head/tail/cat/grep) without asking.
  Use the project-local `./tmp/` (gitignored) for scratch, not system `/tmp`:
  it survives a macOS reboot and stays portable across machines.

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues for `sealexicons/tgllfg` (via `gh`).
See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage roles, each label named for its role
(`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`,
`wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one root `GLOSSARY.md` + `docs/adr/`, created lazily; the
f-structure feat glossary stays in `tlbe/docs/definitions.md`. See
`docs/agents/domain.md`.

## Where to find context this file doesn't cover

- Architecture overview (pipeline layers + monorepo topology) →
  `tlbe/docs/architecture.md`; the generated c-structure rule reference →
  `tlbe/docs/grammar.md` (kept in sync by `test_grammar_doc_sync`)
- Linguistic decisions and analyses → `tlbe/docs/analysis-choices.md` and
  `tlbe/docs/diagnostics.md`
- Coverage history (curated + naturalistic-tier audit roll-up) →
  `tlbe/docs/coverage.md` (audit snapshots were consolidated 2026-05-22;
  prior `docs/coverage-audit-*.md` files retired into the
  Phase 9 — Naturalistic-tier audit closures section)
- f-structure feat inventory → `tlbe/docs/feats-binary-audit.md`
- REST API + local dev stack (routes / OpenAPI / OTel / Keycloak / compose
  profiles / Dockerfiles / perf bench) → `tlbe/docs/architecture.md`
  (§ REST API + dev stack) + the top-level `compose.yaml` and `README.md`
- Current plan-of-record → `.claude/plans/tgllfg-phase-15.md` (production
  deployment); Phase 14 (web inspector) is complete in
  `tgllfg-phase-14.md`, Phase 13 (REST API + dev stack) in
  `tgllfg-phase-13.md`
- The big picture / phase roadmap → `.claude/plans/tgllfg-evolution.md` +
  `tgllfg-roadmap.md`
- License: dual MIT OR Apache-2.0 — see `LICENSE-MIT` and `LICENSE-APACHE`
  (top level + `tlbe/` for the package); the SPDX expression appears in
  `tlbe/pyproject.toml` and every source file's header.
