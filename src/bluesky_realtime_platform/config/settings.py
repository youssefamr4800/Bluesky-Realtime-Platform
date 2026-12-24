from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: Literal["development", "testing", "production"] = "development"
    aws_region: str = "eu-north-1"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    kafka_bootstrap_servers: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    jetstream_url: str = (
        "wss://jetstream.us-east.bsky.network/"
        "xrpc/network.bsky.jetstream.subscribeEvents"
    )


settings = Settings()
