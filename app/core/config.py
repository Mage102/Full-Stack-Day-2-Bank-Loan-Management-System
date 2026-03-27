from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Banking Loan Management System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./banking_lms.db"
    ALLOWED_ORIGINS: list[str] = ["*"]

    class Config:
        env_file = ".env"


settings = Settings()
