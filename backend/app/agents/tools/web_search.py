"""Tavily web search tool wrapper with latency tracking."""

import time
import structlog
from tavily import TavilyClient
from app.config import get_settings

logger = structlog.get_logger()


async def web_search(query: str, max_results: int = 5) -> dict:
    """Execute a web search using Tavily API.

    Args:
        query: Search query string
        max_results: Maximum number of results to return

    Returns:
        dict with keys: results (list[str]), latency_ms (float)
    """
    settings = get_settings()

    if not settings.tavily_api_key:
        logger.warning("tavily_api_key_missing", query=query)
        return {"results": ["[Search unavailable: TAVILY_API_KEY not configured]"], "latency_ms": 0}

    client = TavilyClient(api_key=settings.tavily_api_key)

    start = time.perf_counter()
    try:
        response = client.search(
            query=query,
            max_results=max_results,
            search_depth="basic",
        )
        latency_ms = (time.perf_counter() - start) * 1000

        results = []
        for item in response.get("results", []):
            title = item.get("title", "")
            content = item.get("content", "")
            url = item.get("url", "")
            results.append(f"**{title}**\n{content}\nSource: {url}")

        logger.info(
            "web_search_completed",
            query=query,
            num_results=len(results),
            latency_ms=round(latency_ms, 1),
        )

        return {"results": results, "latency_ms": round(latency_ms, 1)}

    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        logger.error("web_search_failed", query=query, error=str(e))
        return {"results": [f"[Search error: {str(e)}]"], "latency_ms": round(latency_ms, 1)}
