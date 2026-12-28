# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Give the values that repeat a table of their own.

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-28

Part of speech, transitivity, voice, aspect, mood, clitic class and affix
class were text. Each gets a lookup table, and the rows that had the text
refer to it. An empty text becomes NULL.

The lists of affix classes and sandhi flags were ``jsonb``. Each gets a table
with one row for each item, which refers to a lookup table.

Each sense gets all of its own morphology, where ``morph_overrides`` had what
differed from the lemma. A lemma keeps only what an import gave it.

Sources and voice aliases get their place in the YAML, as the other tables
have. A source that only an import gave has none.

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
    "affix_class",
    "sandhi_flag",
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
    _Reference("lemma", "transitivity", "transitivity", required=False, text_default=""),
    _Reference(
        "lemma_sense", "transitivity", "transitivity", required=False, text_default=""
    ),
    _Reference("lex_entry", "voice", "voice", required=False, text_nullable=True),
    _Reference("multiword_expression", "pos", "part_of_speech"),
    _Reference("paradigm_cell", "base_pos", "part_of_speech", text_default="VERB"),
    _Reference("paradigm_cell", "pos", "part_of_speech", required=False, text_default=""),
    _Reference("paradigm_cell", "voice", "voice", required=False),
    _Reference("paradigm_cell", "aspect", "aspect", required=False),
    _Reference("paradigm_cell", "mood", "mood", required=False, text_default="IND"),
    _Reference("paradigm_cell", "transitivity", "transitivity", required=False, text_default=""),
    _Reference("paradigm_cell", "affix_class", "affix_class", required=False, text_default=""),
    _Reference("particle", "pos", "part_of_speech"),
    _Reference("particle", "clitic_class", "clitic_class", required=False, text_nullable=True),
    _Reference("voice_alias", "voice", "voice"),
)


class _List(NamedTuple):
    """A ``jsonb`` list that becomes the table ``<owner>_<lookup>``."""

    owner: str
    column: str
    lookup: str

    @property
    def table(self) -> str:
        return f"{self.owner}_{self.lookup}"


_LISTS = (
    _List("lemma", "affix_class", "affix_class"),
    _List("lemma_sense", "affix_class", "affix_class"),
    _List("lemma_sense", "sandhi_flags", "sandhi_flag"),
    _List("particle", "affix_class", "affix_class"),
    _List("pronoun", "affix_class", "affix_class"),
)

# The morphology of a root: the column, whether it is text or else a list,
# and whether an import gives it to a lemma.
_MORPHOLOGY = (
    ("transitivity", True, True),
    ("affix_class", False, True),
    ("sandhi_flags", False, False),
    ("suffix_stem", True, False),
    ("redup_syllables", False, False),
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


def _list_to_table(list_: _List) -> None:
    owner, column, lookup = list_
    op.create_table(
        list_.table,
        sa.Column(
            f"{owner}_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey(f"{owner}.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("position", sa.Integer, primary_key=True),
        sa.Column(
            f"{lookup}_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey(f"{lookup}.id"),
            nullable=False,
        ),
    )
    _add_values(
        lookup, f"SELECT DISTINCT item FROM {owner}, jsonb_array_elements_text({column}) item"
    )
    # ``number`` counts from 1.
    op.execute(
        f"INSERT INTO {list_.table} ({owner}_id, position, {lookup}_id) "
        f"SELECT {owner}.id, number - 1, {lookup}.id FROM {owner}, "
        f"jsonb_array_elements_text({column}) WITH ORDINALITY AS items (item, number) "
        f"JOIN {lookup} ON {lookup}.name = item"
    )
    op.drop_column(owner, column)


def _table_to_list(list_: _List) -> None:
    owner, column, lookup = list_
    _add_morphology_column(owner, column, is_text=False)
    op.execute(
        f"UPDATE {owner} SET {column} = items.names FROM ("
        f"SELECT {owner}_id, jsonb_agg({lookup}.name ORDER BY position) AS names "
        f"FROM {list_.table} JOIN {lookup} ON {lookup}.id = {lookup}_id GROUP BY {owner}_id"
        f") items WHERE items.{owner}_id = {owner}.id"
    )
    op.drop_table(list_.table)


def _add_morphology_column(table: str, column: str, is_text: bool) -> None:
    type_, default = (sa.Text, "''") if is_text else (postgresql.JSONB, "'[]'::jsonb")
    op.add_column(
        table, sa.Column(column, type_, nullable=False, server_default=sa.text(default))
    )


def _overrides_to_columns() -> None:
    """Give each sense the columns that the lemma has, with its own values."""
    values = []
    for column, is_text, _ in _MORPHOLOGY:
        _add_morphology_column("lemma_sense", column, is_text)
        override = f"morph_overrides {'->>' if is_text else '->'} '{column}'"
        values.append(f"{column} = coalesce({override}, lemma.{column})")
    op.execute(
        f"UPDATE lemma_sense SET {', '.join(values)} FROM lemma WHERE lemma.id = lemma_id"
    )
    op.drop_column("lemma_sense", "morph_overrides")
    # Now only what an import gave stays on the lemma.
    op.execute(
        "UPDATE lemma SET gloss = NULL, transitivity = '', affix_class = '[]' "
        "WHERE import_source_id IS NULL"
    )
    for column, _, imported in _MORPHOLOGY:
        if not imported:
            op.drop_column("lemma", column)


def _columns_to_overrides() -> None:
    """A lemma that wasn't imported had the values of its first sense."""
    for column, is_text, imported in _MORPHOLOGY:
        if not imported:
            _add_morphology_column("lemma", column, is_text)
    columns = [column for column, _, _ in _MORPHOLOGY]
    op.execute(
        "UPDATE lemma SET "
        + ", ".join(f"{c} = lemma_sense.{c}" for c in ("gloss", *columns))
        + " FROM lemma_sense WHERE lemma_id = lemma.id AND sense_index = 0 "
        "AND import_source_id IS NULL"
    )
    op.add_column(
        "lemma_sense",
        sa.Column(
            "morph_overrides",
            postgresql.JSONB,
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
    )
    pairs = ", ".join(f"'{c}', {c}" for c in columns)
    op.execute(f"UPDATE lemma_sense SET morph_overrides = jsonb_build_object({pairs})")
    for column in columns:
        op.drop_column("lemma_sense", column)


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
    _overrides_to_columns()
    for ref in _REFERENCES:
        _text_to_foreign_key(ref)
    for list_ in _LISTS:
        _list_to_table(list_)
    for name, table, columns in _UNIQUE:
        op.create_unique_constraint(name, table, [*columns, "pos_id"])
    op.add_column("source", sa.Column("ordering", sa.Integer))
    op.add_column(
        "voice_alias",
        sa.Column("ordering", sa.Integer, nullable=False, server_default=sa.text("0")),
    )


def downgrade() -> None:
    for table in ("voice_alias", "source"):
        op.drop_column(table, "ordering")
    for list_ in _LISTS:
        _table_to_list(list_)
    for ref in _REFERENCES:
        _foreign_key_to_text(ref)
    _columns_to_overrides()
    for name, table, columns in _UNIQUE:
        op.create_unique_constraint(name, table, [*columns, "pos"])
    for lookup in _LOOKUP_TABLES:
        op.drop_table(lookup)

    op.execute(
        "UPDATE lex_metadata SET value = '0.5.0' "
        "WHERE key = 'data_version' AND value = '0.6.0'"
    )
