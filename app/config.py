from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application configuration settings"""

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/bank_transactions"

    # API
    API_V1_PREFIX: str = "/api"
    PROJECT_NAME: str = "Bank Transactions Dashboard"
    VERSION: str = "1.0.0"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:4200", "http://localhost:80"]

    # Pagination
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 1000

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
