<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Backend and inspector share one repository

`tlbe/` (Python) and `tlfe/` (TypeScript) are sibling trees with their own tools and
path-filtered CI. The inspector's client is generated from the backend's `openapi.json`,
so an API change and its client land together.

## Considered Options

- Separate repositories for the UI, API and library. The trees are kept separable in
  case that is wanted later.

Details: [architecture.md](../../tlbe/docs/architecture.md).
