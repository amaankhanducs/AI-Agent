FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev curl && \
    rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy project definition and install deps
COPY pyproject.toml ./
RUN uv pip install --system --no-cache ".[dev]" 2>/dev/null || \
    pip install --no-cache-dir \
    "fastapi[standard]>=0.115.0" \
    "uvicorn[standard]>=0.32.0" \
    "sqlmodel>=0.0.22" \
    "asyncpg>=0.30.0" \
    "sqlalchemy[asyncio]>=2.0.36" \
    "greenlet>=3.1.0" \
    "psycopg2-binary>=2.9.10" \
    "pydantic>=2.10.0" \
    "pydantic-settings>=2.6.0" \
    "python-jose[cryptography]>=3.3.0" \
    "passlib[bcrypt]>=1.7.4" \
    "bcrypt>=4.2.0" \
    "cryptography>=44.0.0" \
    "openai>=1.55.0" \
    "pymilvus>=2.4.0" \
    "boto3>=1.35.0" \
    "langchain>=0.3.0" \
    "langchain-community>=0.3.0" \
    "langchain-text-splitters>=0.3.0" \
    "pypdf>=5.0.0" \
    "docx2txt" \
    "python-multipart>=0.0.12" \
    "structlog>=24.4.0" \
    "alembic>=1.14.0" \
    "httpx>=0.28.0" \
    "aiofiles>=24.1.0" \
    "email-validator>=2.0.0" \
    "pytest>=8.3.0" \
    "pytest-asyncio>=0.24.0"

COPY . .

# Create storage directory for local file storage (when S3 not configured)
RUN mkdir -p /app/storage

EXPOSE 8000

CMD ["uvicorn", "ai_agent.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
