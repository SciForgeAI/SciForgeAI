from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SCIFORGEAI_", extra="ignore")

    db_path: str = "sciforgeai.db"
    embedder_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_chunks: int = 6
    max_steps: int = 12

    # operational
    log_level: str = "INFO"

settings = Settings()
