from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # App
    app_env: str = "development"
    app_secret_key: str = "dev-secret-key"
    app_debug: bool = True

    # Database (use postgresql+psycopg:// for psycopg3)
    database_url: str = "postgresql+psycopg://docuser:docpass@localhost:5432/docdb"

    # JWT
    jwt_secret_key: str = "dev-jwt-secret"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    # AWS
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_default_region: str = "us-east-1"
    aws_s3_bucket_name: str = "doc-intelligence-local"

    # Worker
    lambda_function_name: str = "doc-intelligence-processor"
    use_local_worker: bool = True

    # Upload limits
    max_upload_size_mb: int = 50
    allowed_extensions: list[str] = ["pdf", "docx", "txt", "png", "jpg", "jpeg"]

    @field_validator("allowed_extensions", mode="before")
    @classmethod
    def parse_extensions(cls, v: object) -> list[str]:
        if isinstance(v, str):
            return [e.strip().lower() for e in v.split(",")]
        return v  # type: ignore[return-value]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
