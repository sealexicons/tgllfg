<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Parses are served as JSON node tables

F-structures are graphs with shared nodes, so nesting them would duplicate or loop. The
API returns each node once with an identifier and uses `{"$ref": "f3"}` for links, plus
a map from c-structure nodes to f-structure nodes.

## Considered Options

- RDF/Turtle with a SPARQL endpoint. A natural fit for graphs and for queries across
  parses, but the inspector does not need it. It can be added beside JSON later.

Details: `tlbe/src/tgllfg/api/v1/parse.py`.
