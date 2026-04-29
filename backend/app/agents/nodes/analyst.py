"""Node 4: Analyst — Data reasoning and chain-of-thought analysis.

Uses GPT-4 with calculator tool for deep analytical reasoning.
"""

import structlog
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.agents.state import AgentState
from app.agents.tools.calculator import calculator
from app.config import get_settings

logger = structlog.get_logger()

ANALYST_SYSTEM_PROMPT = """You are an analytical reasoning specialist. Your job is to:
1. Break down complex questions into structured analysis
2. Use chain-of-thought reasoning to evaluate options
3. Provide balanced, evidence-based conclusions

Structure your analysis as:
- **Context**: What we're analyzing and why
- **Key Factors**: Itemized points to consider
- **Analysis**: Deep reasoning with evidence
- **Conclusion**: Clear, actionable takeaway

If the query involves numbers or calculations, specify them clearly so they can be computed.
Be thorough, balanced, and well-structured."""


async def analyst_node(state: AgentState) -> dict:
    """Performs deep analytical reasoning on the query.

    Input: state.query, state.search_results (optional), state.code_output (optional)
    Output: state.analysis, state.active_node, state.execution_path
    Tools: Calculator (for numeric analysis)
    """
    settings = get_settings()
    query = state.get("query", "")
    search_results = state.get("search_results", [])
    code_output = state.get("code_output", "")

    llm = ChatOpenAI(
        model=settings.analyst_model,
        temperature=0.1,
        api_key=settings.openai_api_key,
    )

    context_parts = [f"User Query: {query}"]
    if search_results:
        context_parts.append(f"Research Findings:\n{chr(10).join(search_results)}")
    if code_output:
        context_parts.append(f"Code Output:\n{code_output}")

    messages = [
        SystemMessage(content=ANALYST_SYSTEM_PROMPT),
        HumanMessage(content="\n\n".join(context_parts)),
    ]

    try:
        response = await llm.ainvoke(messages)
        analysis = response.content

        logger.info("analyst_completed", query=query[:80], analysis_length=len(analysis))

        return {
            "analysis": analysis,
            "active_node": "analyst",
            "execution_path": state.get("execution_path", []) + ["analyst"],
        }

    except Exception as e:
        logger.error("analyst_failed", error=str(e))
        return {
            "analysis": f"[Analysis error: {str(e)}]",
            "active_node": "analyst",
            "execution_path": state.get("execution_path", []) + ["analyst"],
            "error": f"Analyst error: {str(e)}",
        }
