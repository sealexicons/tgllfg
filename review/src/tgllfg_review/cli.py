# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""``tgllfg-review``: run the app, manage the links, get the answers."""

import argparse
import json
import os
import re
from pathlib import Path

import uvicorn

from .links import new_link
from .questions import is_answered, load_questions
from .store import Store, open_store
from .web import create_app


def _letter(text: str) -> str:
    # No names: the letter ends up in the repository.
    if not re.fullmatch("[A-Z]", text):
        raise argparse.ArgumentTypeError("a speaker is a capital letter, not a name")
    return text


def _serve(args: argparse.Namespace, questions: dict, store: Store) -> None:
    # No access log: it would contain the private links.
    app = create_app(questions, store)
    uvicorn.run(app, host=args.host, port=args.port, access_log=False)


def _link(args: argparse.Namespace, questions: dict, store: Store) -> None:
    print(f"{args.url.rstrip('/')}/r/{new_link(store, args.speaker)}")


def _cancel(args: argparse.Namespace, questions: dict, store: Store) -> None:
    if args.speaker not in {s.letter for s in store.speakers()}:
        raise SystemExit(f"there is no speaker {args.speaker}")
    store.set_link(args.speaker, None)
    print(f"{args.speaker}'s link is cancelled. The answers are kept.")


def _status(args: argparse.Namespace, questions: dict, store: Store) -> None:
    asked = questions["questions"]
    for s in store.speakers():
        done = sum(is_answered(q, s.answers) for q in asked)
        cancelled = "" if s.active else ", link cancelled"
        print(f"{s.letter}: {done} of {len(asked)} answered{cancelled}")


def _export(args: argparse.Namespace, questions: dict, store: Store) -> None:
    speakers = store.speakers()
    rows = []
    for s in speakers:
        for q in questions["questions"]:
            if is_answered(q, s.answers):
                row = {"speaker": s.letter, "question": q["id"]} | s.answers[q["id"]]
                rows.append({k: v for k, v in row.items() if v not in ([], "")})
    with args.out.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{len(rows)} answers written to {args.out}")
    if stale := sum(len(s.answers) for s in speakers) - len(rows):
        print(f"left out {stale} that no longer fit the questions")


def _parser() -> argparse.ArgumentParser:
    env = os.environ.get
    parser = argparse.ArgumentParser(prog="tgllfg-review", description=__doc__)
    parser.add_argument(
        "--questions",
        type=Path,
        default=env("REVIEW_QUESTIONS", "questions.json"),
        help="file from `tgllfg audit questions` ($REVIEW_QUESTIONS)",
    )
    parser.add_argument(
        "--store",
        default=env("REVIEW_STORE", "review.db"),
        help="a file for links and answers, or `firestore` ($REVIEW_STORE)",
    )
    commands = parser.add_subparsers(required=True)

    serve = commands.add_parser("serve", help="run the app")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=env("PORT", "8002"))
    serve.set_defaults(run=_serve)

    link = commands.add_parser(
        "link", help="make a private link; the speaker's earlier one stops working"
    )
    link.add_argument("speaker", type=_letter, help="a capital letter")
    link.add_argument(
        "--url",
        default=env("REVIEW_URL", "http://localhost:8002"),
        help="where the app runs ($REVIEW_URL)",
    )
    link.set_defaults(run=_link)

    cancel = commands.add_parser("cancel", help="cancel a speaker's link")
    cancel.add_argument("speaker", type=_letter, help="a capital letter")
    cancel.set_defaults(run=_cancel)

    status = commands.add_parser("status", help="how far each speaker is")
    status.set_defaults(run=_status)

    export = commands.add_parser("export", help="write the answers to a file")
    export.add_argument("--out", type=Path, required=True)
    export.set_defaults(run=_export)
    return parser


def main(argv: list[str] | None = None) -> None:
    args = _parser().parse_args(argv)
    args.run(args, load_questions(args.questions), open_store(args.store))
