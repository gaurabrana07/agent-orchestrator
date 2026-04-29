"""Conditional edge routing functions for the LangGraph state machine.

12 conditional edges that determine which node executes next based on the current state.
"""

from app.agents.state import AgentState


def route_from_router(state: AgentState) -> str:
    """Routes from Router to the appropriate specialist node.

    Edges:
        1. Router → Researcher (intent=research)
        2. Router → Coder (intent=code)
        3. Router → Analyst (intent=analyze)
        4. Router → Writer (intent=simple)
    """
    intent = state.get("intent", "simple")

    routing_map = {
        "research": "researcher",
        "code": "coder",
        "analyze": "analyst",
        "simple": "writer",
    }

    return routing_map.get(intent, "writer")


def route_from_researcher(state: AgentState) -> str:
    """Routes from Researcher based on whether results need analysis.

    Edges:
        5. Researcher → Analyst (complex results needing interpretation)
        6. Researcher → Writer (straightforward results ready for synthesis)
    """
    search_results = state.get("search_results", [])

    if not search_results:
        return "writer"

    query = state.get("query", "").lower()
    analysis_keywords = ["compare", "analyze", "evaluate", "pros and cons", "difference", "impact", "trend"]

    if any(kw in query for kw in analysis_keywords):
        return "analyst"

    return "writer"


def route_from_coder(state: AgentState) -> str:
    """Routes from Coder based on output type.

    Edges:
        7. Coder → Analyst (code output needs interpretation)
        8. Coder → Writer (code output ready for synthesis)
    """
    code_output = state.get("code_output", "")
    query = state.get("query", "").lower()

    interpretation_keywords = ["explain", "analyze", "what does", "interpret", "meaning"]

    if any(kw in query for kw in interpretation_keywords):
        return "analyst"

    return "writer"


def route_from_analyst(state: AgentState) -> str:
    """Routes from Analyst to Writer or back to Coder.

    Edges:
        9. Analyst → Writer (analysis complete, ready for synthesis)
        10. Analyst → Coder (analysis needs computation/verification)
    """
    analysis = state.get("analysis", "")

    needs_code_markers = ["calculate", "compute", "verify with code", "run this", "execute"]
    if any(marker in analysis.lower() for marker in needs_code_markers):
        if not state.get("code_output"):
            return "coder"

    return "writer"


def route_from_writer(state: AgentState) -> str:
    """Routes from Writer always to Reviewer.

    Edge:
        11. Writer → Reviewer (draft response needs QA check)
    """
    return "reviewer"


def route_from_reviewer(state: AgentState) -> str:
    """Routes from Reviewer to END or back to Writer for revision.

    Edge:
        12. Reviewer → END (approved) / Writer (needs_revision)
    """
    review_status = state.get("review_status", "approved")
    revision_count = state.get("revision_count", 0)

    if review_status == "needs_revision" and revision_count < 2:
        return "writer"

    return "__end__"
