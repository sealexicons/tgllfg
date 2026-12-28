# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Store argument frames, the order of clitics, and multiword expressions.

Revision ID: 0011
Revises: 0010
Create Date: 2026-12-28

Nothing has filled ``lex_entry`` until now. A frame can belong to a
particle, such as *dapat*, and it has what the YAML says besides the
values that follow from that: the voice, whether it is transitive, the
extra constraints, and the name of its intrinsic profile.
Its ``jsonb`` columns become ``json``, which keeps the order of keys.

``clitic_priority`` has the entries of ``clitics.yaml``, and
``multiword_expression`` those of ``mwe.yaml``. The parser read both files
with either backend.

``tgllfg lex seed`` has to follow.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0011"
down_revision: str | Sequence[str] | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_FRAME_JSON = (
    "a_structure",
    "morph_constraints",
    "intrinsic_classification",
    "default_mapping",
)


def _store_frames_as(type_: str) -> None:
    for column in _FRAME_JSON:
        op.execute(
            f"ALTER TABLE lex_entry ALTER COLUMN {column} TYPE {type_} USING {column}::{type_}"
        )


def _refer_to_sense(ondelete: str | None) -> None:
    op.drop_constraint("lex_entry_lemma_sense_id_fkey", "lex_entry", type_="foreignkey")
    op.create_foreign_key(
        "lex_entry_lemma_sense_id_fkey",
        "lex_entry",
        "lemma_sense",
        ["lemma_sense_id"],
        ["id"],
        ondelete=ondelete,
    )


def upgrade() -> None:
    op.create_table(
        "intrinsic_profile",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("name", sa.Text, nullable=False, unique=True),
        sa.Column("classification", postgresql.JSON, nullable=False),
    )
    _store_frames_as("json")
    _refer_to_sense("CASCADE")
    op.alter_column("lex_entry", "lemma_sense_id", nullable=True)
    op.alter_column("lex_entry", "intrinsic_classification", nullable=True)
    for column in (
        sa.Column(
            "particle_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("particle.id", ondelete="CASCADE"),
        ),
        sa.Column("voice", sa.Text),
        sa.Column("transitive", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("extra_constraints", postgresql.JSON),
        sa.Column(
            "intrinsic_profile_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("intrinsic_profile.id"),
        ),
        sa.Column("ordering", sa.Integer, nullable=False, server_default=sa.text("0")),
    ):
        op.add_column("lex_entry", column)
    op.create_check_constraint(
        "ck_lex_entry_one_word", "lex_entry", "num_nonnulls(lemma_sense_id, particle_id) = 1"
    )
    op.create_index("ix_lex_entry_particle", "lex_entry", ["particle_id"])

    op.create_table(
        "clitic_priority",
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
        sa.Column("surface", sa.Text, nullable=False),
        sa.Column("priority", sa.Integer, nullable=False),
        sa.Column("notes", sa.Text),
        sa.Column("ordering", sa.Integer, nullable=False),
        sa.UniqueConstraint(
            "language_id", "surface", name="uq_clitic_priority_lang_surface"
        ),
    )

    op.create_table(
        "multiword_expression",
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
        sa.Column("surface", sa.Text, nullable=False),
        sa.Column("pos", sa.Text, nullable=False),
        sa.Column("gloss", sa.Text),
        sa.Column("features", postgresql.JSON, nullable=False),
        sa.Column("loan_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("loan.id")),
        sa.Column("ordering", sa.Integer, nullable=False),
        sa.UniqueConstraint(
            "language_id",
            "surface",
            "pos",
            name="uq_multiword_expression_lang_surface_pos",
        ),
    )


def downgrade() -> None:
    op.drop_table("multiword_expression")
    op.drop_table("clitic_priority")

    # Version 0.4.0 has no frames, and no place for those of particles.
    op.execute("DELETE FROM lex_entry")
    op.drop_index("ix_lex_entry_particle", table_name="lex_entry")
    op.drop_constraint("ck_lex_entry_one_word", "lex_entry", type_="check")
    for column in (
        "ordering",
        "intrinsic_profile_id",
        "extra_constraints",
        "transitive",
        "voice",
        "particle_id",
    ):
        op.drop_column("lex_entry", column)
    op.alter_column("lex_entry", "intrinsic_classification", nullable=False)
    op.alter_column("lex_entry", "lemma_sense_id", nullable=False)
    _refer_to_sense(None)
    _store_frames_as("jsonb")
    op.drop_table("intrinsic_profile")
    op.execute(
        "UPDATE lex_metadata SET value = '0.4.0' "
        "WHERE key = 'data_version' AND value = '0.5.0'"
    )
