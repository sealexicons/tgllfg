# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# tgllfg/morph/loader.py

"""Load the seed YAML lexicon under ``data/tgl/`` into a
:class:`tgllfg.morph.paradigms.MorphData` instance.

The on-disk format is one YAML file per data class — keeping each
file small so the linguist editing one paradigm doesn't see noise
from the rest. The loader is permissive about missing files (a
brand-new project may not yet have, say, ``sandhi.yaml``) but
strict about per-record shape: a malformed entry raises
``ValueError`` with the file path and record index in the message.
"""

from dataclasses import fields
from functools import cache
from pathlib import Path
from typing import Any

import yaml

from ..core.lexicon_loader import load_frames
from .paradigms import (
    MWE,
    AdjectiveCell,
    CliticPriority,
    MorphData,
    Operation,
    Particle,
    Pronoun,
    ProperName,
    Root,
    SandhiRule,
    Source,
    VerbalCell,
)

# Default location: <repo-root>/data/tgl. Resolved relative to this
# source file so the package works whether installed editable or not.
_DEFAULT_DATA_DIR = (
    Path(__file__).resolve().parents[3] / "data" / "tgl"
)

# Phase 9.C.pre — closed enums validated at load time. Typos in
# any of these fail-fast with a clear ``ValueError`` rather than
# silently propagating into downstream tools.
#
# Subclass: named-entity axis + optional gender axis. Each entry's
# ``subclass`` list may carry one named-entity tag and at most one
# gender tag, as in ``[NATIONAL, FEMALE]``. Names of people and places
# have a file of their own, ``names.yaml``, with one of ``_NAME_KINDS``.
_SUBCLASS_NAMED_ENTITY = frozenset({"LANGUAGE", "NATIONAL"})
_GENDERS = frozenset({"MALE", "FEMALE"})
_SUBCLASS_ALLOWED = _SUBCLASS_NAMED_ENTITY | _GENDERS
_NAME_KINDS = frozenset({"PERSON", "SURNAME", "PLACE"})
_NAME_FIELDS = frozenset(f.name for f in fields(ProperName))
_SOURCE_FIELDS = frozenset(f.name for f in fields(Source))
_MWE_FIELDS = frozenset(f.name for f in fields(MWE))

# Loan-source language. Empty (default) = native Tagalog.
_LOAN_ALLOWED = frozenset({"SPANISH", "ENGLISH", "CHINESE"})


def load_morph_data(data_dir: Path | None = None) -> MorphData:
    """Load the seed YAML lexicon. Missing files yield empty lists for
    that data class; missing directories yield an empty ``MorphData``
    so callers can see clear "no data" failures instead of crashes."""
    base = Path(data_dir) if data_dir is not None else _DEFAULT_DATA_DIR
    if not base.is_dir():
        return MorphData()

    # The seed lexicon is split by POS: verbs.yaml first (so the
    # paradigm-generating VERB roots get indexed in their original
    # order), then nouns.yaml, then adjectives.yaml. Together they
    # reproduce the iteration order of the pre-split
    # data/tgl/roots.yaml plus the Phase 5g adjective additions.
    roots = (
        _load_roots(base / "verbs.yaml")
        + _load_roots(base / "nouns.yaml")
        + _load_roots(base / "adjectives.yaml")
        # Phase 5n.C.3 Commit 3 (§18 L31): NUM-pos roots for the
        # cardinal numerals. These drive the ``tig_distrib``
        # paradigm cell (and any future ``base_pos: NUM``
        # paradigms). Bare-NUM lookup continues to come from
        # ``particles.yaml``; the NUM-roots are paradigm inputs
        # only — they are NOT indexed as bare surfaces.
        + _load_roots(base / "numerals.yaml")
    )
    _check_synonyms(roots, base)
    return MorphData(
        roots=roots,
        names=_load_names(base / "names.yaml"),
        paradigm_cells=_load_paradigm_cells(base / "paradigms.yaml"),
        adjective_cells=_load_adjective_cells(base / "adj_paradigms.yaml"),
        particles=_load_particles(base / "particles.yaml"),
        pronouns=_load_pronouns(base / "pronouns.yaml"),
        sandhi_rules=_load_sandhi_rules(base / "sandhi.yaml"),
        mwes=_load_mwes(base / "mwe.yaml"),
        frames=load_frames(base / "lexicon"),
        clitic_priorities=_load_clitic_priorities(base / "clitics.yaml"),
    )


