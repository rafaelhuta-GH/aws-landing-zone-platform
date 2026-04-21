"""Application configuration using Pydantic Settings"""

from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    debug: bool = False
    log_level: str = "INFO"
    api_version: str = "v1"
    app_name: str = "AWS Landing Zone Platform"

    # Database
    database_url: str = "sqlite:///./lz_platform.db"

    # Security
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # CORS
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # AWS
    aws_region: str = "us-east-1"
    aws_account_id: str = "123456789012"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
