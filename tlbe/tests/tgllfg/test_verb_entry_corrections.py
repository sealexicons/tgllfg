# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Suffix forms and glosses of verbs, corrected from dictionaries (#328)."""

import pytest

from tgllfg.core.common import MorphAnalysis
from tgllfg.morph import analyze_tokens, load_morph_data
from tgllfg.text import tokenize


def _analyses(word: str) -> list[MorphAnalysis]:
    return analyze_tokens(tokenize(word))[0]


@pytest.mark.parametrize(("form", "lemma", "voice", "aspect"), [
    # A final glottal stop: no -h- before the suffix
    ("arugain", "aruga", "OV", "CTPL"),
    ("bahain", "baha", "AV", "CTPL"),
    ("bungguin", "bunggo", "OV", "CTPL"),
    ("duruin", "duro", "OV", "CTPL"),
    ("gambalain", "gambala", "OV", "CTPL"),
    ("gisiin", "gisi", "OV", "CTPL"),
    ("hasain", "hasa", "OV", "CTPL"),
    ("kailain", "kaila", "OV", "CTPL"),
    ("likhain", "likha", "OV", "CTPL"),
    ("nguyain", "nguya", "OV", "CTPL"),
    ("pawiin", "pawi", "OV", "CTPL"),
    ("pigain", "piga", "OV", "CTPL"),
    ("pipigain", "piga", "OV", "CTPL"),
    ("pinunlaan", "punla", "DV", "PFV"),
    ("suyuin", "suyo", "OV", "CTPL"),
    ("tagpuan", "tagpo", "DV", "CTPL"),
    # D between vowels
    ("kayurin", "kayod", "OV", "CTPL"),
    ("piniran", "pinid", "DV", "CTPL"),
    # A vowel is lost before the suffix
    ("masdan", "masid", "DV", "CTPL"),
    ("minasdan", "masid", "DV", "PFV"),
    ("kitlin", "kitil", "OV", "CTPL"),
    ("kitilin", "kitil", "OV", "CTPL"),
    ("sarhan", "sara", "DV", "CTPL"),
    ("sinarhan", "sara", "DV", "PFV"),
    ("sinasarhan", "sara", "DV", "IPFV"),
    ("sinarahan", "sara", "DV", "PFV"),
    ("pinasakyan", "sakay", "DV", "PFV"),
    ("pinasasakyan", "sakay", "DV", "IPFV"),
    # -in, not -an
    ("haranahin", "harana", "OV", "CTPL"),
])
def test_corrected_form(form: str, lemma: str, voice: str, aspect: str) -> None:
    assert (lemma, voice, aspect) in {
        (a.feats.get("LEMMA", a.lemma), a.feats["VOICE"], a.feats["ASPECT"])
        for a in _analyses(form) if a.pos == "VERB"
    }


@pytest.mark.parametrize("form", """
arugahin bahahin bungguhin duruhin gambalahin gisihin hasahin kailahin
likhahin nguyahin pawihin pigahin pinunlahan suyuhin tagpuhan
kayudin pinidan masidan sinakayan pinasakayan
haranahan
""".split())
def test_wrong_form_is_unknown(form: str) -> None:
    assert [a.pos for a in _analyses(form)] == ["_UNK"]


def test_confessing_is_not_matching() -> None:
    """*Magtapat* and *ipagtapat* are "confess"; the other forms are not."""
    glosses = {
        affix_class: root.gloss
        for root in load_morph_data().roots
        if root.citation == "tapat" and root.pos == "VERB"
        for affix_class in root.affix_class
    }
    confess = {c for c, gloss in glosses.items() if "confess" in gloss}
    assert confess == {"mag", "ipag_obj"}
    assert "match" in glosses["um"]
