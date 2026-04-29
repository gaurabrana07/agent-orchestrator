from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Provider
    openai_api_key: str = ""

    # Search Tool
    tavily_api_key: str = ""

    # Model Configuration (cascading: cheap vs smart)
    router_model: str = "gpt-3.5-turbo"
    researcher_model: str = "gpt-3.5-turbo"
    coder_model: str = "gpt-4"
    analyst_model: str = "gpt-4"
    writer_model: str = "gpt-3.5-turbo"
    reviewer_model: str = "gpt-3.5-turbo"

    # Cache Configuration
    cache_similarity_threshold: float = 0.92
    cache_enabled: bool = True

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
