"""
Application configuration.

Loads settings from environment variables (and a local .env file in
development). Critical settings are validated at import time so the app
fails fast on startup instead of at the first request.
"""
import os

from dotenv import load_dotenv

# Load variables from a local .env file if present.
load_dotenv()


class Settings:
    def __init__(self) -> None:
        self.OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
        # The exact model string. No fallback by design — if it is not set
        # we raise on startup (see validate()).
        self.OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "").strip()
        self.MATCH_THRESHOLD: int = int(os.getenv("MATCH_THRESHOLD", "80"))

        # Comma-separated list of origins allowed by CORS.
        raw_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173")
        self.ALLOWED_ORIGINS = [
            o.strip() for o in raw_origins.split(",") if o.strip()
        ]

        # Hard limit for uploaded files (10 MB).
        self.MAX_FILE_SIZE: int = 10 * 1024 * 1024

    def validate(self) -> None:
        """Fail fast on missing critical configuration."""
        missing = []
        if not self.OPENAI_API_KEY:
            missing.append("OPENAI_API_KEY")
        if not self.OPENAI_MODEL:
            missing.append("OPENAI_MODEL")
        if missing:
            raise RuntimeError(
                "Missing required environment variables: "
                + ", ".join(missing)
                + ". Copy .env.example to .env and fill them in."
            )


settings = Settings()
