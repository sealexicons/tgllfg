<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Review app

A small web app in which fluent speakers of Tagalog check the parser's readings by pressing buttons.
What they are asked and how the answers count is in
[`tlbe/docs/speaker-review.md`](../tlbe/docs/speaker-review.md).

- **It knows only the questions.** The parser isn't part of it, and it can't show which choice is on
  record or which is the parser's.
- **Each speaker has a private link** and is only a letter here. Whoever has the link can answer as that
  speaker, so send it privately and keep it out of this repository.
- **It works without scripts**, so any phone will do. An answer is saved with each "Save and go on".

## Try it on your own machine

It needs no account and no cloud. Links and answers go into the file `review.db`.

```bash
uv --directory tlbe run tgllfg audit questions --out ../review/questions.json
cd review
uv run tgllfg-review serve
```

In a second terminal, also in `review/`:

```bash
uv run tgllfg-review link A
```

Open the link that it prints. To try it on a phone in the same network, start the app with
`serve --host 0.0.0.0`, and make the link with `link A --url http://<address of your machine>:8002`.

Git ignores the questions, the database and exported answers. Delete `review.db` to start again.

## Put it on the web

[`DEPLOY.md`](DEPLOY.md) has the steps for Google Cloud, what it costs, and how to remove everything.

## Commands

| Command | What it does |
| --- | --- |
| `serve` | runs the app, on port 8002 unless `--port` or `$PORT` says otherwise |
| `link A` | makes speaker A's private link. An earlier one stops working, and the answers stay |
| `cancel A` | cancels the link. The answers stay |
| `status` | shows how far each speaker is |
| `export --out FILE` | writes the answers in the format of `speaker-review.md` |

- **A link is shown only once.** The database has just a fingerprint of it, so that nobody can open the
  pages by reading the database. If a link is lost, make a new one.
- **To count the answers**, run `uv --directory ../tlbe run tgllfg audit answers --import ../review/FILE`.
  It saves them in the repository and prints how often the speakers agree with the readings and with each
  other.
- **Read the comments before you commit the answers.** They can have names in them.
- **If the questions change**, answers whose choices were reworded no longer count. They are asked again,
  and `export` says how many it left out.

Settings can come from the environment:

| Variable | Default | Meaning |
| --- | --- | --- |
| `REVIEW_QUESTIONS` | `questions.json` | the file with the questions |
| `REVIEW_STORE` | `review.db` | a file, or `firestore` |
| `REVIEW_URL` | `http://localhost:8002` | the start of the links |
| `PORT` | `8002` | the port for `serve` |

## The database

[`store.py`](src/tgllfg_review/store.py) is the only module that knows a database. It has one class for
a local file and one for Google's Firestore, and the same tests run on both. To move to another database,
write a third class with the same four methods.

## Tests

```bash
uv run poe check
uv run poe test
uv run poe test-firestore   # needs Docker, for Google's emulator
```
