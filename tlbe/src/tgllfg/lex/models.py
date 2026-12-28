# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""SQLAlchemy 2.x ORM models for the §6.2 lexicon schema.

These are authored *to match* the hand-written Alembic baseline
(``alembic/versions/0001_baseline.py``); the migration is the source
of truth, not the models. ``Base.metadata`` deliberately excludes the
``alembic_version`` table that Alembic manages on its own.

Naming: the plan's ``metadata`` table is ``lex_metadata`` here to
avoid collision with ``Base.metadata``. The plan's ``data_version``
field is the row keyed by ``data_version`` in ``lex_metadata.value``.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSON, JSONB, UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, MappedColumn, mapped_column


class Base(DeclarativeBase):
    pass


_UUID_PK_DEFAULT = text("gen_random_uuid()")

# Features are ``JSON``, not ``JSONB``, which doesn't keep the order of keys.
# The parser builds equations in that order.

# ``paradigm_cell.kind``: a ``VerbalCell`` or an ``AdjectiveCell``.
VERBAL_KIND = "VERBAL"
ADJECTIVAL_KIND = "ADJECTIVAL"


class Language(Base):
    __tablename__ = "language"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    iso_code: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class Source(Base):
    """``ordering`` is the place in ``sources.yaml``, or NULL if the
    source is not in it, but came from an import, for example."""

    __tablename__ = "source"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    short_name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    full_citation: Mapped[str] = mapped_column(Text, nullable=False)
    ordering: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)


class LookupTable(Base):
    """A table that gives an ID to each value of a field."""

    __abstract__ = True
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)


class Loan(LookupTable):
    """A language that a word or expression was borrowed from."""

    __tablename__ = "loan"


class Subclass(LookupTable):
    __tablename__ = "subclass"


class NameKind(LookupTable):
    __tablename__ = "name_kind"


class Gender(LookupTable):
    __tablename__ = "gender"


class PartOfSpeech(LookupTable):
    __tablename__ = "part_of_speech"


class Transitivity(LookupTable):
    __tablename__ = "transitivity"


class Voice(LookupTable):
    __tablename__ = "voice"


class Aspect(LookupTable):
    __tablename__ = "aspect"


class Mood(LookupTable):
    __tablename__ = "mood"


class CliticClass(LookupTable):
    __tablename__ = "clitic_class"


class AffixClass(LookupTable):
    __tablename__ = "affix_class"


class SandhiFlag(LookupTable):
    __tablename__ = "sandhi_flag"


class IntrinsicProfile(LookupTable):
    """A named classification of roles, with the values it stands for.

    ``classification`` maps each role to its ``[r, o]``, where ``null``
    is unspecified. The values are constants in ``core/lexicon.py``.
    """

    __tablename__ = "intrinsic_profile"
    classification: Mapped[Any] = mapped_column(JSON, nullable=False)


class Lemma(Base):
    """A word with its part of speech.

    What the YAML says about it is in its senses. ``gloss``,
    ``transitivity_id``, ``import_source_id`` and the rows of
    ``LemmaAffixClass`` are what ``tgllfg lex import`` gave. Seeding never
    deletes a lemma that has an ``import_source_id``.
    """

    __tablename__ = "lemma"
    __table_args__ = (
        UniqueConstraint("language_id", "citation_form", "pos_id", name="uq_lemma_lang_form_pos"),
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    citation_form: Mapped[str] = mapped_column(Text, nullable=False)
    pos_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("part_of_speech.id"), nullable=False
    )
    gloss: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    import_source_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("source.id")
    )
    transitivity_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("transitivity.id")
    )


def _owner(table: str) -> MappedColumn[UUID]:
    """The row of ``table`` that has the list. The list goes with it."""
    return mapped_column(
        PG_UUID(as_uuid=True), ForeignKey(f"{table}.id", ondelete="CASCADE"), primary_key=True
    )


