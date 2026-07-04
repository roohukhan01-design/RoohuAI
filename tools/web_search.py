"""Web search tool using Tavily API for Roohu AI."""

import os

from config.exceptions import ToolExecutionError
from config.logging_config import logger

try:
    from tavily import TavilyClient  # type: ignore[import-not-found]
except ImportError:
    TavilyClient = None


def _get_api_key() -> str | None:
    """Get Tavily API key from environment."""
    return os.getenv("TAVILY_API_KEY")


def search(query: str) -> str:
    """Search the web using Tavily API.

    Args:
        query: Search query string.

    Returns:
        Formatted search results with title, URL, and summary for top 5 results.

    Raises:
        ToolExecutionError: If search fails.
    """
    api_key = _get_api_key()

    if not api_key or TavilyClient is None:
        logger.warning("Web search requested but not configured (missing API key or SDK)")
        return "Web search is not configured."

    try:
        client = TavilyClient(api_key=api_key)
        logger.info("Searching web for: %s", query)
        response = client.search(query=query, max_results=5)

        results = response.get("results", [])

        if not results:
            logger.info("No search results found for: %s", query)
            return "No search results found."

        output: list[str] = []
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "No URL")
            content = result.get("content", "No summary")

            output.append(f"{i}. {title}")
            output.append(f"   URL: {url}")
            output.append(f"   Summary: {content[:300]}...")
            output.append("")

        logger.info("Search completed with %d results", len(results))
        return "\n".join(output)

    except Exception as e:
        logger.exception("Web search failed for query: %s", query)
        raise ToolExecutionError(f"Search failed: {e}") from e
