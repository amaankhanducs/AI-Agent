"""Application configuration — 12-factor app settings loaded from environment."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables and .env file.

    All values can be overridden via environment variables. Secrets and
    credentials should never have default values in production.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────
    SECRET_KEY: str = "change-me-in-production"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    APP_VERSION: str = "0.1.0"

    # ── Database ─────────────────────────────────────────────────────
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "changeme"
    POSTGRES_DB: str = "ai_agent"
    DATABASE_URL: str = "postgresql+asyncpg://postgres:changeme@db:5432/ai_agent"

    # ── OpenAI ───────────────────────────────────────────────────────
    OPENAI_API_KEY: str = "sk-your-key-here"

    # ── Milvus ───────────────────────────────────────────────────────
    MILVUS_HOST: str = "milvus-standalone"
    MILVUS_PORT: int = 19530

    # ── MinIO (Milvus internal storage) ──────────────────────────────
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_HOST: str = "milvus-minio:9000"
    MINIO_BUCKET: str = "ai-agent"

    # ── AWS S3 ───────────────────────────────────────────────────────
    AWS_ACCESS_KEY: str = "your-access-key"
    AWS_SECRET_KEY: str = "your-secret-key"
    AWS_S3_BUCKET_NAME: str = "your-bucket"
    AWS_REGION: str = "ap-south-1"

    # ── JWT ──────────────────────────────────────────────────────────
    JWT_SECRET_KEY: str = "your-jwt-secret"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080  # 7 days

    # ── Security ─────────────────────────────────────────────────────
    ENCRYPTION_SECRET_KEY: str = "your-encryption-key"
    ENCRYPTION_SALT: str = "change-this-salt-per-deployment"

    # ── File Upload ──────────────────────────────────────────────────
    MAX_UPLOAD_SIZE_BYTES: int = 16 * 1024 * 1024  # 16 MB
    ALLOWED_EXTENSIONS: list[str] = ["txt", "pdf", "doc", "docx"]

    # ── CORS ─────────────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    # ── Embedding ────────────────────────────────────────────────────
    DEFAULT_EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSION: int = 1536

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT.lower() == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton Settings instance.

    Uses lru_cache to ensure the .env file is parsed only once
    and the same Settings object is reused across the application.

    Returns:
        Configured Settings object loaded from environment.
    """
    return Settings()