def _item(table: str) -> MappedColumn[UUID]:
    """The row of ``table`` that is an item in the list."""
    return mapped_column(PG_UUID(as_uuid=True), ForeignKey(f"{table}.id"), nullable=False)


class LemmaAffixClass(Base):
    """One item in the list of affix classes that an import gave a lemma."""

    __tablename__ = "lemma_affix_class"
    lemma_id: Mapped[UUID] = _owner("lemma")
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    affix_class_id: Mapped[UUID] = _item("affix_class")


class ProperName(Base):
    """The name of a person or place, from ``names.yaml``."""

    __tablename__ = "proper_name"
    __table_args__ = (
        UniqueConstraint("language_id", "name", name="uq_proper_name_lang_name"),
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    kind_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("name_kind.id"), nullable=False
    )
    gender_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("gender.id")
    )
    gloss: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("source.id")
    )
    ordering: Mapped[int] = mapped_column(Integer, nullable=False)


class LemmaSense(Base):
    """One linguistically distinct sense of a Lemma.

    A polysemous lemma has one ``lemma`` row plus N ``lemma_sense`` rows;
    a monosemous lemma has the same one lemma row plus exactly one
    sense at ``sense_index = 0``. A lemma that only an import gave has
    none. Per-sense ``feats`` is the
    discriminator that prior Phase 5f writes had to drop because the
    schema couldn't carry it.

    ``ordering`` is the entry's place in the YAML, or NULL if seeding
    didn't write it.
    """

    __tablename__ = "lemma_sense"
    __table_args__ = (
        UniqueConstraint("lemma_id", "sense_index", name="uq_lemma_sense_lemma_index"),
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    lemma_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("lemma.id", ondelete="CASCADE"),
        nullable=False,
    )
    sense_index: Mapped[int] = mapped_column(Integer, nullable=False)
    feats: Mapped[Any] = mapped_column(
        JSON, nullable=False, server_default=text("'{}'::json")
    )
    transitivity_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("transitivity.id")
    )
    suffix_stem: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("''"))
    redup_syllables: Mapped[Any] = mapped_column(
        JSONB, nullable=False, server_default=text("'[]'::jsonb")
    )
    ordering: Mapped[int | None] = mapped_column(Integer)
    gloss: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("source.id")
    )
    loan_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("loan.id")
    )
    notes: Mapped[str | None] = mapped_column(Text)


class LemmaSenseAffixClass(Base):
    """One item in the list of affix classes of a sense."""

    __tablename__ = "lemma_sense_affix_class"
    lemma_sense_id: Mapped[UUID] = _owner("lemma_sense")
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    affix_class_id: Mapped[UUID] = _item("affix_class")


class LemmaSenseSandhiFlag(Base):
    """One item in the list of sandhi flags of a sense."""

    __tablename__ = "lemma_sense_sandhi_flag"
    lemma_sense_id: Mapped[UUID] = _owner("lemma_sense")
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    sandhi_flag_id: Mapped[UUID] = _item("sandhi_flag")


class LemmaSenseSubclass(Base):
    """One item in the list of subclasses of a sense."""

    __tablename__ = "lemma_sense_subclass"
    lemma_sense_id: Mapped[UUID] = _owner("lemma_sense")
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    subclass_id: Mapped[UUID] = _item("subclass")


class LemmaSenseSynonym(Base):
    """One item in the list of synonyms of a sense. It refers to a lemma,
    because the YAML doesn't say which sense of the synonym is meant."""

    __tablename__ = "lemma_sense_synonym"
    lemma_sense_id: Mapped[UUID] = _owner("lemma_sense")
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    synonym_id: Mapped[UUID] = _item("lemma")


