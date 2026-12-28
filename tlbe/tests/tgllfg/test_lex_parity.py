# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The database has everything that the YAML files under ``data/tgl/`` say.

``test_lex_adapter.py`` compares what the parser gets from each backend.
Here, every key of every entry is compared with the database, whether the
parser uses it or not. The files are read without the loaders, which ignore
some unknown keys, and the tables with SQL.

A file or a key that no query in ``_SEQUENCES`` covers is a difference, so a
new one fails here until the database has a place for it.
"""

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
import yaml
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from tgllfg.lex.seed import _DEFAULT_DATA_DIR

type Entry = dict[str, Any]
type Files = dict[str, list[Entry]]


@dataclass(frozen=True)
class _Sequence:
    """Files whose entries, one file after the other, are the rows of
    ``query``. Its columns have the names of the keys."""

    files: tuple[str, ...]
    query: str
    # What the lack of a key means, if not that there is no value.
    defaults: Mapping[str, Any] = field(default_factory=dict)
    # Puts an entry in the form that the database has.
    convert: Callable[[Entry], Entry] = lambda entry: entry


def _names(owner: str, lookup: str, alias: str) -> str:
    """The list of names in the table ``<owner>_<lookup>`` for one row."""
    return (
        f"(SELECT json_agg(v.name ORDER BY i.position) FROM {owner}_{lookup} i "
        f"JOIN {lookup} v ON v.id = i.{lookup}_id WHERE i.{owner}_id = {alias}.id)"
    )


def _with_whole_operations(entry: Entry) -> Entry:
    """An operation without a value has an empty one in the database."""
    return entry | {
        "operations": [{"op": None, "value": ""} | op for op in entry.get("operations", [])]
    }


_SPECIFICATIONS = {"+": True, "-": False, "~": None}


def _frame(entry: Entry) -> Entry:
    """The database has the voice among the constraints too, and ``[r, o]``
    as ``true``, ``false`` and ``null``."""
    out = dict(entry)
    if "morph_constraints" in out and "voice" in out:
        out["morph_constraints"] = out["morph_constraints"] | {"VOICE": out["voice"]}
    if "intrinsic_classification" in out:
        out["intrinsic_classification"] = {
            role: [_SPECIFICATIONS.get(value, value) for value in values]
            for role, values in out["intrinsic_classification"].items()
        }
    return out


_SEQUENCES = (
    _Sequence(
        ("verbs.yaml", "nouns.yaml", "adjectives.yaml", "numerals.yaml"),
        f"""
        SELECT l.citation_form AS citation, pos.name AS pos, s.gloss, t.name AS transitivity,
            {_names("lemma_sense", "affix_class", "s")} AS affix_class,
            {_names("lemma_sense", "sandhi_flag", "s")} AS sandhi_flags,
            s.suffix_stem, s.redup_syllables, s.feats,
            (SELECT json_agg(other.citation_form ORDER BY i.position)
             FROM lemma_sense_synonym i JOIN lemma other ON other.id = i.synonym_id
             WHERE i.lemma_sense_id = s.id) AS synonyms,
            {_names("lemma_sense", "subclass", "s")} AS subclass,
            source.short_name AS source, loan.name AS loan
        FROM lemma_sense s
        JOIN lemma l ON l.id = s.lemma_id
        JOIN part_of_speech pos ON pos.id = l.pos_id
        LEFT JOIN transitivity t ON t.id = s.transitivity_id
        LEFT JOIN source ON source.id = s.source_id
        LEFT JOIN loan ON loan.id = s.loan_id
        ORDER BY s.ordering
        """,
    ),
    _Sequence(
        ("names.yaml",),
        """
        SELECT n.name, k.name AS kind, g.name AS gender, n.gloss, source.short_name AS source
        FROM proper_name n
        JOIN name_kind k ON k.id = n.kind_id
        LEFT JOIN gender g ON g.id = n.gender_id
        LEFT JOIN source ON source.id = n.source_id
        ORDER BY n.ordering
        """,
    ),
    _Sequence(
        ("paradigms.yaml",),
        """
        SELECT base.name AS base_pos, pos.name AS pos, v.name AS voice, a.name AS aspect,
            m.name AS mood, t.name AS transitivity, ac.name AS affix_class, c.operations,
            c.feats, c.lemma_redup_hyphen, c.notes
        FROM paradigm_cell c
        JOIN part_of_speech base ON base.id = c.base_pos_id
        LEFT JOIN part_of_speech pos ON pos.id = c.pos_id
        LEFT JOIN voice v ON v.id = c.voice_id
        LEFT JOIN aspect a ON a.id = c.aspect_id
        LEFT JOIN mood m ON m.id = c.mood_id
        LEFT JOIN transitivity t ON t.id = c.transitivity_id
        LEFT JOIN affix_class ac ON ac.id = c.affix_class_id
        WHERE c.kind = 'VERBAL'
        ORDER BY c.ordering
        """,
        {"base_pos": "VERB", "mood": "IND", "lemma_redup_hyphen": False},
        _with_whole_operations,
    ),
    _Sequence(
        ("adj_paradigms.yaml",),
        """
        SELECT ac.name AS affix_class, c.operations, c.feats, c.notes
        FROM paradigm_cell c LEFT JOIN affix_class ac ON ac.id = c.affix_class_id
        WHERE c.kind = 'ADJECTIVAL'
        ORDER BY c.ordering
        """,
        convert=_with_whole_operations,
    ),
    _Sequence(
        ("particles.yaml",),
        f"""
        SELECT p.surface, pos.name AS pos, p.features AS feats, p.is_clitic,
            cc.name AS clitic_class, {_names("particle", "affix_class", "p")} AS affix_class
        FROM particle p
        JOIN part_of_speech pos ON pos.id = p.pos_id
        LEFT JOIN clitic_class cc ON cc.id = p.clitic_class_id
        ORDER BY p.ordering
        """,
        {"is_clitic": False},
    ),
    _Sequence(
        ("pronouns.yaml",),
        f"""
        SELECT p.surface, p.features AS feats, p.is_clitic,
            {_names("pronoun", "affix_class", "p")} AS affix_class
        FROM pronoun p
        ORDER BY p.ordering
        """,
        {"is_clitic": False},
    ),
    _Sequence(
        ("clitics.yaml",),
        "SELECT surface, priority, notes FROM clitic_priority ORDER BY ordering",
    ),
    _Sequence(
        ("mwe.yaml",),
        """
        SELECT e.surface, pos.name AS pos, e.gloss, e.features AS feats, loan.name AS loan
        FROM multiword_expression e
        JOIN part_of_speech pos ON pos.id = e.pos_id
        LEFT JOIN loan ON loan.id = e.loan_id
        ORDER BY e.ordering
        """,
    ),
    _Sequence(
        ("sandhi.yaml",),
        """
        SELECT conditions ->> 'description' AS description, conditions ->> 'context' AS context,
            pattern, replacement
        FROM sandhi_rule ORDER BY ordering
        """,
    ),
    _Sequence(
        ("affixes.yaml",),
        # ``affix.position`` is the place in the file.
        """
        SELECT shape, type AS position, features, notes FROM affix ORDER BY affix.position
        """,
    ),
    _Sequence(
        ("voice_aliases.yaml",),
        """
        SELECT a.label, v.name AS voice, a.appl, a.caus, a.notes
        FROM voice_alias a JOIN voice v ON v.id = a.voice_id
        ORDER BY a.ordering
        """,
    ),
    _Sequence(
        ("sources.yaml",),
        # Without those that only an import gave.
        """
        SELECT short_name, full_citation FROM source
        WHERE ordering IS NOT NULL ORDER BY ordering
        """,
    ),
    _Sequence(
        (
            "lexicon/intransitive_av.yaml",
            "lexicon/plain_transitive.yaml",
            "lexicon/applicative.yaml",
            "lexicon/causative.yaml",
            "lexicon/control.yaml",
        ),
        # A frame with an inflected spelling is for the word of its ``LEMMA``.
        """
        SELECT coalesce(s.feats ->> 'LEMMA', l.citation_form, p.features ->> 'LEMMA', p.surface)
                AS lemma,
            v.name AS voice, e.transitive, e.pred_template AS pred, e.a_structure,
            e.default_mapping AS gf_defaults, e.extra_constraints,
            CASE WHEN e.extra_constraints IS NULL THEN e.morph_constraints END
                AS morph_constraints,
            profile.name AS intrinsic, e.intrinsic_classification
        FROM lex_entry e
        LEFT JOIN lemma_sense s ON s.id = e.lemma_sense_id
        LEFT JOIN lemma l ON l.id = s.lemma_id
        LEFT JOIN particle p ON p.id = e.particle_id
        LEFT JOIN voice v ON v.id = e.voice_id
        LEFT JOIN intrinsic_profile profile ON profile.id = e.intrinsic_profile_id
        ORDER BY e.ordering
        """,
        {"transitive": True},
        _frame,
    ),
)


class _Loader(yaml.SafeLoader):
    """A loader that refuses a key given twice in one mapping."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
        seen = set()
        for key, _ in node.value:
            if key.value in seen:
                raise yaml.constructor.ConstructorError(
                    problem=f"{key.value!r} is given twice", problem_mark=key.start_mark
                )
            seen.add(key.value)
        return super().construct_mapping(node, deep)


