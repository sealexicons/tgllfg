# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Give the values that repeat a table of their own.

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-28

Part of speech, transitivity, voice, aspect, mood and clitic class were
text. Each gets a lookup table, and the rows that had the text refer to it.
An empty text becomes NULL.

Every value is converted, in both directions, because seeding can't restore
those of an imported word.

``tgllfg lex seed`` has to follow.
"""

from collections.abc import Sequence
from typing import NamedTuple

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0012"
down_revision: str | Sequence[str] | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Each has an ID and a unique name.
_LOOKUP_TABLES = (
    "part_of_speech",
    "transitivity",
    "voice",
    "aspect",
    "mood",
    "clitic_class",
)


class _Reference(NamedTuple):
    """A text column that becomes a foreign key named ``<column>_id``."""

    table: str
    column: str
    lookup: str
    # Whether the row must have a value.
    required: bool = True
    # The text column: whether it allows NULL, and its default.
    text_nullable: bool = False
    text_default: str | None = None


_REFERENCES = (
    _Reference("lemma", "pos", "part_of_speech"),
    _Reference("lex_entry", "voice", "voice", required=False, text_nullable=True),
    _Reference("multiword_expression", "pos", "part_of_speech"),
    _Reference("paradigm_cell", "base_pos", "part_of_speech", text_default="VERB"),
    _Reference("paradigm_cell", "pos", "part_of_speech", required=False, text_default=""),
    _Reference("paradigm_cell", "voice", "voice", required=False),
    _Reference("paradigm_cell", "aspect", "aspect", required=False),
    _Reference("paradigm_cell", "mood", "mood", required=False, text_default="IND"),
    _Reference("paradigm_cell", "transitivity", "transitivity", required=False, text_default=""),
    _Reference("particle", "pos", "part_of_speech"),
    _Reference("particle", "clitic_class", "clitic_class", required=False, text_nullable=True),
    _Reference("voice_alias", "voice", "voice"),
)

# Each contains a column that is replaced, so it goes with the column.
_UNIQUE = (
    ("uq_lemma_lang_form_pos", "lemma", ("language_id", "citation_form")),
    (
        "uq_multiword_expression_lang_surface_pos",
        "multiword_expression",
        ("language_id", "surface"),
    ),
)


def _add_values(lookup: str, query: str) -> None:
    """Add to ``lookup`` the names that ``query`` gives, if they are new."""
    op.execute(f"INSERT INTO {lookup} (name) {query} ON CONFLICT (name) DO NOTHING")


def _text_to_foreign_key(ref: _Reference) -> None:
    key = f"{ref.column}_id"
    op.add_column(
        ref.table,
        sa.Column(key, postgresql.UUID(as_uuid=True), sa.ForeignKey(f"{ref.lookup}.id")),
    )
    _add_values(
        ref.lookup,
        f"SELECT DISTINCT {ref.column} FROM {ref.table} WHERE {ref.column} <> ''",
    )
    op.execute(
        f"UPDATE {ref.table} SET {key} = {ref.lookup}.id FROM {ref.lookup} "
        f"WHERE {ref.lookup}.name = {ref.table}.{ref.column}"
    )
    if ref.required:
        op.alter_column(ref.table, key, nullable=False)
    op.drop_column(ref.table, ref.column)


def _foreign_key_to_text(ref: _Reference) -> None:
    key = f"{ref.column}_id"
    op.add_column(ref.table, sa.Column(ref.column, sa.Text))
    op.execute(
        f"UPDATE {ref.table} SET {ref.column} = {ref.lookup}.name FROM {ref.lookup} "
        f"WHERE {ref.lookup}.id = {ref.table}.{key}"
    )
    if not ref.text_nullable:
        op.execute(f"UPDATE {ref.table} SET {ref.column} = '' WHERE {ref.column} IS NULL")
        op.alter_column(ref.table, ref.column, nullable=False)
    if ref.text_default is not None:
        op.alter_column(
            ref.table, ref.column, server_default=sa.text(f"'{ref.text_default}'")
        )
    op.drop_column(ref.table, key)


def upgrade() -> None:
    for lookup in _LOOKUP_TABLES:
        op.create_table(
            lookup,
            sa.Column(
                "id",
                postgresql.UUID(as_uuid=True),
                primary_key=True,
                server_default=sa.text("gen_random_uuid()"),
            ),
            sa.Column("name", sa.Text, nullable=False, unique=True),
        )
    for ref in _REFERENCES:
        _text_to_foreign_key(ref)
    for name, table, columns in _UNIQUE:
        op.create_unique_constraint(name, table, [*columns, "pos_id"])


def downgrade() -> None:
    for ref in _REFERENCES:
        _foreign_key_to_text(ref)
    for name, table, columns in _UNIQUE:
        op.create_unique_constraint(name, table, [*columns, "pos"])
    for lookup in _LOOKUP_TABLES:
        op.drop_table(lookup)

    op.execute(
        "UPDATE lex_metadata SET value = '0.5.0' "
        "WHERE key = 'data_version' AND value = '0.6.0'"
    )