def load_sources(data_dir: Path | None = None) -> list[Source]:
    """Load ``sources.yaml``. The parser doesn't need it, so it isn't in
    :class:`MorphData`. A missing file yields ``[]``."""
    path = (Path(data_dir) if data_dir is not None else _DEFAULT_DATA_DIR) / "sources.yaml"
    out: list[Source] = []
    seen: set[str] = set()
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        short_name = _require(rec, "short_name", where)
        _require(rec, "full_citation", where)
        _check_text_fields(rec, _SOURCE_FIELDS, where)
        if short_name in seen:
            raise ValueError(f"{where}: the source {short_name!r} is listed twice")
        seen.add(short_name)
        out.append(Source(**rec))
    return out


@cache
def _known_sources() -> frozenset[str]:
    """The short names that ``source`` allows, whatever the data directory."""
    return frozenset(s.short_name for s in load_sources())


def _read_yaml(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        loaded = yaml.safe_load(fh)
    if loaded is None:
        return []
    if not isinstance(loaded, list):
        raise ValueError(
            f"{path}: expected top-level list, got {type(loaded).__name__}"
        )
    for i, rec in enumerate(loaded):
        if not isinstance(rec, dict):
            raise ValueError(f"{path}[{i}]: expected mapping, got {type(rec).__name__}")
    return loaded


def _require(record: dict[str, Any], key: str, where: str) -> Any:
    if key not in record:
        raise ValueError(f"{where}: missing required field {key!r}")
    return record[key]


def _check_text_fields(
    record: dict[str, Any], allowed: frozenset[str], where: str
) -> None:
    """Reject a ``record`` with other fields than ``allowed``, or with a
    value that isn't text."""
    if unknown := record.keys() - allowed:
        raise ValueError(f"{where}: unknown field {sorted(unknown, key=str)}")
    for field, value in record.items():
        if not (isinstance(value, str) and value):
            raise ValueError(f"{where}: {field!r} must be text, not {value!r}")


def _check_value(
    field: str, value: str, allowed: frozenset[str], where: str
) -> None:
    """Reject a ``value`` that isn't ``allowed``. Empty means not given."""
    if value and value not in allowed:
        raise ValueError(
            f"{where}: unknown {field} {value!r}; allowed: {sorted(allowed)}"
        )


def _load_names(path: Path) -> list[ProperName]:
    out: list[ProperName] = []
    seen: set[str] = set()
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        name = _require(rec, "name", where)
        _require(rec, "kind", where)
        _check_text_fields(rec, _NAME_FIELDS, where)
        _check_value("kind", rec["kind"], _NAME_KINDS, where)
        _check_value("gender", rec.get("gender", ""), _GENDERS, where)
        _check_value("source", rec.get("source", ""), _known_sources(), where)
        if not name[:1].isupper():
            raise ValueError(f"{where}: the name {name!r} needs a capital")
        if name.lower() in seen:
            raise ValueError(f"{where}: the name {name!r} is listed twice")
        seen.add(name.lower())
        out.append(ProperName(**rec))
    return out


def _load_roots(path: Path) -> list[Root]:
    out: list[Root] = []
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        affix_class_raw = rec.get("affix_class", [])
        if not isinstance(affix_class_raw, list):
            raise ValueError(f"{where}: 'affix_class' must be a list")
        sandhi_flags_raw = rec.get("sandhi_flags", [])
        if not isinstance(sandhi_flags_raw, list):
            raise ValueError(f"{where}: 'sandhi_flags' must be a list")
        suffix_stem_raw = rec.get("suffix_stem", "")
        if not isinstance(suffix_stem_raw, str):
            raise ValueError(f"{where}: 'suffix_stem' must be a string")
        redup_syllables_raw = rec.get("redup_syllables", [])
        if not isinstance(redup_syllables_raw, list):
            raise ValueError(f"{where}: 'redup_syllables' must be a list")
        feats_raw = rec.get("feats", {})
        if not isinstance(feats_raw, dict):
            raise ValueError(f"{where}: 'feats' must be a mapping")
        synonyms_raw = rec.get("synonyms", [])
        if not isinstance(synonyms_raw, list):
            raise ValueError(f"{where}: 'synonyms' must be a list")
        # Phase 9.C.pre — subclass / source / loan. (``orth_variants``
        # was loader-validated until Phase 9.X.pre-1.21 — see
        # ``Root`` for the migration to ``feats: {LEMMA: ...}``.)
        subclass_raw = rec.get("subclass", [])
        if not isinstance(subclass_raw, list):
            raise ValueError(f"{where}: 'subclass' must be a list")
        for atom in subclass_raw:
            if atom in _NAME_KINDS:
                raise ValueError(
                    f"{where}: subclass {atom!r} is for a name; "
                    "names belong in names.yaml"
                )
            if atom not in _SUBCLASS_ALLOWED:
                raise ValueError(
                    f"{where}: unknown subclass atom {atom!r}; "
                    f"allowed: {sorted(_SUBCLASS_ALLOWED)}"
                )
        named_entity_tags = [
            a for a in subclass_raw if a in _SUBCLASS_NAMED_ENTITY
        ]
        gender_tags = [
            a for a in subclass_raw if a in _GENDERS
        ]
        if len(named_entity_tags) > 1:
            raise ValueError(
                f"{where}: at most one named-entity tag in 'subclass'; "
                f"got {named_entity_tags!r}"
            )
        if len(gender_tags) > 1:
            raise ValueError(
                f"{where}: at most one gender tag in 'subclass'; "
                f"got {gender_tags!r}"
            )
        source_raw = rec.get("source", "")
        _check_value("source", source_raw, _known_sources(), where)
        loan_raw = rec.get("loan", "")
        _check_value("loan", loan_raw, _LOAN_ALLOWED, where)
        # 9.X.pre-1.21: reject lingering ``orth_variants`` YAML
        # usage — the field was removed; variants must now declare
        # a separate root entry with ``feats: {LEMMA: <canonical>}``.
        if "orth_variants" in rec:
            raise ValueError(
                f"{where}: 'orth_variants' field was removed in "
                f"Phase 9.X.pre-1.21; declare a separate root entry "
                f"with feats: {{LEMMA: <canonical>}} instead"
            )
        out.append(Root(
            citation=_require(rec, "citation", where),
            pos=_require(rec, "pos", where),
            gloss=rec.get("gloss", ""),
            transitivity=rec.get("transitivity", ""),
            affix_class=list(affix_class_raw),
            sandhi_flags=list(sandhi_flags_raw),
            suffix_stem=suffix_stem_raw,
            redup_syllables=list(redup_syllables_raw),
            feats=dict(feats_raw),
            synonyms=list(synonyms_raw),
            subclass=list(subclass_raw),
            source=source_raw,
            loan=loan_raw,
        ))
    return out


def _check_synonyms(roots: list[Root], base: Path) -> None:
    """Reject a synonym that isn't another root with the same part of
    speech. The database refers to it by ID."""
    known = {(r.citation, r.pos) for r in roots}
    for r in roots:
        for synonym in r.synonyms:
            if synonym == r.citation:
                raise ValueError(f"{base}: {r.citation!r} is listed as its own synonym")
            if (synonym, r.pos) not in known:
                raise ValueError(
                    f"{base}: {r.citation!r}: the synonym {synonym!r} isn't a {r.pos} root"
                )


def _load_paradigm_cells(path: Path) -> list[VerbalCell]:
    out: list[VerbalCell] = []
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        ops_raw = rec.get("operations", [])
        if not isinstance(ops_raw, list):
            raise ValueError(f"{where}: 'operations' must be a list")
        operations = [
            Operation(op=_require(o, "op", f"{where}.operations[{j}]"),
                      value=o.get("value", ""))
            for j, o in enumerate(ops_raw)
        ]
        feats_raw = rec.get("feats", {})
        if not isinstance(feats_raw, dict):
            raise ValueError(f"{where}: 'feats' must be a mapping")
        # Phase 5n.C.3 Commit 1: ``base_pos`` discriminates verbal vs
        # non-verbal paradigm cells. VERB cells (the legacy default)
        # still require ``voice`` and ``aspect``; NOUN / ADJ / PRON
        # cells are non-verbal derivations and skip those fields.
        base_pos = rec.get("base_pos", "VERB")
        if base_pos == "VERB":
            voice = _require(rec, "voice", where)
            aspect = _require(rec, "aspect", where)
        else:
            voice = rec.get("voice", "")
            aspect = rec.get("aspect", "")
        out.append(VerbalCell(
            base_pos=base_pos,
            pos=rec.get("pos", ""),
            voice=voice,
            aspect=aspect,
            mood=rec.get("mood", "IND"),
            transitivity=rec.get("transitivity", ""),
            affix_class=rec.get("affix_class", ""),
            operations=operations,
            notes=rec.get("notes", ""),
            feats=dict(feats_raw),
            lemma_redup_hyphen=bool(rec.get("lemma_redup_hyphen", False)),
        ))
    return out


def _load_adjective_cells(path: Path) -> list[AdjectiveCell]:
    out: list[AdjectiveCell] = []
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        ops_raw = rec.get("operations", [])
        if not isinstance(ops_raw, list):
            raise ValueError(f"{where}: 'operations' must be a list")
        operations = [
            Operation(op=_require(o, "op", f"{where}.operations[{j}]"),
                      value=o.get("value", ""))
            for j, o in enumerate(ops_raw)
        ]
        feats_raw = rec.get("feats", {})
        if not isinstance(feats_raw, dict):
            raise ValueError(f"{where}: 'feats' must be a mapping")
        out.append(AdjectiveCell(
            affix_class=rec.get("affix_class", ""),
            operations=operations,
            notes=rec.get("notes", ""),
            feats=dict(feats_raw),
        ))
    return out


def _load_particles(path: Path) -> list[Particle]:
    out: list[Particle] = []
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        affix_class_raw = rec.get("affix_class", [])
        if not isinstance(affix_class_raw, list):
            raise ValueError(f"{where}: 'affix_class' must be a list")
        out.append(Particle(
            surface=_require(rec, "surface", where),
            pos=_require(rec, "pos", where),
            feats=dict(rec.get("feats", {})),
            is_clitic=bool(rec.get("is_clitic", False)),
            clitic_class=rec.get("clitic_class", ""),
            affix_class=list(affix_class_raw),
        ))
    return out


def _load_pronouns(path: Path) -> list[Pronoun]:
    out: list[Pronoun] = []
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        affix_class_raw = rec.get("affix_class", [])
        if not isinstance(affix_class_raw, list):
            raise ValueError(f"{where}: 'affix_class' must be a list")
        out.append(Pronoun(
            surface=_require(rec, "surface", where),
            feats=dict(rec.get("feats", {})),
            is_clitic=bool(rec.get("is_clitic", False)),
            affix_class=list(affix_class_raw),
        ))
    return out


def _load_sandhi_rules(path: Path) -> list[SandhiRule]:
    out: list[SandhiRule] = []
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        out.append(SandhiRule(
            description=_require(rec, "description", where),
            pattern=rec.get("pattern", ""),
            replacement=rec.get("replacement", ""),
            context=rec.get("context", ""),
        ))
    return out


def _load_clitic_priorities(path: Path) -> list[CliticPriority]:
    out: list[CliticPriority] = []
    seen: set[str] = set()
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        surface = _require(rec, "surface", where)
        priority = _require(rec, "priority", where)
        texts = {k: v for k, v in rec.items() if k != "priority"}
        _check_text_fields(texts, frozenset({"surface", "notes"}), where)
        if type(priority) is not int:  # ``True`` is an ``int`` too
            raise ValueError(f"{where}: 'priority' must be a whole number, not {priority!r}")
        if surface != surface.lower():
            raise ValueError(f"{where}: the clitic {surface!r} must be in lower case")
        if surface in seen:
            raise ValueError(f"{where}: the clitic {surface!r} is listed twice")
        seen.add(surface)
        out.append(CliticPriority(**rec))
    return out


def _load_mwes(path: Path) -> list[MWE]:
    out: list[MWE] = []
    seen: set[tuple[str, str]] = set()
    for i, rec in enumerate(_read_yaml(path)):
        where = f"{path}[{i}]"
        surface = _require(rec, "surface", where)
        pos = _require(rec, "pos", where)
        texts = {k: v for k, v in rec.items() if k != "feats"}
        _check_text_fields(texts, _MWE_FIELDS, where)
        _check_value("loan", rec.get("loan", ""), _LOAN_ALLOWED, where)
        if not isinstance(rec.get("feats", {}), dict):
            raise ValueError(f"{where}: 'feats' must be a mapping")
        mwe = MWE(**rec)
        if (mwe.norm, pos) in seen:
            raise ValueError(f"{where}: {surface!r} is listed twice as {pos}")
        seen.add((mwe.norm, pos))
        out.append(mwe)
    return out


__all__ = ["load_morph_data"]
