<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Lexicon (Phase 3)

The Phase 3 lexicon is a Postgres 17 database authored from two
sources:

- **Project-owned YAML** under `data/tgl/`: roots, names, sources, paradigms,
  particles, pronouns, sandhi rules, affix inventory, argument frames,
  clitic priorities, multiword expressions. Loaded into the DB by
  `tgllfg lex seed`. The YAML is the source of truth for
  these tables; re-seeding overwrites them, and deletes the lemmas
  that are no longer in the YAML.
- **External CSV imports** with citation tracking, e.g. public-domain
  wordlists or OCR'd dictionaries. Loaded by `tgllfg lex import`,
  attributed to a `source` row. Idempotent UPSERT on
  `(language_id, citation_form, pos)`. Imported lemmas have an
  `import_source_id`, and seeding never deletes them. While the YAML has
  the same word, the parser uses the YAML entry.

## Components

<!-- markdownlint-disable MD013 -->
| Module | Purpose |
| --------------------------- | ------------------------------------------------------------------ |
| `alembic/` | Schema migrations. Migration 0001 is the §6.2 baseline; 0002 adds `paradigm_cell` and `lemma.transitivity` / `lemma.affix_class`; 0004 adds `lemma_sense`; 0008 adds the fields that seeding used to drop; 0009 adds `proper_name`; 0010 adds the lookup tables and the synonyms, and keeps the order of features; 0011 fills in `lex_entry` and adds `clitic_priority` and `multiword_expression`; 0012 adds lookup tables for the other values that repeat, moves the morphology of a root from `lemma` to `lemma_sense`, and keeps the order of sources and voice aliases. |
| `src/tgllfg/lex/models.py` | SQLAlchemy 2.x ORM mirroring the migrations. |
| `src/tgllfg/lex/cache.py` | Frozen-dataclass `LexCache` + `build_cache(session)`. Parser-facing, no SQLAlchemy types leak. |
| `src/tgllfg/lex/repo.py` | `AsyncLexRepository` for ad-hoc reads. |
| `src/tgllfg/lex/seed.py` | YAML → DB upsert (whole-tree, idempotent). |
| `src/tgllfg/lex/import_csv.py` | CSV → DB import with `source` attribution. |
| `src/tgllfg/lex/adapter.py` | `cache_to_morph_data(cache)` → parser-shape `MorphData`. |
| `src/tgllfg/lex/loader.py` | `resolve_morph_data()` backend switch + data-version gate. |
| `src/tgllfg/cli.py` | `tgllfg` CLI entry point. |
<!-- markdownlint-enable MD013 -->

## CLI

```sh
# Apply pending migrations.
tgllfg lex migrate --database-url postgresql://user:pw@host/tgl

# Load the project YAML seed (idempotent).
tgllfg lex seed

# Import an external CSV with explicit source.
tgllfg lex import \
    --source-short-name Kaufman1939 \
    --source-full-citation "Kaufman 1939, Visayan-English Dictionary" \
    /path/to/lemmas.csv
```

`DATABASE_URL` is read from the environment when `--database-url` is
omitted. CSV format for `lex import`:

```csv
citation_form,pos,gloss,transitivity,affix_class
halimbawa,NOUN,example,,
linis,VERB,clean,TR,mag;maka
```

`affix_class` is a semicolon-delimited list. `transitivity`, `gloss`, and
`affix_class` may be empty. Importing a word again replaces all three.

## Test harness

Lexicon tests run against a real Postgres 17 instance, started on demand
by [`testcontainers-python`][tc] from the `postgres:17-alpine` Docker image.
Async tests use SQLAlchemy 2.x's `asyncio` extension (`asyncpg` driver).
Per-test isolation is provided by a transactional fixture (`pg_session`)
that wraps each test in a transaction and rolls back on exit — schema
creation amortizes across the session.

[tc]: https://testcontainers-python.readthedocs.io/

### Why testcontainers (not `pytest-postgresql`)

The plan §6.5 lists both options. We chose `testcontainers` because:

- The user already runs Docker Desktop, so there is no extra system
  dependency on `pg_ctl` or a host Postgres install.
- The same image (`postgres:17-alpine`) runs in CI, in dev, and in tests — no
  drift between a host-installed Postgres and the deployment image.
- Extension availability (`pg_trgm`, `pgcrypto`) is determined by the
  image rather than the host package set, eliminating a class of
  "works-on-my-machine" failures.

### Marker

All Postgres-backed tests are marked `@pytest.mark.postgres`. To skip
them locally when Docker isn't running:

```sh
pytest -m "not postgres"
```

## Backend selection

