# =============================================================================
# Multi-stage Dockerfile for Nebula-X
# Stage 1 — builder: install dependencies and compile wheels
# Stage 2 — runtime: lean image with only what's needed to run
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1: Builder
# ---------------------------------------------------------------------------
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build tools needed for compiled dependencies (asyncpg, orjson, etc.)
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Copy only dependency metadata first (better layer caching)
COPY pyproject.toml ./

# Install production dependencies into a wheel cache
RUN pip install --no-cache-dir --upgrade pip && \
    pip wheel --no-cache-dir --wheel-dir=/build/wheels .[dev]

# ---------------------------------------------------------------------------
# Stage 2: Runtime
# ---------------------------------------------------------------------------
FROM python:3.12-slim AS runtime

# Security: run as non-root user
RUN groupadd --gid 1000 nebula && \
    useradd --uid 1000 --gid nebula --create-home nebula

WORKDIR /app

# Install only the runtime system library for asyncpg
RUN apt-get update && \
    apt-get install -y --no-install-recommends libpq5 && \
    rm -rf /var/lib/apt/lists/*

# Copy pre-built wheels from builder and install
COPY --from=builder /build/wheels /tmp/wheels
COPY pyproject.toml ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir /tmp/wheels/*.whl && \
    rm -rf /tmp/wheels

# Copy application source
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./

# Install the project itself (editable so the src layout is respected)
RUN pip install --no-cache-dir -e .

# Switch to non-root user
USER nebula

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; r = httpx.get('http://localhost:8000/health'); r.raise_for_status()" || exit 1

CMD ["uvicorn", "nebula_x.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
