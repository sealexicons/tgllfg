# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Store everything that the YAML says about roots.

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-28

Features become ``json``, because ``jsonb`` doesn't keep the order of
keys, and the parser builds equations in that order.

The order in existing rows is already lost, so ``tgllfg lex seed`` has
to follow.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0010"
down_revision: str | Sequence[str] | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Table, column, and whether the column has a default.
_FEATURES = (
    ("lemma_sense", "feats", True),
    ("paradigm_cell", "feats", True),
    ("particle", "features", False),
    ("pronoun", "features", False),
    ("affix", "features", False),
)


def _store_features_as(type_: str) -> None:
    for table, column, has_default in _FEATURES:
        # PostgreSQL can't convert the default along with the column.
        if has_default:
            op.alter_column(table, column, server_default=None)
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE {type_} USING {column}::{type_}"
        )
        if has_default:
            op.alter_column(table, column, server_default=sa.text(f"'{{}}'::{type_}"))


def upgrade() -> None:
    _store_features_as("json")


def downgrade() -> None:
    _store_features_as("jsonb")
    # What is left is what version 0.3.0 had, so a later upgrade has to be
    # followed by seeding.
    op.execute(
        "UPDATE lex_metadata SET value = '0.3.0' "
        "WHERE key = 'data_version' AND value = '0.4.0'"
    )
