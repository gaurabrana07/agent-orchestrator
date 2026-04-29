"""Node 2: Researcher — Web search and information gathering.

Uses GPT-3.5 with Tavily search tool to find relevant web information.
"""

import structlog
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.agents.state import AgentState
from app.agents.tools.web_search import web_search
from app.config import get_settings

logger = structlog.get_logger()

RESEARCHER_SYSTEM_PROMPT = """You are a research specialist. Your job is to:
1. Take the user's query and formulate effective search queries
2. Analyze search results to extract the most relevant information
3. Summarize findings clearly with source attribution

Given the user query and search results, provide a structured research summary.
Include key facts, data points, and source URLs where relevant.
Be thorough but concise."""


async def researcher_node(state: AgentState) -> dict:
    """Performs web search and extracts relevant information.

    Input: state.query
    Output: state.search_results, state.active_node, state.execution_path, state.latency_ms
    Tools: Tavily web search
    """
    settings = get_settings()
    query = state.get("query", "")

    search_result = await web_search(query, max_results=5)
    results = search_result["results"]
    search_latency = search_result["latency_ms"]

    llm = ChatOpenAI(
        model=settings.researcher_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )

    search_context = "\n\n---\n\n".join(results)

    messages = [
        SystemMessage(content=RESEARCHER_SYSTEM_PROMPT),
        HumanMessage(content=f"User Query: {query}\n\nSearch Results:\n{search_context}"),
    ]

    try:
        response = await llm.ainvoke(messages)
        processed_results = [response.content]

        logger.info(
            "researcher_completed",
            query=query[:80],
            raw_results=len(results),
            search_latency_ms=search_latency,
        )

        latency_ms = state.get("latency_ms", {})
        latency_ms["web_search"] = search_latency

        return {
            "search_results": processed_results,
            "active_node": "researcher",
            "execution_path": state.get("execution_path", []) + ["researcher"],
            "latency_ms": latency_ms,
        }

    except Exception as e:
        logger.error("researcher_failed", error=str(e))
        return {
            "search_results": [f"[Research error: {str(e)}]"],
            "active_node": "researcher",
            "execution_path": state.get("execution_path", []) + ["researcher"],
            "error": f"Researcher error: {str(e)}",
        }
