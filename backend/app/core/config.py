"""Application settings loaded from environment variables / .env."""
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from ml.config import MODEL_PATH as DEFAULT_MODEL_PATH

BASE_DIR = Path(__file__).resolve().parents[2]  # the backend/ folder


class Settings(BaseSettings):
    PROJECT_NAME: str = "Predictive Maintenance API"
    API_V1_PREFIX: str = "/api/v1"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'pdm.db'}"
    MODEL_PATH: str = str(DEFAULT_MODEL_PATH)

    # Failure-probability thresholds for risk levels and alerts.
    WARNING_THRESHOLD: float = 0.4
    CRITICAL_THRESHOLD: float = 0.7

    # If set, write endpoints (sensor ingest, model reload) require an X-API-Key header.
    API_KEY: str | None = None

    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    @field_validator("DATABASE_URL")
    @classmethod
    def _use_psycopg3(cls, url: str) -> str:
        """Point plain postgres URLs (as Neon, Heroku etc. hand them out) at the psycopg 3 driver."""
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix):]
        return url

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")


settings = Settings()