class LexEntry(Base):
    """An argument frame, from ``data/tgl/lexicon/``.

    It belongs to a sense, or to a particle: *dapat* and *gusto* "want"
    are verbs in ``particles.yaml``. ``morph_constraints`` has all the
    constraints. ``extra_constraints`` has those that the YAML adds to the
    ones that follow from ``voice`` and ``transitive``, or is NULL if the
    YAML gives all of them. ``intrinsic_classification`` is NULL if the
    frame has a named profile. ``ordering`` is the place in the YAML.
    """

    __tablename__ = "lex_entry"
    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(lemma_sense_id, particle_id) = 1", name="ck_lex_entry_one_word"
        ),
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    lemma_sense_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("lemma_sense.id", ondelete="CASCADE")
    )
    particle_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("particle.id", ondelete="CASCADE")
    )
    voice_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("voice.id")
    )
    transitive: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )
    pred_template: Mapped[str] = mapped_column(Text, nullable=False)
    a_structure: Mapped[Any] = mapped_column(JSON, nullable=False)
    morph_constraints: Mapped[Any] = mapped_column(JSON, nullable=False)
    extra_constraints: Mapped[Any | None] = mapped_column(JSON(none_as_null=True))
    intrinsic_profile_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("intrinsic_profile.id")
    )
    intrinsic_classification: Mapped[Any | None] = mapped_column(JSON(none_as_null=True))
    default_mapping: Mapped[Any | None] = mapped_column(JSON(none_as_null=True))
    ordering: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    notes: Mapped[str | None] = mapped_column(Text)


class Affix(Base):
    __tablename__ = "affix"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    shape: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(Text, nullable=False)
    features: Mapped[Any] = mapped_column(JSON, nullable=False)
    position: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)


class Paradigm(Base):
    __tablename__ = "paradigm"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)


class ParadigmSlot(Base):
    __tablename__ = "paradigm_slot"
    paradigm_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("paradigm.id", ondelete="CASCADE"),
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    affix_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("affix.id"), nullable=False
    )


class SandhiRule(Base):
    __tablename__ = "sandhi_rule"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    pattern: Mapped[str] = mapped_column(Text, nullable=False)
    replacement: Mapped[str] = mapped_column(Text, nullable=False)
    conditions: Mapped[Any] = mapped_column(JSONB, nullable=False)
    ordering: Mapped[int] = mapped_column(Integer, nullable=False)


class Particle(Base):
    __tablename__ = "particle"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    surface: Mapped[str] = mapped_column(Text, nullable=False)
    pos_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("part_of_speech.id"), nullable=False
    )
    features: Mapped[Any] = mapped_column(JSON, nullable=False)
    is_clitic: Mapped[bool] = mapped_column(Boolean, nullable=False)
    clitic_class_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("clitic_class.id")
    )
    ordering: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    notes: Mapped[str | None] = mapped_column(Text)


class ParticleAffixClass(Base):
    """One item in the list of affix classes of a particle."""

    __tablename__ = "particle_affix_class"
    particle_id: Mapped[UUID] = _owner("particle")
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    affix_class_id: Mapped[UUID] = _item("affix_class")


class Pronoun(Base):
    __tablename__ = "pronoun"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    surface: Mapped[str] = mapped_column(Text, nullable=False)
    features: Mapped[Any] = mapped_column(JSON, nullable=False)
    is_clitic: Mapped[bool] = mapped_column(Boolean, nullable=False)
    ordering: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))


class PronounAffixClass(Base):
    """One item in the list of affix classes of a pronoun."""

    __tablename__ = "pronoun_affix_class"
    pronoun_id: Mapped[UUID] = _owner("pronoun")
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    affix_class_id: Mapped[UUID] = _item("affix_class")


class CliticPriority(Base):
    """The place of a clitic among several, from ``clitics.yaml``."""

    __tablename__ = "clitic_priority"
    __table_args__ = (
        UniqueConstraint("language_id", "surface", name="uq_clitic_priority_lang_surface"),
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    surface: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    ordering: Mapped[int] = mapped_column(Integer, nullable=False)


class MultiwordExpression(Base):
    """Several words that the parser reads as one, from ``mwe.yaml``."""

    __tablename__ = "multiword_expression"
    __table_args__ = (
        UniqueConstraint(
            "language_id",
            "surface",
            "pos_id",
            name="uq_multiword_expression_lang_surface_pos",
        ),
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    surface: Mapped[str] = mapped_column(Text, nullable=False)
    pos_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("part_of_speech.id"), nullable=False
    )
    gloss: Mapped[str | None] = mapped_column(Text)
    features: Mapped[Any] = mapped_column(JSON, nullable=False)
    loan_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("loan.id")
    )
    ordering: Mapped[int] = mapped_column(Integer, nullable=False)


