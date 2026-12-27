# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Phase 5g Commit 4: lex inventory expansion (~30 adjectives).

Roadmap §12.1 calls for a ~30–50 high-frequency adjective inventory
covering size / shape / colour / evaluative / sensory / quality
dimensions. Phase 5g Commit 1 seeded 6 entries (``ganda``,
``talino``, ``tanda``, ``liit``, ``taas``, ``bilis``); Commit 4
expands to 30 by adding 24 entries.

Adjective dimensions covered (Phase 5g — colour deferred because
common Tagalog colour terms ``puti`` / ``itim`` / ``pula`` /
``dilaw`` etc. are bare adjectives that don't take ``ma-``;
they need a separate paradigm or a non-paradigmatic ADJ-class
treatment, which lands in Phase 5h or a dedicated commit):

* **Size**: ``laki``, ``liit``, ``taas``, ``baba``, ``haba``,
  ``ikli``, ``lapad``, ``kapal``, ``nipis``  (9)
* **Quality**: ``ganda``, ``talino``, ``tanda``, ``bilis``,
  ``bait``, ``sipag``, ``tamad``, ``tapang``, ``lakas``,
  ``hina``, ``linis``  (11)
* **Sensory**: ``init``, ``lamig``, ``sarap``, ``ingay``,
  ``bango``, ``baho``  (6)
* **Evaluative**: ``saya``, ``lungkot``, ``yaman``, ``hirap``  (4)

