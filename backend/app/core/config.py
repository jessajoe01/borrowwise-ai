from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# config.py -> core -> app -> backend -> repo root
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "BorrowWise AI"
    api_prefix: str = "/api"

    database_url: str = "sqlite:///./borrowwise.db"

    secret_key: str = "dev-only-change-me"
    access_token_expire_minutes: int = 60

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5"

    frontend_origin: str = "http://localhost:5173"

    # extra="ignore" lets the shared .env contain frontend (VITE_*) values too
    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")


settings = Settings()