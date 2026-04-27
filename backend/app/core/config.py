import os
from pathlib import Path

from dotenv import load_dotenv


backend_env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(backend_env_path)


class Settings:
    """Application settings loaded from environment variables."""

    app_name: str = "VKR LLM Filter Backend"
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: str = os.getenv("DB_PORT", "5432")
    db_name: str = os.getenv("DB_NAME", "vkr_llm_filter")
    db_user: str = os.getenv("DB_USER", "postgres")
    db_password: str = os.getenv("DB_PASSWORD", "postgres")
    gigachat_credentials: str | None = os.getenv("GIGACHAT_CREDENTIALS")
    gigachat_scope: str = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
    gigachat_model: str | None = os.getenv("GIGACHAT_MODEL")
    default_llm_provider: str = os.getenv("DEFAULT_LLM_PROVIDER", "gigachat")
    xai_api_key: str | None = os.getenv("XAI_API_KEY")
    xai_base_url: str = os.getenv("XAI_BASE_URL", "https://api.x.ai/v1")
    xai_model: str = os.getenv("XAI_MODEL", "grok-4-1-fast")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_moderation_model: str = os.getenv(
        "OPENAI_MODERATION_MODEL", "omni-moderation-latest"
    )

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


settings = Settings()