Eight roots also exist in ``verbs.yaml`` as INTR "be X" stative
verbs or as TR/INTR verbs with a distinct sense (``baba`` "go
down, descend", ``linis`` "clean (TR)"). The Phase 5g additive
policy leaves verbs.yaml untouched; the ADJ entries produce the
``ma + root`` surface that the verbal paradigm doesn't generate.
"""

import pytest

from tgllfg.core.common import FStructure, Token
from tgllfg.morph import Analyzer, load_morph_data
from tgllfg.core.pipeline import parse_text


def _tok(s: str) -> Token:
    return Token(surface=s, norm=s.lower(), start=0, end=len(s))


# === Per-dimension inventory tables =====================================

SIZE = [
    ("laki",  "malaki",  "big, large"),
    ("liit",  "maliit",  "small"),
    ("taas",  "mataas",  "high, tall"),
    ("baba",  "mababa",  "low"),
    ("haba",  "mahaba",  "long"),
    ("ikli",  "maikli",  "short (in length)"),
    ("lapad", "malapad", "wide, broad"),
    ("kapal", "makapal", "thick"),
    ("nipis", "manipis", "thin"),
]

QUALITY = [
    ("ganda",  "maganda",  "beautiful"),
    ("talino", "matalino", "intelligent"),
    ("tanda",  "matanda",  "old"),
    ("bilis",  "mabilis",  "quick, fast"),
    ("bait",   "mabait",   "kind, well-behaved"),
    ("sipag",  "masipag",  "diligent, industrious"),
    ("tamad",  "matamad",  "lazy"),
    ("tapang", "matapang", "brave"),
    ("lakas",  "malakas",  "strong"),
    ("hina",   "mahina",   "weak"),
    ("linis",  "malinis",  "clean"),
]

SENSORY = [
    ("init",  "mainit",  "hot"),
    ("lamig", "malamig", "cold"),
    ("sarap", "masarap", "delicious, tasty"),
    ("ingay", "maingay", "noisy"),
    ("bango", "mabango", "fragrant"),
    ("baho",  "mabaho",  "smelly, foul"),
]

EVALUATIVE = [
    ("saya",    "masaya",    "happy, joyful"),
    ("lungkot", "malungkot", "sad"),
    ("yaman",   "mayaman",   "wealthy, rich"),
    ("hirap",   "mahirap",   "poor, difficult"),
]

ALL_INVENTORY = SIZE + QUALITY + SENSORY + EVALUATIVE


# === Per-dimension surface coverage =====================================


class TestSizeDimension:
    @pytest.mark.parametrize("root,surface,_gloss", SIZE)
    def test_surface_analyzes_as_adj(
        self, root: str, surface: str, _gloss: str
    ) -> None:
        analyzer = Analyzer.from_default()
        out = analyzer.analyze_one(_tok(surface))
        adj = [a for a in out if a.pos == "ADJ"]
        assert len(adj) == 1
        assert adj[0].lemma == root
        assert adj[0].feats.get("PREDICATIVE") is True
        assert adj[0].feats.get("LEMMA") == root


class TestQualityDimension:
    @pytest.mark.parametrize("root,surface,_gloss", QUALITY)
    def test_surface_analyzes_as_adj(
        self, root: str, surface: str, _gloss: str
    ) -> None:
        analyzer = Analyzer.from_default()
        out = analyzer.analyze_one(_tok(surface))
        adj = [a for a in out if a.pos == "ADJ"]
        assert len(adj) == 1
        assert adj[0].lemma == root


class TestSensoryDimension:
    @pytest.mark.parametrize("root,surface,_gloss", SENSORY)
    def test_surface_analyzes_as_adj(
        self, root: str, surface: str, _gloss: str
    ) -> None:
        analyzer = Analyzer.from_default()
        out = analyzer.analyze_one(_tok(surface))
        adj = [a for a in out if a.pos == "ADJ"]
        assert len(adj) == 1
        assert adj[0].lemma == root


class TestEvaluativeDimension:
    @pytest.mark.parametrize("root,surface,_gloss", EVALUATIVE)
    def test_surface_analyzes_as_adj(
        self, root: str, surface: str, _gloss: str
    ) -> None:
        analyzer = Analyzer.from_default()
        out = analyzer.analyze_one(_tok(surface))
        adj = [a for a in out if a.pos == "ADJ"]
        assert len(adj) == 1
        assert adj[0].lemma == root


# === Inventory totals ====================================================


class TestInventoryTotals:
    """Sanity checks on the full lexicon shape after Commit 4.

    Phase 5h Commit 2 adds three non-productive ADJ entries
    (``pareho`` / ``magkapareho`` / ``magkaiba`` — equative-identity
    predicates with ``affix_class: []``). The Phase 5g inventory of
    30 ``ma_adj``-opting roots is unchanged; Phase 5h additions are
    counted separately by affix_class to keep this test stable
    across Phase 5g and Phase 5h+.

    Phase 5n.A Commit 1 (be-X-root pruning, §18 L35) migrates 9
    pure-adjectival roots from verbs.yaml to adjectives.yaml under
    a new "Body / condition" section, all opting into ``ma_adj``;
    the count rises from 30 to 39.
    """

    def test_forty_one_ma_adj_roots(self) -> None:
        """Phase 5g seeded 30 ADJ roots opting into ``ma_adj``;
        Phase 5n.A Commit 1 added 9 (bingi / bulag / galit / ginaw /
        gulat / gutom / hilo / tibay / tigang) for 39; Phase 5n.C.3
        Commit 8 (§18 L38) added ``dali`` for 40; Phase 8.C adds
        ``tigas`` for 41; Phase 8.L adds 3 (bagsik / buti / payat)
        for 44; Phase 9.F adds 4 (aga / bigat / husay / runong)
        for 48 (audit-surfaced ma-ADJ predicates: maaga / mabigat
        / mahusay / marunong); Phase 9.X.pre-1.8 adds 9 (hilig /
        hiya / ilap / ingat / lalim / lumanay / sama / tamis / tapat)
        for 57; Phase 9.X.pre-1.18 adds 1 (sagana) for 58;
        Phase 9.X.pre-1.30 adds 6 (asim / bagal / dulas / galing /
        hinog / layo) for 64 (audit-surfaced ma-ADJ predicates:
        maasim / mabagal / madulas / magaling / mahinog / malayo);
        Phase 10.J.post-7.3 adds 1 (sungit) for 65; issue #272 adds 3 (damdamin / dilim / tindi) for 68;
        issue #284 adds 6 (galang / lambot / lapit / mantika / sakit / ulan) for 74;
        issue #292 adds 5 (araw / gulo / hangin / liwanag / ulap) for 79.
        """
        data = load_morph_data()
        ma_adj_roots = [
            r for r in data.roots
            if r.pos == "ADJ" and "ma_adj" in r.affix_class
        ]
        assert len(ma_adj_roots) == 79, (
            f"expected 79 ma_adj-opting ADJ roots (30 Phase 5g "
            f"+ 9 Phase 5n.A C1 + 1 Phase 5n.C.3 C8 + 1 Phase 8.C "
            f"+ 3 Phase 8.L + 4 Phase 9.F + 9 Phase 9.X.pre-1.8 "
            f"+ 1 Phase 9.X.pre-1.18 + 6 Phase 9.X.pre-1.30 "
            f"+ 1 Phase 10.J.post-7.3 sungit + 3 issue #272 + 6 issue #284 "
            f"+ 5 issue #292); "
            f"got {len(ma_adj_roots)}"
        )

    def test_phase5g_inventory_lemmas_present(self) -> None:
        """The full 30-entry Phase 5g inventory is a subset of the
        loaded ADJ roots. Phase 5h Commit 2 entries (non-productive
        equative-identity predicates) are allowed as extras and
        verified separately in test_phase5h_equative.py."""
        data = load_morph_data()
        adj_lemmas = {r.citation for r in data.roots if r.pos == "ADJ"}
        expected = {entry[0] for entry in ALL_INVENTORY}
        missing = expected - adj_lemmas
        assert not missing, f"missing Phase 5g ADJ lemmas: {sorted(missing)}"


# === Multi-POS coexistence (Phase 5g additive policy) ====================
#
# Eight roots in the inventory also have VERB entries in verbs.yaml.
# Phase 5g doesn't touch verbs.yaml; both analyses coexist.


COEXIST_ROOTS = [
    # (root, adj_surface, an existing verbal_surface that shouldn't disappear)
    ("ganda",   "maganda",  "gumanda"),     # AV PFV inchoative
    ("bilis",   "mabilis",  "bumilis"),     # AV PFV inchoative
    ("lakas",   "malakas",  "lumakas"),     # AV PFV inchoative
    ("yaman",   "mayaman",  "yumaman"),     # AV PFV inchoative
    ("ingay",   "maingay",  "ingay"),       # bare not generated; check verbal forms exist
]


class TestVerbalCoexistence:
    """For roots shared between adjectives.yaml and verbs.yaml,
    both POS analyses are produced. The ADJ surface is the
    productive ``ma + root``; the verbal surface is the inchoative
    ``-um-`` form (``gumanda`` "become beautiful", ``bumilis``
    "become quick", ``lumakas`` "become strong", ``yumaman`` "become
    wealthy"). Phase 5n.A Commit 1 slimmed these four roots'
    ``affix_class`` to ``[um]`` so the only verbal reading is the
    inchoative; the prior ``ma-NVOL`` cells (``naganda`` /
    ``magaganda`` / ``mayaman`` etc.) no longer fire as VERB."""

    @pytest.mark.parametrize("root,adj_surface,verb_surface", COEXIST_ROOTS[:4])
    def test_inchoative_um_form_still_parses(
        self, root: str, adj_surface: str, verb_surface: str
    ) -> None:
        analyzer = Analyzer.from_default()
        out = analyzer.analyze_one(_tok(verb_surface))
        verbs = [a for a in out if a.pos == "VERB"]
        assert any(a.lemma == root for a in verbs), (
            f"verbal surface {verb_surface!r} for root {root!r} "
            f"should still produce a VERB analysis after Phase 5g"
        )

    @pytest.mark.parametrize("root,adj_surface,_verb_surface", COEXIST_ROOTS)
    def test_adj_surface_only_adj(
        self, root: str, adj_surface: str, _verb_surface: str
    ) -> None:
        # The bare ``ma + root`` surface is ADJ-only — no verbal
        # paradigm cell produces this form.
        analyzer = Analyzer.from_default()
        out = analyzer.analyze_one(_tok(adj_surface))
        verbs = [a for a in out if a.pos == "VERB"]
        adj = [a for a in out if a.pos == "ADJ"]
        assert verbs == [], (
            f"adj surface {adj_surface!r} should produce no VERB "
            f"analysis; got {[(a.pos, a.lemma) for a in out]}"
        )
        assert len(adj) == 1


# === Integration: full-sentence parse for one adj per dimension ==========


class TestSentenceIntegration:
    """Sample one adjective per dimension and verify a complete
    predicative-adj sentence parse using the Phase 5g Commit 3
    rule. This pins the inventory expansion to the existing
    grammar-rule layer."""

    @pytest.mark.parametrize("text,expected_lemma", [
        # SIZE
        ("Malaki ang bahay.",   "laki"),
        ("Mababa ang bundok.",  "baba"),
        # QUALITY
        ("Mabait ang bata.",    "bait"),
        ("Masipag ang nanay.",  "sipag"),
        ("Matapang ang lalaki.", "tapang"),
        ("Malinis ang aklat.",  "linis"),
        # SENSORY
        ("Mainit ang kape.",    "init"),
        ("Malamig ang tubig.",  "lamig"),
        ("Masarap ang isda.",   "sarap"),
        # EVALUATIVE
        ("Masaya ang bata.",    "saya"),
        ("Mahirap ang trabaho.", "hirap"),
    ])
    def test_parses_with_correct_adj_lemma(
        self, text: str, expected_lemma: str
    ) -> None:
        parses = parse_text(text, n_best=1)
        assert parses, f"no parse for {text!r}"
        f = parses[0][1]
        assert f.feats.get("PRED") == "ADJ <SUBJ>"
        assert f.feats.get("ADJ_LEMMA") == expected_lemma
        assert f.feats.get("PREDICATIVE") is True
        subj = f.feats.get("SUBJ")
        assert isinstance(subj, FStructure)
        assert subj.feats.get("CASE") == "NOM"
