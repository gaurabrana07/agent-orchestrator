"""Node 5: Writer — Response synthesis and formatting.

Uses GPT-3.5 to synthesize all gathered information into a polished response.
"""

import structlog
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.agents.state import AgentState
from app.config import get_settings

logger = structlog.get_logger()

WRITER_SYSTEM_PROMPT = """You are a response synthesis specialist. Your job is to:
1. Take all available context (research, code, analysis) and craft a comprehensive response
2. Format the response in clean Markdown
3. Be clear, accurate, and well-structured

Guidelines:
- Use headings, bullet points, and code blocks where appropriate
- Cite sources when research data is available
- Include code with explanations when code output is available
- Provide a clear conclusion or summary
- Be thorough but not unnecessarily verbose
- If you're answering a simple question, keep it concise"""


async def writer_node(state: AgentState) -> dict:
    """Synthesizes all available state into a polished final response.

    Input: state.query, state.search_results, state.code_output, state.analysis
    Output: state.draft_response, state.active_node, state.execution_path
    Tools: None (LLM-only synthesis)
    """
    settings = get_settings()
    query = state.get("query", "")
    search_results = state.get("search_results", [])
    code_output = state.get("code_output", "")
    analysis = state.get("analysis", "")
    review_status = state.get("review_status", "")

    llm = ChatOpenAI(
        model=settings.writer_model,
        temperature=0.3,
        api_key=settings.openai_api_key,
    )

    context_parts = [f"User Query: {query}"]

    if search_results:
        context_parts.append(f"Research Findings:\n{chr(10).join(search_results)}")
    if code_output:
        context_parts.append(f"Code & Output:\n{code_output}")
    if analysis:
        context_parts.append(f"Analysis:\n{analysis}")

    if review_status == "needs_revision":
        context_parts.append(
            "NOTE: A previous draft was flagged for revision. Please improve clarity, accuracy, and completeness."
        )

    messages = [
        SystemMessage(content=WRITER_SYSTEM_PROMPT),
        HumanMessage(content="\n\n---\n\n".join(context_parts)),
    ]

    try:
        response = await llm.ainvoke(messages)
        draft = response.content

        logger.info("writer_completed", query=query[:80], draft_length=len(draft))

        return {
            "draft_response": draft,
            "active_node": "writer",
            "execution_path": state.get("execution_path", []) + ["writer"],
        }

    except Exception as e:
        logger.error("writer_failed", error=str(e))
        return {
            "draft_response": f"[Writer error: {str(e)}]",
            "active_node": "writer",
            "execution_path": state.get("execution_path", []) + ["writer"],
            "error": f"Writer error: {str(e)}",
        }
