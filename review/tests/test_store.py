# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Both stores have to do the same, so the same tests run on both."""

import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest

from tgllfg_review.store import FileStore, FirestoreStore, Store, open_store

EMULATOR = "gcr.io/google.com/cloudsdktool/google-cloud-cli:emulators"


@pytest.fixture(scope="session")
def emulator() -> Iterator[str]:
    from testcontainers.core.container import DockerContainer
    from testcontainers.core.wait_strategies import LogMessageWaitStrategy

    command = "gcloud emulators firestore start --host-port=0.0.0.0:8080"
    container = DockerContainer(EMULATOR).with_command(command).with_exposed_ports(8080)
    container.waiting_for(LogMessageWaitStrategy("Dev App Server is now running"))
    with container:
        yield f"{container.get_container_host_ip()}:{container.get_exposed_port(8080)}"


@pytest.fixture(params=["file", pytest.param("firestore", marks=pytest.mark.firestore)])
def store(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Store:
    if request.param == "file":
        return FileStore(tmp_path / "review.db")
    monkeypatch.setenv("FIRESTORE_EMULATOR_HOST", request.getfixturevalue("emulator"))
    # A project of its own for each test, so that each starts empty.
    return FirestoreStore(project=f"test-{uuid.uuid4().hex[:12]}")


def test_a_link_finds_its_speaker(store: Store) -> None:
    store.set_link("A", "link-a")
    store.set_link("B", "link-b")
    found = store.find("link-a")
    assert found is not None
    assert (found.letter, found.active, found.answers) == ("A", True, {})
    assert store.find("link-c") is None


def test_a_cancelled_link_finds_nobody_but_the_answers_stay(store: Store) -> None:
    store.set_link("A", "old")
    store.save("A", "1000000000", {"natural": "yes"})
    store.set_link("A", None)
    assert store.find("old") is None
    [speaker] = store.speakers()
    assert (speaker.letter, speaker.active) == ("A", False)
    assert speaker.answers == {"1000000000": {"natural": "yes"}}


def test_a_new_link_replaces_the_old_one_and_keeps_the_answers(store: Store) -> None:
    store.set_link("A", "old")
    store.save("A", "1000000000", {"natural": "yes"})
    store.set_link("A", "new")
    assert store.find("old") is None
    found = store.find("new")
    assert found is not None
    assert found.answers == {"1000000000": {"natural": "yes"}}


def test_an_answer_replaces_only_the_one_to_the_same_question(store: Store) -> None:
    store.set_link("A", "link-a")
    store.set_link("B", "link-b")
    store.save("A", "1000000000", {"meaning": ["x", "y"], "comment": "Hm."})
    store.save("A", "2000000000", {"meaning": ["z"]})
    store.save("A", "1000000000", {"meaning": ["y"], "comment": ""})
    a, b = store.speakers()
    assert a.answers == {
        "1000000000": {"meaning": ["y"], "comment": ""},
        "2000000000": {"meaning": ["z"]},
    }
    assert b.answers == {}


def test_answers_are_there_when_the_file_is_opened_again(tmp_path: Path) -> None:
    path = tmp_path / "review.db"
    first = open_store(str(path))
    first.set_link("A", "link-a")
    first.save("A", "1000000000", {"natural": "no"})
    found = open_store(str(path)).find("link-a")
    assert found is not None
    assert found.answers == {"1000000000": {"natural": "no"}}
