# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Columns for the parts of the YAML lexicon that seeding dropped.

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-25

* ``paradigm_cell`` gets the remaining fields of a paradigm cell, and
  ``kind``, which tells the adjective cells (``adj_paradigms.yaml``)
  from the others (``paradigms.yaml``).
* ``particle`` and ``pronoun`` get ``affix_class``.
* ``lemma_sense.morph_overrides`` holds what a second entry with the
  same root and part of speech sets differently from the first, such
  as the intransitive *dilig*.
* ``ordering`` keeps the order of the YAML entries, which decides
  between pronouns with one spelling and orders the analyses of an
  ambiguous word. It is NULL for a sense that seeding didn't write.

The defaults leave a database that is already seeded as incomplete as
it was; ``tgllfg lex seed`` fills the columns.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0008"
down_revision: str | Sequence[str] | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _text(name: str, default: str) -> sa.Column:
    return sa.Column(name, sa.Text, nullable=False, server_default=sa.text(f"'{default}'"))


def _jsonb(name: str, default: str) -> sa.Column:
    return sa.Column(
        name,
        postgresql.JSONB,
        nullable=False,
        server_default=sa.text(f"'{default}'::jsonb"),
    )


def _ordering() -> sa.Column:
    return sa.Column("ordering", sa.Integer, nullable=False, server_default=sa.text("0"))


def upgrade() -> None:
    op.add_column("paradigm_cell", _text("kind", "VERBAL"))
    op.add_column("paradigm_cell", _text("base_pos", "VERB"))
    op.add_column("paradigm_cell", _text("pos", ""))
    op.add_column("paradigm_cell", _jsonb("feats", "{}"))
    op.add_column(
        "paradigm_cell",
        sa.Column(
            "lemma_redup_hyphen",
            sa.Boolean,
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    for table in ("particle", "pronoun"):
        op.add_column(table, _jsonb("affix_class", "[]"))
        op.add_column(table, _ordering())
    op.add_column("lemma_sense", _jsonb("morph_overrides", "{}"))
    op.add_column("lemma_sense", sa.Column("ordering", sa.Integer))


def downgrade() -> None:
    # Without ``kind``, an adjective cell would pass for a verb cell.
    op.execute("DELETE FROM paradigm_cell WHERE kind = 'ADJECTIVAL'")
    # The data is incomplete again, so a later upgrade has to be
    # followed by seeding.
    op.execute("UPDATE lex_metadata SET value = '0.1.0' WHERE key = 'data_version'")
    op.drop_column("lemma_sense", "ordering")
    op.drop_column("lemma_sense", "morph_overrides")
    for table in ("particle", "pronoun"):
        op.drop_column(table, "ordering")
        op.drop_column(table, "affix_class")
    for column in ("lemma_redup_hyphen", "feats", "pos", "base_pos", "kind"):
        op.drop_column("paradigm_cell", column)
