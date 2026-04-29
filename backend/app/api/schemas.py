"""Pydantic schemas for API request/response models."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request body for /api/chat and /api/stream endpoints."""
    query: str = Field(..., min_length=1, max_length=2000, description="User query to process")


class NodeStatus(BaseModel):
    """Status of a single agent node in the execution."""
    name: str
    status: str  # "pending" | "active" | "completed" | "skipped"
    model: str | None = None


class ChatResponse(BaseModel):
    """Response from /api/chat endpoint."""
    response: str
    query: str
    intent: str
    execution_path: list[str]
    token_usage: dict = {}
    latency_ms: dict = {}
    cache_hit: bool = False
    error: str | None = None


class StreamEvent(BaseModel):
    """Server-Sent Event payload for /api/stream endpoint."""
    event: str  # "node_start" | "node_end" | "token" | "done" | "error"
    node: str | None = None
    data: str = ""
    execution_path: list[str] = []


class GraphConfig(BaseModel):
    """Graph node/edge configuration for frontend visualization."""
    nodes: list[dict]
    edges: list[dict]


class MetricsResponse(BaseModel):
    """Aggregated metrics from the system."""
    total_queries: int = 0
    total_tokens: dict = {}
    avg_latency_ms: dict = {}
    cache_hit_rate: float = 0.0
    model_usage: dict = {}
    recent_queries: list[dict] = []
