from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel, Field


class Settings(BaseModel):
    app_name: str = "Veloria v1"
    app_env: str = Field(default_factory=lambda: os.getenv("APP_ENV", "development"))

    api_host: str = Field(default_factory=lambda: os.getenv("API_HOST", "0.0.0.0"))
    api_port: int = Field(default_factory=lambda: int(os.getenv("API_PORT", "8001")))

    model_provider: str = Field(default_factory=lambda: os.getenv("MODEL_PROVIDER", "ollama"))
    model_large: str = Field(default_factory=lambda: os.getenv("VELORIA_MODEL_LARGE", "qwen3.5:9b"))
    model_small: str = Field(default_factory=lambda: os.getenv("VELORIA_MODEL_SMALL", "qwen3.5:4b"))
    ollama_base_url: str = Field(default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://ollama:11434"))
    vllm_base_url: str = Field(default_factory=lambda: os.getenv("VLLM_BASE_URL", "http://localhost:8002"))
    vllm_api_key: str = Field(default_factory=lambda: os.getenv("VLLM_API_KEY", "EMPTY"))
    model_timeout_seconds: float = Field(default_factory=lambda: float(os.getenv("MODEL_TIMEOUT_SECONDS", "12")))
    model_retries: int = Field(default_factory=lambda: int(os.getenv("MODEL_RETRIES", "1")))

    vector_db: str = Field(default_factory=lambda: os.getenv("VECTOR_DB", "chromadb"))
    vector_db_host: str = Field(default_factory=lambda: os.getenv("VECTOR_DB_HOST", "vector-db"))
    vector_db_port: int = Field(default_factory=lambda: int(os.getenv("VECTOR_DB_PORT", "8000")))

    redis_url: str = Field(default_factory=lambda: os.getenv("REDIS_URL", "redis://redis:6379"))

    evaluator_threshold: int = Field(default_factory=lambda: int(os.getenv("EVALUATOR_THRESHOLD", "80")))
    evaluator_max_iterations: int = Field(default_factory=lambda: int(os.getenv("EVALUATOR_MAX_ITERATIONS", "3")))

    workspace_root: str = Field(default_factory=lambda: os.getenv("WORKSPACE_ROOT", "workspace"))
    git_author: str = Field(default_factory=lambda: os.getenv("GIT_AUTHOR", "Veloria"))

    figma_mcp_url: str | None = Field(default_factory=lambda: os.getenv("FIGMA_MCP_URL"))
    stitch_mcp_url: str | None = Field(default_factory=lambda: os.getenv("STITCH_MCP_URL"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
