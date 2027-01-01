<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# tgllfg — monorepo

A prototype LFG (Lexical-Functional Grammar) parser for Tagalog, plus
its web inspector. The top-level trees:

- **[`tlbe/`](tlbe/)** — *Tagalog LFG BackEnd*: the Python parser
  (lexicon → morphology → chart parser → unifier → LMT) and the
  `tgllfg` CLI. See [`tlbe/README.md`](tlbe/README.md).
- **[`tlfe/`](tlfe/)** — *Tagalog LFG FrontEnd*: the web inspector
  (Vite + React). See [`tlfe/README.md`](tlfe/README.md).
- **[`review/`](review/)** — a small web app in which fluent speakers
  check the parser's readings. See [`review/README.md`](review/README.md).

The top level holds material that belongs to none of them — the local dev
stack (`compose.yaml`, `Dockerfile.tlbe` / `Dockerfile.tlfe`, `deploy/`,
`.env.template`), the committed `openapi.json` API contract, CI
configuration, and the project licenses.

## An example

*Hindi binili ng matandang mangingisda ang bangka ni Ben kahapon.* means "The old fisherman didn't
buy Ben's boat yesterday." The parser gives one parse, with three structures. The web inspector
shows them all.

The **c-structure** says how the words are grouped. The words are written in here, with the linker
*-ng* of *matandang* as a word of its own:

```text
S
  S
    PART                hindi
    S
      V                 binili
      NP[CASE=GEN]
        ADP             ng
        N
          ADJ           matanda
          PART          -ng
          N
            NOUN        mangingisda
      NP[CASE=NOM]
        NP[CASE=NOM]
          DET           ang
          N
            NOUN        bangka
        NP[CASE=GEN]
          ADP           ni
          N
            NOUN        Ben
  AdvP
    ADV                 kahapon
```

The **f-structure** says who does what. Some features are left out here:

```json
{
  "PRED": "BUY <SUBJ, OBJ-AGENT>",
  "VOICE": "OV",
  "ASPECT": "PFV",
  "POLARITY": "NEG",
  "SUBJ": {
    "LEMMA": "bangka",
    "CASE": "NOM",
    "POSS": { "LEMMA": "ben", "CASE": "GEN" }
  },
  "OBJ-AGENT": {
    "LEMMA": "mangingisda",
    "CASE": "GEN",
    "ADJ-MOD": [{ "LEMMA": "tanda" }]
  },
  "ADJUNCT": [{ "LEMMA": "kahapon", "ADV_TYPE": "TIME" }]
}
```

*Binili* is in object voice (`OV`), so the *ang* phrase, the boat, is the subject. The fisherman, who
acts, is the `OBJ-AGENT`. *Matanda* "old" stands under its root, *tanda*.

The **a-structure** says which function each role of the verb has:

```json
{
  "PRED": "BUY",
  "roles": ["AGENT", "THEME"],
  "role_to_GF": { "THEME": "SUBJ", "AGENT": "OBJ-AGENT" }
}
```

## How well it parses

As of 2026-12-30:

| Sentences | Number | All words known | They parse | First parse right |
| --- | --- | --- | --- | --- |
| Used for development, mostly from eight books | 7,217 | 98.6% | 80.1% | about 66% |
| Everyday sentences it wasn't developed with | 400 | 63.2% | 51.0% | about 36% |
| News it wasn't developed with | 200 | 8.0% | 1.5% | 1.0% |

All figures are shares of all the sentences in the row. Most of the unseen sentences that don't parse
have a word that the lexicon lacks. Those used for development fail mostly for other reasons, such as
missing grammar rules. The parser can't handle news yet.

The last column is an estimate. Not every parse was judged, but a random sample of those that parse:
82.8% of these are right in the first row (77% to 87%), and 71.1% in the second (64% to 77%). In the
news, 2 of the 3 parses are right.

- **Who judged:** so far only Claude, a language model that also helps to develop the parser, from
  dictionaries, grammars and translations. **No fluent speaker of Tagalog has checked the judgements yet.**
- **Unknown words:** the parser may leave out a word it doesn't know and parse the rest. Parses with
  all of their words are 80.0%, 48.8% and 1.0%.
- **How many:** 198 parsed sentences of the first kind and 197 of the second, drawn at random. The
  168 that we wrote ourselves are in the 7,217, but not in the draw. The ranges are 95% intervals.

[Measuring correctness](tlbe/docs/measuring-correctness.md) has the method, the sources and the kinds
of error. [The coverage report](tlbe/docs/coverage.md) has the figures by source.

## Running the dev stack

The whole stack runs on Docker Desktop via the top-level `compose.yaml`:

- **`docker compose up`** — the lean default: Postgres, the migrate/seed
  jobs, the API (`tlbe`), and the web frontend (`tlfe`, nginx), in
  **anonymous** auth mode. API at `http://localhost:8000` (OpenAPI at
  `/api/docs`); frontend at `http://localhost:8080`.
- **`AUTH_MODE=keycloak docker compose --profile auth up`** — adds Keycloak
  (realm imported on start; dev login `dev` / `dev`) and enforces JWT auth
  with role gates on the API.
- **observability** — set `OTEL_EXPORTER_OTLP_ENDPOINT=http://alloy:4317`
  and run `docker compose --profile observability up` to add the Grafana
  LGTM stack (Alloy → Tempo / Prometheus / Loki + Grafana at
  `http://localhost:3000`).

Copy `.env.template` to `.env` to override defaults (ports, credentials).
The service topology is in
[`tlbe/docs/architecture.md`](tlbe/docs/architecture.md).

## License

Dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE)
at your option. The SPDX expression `MIT OR Apache-2.0` appears in every
source file's header.

Copyright (c) 2025-2026 G & R Associates LLC.
