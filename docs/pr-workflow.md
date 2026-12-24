<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Phase + PR workflow

- **Each phase / sub-PR merges to `main` via its own PR**, by **merge-commit,
  not squash** — sub-PR history is part of the phase narrative.
- **PR descriptions omit the "Generated with Claude Code" footer.**
- **Wave nomenclature is split**: implementation plans use `Wave A / B / C`;
  audit work uses `Wave 1 / 2 / 3`. Don't conflate in branch names.
- **Audit-before-scheduling**: sentences-closed-per-PR is the gating metric
  for construction-class sub-PRs. With 0 direct closures, the candidate goes to
  the backlog (`.claude/plans/tgllfg-out-of-scope.md` §18.1.3), not the
  current phase.
- **Anti-deferral**: close pinned variants in-PR or as a named in-Phase
  follow-on. Anything left out of scope needs a written successor item.
- **Post-PR cleanup is routine** — after a PR merges, switch to `main`, pull,
  and delete the local + remote branches without asking.
- **Commit messages**: long-body by default, including the pre-commit gate's
  "N passed in Xs" as evidence it ran clean.
