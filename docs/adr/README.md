<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Architecture decision records

Decisions that are hard to reverse, surprising without context, and the result of a real
trade-off. Each file records the decision as it stands now. When a decision changes, add
a new ADR and mark the old one superseded.

Analyses of individual constructions are in
[analysis-choices.md](../../tlbe/docs/analysis-choices.md), and feature definitions are
in [definitions.md](../../tlbe/docs/definitions.md).

## Grammar

- [ADR-0001](0001-four-voice-system.md): Four voices, with applicative and causative as
  separate features
- [ADR-0002](0002-ng-non-pivot-is-core-object.md): The *ng*-marked non-pivot is a core
  object, not an oblique agent
- [ADR-0003](0003-relativize-subjects-only.md): Only subjects relativize, through a gap
- [ADR-0004](0004-ma-adjectives-are-adjectives.md): *Ma-* adjectives are adjectives that
  can be predicates, not stative verbs
- [ADR-0005](0005-existentials-are-clause-typing-particles.md): Existentials are
  clause-typing particles, and possession is an existential
- [ADR-0006](0006-coordination-has-no-predicate.md): A coordinate structure is a new
  f-structure without a predicate
- [ADR-0007](0007-gapping-shares-the-predicate.md): Gapped clauses share the first
  clause's predicate
- [ADR-0008](0008-reflexives-bound-by-actor.md): *Sarili* is bound by the actor, inside
  the reflexive noun phrase
- [ADR-0009](0009-noun-phrases-share-the-noun-f-structure.md): A noun phrase shares one
  f-structure with its case marker and noun
- [ADR-0030](0030-actor-voice-without-an-object.md): Actor-voice verbs don't need an
  object
- [ADR-0031](0031-gap-in-a-wanted-clause.md): The gap can be the subject of a wanted
  clause
- [ADR-0032](0032-tried-clause-is-the-subject.md): What is tried or feared is the subject
  of the verb

## Engine

- [ADR-0010](0010-reorder-clitics-before-parsing.md): Second-position clitics are
  reordered before parsing
- [ADR-0011](0011-strict-category-matching.md): A category matches only if it carries
  every feature the rule asks for
- [ADR-0012](0012-atomic-unification.md): A failed unification leaves the graph
  unchanged
- [ADR-0013](0013-functional-uncertainty-only-reads.md): Functional uncertainty finds
  structure but never creates it
- [ADR-0014](0014-mapping-theory-checks-the-grammar.md): Mapping theory checks the
  grammar's functions instead of assigning them
- [ADR-0015](0015-bounded-forest-search.md): Forest search is capped, by rule and by
  sentence

## Lexicon and morphology

- [ADR-0016](0016-python-morphology-rules.md): Morphology is a Python rule cascade, not
  a finite-state transducer
- [ADR-0017](0017-yaml-lexicon-optional-postgres.md): YAML holds the lexicon; PostgreSQL
  is an optional copy
- [ADR-0018](0018-grammar-rules-in-python.md): Grammar rules are Python code, not data
- [ADR-0019](0019-features-belong-to-senses.md): Lexical features belong to a sense, not
  a lemma
- [ADR-0020](0020-boolean-features.md): Yes/no features are Python booleans listed in
  one catalogue
- [ADR-0021](0021-paradigms-are-opt-in.md): Roots opt in to each paradigm
- [ADR-0022](0022-prefix-hyphenation-policy.md): Hyphens after *mag-*, *nag-* and *pag-*
  are significant
- [ADR-0029](0029-guess-names-from-capitals.md): Unknown capitalized words are guessed
  to be names

## Engineering

- [ADR-0023](0023-monorepo.md): Backend and inspector share one repository
- [ADR-0024](0024-ship-container-images.md): The project ships container images, not a
  Python package
- [ADR-0034](0034-review-app-on-google-cloud.md): The review app runs on Google Cloud, with
  Firestore
- [ADR-0025](0025-audit-instead-of-gold-evaluation.md): A corpus audit guards coverage
  instead of gold-standard scoring
- [ADR-0033](0033-judged-sample-measures-correctness.md): A judged random sample measures
  how often parses are right
- [ADR-0026](0026-gate-performance-on-forest-size.md): CI gates performance on forest
  size, not time
- [ADR-0027](0027-json-node-tables.md): Parses are served as JSON node tables
- [ADR-0028](0028-local-token-verification.md): The API verifies Keycloak tokens itself
  and can run anonymously
