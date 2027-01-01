<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# The review app runs on Google Cloud, with Firestore

Fluent speakers check the parser's readings in a small web app ([`review/`](../../review/README.md)).
It runs on Google Cloud Run and keeps links and answers in Firestore. The parser and the inspector stay
self-hosted, as [ADR-0024](0024-ship-container-images.md) says.

The speakers need an address that works on their phones now, and the project's own servers don't exist
yet. The app is used by a few people for some weeks, needs nothing from the parser, and holds other
people's comments. So it gets a place of its own that costs almost nothing while nobody uses it and can
be deleted as a whole.

Firestore was chosen over PostgreSQL, which the project uses elsewhere, because of the fixed cost. The app
stores one small document for each speaker and needs no queries beyond "who has this link?".

## Considered Options

- The main application's stack, with Keycloak. Its servers aren't there yet, and speakers would need
  accounts.
- Cloud Run with Cloud SQL (PostgreSQL). The smallest database costs about $10 a month, used or not.
- AWS Lambda with DynamoDB. It costs as little, but takes more to set up and look after. With a
  PostgreSQL database it is about $14 to $18 a month.
- A form service. It can't show the questions in the way the method needs, and the answers would lie with
  one more company.

Prices are from 2027-01-01.

## Consequences

- The project depends on Google for this app, though not for the parser. All database code is in one
  module with four methods, and a second version of it uses a local file, so moving is cheap.
- Costs have no hard limit. One running copy at most, a spending cap on Cloud Run and an alert keep them
  small, but the cap works with a delay and doesn't cover Firestore.
- Whoever has a private link can answer as that speaker. Links can be cancelled one by one.
- Its image is built by Google from `review/Dockerfile`, for amd64, not with the arm64 images of the main
  application.

Details: [DEPLOY.md](../../review/DEPLOY.md).
