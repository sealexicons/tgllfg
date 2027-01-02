# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The pages that a speaker sees. Plain forms without scripts, so that they
work on any phone."""

from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from starlette.datastructures import FormData
from starlette.exceptions import HTTPException as StarletteHTTPException

from .links import find_speaker
from .questions import (
    LONGEST_COMMENT,
    NATURAL,
    NOT_SURE,
    SOMETHING_ELSE,
    check_format,
    is_answered,
    problems,
)
from .store import Speaker, Store

_HERE = Path(__file__).parent
_EMPTY = {"natural": "", "meaning": [], "goes": [], "comment": ""}
# The address of a page is the key to it. So no other site, cache or search
# engine should get to see it.
_HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'none'; style-src 'self'; form-action 'self';"
        " base-uri 'none'; frame-ancestors 'none'"
    ),
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Robots-Tag": "noindex, nofollow",
}


def _from_form(form: FormData) -> dict:
    def texts(name: str) -> list[str]:
        return [v for v in form.getlist(name) if isinstance(v, str)]

    def text(name: str) -> str:
        return next(iter(texts(name)), "")

    return {
        "natural": text("natural"),
        "meaning": texts("meaning"),
        "goes": texts("goes"),
        # Browsers send line ends as two characters but count them as one.
        "comment": text("comment").replace("\r\n", "\n").strip(),
    }


def _next(questions: list[dict], answers: dict[str, dict], number: int) -> int | None:
    """The next open question after this one, else the first open one."""
    numbers = range(1, len(questions) + 1)
    todo = [n for n in numbers if not is_answered(questions[n - 1], answers)]
    return next((n for n in todo if n > number), todo[0] if todo else None)


def create_app(questions: dict, store: Store) -> FastAPI:
    check_format(questions)
    asked: list[dict] = questions["questions"]
    app = FastAPI(openapi_url=None)
    templates = Jinja2Templates(_HERE / "templates")
    templates.env.globals.update(
        NATURAL=NATURAL,
        SOMETHING_ELSE=SOMETHING_ELSE,
        NOT_SURE=NOT_SURE,
        LONGEST_COMMENT=LONGEST_COMMENT,
        total=len(asked),
    )

    @app.middleware("http")
    async def add_headers(request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers.update(_HEADERS)
        return response

    @app.exception_handler(StarletteHTTPException)
    @app.exception_handler(RequestValidationError)
    def not_found(request: Request, error: Exception) -> Response:
        status = error.status_code if isinstance(error, StarletteHTTPException) else 404
        return templates.TemplateResponse(request, "no_page.html", status_code=status)

    def speaker_of(key: str) -> Speaker:
        speaker = find_speaker(store, key)
        if speaker is None:
            raise HTTPException(404)
        return speaker

    def question_of(number: int) -> dict:
        if not 1 <= number <= len(asked):
            raise HTTPException(404)
        return asked[number - 1]

    def question_page(
        request: Request, key: str, number: int, answer: dict, wrong: dict[str, str]
    ) -> Response:
        return templates.TemplateResponse(
            request,
            "question.html",
            {
                "home": f"/r/{key}",
                "number": number,
                "question": question_of(number),
                "answer": answer,
                "wrong": wrong,
            },
            status_code=422 if wrong else 200,
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/style.css")
    def style() -> Response:
        return FileResponse(_HERE / "style.css")

    @app.get("/r/{key}")
    def start(request: Request, key: str) -> Response:
        answers = speaker_of(key).answers
        done = [is_answered(q, answers) for q in asked]
        return templates.TemplateResponse(
            request,
            "start.html",
            {"home": f"/r/{key}", "done": done, "next": _next(asked, answers, 0)},
        )

    @app.get("/r/{key}/{number}")
    def show(request: Request, key: str, number: int) -> Response:
        answers = speaker_of(key).answers
        answer = answers.get(question_of(number)["id"], _EMPTY)
        return question_page(request, key, number, answer, {})

    @app.post("/r/{key}/{number}")
    async def save(request: Request, key: str, number: int) -> Response:
        # The link is checked before anything that was sent is read.
        speaker = await run_in_threadpool(speaker_of, key)
        question = question_of(number)
        form = await request.form()
        answer, then = _from_form(form), form.get("then")
        leave = then in ("back", "stop")
        answers = speaker.answers
        if not (leave and answer == _EMPTY):
            if wrong := problems(question, answer):
                return question_page(request, key, number, answer, wrong)
            answer["at"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
            await run_in_threadpool(store.save, speaker.letter, question["id"], answer)
            answers = answers | {question["id"]: answer}
        if then == "back":
            to = number - 1 or None
        elif then == "stop":
            to = None
        else:
            to = _next(asked, answers, number)
        return RedirectResponse(f"/r/{key}/{to}" if to else f"/r/{key}", 303)

    return app
