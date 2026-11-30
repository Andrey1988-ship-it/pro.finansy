from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Pro.Finansy Async Calculator"
    app_version: str = "0.1.0"
    log_level: str = "INFO"

    redis_url: str = "redis://localhost:6379/0"
    in_memory_broker: bool = False
    task_simulated_delay: float = 0.5
    task_ttl_seconds: int = 86400


settings = Settings()
