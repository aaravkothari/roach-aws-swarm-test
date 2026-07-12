"""Typed application settings loaded from environment variables or a local .env file."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=False
    )

    app_env: str = "local"
    app_base_url: str = "http://localhost:8000"
    log_level: str = "INFO"
    cockroach_database_url: str = (
        "cockroachdb+psycopg://root@localhost:26257/swarm_brief?sslmode=disable"
    )
    default_workspace_slug: str = "demo"
    aws_region: str = "us-east-1"
    bedrock_chat_model_id: str = "amazon.nova-lite-v1:0"
    bedrock_embed_model_id: str = "amazon.titan-embed-text-v2:0"
    embedding_dimensions: int = Field(default=1024, ge=1)
    chunk_target_chars: int = Field(default=2500, ge=100)
    chunk_overlap_chars: int = Field(default=250, ge=0)
    document_top_k: int = Field(default=6, ge=1)
    memory_top_k: int = Field(default=3, ge=0)
    task_max_attempts: int = Field(default=3, ge=1)
    task_lease_seconds: int = Field(default=360, ge=30)
    long_term_memory_enabled: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
