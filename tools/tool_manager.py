"""Tool Manager for Roohu AI - Routes user requests to appropriate tools."""


from config.logging_config import logger
from tools.python_executor import execute_python as python_execute
from tools.web_search import search as web_search

WEB_KEYWORDS: list[str] = [
    "search",
    "latest",
    "today",
    "news",
    "internet",
]

FILE_KEYWORDS: list[str] = [
    "read file",
    "open file",
    "pdf",
    "txt",
]

IMAGE_KEYWORDS: list[str] = [
    "image",
    "draw",
    "logo",
]


def _contains_keyword(text: str, keywords: list[str]) -> bool:
    """Check if text contains any of the given keywords (case-insensitive).

    Args:
        text: Text to search in.
        keywords: List of keywords to search for.

    Returns:
        True if any keyword is found, False otherwise.
    """
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in keywords)


def _extract_python_code(user_input: str) -> str | None:
    """Extract Python code from 'run python' or 'execute python' prefix.

    Args:
        user_input: The user's message.

    Returns:
        Extracted code string or None if no prefix found.
    """
    text = user_input.strip()
    lower = text.lower()

    if lower.startswith("run python"):
        return text[10:].strip()
    if lower.startswith("execute python"):
        return text[14:].strip()

    return None


def _extract_search_query(user_input: str) -> str | None:
    """Extract search query from 'search ...' prefix.

    Args:
        user_input: The user's message.

    Returns:
        Extracted query string or None if no prefix found.
    """
    text = user_input.strip()
    lower = text.lower()

    if lower.startswith("search "):
        return text[7:].strip()
    if lower.startswith("latest "):
        return text[7:].strip()
    if lower.startswith("today "):
        return text[6:].strip()
    if lower.startswith("news "):
        return text[5:].strip()
    if lower.startswith("internet "):
        return text[9:].strip()

    return None


def read_file(path: str) -> str:
    """Placeholder for file reading tool.

    Args:
        path: File path to read.

    Returns:
        Placeholder response.
    """
    logger.debug("File read requested: %s", path)
    return "[Tool Manager] File reading tool selected."


def generate_image(prompt: str) -> str:
    """Placeholder for image generation tool.

    Args:
        prompt: Image generation prompt.

    Returns:
        Placeholder response.
    """
    logger.debug("Image generation requested: %s", prompt[:50])
    return "[Tool Manager] Image generation tool selected."


def execute(user_input: str) -> str | None:
    """Inspect user input and route to the appropriate tool.

    Args:
        user_input: The user's message.

    Returns:
        Tool result string if a tool was selected, None otherwise.
    """
    # Check for explicit python execution commands first
    python_code = _extract_python_code(user_input)
    if python_code is not None:
        logger.info("Routing to Python executor")
        return python_execute(python_code)

    # Check for explicit search commands
    search_query = _extract_search_query(user_input)
    if search_query is not None:
        logger.info("Routing to web search: %s", search_query)
        return web_search(search_query)

    text = user_input.lower().strip()

    if _contains_keyword(text, WEB_KEYWORDS):
        logger.info("Routing to web search (keyword match)")
        return web_search(user_input)

    if _contains_keyword(text, FILE_KEYWORDS):
        logger.info("Routing to file reader (keyword match)")
        return read_file(user_input)

    if _contains_keyword(text, IMAGE_KEYWORDS):
        logger.info("Routing to image generator (keyword match)")
        return generate_image(user_input)

    return None