def _read_files(data_dir: Path) -> Files:
    """The entries of every YAML file, by its path in ``data_dir``."""
    return {
        path.relative_to(data_dir).as_posix(): yaml.load(
            path.read_text(encoding="utf-8"), _Loader
        )
        for path in sorted(data_dir.rglob("*"))
        if path.suffix in {".yaml", ".yml"}
    }


async def _read_database(engine: AsyncEngine) -> list[list[Entry]]:
    """The rows for each of ``_SEQUENCES``."""
    async with engine.connect() as conn:
        return [
            [dict(row) for row in (await conn.execute(text(s.query))).mappings()]
            for s in _SEQUENCES
        ]


def _comparable(value: Any) -> str:
    """Two values are equal only if their keys are in the same order, and a
    whole number isn't equal to a truth value. No value is like an empty one."""
    return json.dumps(None if value in ("", [], {}) else value)


def _differences(files: Files, database: list[list[Entry]]) -> list[str]:
    covered = {file for sequence in _SEQUENCES for file in sequence.files}
    out = [f"{file}: no table has it" for file in sorted(files.keys() - covered)]
    out += [f"{file}: missing" for file in sorted(covered - files.keys())]
    for sequence, rows in zip(_SEQUENCES, database, strict=True):
        entries = [
            (f"{file}[{i}]", entry)
            for file in sequence.files
            for i, entry in enumerate(files.get(file, []))
        ]
        if len(entries) != len(rows):
            out.append(f"{sequence.files}: {len(entries)} entries, {len(rows)} rows")
        for (where, entry), row in zip(entries, rows, strict=False):
            out += [f"{where}: no column has {key!r}" for key in entry if key not in row]
            expected = {**sequence.defaults, **sequence.convert(entry)}
            out += [
                f"{where}: {key!r} is {expected.get(key)!r}, but {value!r} in the database"
                for key, value in row.items()
                if _comparable(expected.get(key)) != _comparable(value)
            ]
    return out


