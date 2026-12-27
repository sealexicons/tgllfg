<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Shell and scratch files

- **No `$((expr))` arithmetic or `${PIPESTATUS[*]}` expansion in Bash
  one-liners** — both trip the permission prompt.
- **Write Python diagnostics to `./tmp/probe_*.py` with the Write tool**, then
  run the file with `uv run python`. No heredocs and no inline code.
- **Scratch goes in the project's gitignored `tmp/`**, not system `/tmp` (it
  survives a reboot): `tlbe/tmp/` for backend work, `tlfe/tmp/` for frontend,
  no crossover. Read / write / execute / remove there freely without asking.
