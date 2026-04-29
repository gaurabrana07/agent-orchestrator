"""API routes for the Multi-Agent Orchestrator."""

import json
import time
import structlog
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from app.api.schemas import ChatRequest, ChatResponse, GraphConfig, MetricsResponse
from app.agents.graph import agent_graph, get_graph_config
from app.cache import semantic_cache
from app.models.cascading import get_usage_stats
from app.utils.token_tracker import estimate_query_tokens, get_token_stats
from app.utils.latency import get_latency_stats

logger = structlog.get_logger()
router = APIRouter()

# In-memory metrics store (replace with DB in production)
metrics_store: dict = {
    "total_queries": 0,
    "total_tokens": {},
    "latency_samples": [],
    "cache_hits": 0,
    "cache_misses": 0,
    "model_usage": {},
    "recent_queries": [],
}


def _build_initial_state(query: str) -> dict:
    """Build the initial AgentState for a new query."""
    return {
        "messages": [HumanMessage(content=query)],
        "query": query,
        "intent": "",
        "search_results": [],
        "code_output": "",
        "analysis": "",
        "draft_response": "",
        "review_status": "",
        "revision_count": 0,
        "active_node": "",
        "execution_path": [],
        "token_usage": {},
        "cache_hit": False,
        "latency_ms": {},
        "error": "",
    }


def _update_metrics(state: dict, elapsed_ms: float) -> None:
    """Update the in-memory metrics store after a query."""
    metrics_store["total_queries"] += 1

    if state.get("cache_hit"):
        metrics_store["cache_hits"] += 1
    else:
        metrics_store["cache_misses"] += 1

    metrics_store["latency_samples"].append(elapsed_ms)
    if len(metrics_store["latency_samples"]) > 100:
        metrics_store["latency_samples"] = metrics_store["latency_samples"][-100:]

    metrics_store["recent_queries"].append({
        "query": state.get("query", "")[:100],
        "intent": state.get("intent", ""),
        "path": state.get("execution_path", []),
        "latency_ms": round(elapsed_ms, 1),
        "cache_hit": state.get("cache_hit", False),
    })
    if len(metrics_store["recent_queries"]) > 20:
        metrics_store["recent_queries"] = metrics_store["recent_queries"][-20:]


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Process a query through the multi-agent graph and return the full response."""
    start = time.perf_counter()

    # Check semantic cache first
    cached = semantic_cache.lookup(request.query)
    if cached:
        elapsed_ms = (time.perf_counter() - start) * 1000
        cached["cache_hit"] = True
        _update_metrics(cached, elapsed_ms)
        logger.info("cache_hit_returned", query=request.query[:80], elapsed_ms=round(elapsed_ms, 1))
        return ChatResponse(**cached)

    initial_state = _build_initial_state(request.query)

    try:
        final_state = await agent_graph.ainvoke(initial_state)
        elapsed_ms = (time.perf_counter() - start) * 1000

        # Track tokens
        token_breakdown = estimate_query_tokens(final_state)

        _update_metrics(final_state, elapsed_ms)

        logger.info(
            "chat_completed",
            query=request.query[:80],
            intent=final_state.get("intent"),
            path=final_state.get("execution_path"),
            elapsed_ms=round(elapsed_ms, 1),
        )

        response_data = {
            "response": final_state.get("draft_response", "No response generated."),
            "query": request.query,
            "intent": final_state.get("intent", "unknown"),
            "execution_path": final_state.get("execution_path", []),
            "token_usage": token_breakdown,
            "latency_ms": final_state.get("latency_ms", {}),
            "cache_hit": False,
            "error": final_state.get("error") or None,
        }

        # Store in semantic cache for future hits
        semantic_cache.store(request.query, response_data, estimated_tokens=token_breakdown.get("total", 3500))

        return ChatResponse(**response_data)

    except Exception as e:
        logger.error("chat_failed", query=request.query[:80], error=str(e))
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {str(e)}")


@router.post("/stream")
async def stream(request: ChatRequest):
    """Process a query and stream node transitions + final response via SSE."""
    initial_state = _build_initial_state(request.query)

    async def event_generator():
        try:
            async for event in agent_graph.astream(initial_state, stream_mode="updates"):
                for node_name, node_output in event.items():
                    yield f"data: {json.dumps({'event': 'node_update', 'node': node_name, 'data': node_output.get('active_node', node_name), 'execution_path': node_output.get('execution_path', [])})}\n\n"

                    if node_name == "reviewer" and node_output.get("review_status") == "approved":
                        final_response = node_output.get("draft_response", "")
                        if not final_response:
                            pass

            final_state = await agent_graph.ainvoke(initial_state)
            yield f"data: {json.dumps({'event': 'done', 'data': final_state.get('draft_response', ''), 'execution_path': final_state.get('execution_path', []), 'intent': final_state.get('intent', ''), 'latency_ms': final_state.get('latency_ms', {}), 'cache_hit': final_state.get('cache_hit', False)})}\n\n"

        except Exception as e:
            logger.error("stream_failed", error=str(e))
            yield f"data: {json.dumps({'event': 'error', 'data': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


@router.get("/graph-config", response_model=GraphConfig)
async def graph_config():
    """Return node/edge definitions for frontend graph visualization."""
    config = get_graph_config()
    return GraphConfig(**config)


@router.get("/metrics", response_model=MetricsResponse)
async def metrics():
    """Return aggregated system metrics."""
    total_q = metrics_store["total_queries"]
    hits = metrics_store["cache_hits"]
    misses = metrics_store["cache_misses"]

    cache_hit_rate = hits / (hits + misses) if (hits + misses) > 0 else 0.0

    latency_samples = metrics_store["latency_samples"]
    avg_latency = sum(latency_samples) / len(latency_samples) if latency_samples else 0.0

    # Merge in detailed stats from subsystems
    cache_stats = semantic_cache.get_stats()
    model_stats = get_usage_stats()
    token_stats = get_token_stats()
    latency_stats = get_latency_stats()

    return MetricsResponse(
        total_queries=total_q,
        total_tokens=token_stats,
        avg_latency_ms={"overall": round(avg_latency, 1), **latency_stats.get("operations", {})},
        cache_hit_rate=cache_stats.get("hit_rate", 0.0),
        model_usage=model_stats,
        recent_queries=metrics_store["recent_queries"],
    )
