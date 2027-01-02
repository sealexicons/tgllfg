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
  the backlog (`.claude/plans/tgllfg-backlog.md` §18.1.3), not the
  current phase.
- **Anti-deferral**: close pinned variants in-PR or as a named in-Phase
  follow-on. Anything left out of scope needs a written successor item.
- **Commit messages**: long-body by default, including the pre-commit gate's
  "N passed in Xs" as evidence it ran clean.

## From issue to merge

The user stages, commits, pushes the commits and checks CI. The agent does the
rest, one issue at a time, and stops at each **Pause**.

Give every new issue its labels when creating it: one for its kind, and
`ready-for-agent` once it is fully specified (`docs/agents/triage-labels.md`).
The kinds are `bug` (something is wrong), `feature` (something new that the
project could not do before) and `enhancement` (an improvement or extension of
something that exists).

1. **When the user says to start an issue** ("Proceed" or "Continue" after the
   last pause below), create its branch from `main` and push the empty branch
   (`git push -u`) before the first edit. The branch prefix matches the kind
   label: `bugfix/`, `feature/` or `enhancement/`, then the issue number and a
   short name.
2. **Implement test-first**, then review the diff twice: against the repo's
   standards and against the issue. Fix what the reviews find, and run the
   gates (`docs/build-and-test.md`) on the final state of the files. A change
   to the grammar, lexicon or morphology also needs the steps below.
3. **Pause** with a summary and the files to stage, one per line, and say how
   many there are. If a file changes after it was staged, say which ones to
   stage again.
4. **On `/commit-message`**, write the message from what is staged, ending
   with `Closes #<n>`.
5. **Pause after the user has pushed**, until they ask for the PR crank.
   "Pushed" alone is not that request: they check CI first.
6. **On "Turn PR crank"**, do all of this in one go:
   1. Create the PR, wait for its checks, and merge it. If a check fails, stop
      and report it.
   2. Go through the acceptance criteria of each issue that the merge closed.
      Tick those that are met (`gh issue edit <n> --body-file`), each on
      evidence such as a test, a count or a doc. Leave the others open, and
      say why in a comment on the issue and in the report to the user. Then
      remove the issue's `ready-for-agent` label, if it has one
      (`gh issue edit <n> --remove-label ready-for-agent`).
   3. Switch to `main`, pull, and delete the local and remote branches.
   4. Update the plans in `.claude/plans/`.
   5. Update the Docker images and the local database if the merged change
      calls for it (last section).
7. **Pause on `main`** until the next "Proceed" or "Continue", even when the
   next issue is already agreed.

## Batches

A batch is one PR that closes several related backlog items, with one commit
for each item or for a few that share a rule. The backlog
(`.claude/plans/tgllfg-backlog.md`) lists the batches. The steps above apply,
with these differences:

1. Save the top parses of the audit sentences once, before the first commit.
2. For each commit, work test-first. If it changes a rule, regenerate
   `tlbe/docs/grammar.md` (`uv run tgllfg docs grammar`). Run
   `uv run poe check` and `test-fast`, and **pause** with the files to stage and
   their number. On `/commit-message`, write the message, ending with
   `Commit <k> of issue #<n>.` **Pause again** when the user says that it is
   committed and pushed, so that they can compact the session. Start the next
   commit on their next "Proceed" or "Continue".
3. Leave the other generated files out of these commits: the audit baseline,
   the pinned parses and the entry in `tlbe/docs/coverage.md`. If `test-fast`
   fails only because one of them is out of date, say so in the summary and the
   commit message.
4. The last commit covers the batch as a whole: compare the audit parses with
   the saved ones, review the full diff against `main` twice, fix the findings,
   refresh the generated files, and run the final gate. Its message has the
   counts, and a `Closes #<n>` line for each issue that the batch closes.
5. Then go on from step 5 above: **pause** until the user has pushed and asks
   for the PR crank.

## Changes to the grammar, lexicon or morphology

Check a point of grammar in both Schachter & Otanes 1972 and Kroeger 1991
before writing a rule or a test for it, and in Zamar 2023 for current usage. Cite
what you used, and say where they differ. The texts are in
`tlbe/data/tgl/references/` (`docs/plans-and-references.md`).

1. **Before the first edit**, save the top parses of every audit sentence to
   `tlbe/tmp/`. Save them again after the last edit and compare: explain each
   lost sentence and each changed top parse, and check that newly parsed
   sentences have the right analysis. A wrong parse is worse than none.
2. Check the pinned parses (`uv run python scripts/check_parses_unchanged.py
   --check`) and the forest sizes (`uv run tgllfg bench --check-counts`).
3. Regenerate `tlbe/docs/grammar.md` (`uv run tgllfg docs grammar`) if a rule
   changed, and refresh the audit baseline (`uv run tgllfg audit baseline
   --run --workers 10`).
4. Add an entry to `tlbe/docs/coverage.md` with the counts before and after,
   the closed sentences and the changed parses. Bring the tables at its top up
   to date, and the figures in the main `README.md`.
5. Give every gap that is found but not fixed a row in
   `.claude/plans/tgllfg-backlog.md` §18.1.3.

## Docker images and the local database

Part of every PR crank, decided from the merged diff without asking:

| Merged change                                         | Rebuild | Database changes |
| ----------------------------------------------------- | ------- | ---------------- |
| Backend code or dependencies, `Dockerfile.tlbe`       | `tlbe`  | no               |
| Lexicon YAML, seeding, database models or a migration | `tlbe`  | yes              |
| Frontend code or dependencies, `Dockerfile.tlfe`      | `tlfe`  | no               |
| Review app (`review/`)                                | none    | no               |
| Only docs, tests or plans                             | none    | no               |

The review app isn't part of the stack. If it or its questions changed, ask the
user whether to deploy it again (`review/DEPLOY.md`).

If nothing needs a rebuild, stop here. Otherwise, from the updated `main`:

1. `docker compose build <service>`.
2. If the database changes, prepare for it:
   1. `docker compose up -d --wait postgres`, and back up with `pg_dump` into
      `tlbe/tmp/`.
   2. Seeding deletes words that are no longer in the YAML, and has no preview.
      Compare the `lemma` table with the roots in the YAML first, and
      `proper_name` with `names.yaml`. If a word
      would be deleted that nobody removed on purpose, stop and ask.
3. `docker compose up -d --wait tlbe tlfe`. This always migrates and seeds. If
   the database changed, check that its lexicon equals the YAML one.
4. Try a sentence the PR fixed, and a lexicon search, on ports 8000 (`tlbe`)
   and 8080 (`tlfe`).
5. `docker compose down`, without `-v`, so that the database volume is kept.
