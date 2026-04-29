from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """Shared state passed between all agent nodes in the graph.

    Fields:
        messages: Chat message history (auto-merged by LangGraph)
        query: The original user query
        intent: Router classification (research | code | analyze | simple)
        search_results: Web search results from Researcher node
        code_output: Python REPL output from Coder node
        analysis: Reasoning output from Analyst node
        draft_response: Synthesized response from Writer node
        review_status: 'approved' or 'needs_revision' from Reviewer
        revision_count: Number of revision attempts (max 2)
        active_node: Currently executing node name (for frontend viz)
        execution_path: Ordered list of visited node names
        token_usage: Per-model token counts {model: {prompt: N, completion: N}}
        cache_hit: Whether this query was served from semantic cache
        latency_ms: Per-tool latency measurements {tool_name: ms}
        error: Error message if something went wrong
    """

    messages: Annotated[list[BaseMessage], add_messages]
    query: str
    intent: str
    search_results: list[str]
    code_output: str
    analysis: str
    draft_response: str
    review_status: str
    revision_count: int
    active_node: str
    execution_path: list[str]
    token_usage: dict
    cache_hit: bool
    latency_ms: dict
    error: str
