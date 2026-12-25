<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Build, test, lint

Run backend commands from `tlbe/` (or `uv --directory tlbe run …` from the
root), always through **uv + poe** rather than bare `pytest` / `ruff`: the poe
aliases add `-n auto`, and raw pytest is ~5× slower. Frontend npm scripts run
from `tlfe/`.

| Need                               | Command                    | Bash timeout | Notes                               |
| ---------------------------------- | -------------------------- | ------------ | ----------------------------------- |
| Pre-commit gate (lex / DB change)  | `uv run poe test-gate`     | 420000ms     | test-both + test-postgres; ~210s    |
| Pre-commit gate (other Python)     | `uv run poe test-both`     | 300000ms     | fast + slow in parallel; ~190s      |
| Iteration loop (most tests)        | `uv run poe test-fast`     | 180000ms     | ~125s                               |
| Iteration loop (`slow` only)       | `uv run poe test-slow`     | 180000ms     | ~15s                                |
| Before cutting a phase PR          | `uv run poe test-xslow`    | 600000ms     | tests > 60s each; in no other gate  |
| Postgres-backed only               | `uv run poe test-postgres` | 180000ms     | needs Docker; serial                |
| Lint + type check                  | `uv run poe check`         | 180000ms     | ruff + mypy + pyright + yamllint    |
| Perf regression gate               | `uv run poe bench`         |              | forest-size count gate              |
| Markdown lint                      | `markdownlint <files>`     |              | Homebrew binary on PATH, not npx    |

- **Docs-only diffs**: run `markdownlint` only; skip pytest and `check`.
- **Never run the corpus audit and a test suite at the same time.** Both
  `tgllfg audit baseline --run` and the `-n auto` pytest tasks use every core,
  so together they slow each other down and can cause timeouts. Run one, then
  the other.
- **Run gates in the foreground**, and capture on the first run so you never
  re-run pytest just to grep failures:
  `uv run poe test-fast 2>&1 | tee ./tmp/pytest.log | tail -200` (tee, then
  tail). The pipe hides the exit code, so judge by pytest's summary line.
