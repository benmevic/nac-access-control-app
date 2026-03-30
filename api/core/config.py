from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://nacuser:changeme@postgres:5432/nacdb"
    REDIS_URL: str = "redis://:changeme@redis:6379/0"
    RATE_LIMIT_MAX_ATTEMPTS: int = 5
    RATE_LIMIT_WINDOW_SECONDS: int = 300
    API_SECRET_KEY: str = "changeme_secret"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
