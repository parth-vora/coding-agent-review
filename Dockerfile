FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project
COPY agent ./agent

ENV PATH=/app/.venv/bin:$PATH PYTHONPATH=/work/src
RUN useradd -m agent && mkdir /work /out && chown agent /work /out \
    && git config --system user.name agent && git config --system user.email agent@localhost \
    && git config --system --add safe.directory '*'
USER agent
WORKDIR /work
