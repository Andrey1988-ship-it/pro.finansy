FROM ubuntu:latest
LABEL authors="andrey"

ENTRYPOINT ["top", "-b"]

# --- Stage 1: Builder ---
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.5.1 /uv /bin/uv

WORKDIR /app
ARG OFFLINE_BUILD=false

COPY pyproject.toml README.md ./
COPY src ./src
COPY vendor* ./vendor/

RUN uv venv /opt/venv
ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN if [ "$OFFLINE_BUILD" = "true" ]; then \
        uv pip install --no-index --find-links=./vendor .; \
    else \
        uv pip install .; \
    fi

# --- Stage 2: Runtime ---
FROM python:3.12-slim AS runtime

RUN useradd --create-home --shell /bin/bash appuser
WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app/src ./src

ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app/src"
ENV PYTHONUNBUFFERED=1

USER appuser
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
