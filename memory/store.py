"""Long-term memory store for user profile and conversation history."""

import json
import os
from typing import Any

from config.logging_config import logger

PROFILE_PATH = "memory/user_profile.json"
HISTORY_PATH = "memory/history.json"


def _load_json(path: str, default: Any) -> Any:
    """Load JSON from file with error handling."""
    if not os.path.exists(path):
        logger.debug("File not found, returning default: %s", path)
        return default
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.warning("Failed to load %s: %s", path, e)
        return default


def _save_json(path: str, data: Any) -> None:
    """Save JSON to file, creating directories as needed."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.debug("Saved JSON to %s", path)
    except OSError as e:
        logger.error("Failed to save %s: %s", path, e)
        raise


def load_profile() -> dict[str, Any]:
    """Load the user profile from disk."""
    profile = _load_json(PROFILE_PATH, {})
    logger.debug("Loaded profile: %s", profile)
    return profile if isinstance(profile, dict) else {}


def save_profile(profile: dict[str, Any]) -> None:
    """Save the user profile to disk."""
    _save_json(PROFILE_PATH, profile)


def load_history() -> list[dict[str, str]]:
    """Load the conversation history from disk."""
    history = _load_json(HISTORY_PATH, [])
    logger.debug("Loaded history with %d messages", len(history))
    return history if isinstance(history, list) else []


def save_history(history: list[dict[str, str]]) -> None:
    """Save the conversation history to disk."""
    _save_json(HISTORY_PATH, history)


def get_profile(name: str) -> str | None:
    """Get a single field from the user profile."""
    profile = load_profile()
    value = profile.get(name)
    logger.debug("get_profile(%s) = %s", name, value)
    return value if isinstance(value, str) else None


def set_profile(name: str, value: Any) -> None:
    """Set a single field in the user profile and persist it."""
    profile = load_profile()
    profile[name] = value
    save_profile(profile)
    logger.info("Set profile[%s] = %s", name, value)


def add_message(role: str, content: str) -> None:
    """Append a message to conversation history and persist it."""
    history = load_history()
    history.append({"role": role, "content": content})
    save_history(history)
    logger.debug("Added message: %s: %s", role, content[:50])


def get_recent_history(limit: int = 10) -> list[dict[str, str]]:
    """Get the most recent messages from conversation history."""
    history = load_history()
    return history[-limit:]