@pytest.mark.postgres
async def test_the_database_has_every_key_of_every_yaml_file(
    seeded_engine: AsyncEngine,
) -> None:
    files = _read_files(_DEFAULT_DATA_DIR)
    assert all(files.values()), "a file without entries proves nothing"
    differences = _differences(files, await _read_database(seeded_engine))
    assert not differences, "\n".join(differences[:20])


def _changed(value: Any) -> Any:
    """``value`` with a small change."""
    match value:
        case bool():
            return not value
        case int():
            return value + 1
        case str():
            return value + "x"
        case list():
            return [*value, value[-1]]
        case dict():
            return {**value, "X": "x"}
    raise TypeError(f"no change for {value!r}")


@pytest.mark.postgres
async def test_the_comparison_finds_every_kind_of_difference(
    seeded_engine: AsyncEngine,
) -> None:
    """Change the YAML of one entry at a time, for every key that a file
    uses, and the comparison finds it."""
    files = _read_files(_DEFAULT_DATA_DIR)
    database = await _read_database(seeded_engine)

    def found(file: str, entries: list[Entry]) -> list[str]:
        return _differences({**files, file: entries}, database)

    assert found("lexicon/proverbs.yaml", []) == ["lexicon/proverbs.yaml: no table has it"]
    for file, entries in files.items():
        assert found(file, [entries[0] | {"glos": "x"}, *entries[1:]]) == [
            f"{file}[0]: no column has 'glos'"
        ]
        assert found(file, [entries[1], entries[0], *entries[2:]]), f"order in {file}"
        assert found(file, entries[:-1]), f"missing entry in {file}"
        for key in sorted({key for entry in entries for key in entry}):
            # The entry with the longest value, so that it has an order.
            i, value = max(
                ((i, entry[key]) for i, entry in enumerate(entries) if key in entry),
                key=lambda pair: len(pair[1]) if isinstance(pair[1], list | dict) else 0,
            )
            variants = [_changed(value)]
            if isinstance(value, dict) and len(value) > 1:
                variants.append(dict(reversed(value.items())))
            if isinstance(value, list) and len(value) > 1:
                variants.append(value[::-1])
            for variant in variants:
                changed = [*entries]
                changed[i] = entries[i] | {key: variant}
                assert found(file, changed), f"{file}[{i}]: {key!r} as {variant!r}"


def test_a_key_given_twice_is_an_error(tmp_path: Path) -> None:
    """YAML would keep the last value and lose the first."""
    (tmp_path / "nouns.yaml").write_text(
        "- citation: aso\n  gloss: dog\n  gloss: cat\n", encoding="utf-8"
    )
    with pytest.raises(yaml.constructor.ConstructorError, match="'gloss' is given twice"):
        _read_files(tmp_path)
