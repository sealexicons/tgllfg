# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Irregular suffix stem on lemma.

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-24

``lemma.suffix_stem`` holds the stem that suffixes attach to when no
sandhi rule derives it from the citation (``kuha`` → ``kun-in``). It
mirrors ``suffix_stem`` in ``data/tgl/verbs.yaml``; empty for regular
roots.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "lemma",
        sa.Column(
            "suffix_stem",
            sa.Text,
            nullable=False,
            server_default=sa.text("''"),
        ),
    )


def downgrade() -> None:
    op.drop_column("lemma", "suffix_stem")