The parser picks its lexicon backend from `TGLLFG_LEX_BACKEND`:

| Backend | Source | Default? |
| ------------------ | ----------------------------------------- | ---------- |
| `yaml` (default) | `data/tgl/**/*.yaml` | yes |
| `db` | Postgres at `DATABASE_URL` | no |

`Analyzer.from_default()` honors this. The demo and offline contexts
keep working without any database (`TGLLFG_LEX_BACKEND` unset →
`yaml`). When `TGLLFG_LEX_BACKEND=db`, `DATABASE_URL` is required.

### Both backends give the same lexicon

A freshly seeded database gives the same entries as the YAML, in the
same order, and so the same words with the same analyses. The keys of
the features are in the same order too, because the parser builds
equations in that order. That is why features and argument frames are
stored as `json`, not as `jsonb`, which reorders keys.
`uv run poe test-gate`, the final gate before a commit, always runs the two
tests that compare them:

- `test_lex_adapter.py` compares what the parser gets from each backend.
- `test_lex_parity.py` compares every key of every entry in every YAML file
  with the tables, order included, also those that the parser doesn't use,
  such as `sources.yaml`. It fails on a file or a key that it doesn't know.

With `db`, the parser reads no YAML at all.

A new field on a root, name, cell, particle, pronoun, clitic priority or
multiword expression (`morph/paradigms.py`), or on an argument frame
(`core/common.py`), needs a column (`lex/models.py` and a migration), a
value in `lex/seed.py`, and a line in `lex/cache.py` and
`lex/adapter.py`. It also needs a column in the query for its file in
`test_lex_parity.py`. Once an entry in the YAML uses the field, both tests
fail until it has them, even if the analyzer doesn't use it. A new file
needs a table and a query.

### Values that repeat

These fields have few different values. Each has a lookup table, and rows
refer to it by ID:

| Field in the YAML | Lookup table | Referred to by |
| --- | --- | --- |
| `source` | `source` | `lemma_sense.source_id`, `proper_name.source_id` |
| `loan` | `loan` | `lemma_sense.loan_id`, `multiword_expression.loan_id` |
| `subclass` | `subclass` | `lemma_sense_subclass`, one row for each item, in order |
| `kind` of a name | `name_kind` | `proper_name.kind_id` |
| `gender` of a name | `gender` | `proper_name.gender_id` |
| `intrinsic` of an argument frame | `intrinsic_profile` | `lex_entry.intrinsic_profile_id` |
| `pos`, `base_pos` | `part_of_speech` | `pos_id` of `lemma`, `particle`, `multiword_expression` and `paradigm_cell`, |
| | | `paradigm_cell.base_pos_id` |
| `voice` | `voice` | `voice_id` of `paradigm_cell`, `lex_entry` and `voice_alias` |
| `aspect` | `aspect` | `paradigm_cell.aspect_id` |
| `mood` | `mood` | `paradigm_cell.mood_id` |
| `transitivity` | `transitivity` | `transitivity_id` of `lemma_sense`, `lemma` and `paradigm_cell` |
| `affix_class` of a cell | `affix_class` | `paradigm_cell.affix_class_id` |
| `affix_class` of a word | `affix_class` | `lemma_sense_affix_class`, `lemma_affix_class`, |
| | | `particle_affix_class` and `pronoun_affix_class`, one row for each item, in order |
| `sandhi_flags` | `sandhi_flag` | `lemma_sense_sandhi_flag`, one row for each item, in order |
| `clitic_class` | `clitic_class` | `particle.clitic_class_id` |

Everything that the YAML says about a root is on `lemma_sense`, not on
`lemma`, because a word can have several entries, each with its own gloss,
source and morphology. *Dilig* is one entry that is transitive and one that
isn't.

Apart from the citation form and the part of speech, `lemma` has only what
`tgllfg lex import` was given: `gloss`, `transitivity_id`,
`import_source_id` and the rows of `lemma_affix_class`. They are empty for a
word that wasn't imported. The parser uses them only if the word has no
senses.

The `synonyms` of a root work in the same way, but refer to words:
`lemma_sense_synonym` has one row for each synonym, in order, with the ID
of its `lemma`. The loader therefore rejects a synonym that isn't a root
with the same part of speech.

Seeding adds every source in `sources.yaml`, with its place in the file
as `ordering`. That is `NULL` for a source that only an import gave, or that
left the file. Seeding also adds the values that the YAML uses of the other
fields. An import can add a part of speech, a transitivity and affix classes.

### Argument frames

`lex_entry` has one row for each frame in `data/tgl/lexicon/`
([lex-yaml-schema.md](lex-yaml-schema.md)). A row refers to the word that
the frame is for:

