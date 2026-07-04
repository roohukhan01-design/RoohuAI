"""LLM client for OpenRouter API with system prompt and memory support."""

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

from config.exceptions import LLMError
from config.logging_config import logger
from config.settings import BASE_URL, MODEL, OPENROUTER_API_KEY, validate_config
from memory.store import add_message, get_recent_history, load_profile

# Validate configuration on import
validate_config()

client = OpenAI(
    base_url=BASE_URL,
    api_key=OPENROUTER_API_KEY,
)


def _build_memory_context() -> str:
    """Build a context string from user profile and recent history.

    Returns:
        Formatted context string with profile and recent history.
    """
    profile = load_profile()
    history = get_recent_history(10)

    parts: list[str] = []

    if profile:
        profile_str = ", ".join(f"{k}: {v}" for k, v in profile.items())
        parts.append(f"User profile: {profile_str}")

    if history:
        history_str = "\n".join(
            f"{msg['role']}: {msg['content']}" for msg in history
        )
        parts.append(f"Recent conversation:\n{history_str}")

    context = "\n\n".join(parts)
    logger.debug("Built memory context: %s chars", len(context))
    return context


def chat(prompt: str, system: str | None = None) -> str:
    """Send a chat request to the LLM via OpenRouter with memory context.

    Args:
        prompt: The user's message/prompt.
        system: Optional system prompt to set context/behavior.

    Returns:
        The model's response content as a string.

    Raises:
        LLMError: If the API response is invalid or empty.
    """
    memory_context = _build_memory_context()

    messages: list[ChatCompletionMessageParam] = []

    combined_system = system
    if memory_context:
        combined_system = (system + "\n\n" + memory_context) if system else memory_context

    if combined_system:
        messages.append({"role": "system", "content": combined_system})

    messages.append({"role": "user", "content": prompt})

    logger.info("Sending request to LLM (model=%s, messages=%d)", MODEL, len(messages))

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
        )
    except Exception as e:
        logger.error("LLM API call failed: %s", e)
        raise LLMError("Failed to call LLM API", {"error": str(e)}) from e

    if not response.choices or not response.choices[0].message:
        logger.error("Invalid response: no choices returned")
        raise LLMError("Invalid response from OpenRouter API: no choices returned")

    content = response.choices[0].message.content

    if content is None:
        logger.error("OpenRouter API returned empty content")
        raise LLMError("OpenRouter API returned empty content")

    add_message("user", prompt)
    add_message("assistant", content)

    logger.info("Received response (%d chars)", len(content))
    return content
