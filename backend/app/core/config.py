from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AshkanERP API"
    environment: str = "development"
    secret_key: str = "change-this-to-a-long-random-secret"
    database_url: str = "sqlite:///./ashkanerp.db"
    cors_origins: str = "http://localhost:4200"
    access_token_minutes: int = 60
    ai_provider: str = "local"
    openai_api_key: str = ""
    openai_model: str = ""
    redis_url: str = "redis://localhost:6379/0"
    otel_enabled: bool = False
    otel_service_name: str = "ashkanerp-api"
    otel_exporter_otlp_endpoint: str = ""
    backup_dir: str = "./backups"
    backup_retention_days: int = 14
    event_worker_enabled: bool = True
    event_stream_name: str = "ashkanerp:events"
    event_consumer_group: str = "ashkanerp-workers"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
