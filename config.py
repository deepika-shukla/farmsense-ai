"""
Centralised application configuration loaded from environment variables.
Uses pydantic-settings for type-safe, validated config with .env file support.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Gemini API key (get one free at https://aistudio.google.com/app/apikey)
    GOOGLE_API_KEY: str = ""

    # Google Cloud (only needed for Vertex AI / AlloyDB in production)
    GOOGLE_CLOUD_PROJECT: str = "your-gcp-project-id"
    GOOGLE_CLOUD_LOCATION: str = "asia-southeast1"

    # Gemini
    GEMINI_MODEL: str = "gemini-2.0-flash"

    # AlloyDB
    ALLOYDB_INSTANCE_URI: str = ""
    ALLOYDB_DB_NAME: str = "farmsense"
    ALLOYDB_USER: str = "farmsense_user"
    ALLOYDB_PASSWORD: str = ""

    # External APIs
    OPENWEATHER_API_KEY: str = ""
    NASA_POWER_API_BASE: str = "https://power.larc.nasa.gov/api/temporal/daily/point"

    # App
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    LOG_LEVEL: str = "info"


settings = Settings()