class Example(Base):
    __tablename__ = "example"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    source_ref: Mapped[str | None] = mapped_column(Text)
    expected_c: Mapped[Any | None] = mapped_column(JSONB)
    expected_f: Mapped[Any | None] = mapped_column(JSONB)
    expected_a: Mapped[Any | None] = mapped_column(JSONB)
    notes: Mapped[str | None] = mapped_column(Text)


class VoiceAlias(Base):
    __tablename__ = "voice_alias"
    __table_args__ = (
        UniqueConstraint("language_id", "label", name="uq_voice_alias_lang_label"),
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    label: Mapped[str] = mapped_column(Text, nullable=False)
    voice_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("voice.id"), nullable=False
    )
    appl: Mapped[str | None] = mapped_column(Text)
    caus: Mapped[str | None] = mapped_column(Text)
    ordering: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    notes: Mapped[str | None] = mapped_column(Text)


class ParadigmCellRow(Base):
    """Operational view of a paradigm cell.

    The §6.2 ``paradigm`` / ``paradigm_slot`` / ``affix`` triple
    describes affix inventories abstractly. This table mirrors the
    ``ParadigmCell`` shape consumed by ``morph.analyzer.generate_form``:
    one row per (voice, aspect, mood, transitivity, affix_class) cell,
    with the ordered operation list stored as JSONB. A cell of
    ``ADJECTIVAL_KIND`` has no voice, aspect, mood or transitivity.
    """

    __tablename__ = "paradigm_cell"
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, server_default=_UUID_PK_DEFAULT
    )
    language_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("language.id"), nullable=False
    )
    kind: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'VERBAL'"))
    base_pos_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("part_of_speech.id"), nullable=False
    )
    pos_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("part_of_speech.id")
    )
    voice_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("voice.id")
    )
    aspect_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("aspect.id")
    )
    mood_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("mood.id")
    )
    transitivity_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("transitivity.id")
    )
    affix_class_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("affix_class.id")
    )
    operations: Mapped[Any] = mapped_column(JSONB, nullable=False)
    feats: Mapped[Any] = mapped_column(
        JSON, nullable=False, server_default=text("'{}'::json")
    )
    lemma_redup_hyphen: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    ordering: Mapped[int] = mapped_column(Integer, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class LexMetadata(Base):
    __tablename__ = "lex_metadata"
    key: Mapped[str] = mapped_column(Text, primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)


__all__ = [
    "ADJECTIVAL_KIND",
    "VERBAL_KIND",
    "Affix",
    "AffixClass",
    "Aspect",
    "Base",
    "CliticClass",
    "CliticPriority",
    "Example",
    "Gender",
    "IntrinsicProfile",
    "Language",
    "Lemma",
    "LemmaAffixClass",
    "LemmaSense",
    "LemmaSenseAffixClass",
    "LemmaSenseSandhiFlag",
    "LemmaSenseSubclass",
    "LemmaSenseSynonym",
    "LexEntry",
    "LexMetadata",
    "Loan",
    "LookupTable",
    "Mood",
    "MultiwordExpression",
    "NameKind",
    "Paradigm",
    "ParadigmCellRow",
    "ParadigmSlot",
    "PartOfSpeech",
    "Particle",
    "ParticleAffixClass",
    "Pronoun",
    "PronounAffixClass",
    "ProperName",
    "SandhiFlag",
    "SandhiRule",
    "Source",
    "Subclass",
    "Transitivity",
    "Voice",
    "VoiceAlias",
]
