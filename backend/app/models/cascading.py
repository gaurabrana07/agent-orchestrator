"""Model cascading — use cheap models first, escalate to smart models when needed.

Strategy:
  - Tier 1 (GPT-3.5-turbo): Router, Researcher, Writer, Reviewer — fast & cheap
  - Tier 2 (GPT-4): Coder, Analyst — complex reasoning
  - Dynamic escalation: Router detects complexity → can upgrade tier for Writer/Reviewer

This saves ~60% on API costs by using GPT-3.5 for most operations.
"""

import structlog
from langchain_openai import ChatOpenAI
from app.config import get_settings

logger = structlog.get_logger()

_usage_stats = {
    "gpt-3.5-turbo": {"calls": 0, "tokens": 0},
    "gpt-4": {"calls": 0, "tokens": 0},
}

# Complexity keywords that trigger model escalation
COMPLEX_INDICATORS = [
    "explain in detail", "step by step", "comprehensive",
    "compare and contrast", "analyze deeply", "technical explanation",
    "architecture", "system design", "optimize", "algorithm",
    "mathematical proof", "derive", "multi-step",
]


def get_model_for_node(node_name: str, query: str = "", force_tier: int | None = None) -> ChatOpenAI:
    """Get the appropriate LLM instance for a given node.

    Args:
        node_name: Name of the agent node
        query: User query (used for complexity detection)
        force_tier: Override tier (1=cheap, 2=smart)

    Returns:
        Configured ChatOpenAI instance
    """
    settings = get_settings()

    # Default model mapping (from config)
    model_map = {
        "router": settings.router_model,
        "researcher": settings.researcher_model,
        "coder": settings.coder_model,
        "analyst": settings.analyst_model,
        "writer": settings.writer_model,
        "reviewer": settings.reviewer_model,
    }

    model_name = model_map.get(node_name, settings.router_model)

    # Dynamic escalation for writer/reviewer on complex queries
    if force_tier == 2 or (node_name in ("writer", "reviewer") and _is_complex(query)):
        model_name = "gpt-4"
        logger.info("model_escalated", node=node_name, from_model=model_map.get(node_name), to_model="gpt-4", reason="complex_query")

    # Temperature mapping
    temp_map = {
        "router": 0,
        "researcher": 0,
        "coder": 0,
        "analyst": 0.1,
        "writer": 0.3,
        "reviewer": 0,
    }

    llm = ChatOpenAI(
        model=model_name,
        temperature=temp_map.get(node_name, 0),
        api_key=settings.openai_api_key,
    )

    _usage_stats.setdefault(model_name, {"calls": 0, "tokens": 0})
    _usage_stats[model_name]["calls"] += 1

    logger.info("model_selected", node=node_name, model=model_name)

    return llm


def _is_complex(query: str) -> bool:
    """Detect if a query is complex enough to warrant model escalation."""
    query_lower = query.lower()

    if any(indicator in query_lower for indicator in COMPLEX_INDICATORS):
        return True

    if len(query.split()) > 50:
        return True

    return False


def record_token_usage(model: str, prompt_tokens: int, completion_tokens: int) -> None:
    """Record token usage for a model."""
    _usage_stats.setdefault(model, {"calls": 0, "tokens": 0})
    _usage_stats[model]["tokens"] += prompt_tokens + completion_tokens


def get_usage_stats() -> dict:
    """Return model usage statistics."""
    total_calls = sum(v["calls"] for v in _usage_stats.values())
    cheap_calls = _usage_stats.get("gpt-3.5-turbo", {}).get("calls", 0)
    cheap_ratio = cheap_calls / total_calls if total_calls > 0 else 0.0

    return {
        "model_usage": dict(_usage_stats),
        "total_calls": total_calls,
        "cheap_model_ratio": round(cheap_ratio, 3),
        "estimated_savings_pct": round(cheap_ratio * 95, 1),  # GPT-3.5 is ~95% cheaper
    }
