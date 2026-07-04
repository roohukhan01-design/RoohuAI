"""Configuration settings for RoohuAI loaded from environment variables."""

import os

from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY: str | None = os.getenv("OPENROUTER_API_KEY")

BASE_URL: str = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

MODEL: str = os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free")


def validate_config() -> None:
    """Validate that required configuration is present.

    Raises:
        ValueError: If required configuration is missing.
    """
    if not OPENROUTER_API_KEY:
        raise ValueError(
            "OPENROUTER_API_KEY not found in environment. "
            "Please set it in your .env file."
        )
