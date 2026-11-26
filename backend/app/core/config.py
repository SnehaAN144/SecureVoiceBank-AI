from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SecureVoiceBank-AI"

    APP_VERSION: str = "1.0.0"

    APP_DESCRIPTION: str = (
        "AI-powered real-time voice cloning detection "
        "and banking fraud risk assessment system"
    )

    ENVIRONMENT: str = "development"

    API_V1_PREFIX: str = "/api/v1"

    DEBUG: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()