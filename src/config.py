from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    anthropic_api_key: SecretStr
    openai_api_key: SecretStr

    embedding_model: str = "text-embedding-3-small"
    generation_model: str = "claude-sonnet-4-20250514"
    rerank_model: str = "claude-haiku-4-5-20251001"
    chroma_db_path: str = "./chroma_db"
    chunk_size: int = 500
    chunk_overlap: int = 50
    log_level: str = "INFO"


settings = Settings()
