"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Central application settings."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Resolva — Sanjivani University IT Helpdesk"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "dev-secret-change-in-production"
    access_token_expire_minutes: int = 480
    algorithm: str = "HS256"

    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'support_agent.db'}"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    gemini_timeout_seconds: int = 20

    @field_validator("gemini_api_key", mode="before")
    @classmethod
    def normalize_gemini_key(cls, value: object) -> str:
        if value is None:
            return ""
        text = str(value).strip().strip('"').strip("'")
        placeholders = {
            "",
            "your-gemini-api-key-here",
            "changeme",
            "none",
            "null",
            "api_key",
        }
        if text.lower() in placeholders:
            return ""
        return text

    # auto: Gemini embeddings when GEMINI_API_KEY works, else local MiniLM.
    embedding_provider: str = "auto"
    gemini_embedding_model: str = "gemini-embedding-001"
    embedding_model: str = "all-MiniLM-L6-v2"
    chunk_size: int = 1000
    chunk_overlap: int = 150
    retrieval_top_k: int = 5
    # Cosine floors differ per model: Gemini scores sit higher than MiniLM's.
    similarity_threshold: float = 0.35
    gemini_similarity_threshold: float = 0.69
    chroma_persist_dir: str = str(BASE_DIR / "data" / "chroma")

    max_tool_calls: int = 5
    confirm_sensitive_actions: bool = True

    max_upload_size_mb: int = 10
    upload_dir: str = str(BASE_DIR / "data" / "uploads")
    knowledge_base_dir: str = str(BASE_DIR / "data" / "knowledge_base")

    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    rate_limit: str = "60/minute"

    @field_validator("chunk_overlap")
    @classmethod
    def validate_overlap(cls, value: int, info) -> int:
        chunk_size = info.data.get("chunk_size", 1000)
        if value >= chunk_size:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
        return value

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    def ensure_directories(self) -> None:
        """Create required data directories if they do not exist."""
        for path in (
            Path(self.upload_dir),
            Path(self.knowledge_base_dir),
            Path(self.chroma_persist_dir),
            Path(self.database_url.replace("sqlite:///", "")).parent
            if self.database_url.startswith("sqlite")
            else Path(BASE_DIR / "data"),
        ):
            path.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings


settings = get_settings()
