from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/registry"
    redis_url: str = "redis://localhost:6379"
    xrpl_http_url: str = "https://s1.ripple.com:51234"
    xrpl_ws_url: str = "wss://s1.ripple.com"
    debug: bool = False

    # Auth settings
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Ingestion settings
    xrpl_bootstrap_issuers: list[str] = []
    metrics_refresh_interval_seconds: int = 300


settings = Settings()
