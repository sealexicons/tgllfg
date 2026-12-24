<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# The API verifies Keycloak tokens itself and can run anonymously

The API caches Keycloak's public keys and checks each token locally, so requests do not
depend on a call to Keycloak. `AUTH_MODE=anonymous`, the default in the development
stack, grants every role so that the inspector and parser can be worked on without
logging in.

## Considered Options

- Asking Keycloak to validate every request.

## Consequences

- A revoked token stays valid until it expires.
- Any deployment that is not local must set `AUTH_MODE=keycloak`.

Details: [architecture.md](../../tlbe/docs/architecture.md).
