# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The container image that runs in the cloud, with the emulator as its
database."""

import json
import shutil
import urllib.request
from pathlib import Path

import pytest

from tgllfg_review.links import new_link
from tgllfg_review.store import FirestoreStore

REVIEW = Path(__file__).parent.parent
PROJECT = "test-image"


@pytest.mark.firestore
def test_the_image_serves_a_speakers_pages(
    emulator: str, questions: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from testcontainers.core.container import DockerContainer
    from testcontainers.core.image import DockerImage
    from testcontainers.core.wait_strategies import HttpWaitStrategy

    # A copy, because the questions of the real image are in the folder too.
    context = tmp_path / "review"
    unneeded = shutil.ignore_patterns(".venv", ".*_cache", "*.db")
    shutil.copytree(REVIEW, context, ignore=unneeded)
    (context / "questions.json").write_text(json.dumps(questions), encoding="utf-8")

    monkeypatch.setenv("FIRESTORE_EMULATOR_HOST", emulator)
    key = new_link(FirestoreStore(project=PROJECT), "A")
    database = f"host.docker.internal:{emulator.rpartition(':')[2]}"
    with DockerImage(path=context, tag="tgllfg-review:test") as image:
        app = (
            DockerContainer(str(image))
            .with_env("FIRESTORE_EMULATOR_HOST", database)
            .with_env("GOOGLE_CLOUD_PROJECT", PROJECT)
            # Cloud Run chooses the port in the same way.
            .with_env("PORT", "9000")
            .with_exposed_ports(9000)
            .with_kwargs(extra_hosts={"host.docker.internal": "host-gateway"})
            .waiting_for(HttpWaitStrategy(9000, "/health").for_status_code(200))
        )
        with app:
            host, port = app.get_container_host_ip(), app.get_exposed_port(9000)
            with urllib.request.urlopen(f"http://{host}:{port}/r/{key}/1") as page:
                assert "Kumain si Ana sa bahay." in page.read().decode()
