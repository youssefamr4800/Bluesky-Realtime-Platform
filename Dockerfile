
# ---------- Build stage ----------
FROM python:3.12-slim AS builder

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Install dependencies first for better Docker layer caching
COPY pyproject.toml uv.lock README.md ./

RUN uv sync --frozen --no-dev --no-install-project

# Copy application source
COPY src ./src

# Install the application as a regular package (not editable)
RUN uv sync --frozen --no-dev --no-editable


# ---------- Runtime stage ----------
FROM python:3.12-slim AS runtime

WORKDIR /app

# Create a non-root user
RUN groupadd --system app && \
    useradd --system --gid app --create-home app

# Copy the installed virtual environment
COPY --from=builder --chown=app:app /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Run as non-root
USER app

# Start the ingestion service
ENTRYPOINT ["bluesky-realtime-platform"]
