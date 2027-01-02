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
| Final gate before a commit         | `uv run poe test-gate`     | 180000ms     | test-both + test-postgres; ~65s     |
| All tests except the database ones | `uv run poe test-both`     | 180000ms     | fast + slow in parallel; ~40s       |
| Iteration loop (most tests)        | `uv run poe test-fast`     | 180000ms     | ~35s                                |
| Iteration loop (`slow` only)       | `uv run poe test-slow`     | 180000ms     | ~15s                                |
| Before cutting a phase PR          | `uv run poe test-xslow`    | 600000ms     | tests > 60s each; in no other gate  |
| Postgres-backed only               | `uv run poe test-postgres` | 180000ms     | needs Docker; 4 workers; ~20s       |
| Lint + type check                  | `uv run poe check`         | 180000ms     | ruff + mypy + pyright + yamllint    |
| Perf regression gate               | `uv run poe bench`         |              | forest-size count gate              |
| Markdown lint                      | `markdownlint <files>`     |              | Homebrew binary on PATH, not npx    |

The review app in `review/` has tasks of its own, run with `uv --directory review
run poe <task>`: `check`, `test` (~1s) and `test-firestore` (needs Docker; ~20s, but
the first run downloads an image of 1.5 GB). The last one also builds the app's own
image and tries it. Run all three for a change there. The gates of `tlbe/` don't cover
it, and it doesn't need them.

- **The final gate is always `test-gate`** for a change to Python or to the
  lexicon data, because it also checks that the database lexicon equals the
  YAML one. It needs Docker. If Docker isn't running, start it; `test-both`
  alone is not the final gate.
- **Docs-only diffs**: run `markdownlint` only; skip pytest and `check`.
  If a Tagalog example was added or changed, also run `uv run poe test-fast
  tests/tgllfg/test_readme_example.py tests/tgllfg/test_audit_unseen.py`.
- **Never run the corpus audit and a test suite at the same time.** Both
  `tgllfg audit baseline --run` and the `-n auto` pytest tasks use every core,
  so together they slow each other down and can cause timeouts. Run one, then
  the other.
- **Run gates in the foreground**, and capture on the first run so you never
  re-run pytest just to grep failures:
  `uv run poe test-fast 2>&1 | tee ./tmp/pytest.log | tail -200` (tee, then
  tail). The pipe hides the exit code, so judge by pytest's summary line.
- **Tests share one YAML lexicon** in each test process
  (`tlbe/tests/tgllfg/conftest.py`), because loading it takes about half a
  second. A test that changes the lexicon or its analyzer must work on a
  `copy.deepcopy`; otherwise the run ends with an error.
