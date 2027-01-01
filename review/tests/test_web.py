# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""What a speaker can do in the browser."""

from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tgllfg_review.links import new_link
from tgllfg_review.store import FileStore, Store
from tgllfg_review.web import create_app

GOOD = {
    "natural": "yes",
    "meaning": "aaaaaaa2",
    "goes": "bbbbbbb1",
    "comment": "",
    "then": "next",
}


@pytest.fixture
def store(tmp_path: Path) -> Store:
    return FileStore(tmp_path / "review.db")


@pytest.fixture
def client(questions: dict, store: Store) -> TestClient:
    return TestClient(create_app(questions, store), follow_redirects=False)


@pytest.fixture
def a(store: Store) -> str:
    """Where speaker A's pages are."""
    return f"/r/{new_link(store, 'A')}"


def _answers(store: Store, letter: str = "A") -> dict:
    return {s.letter: s.answers for s in store.speakers()}[letter]


def test_the_first_page_explains_and_starts(client: TestClient, a: str) -> None:
    page = client.get(a)
    assert page.status_code == 200
    assert "0 of 3" in page.text
    assert f'href="{a}/1"' in page.text
    for needed in ("more than one", "she", "textbook"):
        assert needed in page.text


def test_a_question_has_the_sentence_the_lines_around_it_and_the_choices(
    client: TestClient, a: str
) -> None:
    page = client.get(f"{a}/1").text
    for shown in (
        "Kumain si Ana sa bahay.",
        "Nasaan si Ana?",
        "Does it sound natural?",
        "Ana ate at home.",
        "where she ate",
        "Something else",
        "Not sure",
    ):
        assert shown in page
    assert page.index("Ana will eat") < page.index("Ana ate")
    assert "What does" not in client.get(f"{a}/2").text


def test_english_is_text_and_not_html(client: TestClient, a: str) -> None:
    assert "Ben &amp; &lt;Ana&gt;" in client.get(f"{a}/2").text


def test_an_answer_is_saved_and_leads_to_the_next_question(
    client: TestClient, store: Store, a: str
) -> None:
    form = GOOD | {"meaning": ["aaaaaaa2", "else"], "comment": " Two\r\nlines "}
    reply = client.post(f"{a}/1", data=form)
    assert (reply.status_code, reply.headers["location"]) == (303, f"{a}/2")
    answer = _answers(store)["1000000000"]
    at = datetime.fromisoformat(answer.pop("at"))
    assert at.utcoffset() is not None
    assert answer == {
        "natural": "yes",
        "meaning": ["aaaaaaa2", "else"],
        "goes": ["bbbbbbb1"],
        "comment": "Two\nlines",
    }
    assert "1 of 3" in client.get(a).text


def test_a_speaker_can_go_back_and_change_an_answer(
    client: TestClient, store: Store, a: str
) -> None:
    client.post(f"{a}/1", data=GOOD | {"comment": "Hm."})
    page = client.get(f"{a}/1").text
    assert page.count("checked") == 3
    assert "Hm." in page
    client.post(f"{a}/1", data=GOOD | {"meaning": "unsure"})
    assert _answers(store)["1000000000"]["meaning"] == ["unsure"]


def test_after_a_change_the_speaker_goes_on_where_they_were(
    client: TestClient, a: str
) -> None:
    client.post(f"{a}/1", data=GOOD)
    client.post(f"{a}/2", data={"natural": "no", "meaning": "else", "then": "next"})
    reply = client.post(f"{a}/1", data=GOOD)
    assert reply.headers["location"] == f"{a}/3"


def test_back_and_stop_save_what_is_complete(
    client: TestClient, store: Store, a: str
) -> None:
    two = {"natural": "odd", "meaning": "ccccccc1"}
    reply = client.post(f"{a}/2", data=two | {"then": "back"})
    assert reply.headers["location"] == f"{a}/1"
    assert "2000000000" in _answers(store)
    reply = client.post(f"{a}/1", data=GOOD | {"then": "stop"})
    assert reply.headers["location"] == a
    assert "1000000000" in _answers(store)


def test_back_and_stop_work_on_an_empty_question(
    client: TestClient, store: Store, a: str
) -> None:
    reply = client.post(f"{a}/2", data={"then": "back"})
    assert reply.headers["location"] == f"{a}/1"
    assert client.post(f"{a}/2", data={"then": "stop"}).headers["location"] == a
    assert _answers(store) == {}


