import os
from pydantic_settings import BaseSettings

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "app.db")


def parse_cors_origins(value: str) -> list[str]:
    """Parse comma-separated CORS origins and reject unsafe wildcards."""
    origins = [
        origin.strip().rstrip("/")
        for origin in value.split(",")
        if origin.strip()
    ]
    if not origins or "*" in origins:
        raise ValueError("CORS origins must be explicit URLs")
    return origins


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI/ML Candidate Screening System"
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    CORS_ALLOWED_ORIGINS: str = "http://localhost:5173"

    @property
    def cors_origins(self) -> list[str]:
        return parse_cors_origins(self.CORS_ALLOWED_ORIGINS)

    class Config:
        env_file = os.path.join(BASE_DIR, ".env")


settings = Settings()
