from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    postgres_user: str = Field(alias="POSTGRES_USER")
    postgres_password: str = Field(alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(alias="POSTGRES_DB")
    postgres_host: str = Field(alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="PGPORT")

    celery_broker_url: str = Field(
        default="redis://backend-redis:6379/0", alias="CELERY_BROKER_URL"
    )
    celery_result_backend: str | None = Field(default=None, alias="CELERY_RESULT_BACKEND")

    upload_chunk_size: int = Field(default=1024 * 1024, alias="UPLOAD_CHUNK_SIZE")
    suspicious_size_threshold: int = Field(
        default=10 * 1024 * 1024, alias="SUSPICIOUS_SIZE_THRESHOLD"
    )

    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )

    base_dir: Path = Path(__file__).resolve().parent.parent
    storage_dir: Path = Path(__file__).resolve().parent.parent / "storage" / "files"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def celery_backend_url(self) -> str:
        return self.celery_result_backend or self.celery_broker_url


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()  # type: ignore[call-arg]
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings
