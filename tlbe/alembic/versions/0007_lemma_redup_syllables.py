# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Spellings of the repeated syllable on lemma.

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-25

``lemma.redup_syllables`` holds the spellings of the repeated first
syllable of a loan such as ``hiking`` (``nagha-hiking``). It mirrors
``redup_syllables`` in ``data/tgl/verbs.yaml``; empty for other roots.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0007"
down_revision: str | Sequence[str] | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "lemma",
        sa.Column(
            "redup_syllables",
            postgresql.JSONB,
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
    )


def downgrade() -> None:
    op.drop_column("lemma", "redup_syllables")
