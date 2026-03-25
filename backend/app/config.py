from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # AI Provider — "openai" (default) or "anthropic"
    AI_PROVIDER: str = "openai"

    # API keys — set the one matching your AI_PROVIDER
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # Optional - free tier / no key needed for most APIs
    HUD_API_TOKEN: Optional[str] = None
    CENSUS_API_KEY: Optional[str] = None

    # Auth
    JWT_SECRET: str = "change-me-in-production"
    APP_USERNAME: str = "admin"
    APP_PASSWORD: str = "changeme"

    # App settings
    APP_ENV: str = "development"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
