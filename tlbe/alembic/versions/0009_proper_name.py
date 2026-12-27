# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""A table for the names of people and places.

Revision ID: 0009
Revises: 0008
Create Date: 2026-12-27

Names used to be ``lemma`` rows with the part of speech ``NOUN``.
``tgllfg lex seed`` deletes those rows, except imported ones, and fills
``proper_name`` from ``names.yaml``.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0009"
down_revision: str | Sequence[str] | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "proper_name",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "language_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("language.id"),
            nullable=False,
        ),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column("gender", sa.Text),
        sa.Column("gloss", sa.Text),
        sa.Column("source", sa.Text),
        sa.Column("ordering", sa.Integer, nullable=False),
        sa.UniqueConstraint("language_id", "name", name="uq_proper_name_lang_name"),
    )
    op.execute(
        "CREATE INDEX ix_proper_name_name_trgm "
        "ON proper_name USING gin (name gin_trgm_ops)"
    )


def downgrade() -> None:
    # The names are gone from ``lemma`` too, so a later upgrade has to be
    # followed by seeding.
    op.execute("UPDATE lex_metadata SET value = '0.1.0' WHERE key = 'data_version'")
    op.drop_table("proper_name")
