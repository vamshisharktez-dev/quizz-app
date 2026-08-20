"""
config.py - Secure Configuration and Environment Management for Quiz App.

Reads environment variables from backend/.env using pydantic-settings.
Provides validated settings and helper methods to check configuration status
without exposing raw secret keys to logs or endpoints.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


# Locate the .env file in the backend directory
BACKEND_DIR = Path(__file__).resolve().parent
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Application settings and environment variable definitions."""
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    ENVIRONMENT: str = "development"

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def is_supabase_configured(self) -> bool:
        """
        Returns True if SUPABASE_URL and SUPABASE_KEY are provided and not placeholders.
        """
        url = self.SUPABASE_URL.strip()
        key = self.SUPABASE_KEY.strip()
        if not url or not key:
            return False
        if "your-project-id" in url or "your-supabase-key" in key:
            return False
        return True

    @property
    def masked_supabase_url(self) -> str:
        """
        Returns a safely masked preview of the Supabase URL for status checks.
        Never reveals the secret key.
        """
        url = self.SUPABASE_URL.strip()
        if not url:
            return "Not Set"
        if len(url) > 15:
            return f"{url[:12]}...{url[-6:]}"
        return f"{url[:4]}***"


# Singleton instance of settings to import across the backend
settings = Settings()
