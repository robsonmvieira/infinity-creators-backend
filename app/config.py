from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = (
        "postgresql://postgres:postgres@localhost:5436/infinityCreatorsDatabase"
    )
    secret_key: str = "troque-esta-chave-em-producao"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 14

    # Database credentials
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "infinityCreatorsDatabase"

    # API keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None

    # AI models
    model: str = "gpt-4o-mini"

    # App settings
    app_env: str = "development"
    debug: str = "0"

    # CORS
    cors_allowed_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
