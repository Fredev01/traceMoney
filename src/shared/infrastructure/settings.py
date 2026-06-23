from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/tracemoney"
    environment: str = "development"
    cors_origins: list[str] = ["http://localhost:3000"]

    # Servidor / TLS (ver docs/plans/backend-https-uvicorn-tls.md)
    host: str = "0.0.0.0"
    port: int = 8000
    ssl_certfile: str | None = None
    ssl_keyfile: str | None = None


settings = Settings()
