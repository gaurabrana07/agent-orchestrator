"""Node 6: Reviewer — Quality assurance gate with retry logic.

Uses GPT-3.5 to review drafts for accuracy, completeness, and quality.
Approves or sends back to Writer for revision (max 2 retries).
"""

import structlog
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.agents.state import AgentState
from app.config import get_settings

logger = structlog.get_logger()

REVIEWER_SYSTEM_PROMPT = """You are a quality assurance reviewer. Your job is to:
1. Review the draft response for accuracy, completeness, and quality
2. Decide whether to APPROVE or REQUEST REVISION

Check for:
- Factual accuracy (does the response make sense?)
- Completeness (does it fully address the user's query?)
- Clarity (is it well-structured and easy to understand?)
- Formatting (proper Markdown, code blocks, etc.)

Respond in this EXACT format:
STATUS: approved
or
STATUS: needs_revision
FEEDBACK: [specific issues to fix]

Only request revision for significant issues. Minor imperfections should be approved."""


async def reviewer_node(state: AgentState) -> dict:
    """Reviews draft response and approves or requests revision.

    Input: state.query, state.draft_response, state.revision_count
    Output: state.review_status, state.revision_count, state.active_node, state.execution_path
    Tools: None (LLM-only review)
    """
    settings = get_settings()
    query = state.get("query", "")
    draft = state.get("draft_response", "")
    revision_count = state.get("revision_count", 0)

    if revision_count >= 2:
        logger.info("reviewer_max_retries_reached", revision_count=revision_count)
        return {
            "review_status": "approved",
            "active_node": "reviewer",
            "execution_path": state.get("execution_path", []) + ["reviewer"],
        }

    llm = ChatOpenAI(
        model=settings.reviewer_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )

    messages = [
        SystemMessage(content=REVIEWER_SYSTEM_PROMPT),
        HumanMessage(content=f"User Query: {query}\n\nDraft Response:\n{draft}"),
    ]

    try:
        response = await llm.ainvoke(messages)
        review_text = response.content.strip().lower()

        if "status: needs_revision" in review_text:
            review_status = "needs_revision"
            new_revision_count = revision_count + 1
        else:
            review_status = "approved"
            new_revision_count = revision_count

        logger.info(
            "reviewer_completed",
            status=review_status,
            revision_count=new_revision_count,
        )

        return {
            "review_status": review_status,
            "revision_count": new_revision_count,
            "active_node": "reviewer",
            "execution_path": state.get("execution_path", []) + ["reviewer"],
        }

    except Exception as e:
        logger.error("reviewer_failed", error=str(e))
        return {
            "review_status": "approved",
            "active_node": "reviewer",
            "execution_path": state.get("execution_path", []) + ["reviewer"],
            "error": f"Reviewer error: {str(e)}",
        }
