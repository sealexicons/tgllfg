# Copyright (c) 2025-2026 G & R Associates LLC
# SPDX-License-Identifier: MIT OR Apache-2.0

# The review app for Google Cloud Run. It is in this folder, not at the root
# like the others, because `gcloud run deploy --source review` needs it here.
#   docker build -t tgllfg-review review

FROM python:3.14-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.11.19 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src src
RUN uv sync --frozen --no-dev --no-editable

FROM python:3.14-slim
RUN useradd --system --uid 10001 review
WORKDIR /app
COPY --from=builder /app/.venv .venv
# Git ignores this file. `tgllfg audit questions` makes it.
COPY questions.json ./

# Without REVIEW_STORE the answers would go into a file in the container and
# be lost with it.
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    REVIEW_STORE=firestore
USER review

# Cloud Run sets $PORT and checks by itself that the app is up.
ENTRYPOINT ["tgllfg-review"]
CMD ["serve", "--host", "0.0.0.0"]
