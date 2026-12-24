<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# The project ships container images, not a Python package

The target is self-hosted Kubernetes on three Mac Mini M4 machines, so the deliverables
are arm64 images for the API and for nginx serving the built inspector. The parser is
used through its API and command line, not imported by other projects.

## Considered Options

- Publishing a wheel to PyPI.
- Static hosting on S3 and CloudFront. Possible later if traffic calls for it.

## Consequences

- Production manifests are future work (Phase 100).

Details: [architecture.md](../../tlbe/docs/architecture.md).
