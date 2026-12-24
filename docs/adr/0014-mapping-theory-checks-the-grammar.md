<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Mapping theory checks the grammar's functions instead of assigning them

Grammar rules assign grammatical functions directly. Lexical Mapping Theory (Bresnan &
Kanerva) then derives the expected mapping from argument structure and voice, and the
two are compared. The grammar stays readable and the theory still exposes disagreements.

## Considered Options

- Letting the mapping assign functions, so that rules would only identify roles.

## Consequences

- A missing subject or a doubly mapped role blocks a parse. Any other disagreement is
  reported as `lmt-mismatch`, which does not block.
- One function is assigned after solving: *sa*-phrases become typed obliques.

Details: [lmt.md](../../tlbe/docs/lmt.md).