@pytest.mark.parametrize("then", ["next", "back", "stop"])
def test_a_half_finished_answer_is_shown_again_with_what_is_missing(
    client: TestClient, store: Store, a: str, then: str
) -> None:
    form = {"meaning": "aaaaaaa2", "comment": "Typed a lot", "then": then}
    page = client.post(f"{a}/1", data=form)
    assert page.status_code == 422
    assert "Typed a lot" in page.text
    assert page.text.count("checked") == 1
    assert page.text.count("Please choose") == 2
    assert _answers(store) == {}


def test_a_half_finished_answer_can_be_left(
    client: TestClient, store: Store, a: str
) -> None:
    page = client.post(f"{a}/2", data={"natural": "yes", "then": "stop"}).text
    assert f'href="{a}"' in page
    assert "without saving" in page


@pytest.mark.parametrize(
    "wrong",
    [
        {"natural": "maybe"},
        {"meaning": "ccccccc1"},
        {"meaning": ["unsure", "aaaaaaa2"]},
        {"meaning": ["aaaaaaa2", "aaaaaaa2"]},
        {"goes": ["unsure", "else"]},
        {"comment": "x" * 1001},
    ],
)
def test_an_answer_that_does_not_fit_is_not_saved(
    client: TestClient, store: Store, a: str, wrong: dict
) -> None:
    assert client.post(f"{a}/1", data=GOOD | wrong).status_code == 422
    assert _answers(store) == {}


def test_after_the_last_answer_the_first_page_says_thanks(
    client: TestClient, a: str
) -> None:
    client.post(f"{a}/1", data=GOOD)
    client.post(f"{a}/2", data={"natural": "yes", "meaning": "ccccccc1"})
    reply = client.post(f"{a}/3", data={"natural": "yes", "meaning": "ddddddd1"})
    assert reply.headers["location"] == a
    page = client.get(a).text
    assert "3 of 3" in page
    assert "Thank you" in page


def test_an_answer_whose_choices_were_changed_later_is_asked_again(
    client: TestClient, store: Store, a: str
) -> None:
    old = {"natural": "yes", "meaning": ["99999999"], "goes": [], "comment": "Hm."}
    store.save("A", "2000000000", old)
    assert "0 of 3" in client.get(a).text


def test_speakers_do_not_see_each_others_answers(
    client: TestClient, store: Store, a: str
) -> None:
    b = f"/r/{new_link(store, 'B')}"
    client.post(f"{a}/1", data=GOOD | {"comment": "From A"})
    assert "0 of 3" in client.get(b).text
    page = client.get(f"{b}/1").text
    assert "From A" not in page
    assert "checked" not in page


def test_a_cancelled_or_unknown_link_opens_nothing(
    client: TestClient, store: Store, a: str
) -> None:
    store.set_link("A", None)
    for path in (a, f"{a}/1", "/r/made-up", "/r/made-up/1", "/"):
        page = client.get(path)
        assert page.status_code == 404
        assert "Kumain" not in page.text
    assert client.post(f"{a}/1", data=GOOD).status_code == 404
    assert _answers(store) == {}


@pytest.mark.parametrize("number", ["0", "4", "-1", "x"])
def test_there_is_no_page_for_another_number(
    client: TestClient, a: str, number: str
) -> None:
    assert client.get(f"{a}/{number}").status_code == 404


def test_the_link_does_not_leak(client: TestClient, a: str) -> None:
    for path in (a, f"{a}/1", "/r/made-up"):
        headers = client.get(path).headers
        assert headers["referrer-policy"] == "no-referrer"
        assert headers["cache-control"] == "no-store"
        assert "noindex" in headers["x-robots-tag"]
        assert "default-src 'none'" in headers["content-security-policy"]


def test_the_page_fits_a_phone(client: TestClient, a: str) -> None:
    assert 'name="viewport"' in client.get(f"{a}/1").text
    assert client.get("/style.css").status_code == 200


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_questions_in_another_format_are_refused(questions: dict, store: Store) -> None:
    with pytest.raises(ValueError, match="format"):
        create_app(questions | {"format": 2}, store)
