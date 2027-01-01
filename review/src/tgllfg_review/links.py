# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Private links. Whoever has a speaker's link can answer as that speaker."""

import hashlib
import secrets

from .store import Speaker, Store


def _stored(key: str) -> str:
    """The database gets only this, so that whoever reads it can't open the
    pages. The key is long and random, so a plain hash is enough."""
    return hashlib.sha256(key.encode()).hexdigest()


def new_link(store: Store, letter: str) -> str:
    """Make the key of a new link. The speaker's earlier link stops working."""
    key = secrets.token_urlsafe(24)
    store.set_link(letter, _stored(key))
    return key


def find_speaker(store: Store, key: str) -> Speaker | None:
    return store.find(_stored(key))
