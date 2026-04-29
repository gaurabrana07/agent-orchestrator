"""Token tracking utility — counts prompt and completion tokens per query."""

import tiktoken
import structlog

logger = structlog.get_logger()

_query_log: list[dict] = []


def count_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
    """Count the number of tokens in a text string.

    Args:
        text: Input text to tokenize
        model: Model name for encoding selection

    Returns:
        Token count
    """
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")

    return len(encoding.encode(text))


def estimate_query_tokens(state: dict) -> dict:
    """Estimate total tokens used across all nodes for a query.

    Args:
        state: Final AgentState dict

    Returns:
        Dict with per-node and total token estimates
    """
    token_breakdown = {}
    total = 0

    fields_to_count = {
        "query": "input",
        "search_results": "researcher",
        "code_output": "coder",
        "analysis": "analyst",
        "draft_response": "writer",
    }

    for field, node in fields_to_count.items():
        value = state.get(field, "")
        if isinstance(value, list):
            value = " ".join(str(v) for v in value)
        if value:
            tokens = count_tokens(str(value))
            token_breakdown[node] = tokens
            total += tokens

    token_breakdown["total"] = total

    _query_log.append({
        "query": state.get("query", "")[:80],
        "tokens": token_breakdown,
        "cache_hit": state.get("cache_hit", False),
    })

    if len(_query_log) > 50:
        _query_log.pop(0)

    logger.info("tokens_estimated", total=total, breakdown=token_breakdown)

    return token_breakdown


def get_token_stats() -> dict:
    """Return aggregated token statistics."""
    if not _query_log:
        return {"avg_tokens": 0, "total_tokens": 0, "queries_tracked": 0}

    totals = [q["tokens"].get("total", 0) for q in _query_log]
    cache_savings = sum(q["tokens"].get("total", 0) for q in _query_log if q.get("cache_hit"))

    return {
        "avg_tokens_per_query": round(sum(totals) / len(totals)) if totals else 0,
        "total_tokens": sum(totals),
        "queries_tracked": len(_query_log),
        "tokens_saved_by_cache": cache_savings,
        "recent": _query_log[-5:],
    }
