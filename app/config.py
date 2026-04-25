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

    # AWS S3
    s3_bucket_name: str = ""
    aws_region: str = "us-east-1"
    s3_access_key: str = ""
    s3_secret_key: str = ""
    s3_endpoint_url: Optional[str] = None

    # Runware (image generation)
    runware_api_key: str = ""

    # Content pipeline models
    # Para produção usar "claude-sonnet-4-6" via CONTENT_WRITE_MODEL no .env
    content_write_model: str = "gemini-2.0-flash"
    content_write_provider: str = "gemini"
    content_cheap_model: str = "gemini-2.0-flash"

    # App settings
    app_env: str = "development"
    debug: str = "0"

    # CORS
    cors_allowed_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
