"""Node 1: Router — Intent classification and query routing.

Uses GPT-3.5 (fast, cheap) to classify the user query into one of:
- research: needs web search
- code: needs Python execution
- analyze: needs reasoning/analysis
- simple: direct answer, no specialist needed
"""

import structlog
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.agents.state import AgentState
from app.config import get_settings

logger = structlog.get_logger()

ROUTER_SYSTEM_PROMPT = """You are an intent classifier for a multi-agent AI system.

Given a user query, classify it into EXACTLY ONE of these categories:
- "research": Query requires up-to-date web information, current events, recent data, or facts you don't know
- "code": Query requires writing, running, or debugging Python code, calculations, or data processing
- "analyze": Query requires deep reasoning, comparison, evaluation, pros/cons analysis, or strategic thinking
- "simple": Query is a greeting, simple factual question, or can be answered directly without tools

Respond with ONLY the category name, nothing else. One word."""


async def router_node(state: AgentState) -> dict:
    """Classifies user intent and updates state for downstream routing.

    Input: state.query (user's original question)
    Output: state.intent, state.active_node, state.execution_path
    Tools: None (LLM-only classification)
    """
    settings = get_settings()
    query = state.get("query", "")

    llm = ChatOpenAI(
        model=settings.router_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )

    messages = [
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        HumanMessage(content=query),
    ]

    try:
        response = await llm.ainvoke(messages)
        intent = response.content.strip().lower()

        valid_intents = {"research", "code", "analyze", "simple"}
        if intent not in valid_intents:
            logger.warning("router_invalid_intent", raw_intent=intent, defaulting_to="simple")
            intent = "simple"

        logger.info("router_classified", query=query[:80], intent=intent)

        execution_path = state.get("execution_path", []) + ["router"]

        return {
            "intent": intent,
            "active_node": "router",
            "execution_path": execution_path,
        }

    except Exception as e:
        logger.error("router_failed", error=str(e))
        return {
            "intent": "simple",
            "active_node": "router",
            "execution_path": state.get("execution_path", []) + ["router"],
            "error": f"Router error: {str(e)}",
        }
