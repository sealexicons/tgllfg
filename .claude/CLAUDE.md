<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# tgllfg

Prototype LFG parser for Tagalog: `tlbe/` (Python backend + `tgllfg` CLI) and
`tlfe/` (React web inspector).

## Project docs

These docs hold binding project instructions, not background. Read the
matching one **before** acting (paths are from the repo root):

- `docs/shell-and-scratch.md` — before the first Bash command or scratch file
  of a session.
- `docs/build-and-test.md` — before running any test, lint, type check or
  bench: `uv run poe` gates, Bash timeouts, docs-only rule.
- `docs/coding-conventions.md` — before creating or editing any tracked file:
  SPDX headers, `__init__.py`, feature names, `BINARY_FEATS`, `LEMMA` variants.
- `docs/pr-workflow.md` — before starting an issue, branching, writing a commit
  message, turning the PR crank (which includes Docker and the local database),
  or scheduling a construction sub-PR.
- `docs/source-tree.md` — when locating code: abridged directory map.
- `docs/plans-and-references.md` — when looking for a phase plan, Tagalog
  reference work, audit corpus, or architecture / linguistic-analysis doc.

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
