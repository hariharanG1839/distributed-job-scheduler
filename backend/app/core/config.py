from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Distributed Job Scheduler"
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000

    DATABASE_URL: str

    JWT_SECRET_KEY: str = "supersecretkey_change_this"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    WORKER_POLL_INTERVAL_SECONDS: int = 3
    WORKER_MAX_CONCURRENCY: int = 3

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()