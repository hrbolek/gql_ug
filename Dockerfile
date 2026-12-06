# syntax=docker/dockerfile:1
#
# gql_ug — federovany GraphQL subgraph.
#
# Multi-stage build:
#   builder  — vytvori venv a nainstaluje zavislosti (vcetne build toolchainu)
#   runtime  — jen Python + preneseny venv + aplikacni kod, bez toolchainu
#
# Velikost je snizena tim, ze:
#   - datove soubory (systemdata*.json) se do image nekopiruji,
#     pouzije se jen systemdata.min.json (30 kB) s ciselniky,
#   - .venv a testy jsou v .dockerignore,
#   - curl neni potreba, healthcheck pouziva Python.
#
# Venv je verzove nezavisly: obe stage pouzivaji stejny PYTHON_IMAGE,
# takze cesta k interpreteru v /opt/venv v runtime existuje.

ARG PYTHON_IMAGE=python:3.13-slim-bookworm

###############################################################
# Builder
###############################################################
FROM ${PYTHON_IMAGE} AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

# Build toolchain jen v teto fazi.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libffi-dev \
        libssl-dev \
        pkg-config \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH

WORKDIR /build
COPY requirements.txt ./
RUN pip install -r requirements.txt

###############################################################
# Runtime
###############################################################
FROM ${PYTHON_IMAGE} AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH=/opt/venv/bin:$PATH

# Runtime knihovny, ktere potrebuji nektere wheely.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv

WORKDIR /app

# Aplikacni kod. Datove soubory vyrazeny pres .dockerignore.
COPY . /app

# Jen minimalni ciselniky, aby sluzba nastartovala i bez volume.
COPY systemdata.min.json /app/systemdata.json

RUN groupadd --system app \
    && useradd --system --gid app --home-dir /app --shell /usr/sbin/nologin app \
    && chown -R app:app /app

USER app

EXPOSE 8000

HEALTHCHECK --interval=60s --timeout=10s --start-period=60s --retries=3 \
    CMD ["python", "-c", "import json,urllib.request; req=urllib.request.Request('http://localhost:8000/gql', data=json.dumps({'query':'query{__typename}'}).encode(), headers={'Content-Type':'application/json'}); urllib.request.urlopen(req, timeout=8)"]

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