- A frame with a voice is for a verb root, so it refers to a
  `lemma_sense`. If the root has several, it is the one with the
  `CTRL_CLASS` of the frame, or else the first.
- A frame without a voice is for a verb in `particles.yaml`, so it refers
  to a `particle` that has the features the frame asks for. *Gusto* "want"
  is one, although there is also a verb root *gusto* "come to like".

Seeding fails if there is no such word. The parser doesn't use the choice
of sense: it looks frames up by lemma and features.

`morph_constraints` has all the constraints. `extra_constraints` has only
those that the YAML adds to the automatic ones, or `NULL` if the YAML
gives them all. `intrinsic_profile` has the values of a profile as well as
its name. A frame that lists its own values has them in
`lex_entry.intrinsic_classification`.

### Order of clitics

`clitic_priority` has one row for each entry in `clitics.yaml`. Of several
clitics, the one with the lowest `priority` comes first, and one that isn't
listed comes last. Spellings of the same word share a priority (*niya* and
*nya*). `ordering` is only the place in the file. The loader rejects a
clitic that is listed twice, and one with a capital.

### Multiword expressions

`multiword_expression` has one row for each entry in `mwe.yaml`: several
words that the parser reads as one, such as *ice cream*. An expression can
be listed once for each part of speech. The words in `surface` are
separated as the tokenizer separates them, so there is an entry `eh , di`.

## Data-version compatibility

`tgllfg lex seed` writes a `data_version` row into `lex_metadata`. At
parser startup the DB-backed loader checks this against
`MIN_COMPATIBLE_DATA_VERSION` (defined in `src/tgllfg/lex/loader.py`).
If the DB's version is older than the parser requires, the loader
raises `IncompatibleDataVersionError` with a recovery hint
(run `tgllfg lex migrate` and `tgllfg lex seed`). The check fires only on the `db`
backend; the YAML path has no version concept.

When introducing a breaking change to the seed shape:

1. Bump `DATA_VERSION` in `src/tgllfg/lex/seed.py`.
2. Bump `MIN_COMPATIBLE_DATA_VERSION` in `src/tgllfg/lex/loader.py`
   to match.
3. Run `tgllfg lex migrate` and `tgllfg lex seed` to update existing
   databases.

## Names of people and places

Proper names are in a file of their own, `names.yaml`, and in the table
`proper_name`, apart from the nouns. The loader rejects a name in
`nouns.yaml`. Most names need no entry
([ADR-0029](../../docs/adr/0029-guess-names-from-capitals.md)).

| Field | Values |
| --- | --- |
| `name` | With its capital: `Juan` |
| `kind` | `PERSON`, `SURNAME` or `PLACE` |
| `gender` | `MALE` or `FEMALE` (optional) |
| `gloss` | If it isn't the name itself: *Manila* for *Maynila* (optional) |
| `source` | As for roots (optional) |

The parser treats a name as a noun, and so does the search
(`/api/v1/lex/search`), which looks in both tables. The search shows every
entry of a word: *pilit* has one match for "force, compel" and one for
"insist", with the same `id`.

## Adding a lemma end-to-end

The path you take depends on whether the lemma is project-owned (the
team is the authority for the data) or externally sourced (citations
matter).

**Project-owned (the common case):** add to the YAML, re-seed.

```yaml
# data/tgl/verbs.yaml
- citation: linis
  pos: VERB
  gloss: clean
  transitivity: TR
  affix_class: [mag, maka]
```

```sh
tgllfg lex seed
```

**Externally sourced (with citation):** drop a CSV, run import.

```sh
echo 'citation_form,pos,gloss,transitivity,affix_class
linis,VERB,clean,TR,mag;maka' > /tmp/external.csv

tgllfg lex import \
    --source-short-name Kaufman1939 \
    --source-full-citation "Kaufman, J. 1939. Visayan-English Dictionary" \
    /tmp/external.csv
```

Either way, the lemma becomes visible to the parser on the next
`Analyzer.from_default()` call (no in-process cache invalidation
needed — the cache is built fresh on each load).

## Schema overview

See the migrations in `alembic/versions/` for the canonical
specification. Tables: `language`, `source`,
`lemma`, `lemma_sense`, `lex_entry`, `affix`, `paradigm`, `paradigm_slot`,
`paradigm_cell`, `sandhi_rule`, `particle`, `pronoun`, `clitic_priority`,
`multiword_expression`, `proper_name`, `example`, `voice_alias`, `lex_metadata`, and the
[lookup tables](#values-that-repeat). Plan §6.2 has the rationale for each;
`docs/analysis-choices.md` records the deviations made when
finalising the schema.
