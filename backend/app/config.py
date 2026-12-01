"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime settings for the AI Startup Strategy Advisor backend."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI Startup Strategy Advisor"
    app_env: str = "development"
    log_level: str = "INFO"

    google_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"
    gemini_embedding_model: str = "models/text-embedding-004"
    demo_mode: bool = False

    database_path: str = str(BASE_DIR / "data" / "advisor.db")
    knowledge_base_dir: str = str(BASE_DIR / "knowledge_base")
    faiss_index_dir: str = str(BASE_DIR / "data" / "faiss_index")
    log_dir: str = str(BASE_DIR / "logs")

    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_demo_mode(self) -> bool:
        return self.demo_mode or not bool(self.google_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
