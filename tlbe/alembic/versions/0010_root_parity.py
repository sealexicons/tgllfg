# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Store everything that the YAML says about roots.

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-28

Features become ``json``, because ``jsonb`` doesn't keep the order of
keys, and the parser builds equations in that order.

Senses get the source, loan language and subclasses of a root. These,
and the kind, gender and source of a name, refer to lookup tables.
Senses also get the synonyms of a root, which refer to lemmas.
``lemma.import_source_id`` replaces ``lemma.source_ref``. Only an import
sets it, so it marks the words that seeding must keep.

Existing rows lack all this, and the order of their keys is already lost,
so ``tgllfg lex seed`` has to follow.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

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


# Each has an ID and a unique name.
_LOOKUP_TABLES = ("loan", "subclass", "name_kind", "gender")

# Table, column with text, column with a foreign key, table that it refers
# to, and whether the column may be empty.
_REFERENCES = (
    ("lemma", "source_ref", "import_source_id", "source", True),
    ("proper_name", "kind", "kind_id", "name_kind", False),
    ("proper_name", "gender", "gender_id", "gender", True),
    ("proper_name", "source", "source_id", "source", True),
)


# Each holds a list that a sense has: the table, the column with a foreign
# key, and the table that it refers to.
_SENSE_LISTS = (
    ("lemma_sense_subclass", "subclass_id", "subclass"),
    ("lemma_sense_synonym", "synonym_id", "lemma"),
)


def _name_column(lookup: str) -> str:
    return "short_name" if lookup == "source" else "name"


def _foreign_key(column: str, lookup: str) -> sa.Column:
    return sa.Column(column, postgresql.UUID(as_uuid=True), sa.ForeignKey(f"{lookup}.id"))


def _text_to_foreign_key(
    table: str, column: str, key: str, lookup: str, nullable: bool
) -> None:
    op.add_column(table, _foreign_key(key, lookup))
    name = _name_column(lookup)
    # A source that only a word mentions has no citation but its name.
    columns, values = (
        (f"{name}, full_citation", f"{column}, {column}")
        if lookup == "source"
        else (name, column)
    )
    op.execute(
        f"INSERT INTO {lookup} ({columns}) SELECT DISTINCT {values} FROM {table} "
        f"WHERE {column} IS NOT NULL ON CONFLICT ({name}) DO NOTHING"
    )
    op.execute(
        f"UPDATE {table} SET {key} = {lookup}.id FROM {lookup} "
        f"WHERE {lookup}.{name} = {table}.{column}"
    )
    if not nullable:
        op.alter_column(table, key, nullable=False)
    op.drop_column(table, column)


def _foreign_key_to_text(
    table: str, column: str, key: str, lookup: str, nullable: bool
) -> None:
    op.add_column(table, sa.Column(column, sa.Text))
    op.execute(
        f"UPDATE {table} SET {column} = {lookup}.{_name_column(lookup)} FROM {lookup} "
        f"WHERE {lookup}.id = {table}.{key}"
    )
    if not nullable:
        op.alter_column(table, column, nullable=False)
    op.drop_column(table, key)


def upgrade() -> None:
    _store_features_as("json")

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
    for reference in _REFERENCES:
        _text_to_foreign_key(*reference)

    # Nothing has ever written ``source_ref``.
    op.drop_column("lemma_sense", "source_ref")
    op.add_column("lemma_sense", _foreign_key("source_id", "source"))
    op.add_column("lemma_sense", _foreign_key("loan_id", "loan"))
    for table, key, referred in _SENSE_LISTS:
        op.create_table(
            table,
            sa.Column(
                "lemma_sense_id",
                postgresql.UUID(as_uuid=True),
                sa.ForeignKey("lemma_sense.id", ondelete="CASCADE"),
                primary_key=True,
            ),
            sa.Column("position", sa.Integer, primary_key=True),
            sa.Column(
                key,
                postgresql.UUID(as_uuid=True),
                sa.ForeignKey(f"{referred}.id"),
                nullable=False,
            ),
        )


def downgrade() -> None:
    for table, _, _ in _SENSE_LISTS:
        op.drop_table(table)
    op.drop_column("lemma_sense", "loan_id")
    op.drop_column("lemma_sense", "source_id")
    # Empty, because version 0.3.0 takes a sense with a source for an import.
    op.add_column("lemma_sense", sa.Column("source_ref", sa.Text))
    for reference in _REFERENCES:
        _foreign_key_to_text(*reference)
    for lookup in _LOOKUP_TABLES:
        op.drop_table(lookup)

    _store_features_as("jsonb")
    # What is left is what version 0.3.0 had, so a later upgrade has to be
    # followed by seeding.
    op.execute(
        "UPDATE lex_metadata SET value = '0.3.0' "
        "WHERE key = 'data_version' AND value = '0.4.0'"
    )
