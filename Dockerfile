FROM ghcr.io/astral-sh/uv:latest AS uv_bin

FROM python:3.12-slim

WORKDIR /app

# Variables para optimizar Python y uv
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Copiamos uv desde la imagen oficial
COPY --from=uv_bin /uv /uvx /bin/

# Instalamos dependencias de sistema necesarias para compilar (ChromaDB/PyTorch)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiamos archivos de dependencias
COPY pyproject.toml uv.lock ./

# Instalamos dependencias creando un .venv (esto evita el ModuleNotFoundError)
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# Copiamos todo el código del proyecto
COPY . .

# IMPORTANTE: Agregamos el .venv al PATH para que 'python' use ese entorno
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH=/app

# Exponemos los puertos necesarios
EXPOSE 8000 8501
