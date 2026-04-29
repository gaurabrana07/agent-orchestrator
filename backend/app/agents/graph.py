"""LangGraph state machine — the core directed acyclic graph.

Defines the StateGraph with 6 nodes and 12 conditional routing edges.
This is the heart of the multi-agent orchestration system.
"""

from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes.router import router_node
from app.agents.nodes.researcher import researcher_node
from app.agents.nodes.coder import coder_node
from app.agents.nodes.analyst import analyst_node
from app.agents.nodes.writer import writer_node
from app.agents.nodes.reviewer import reviewer_node
from app.agents.edges import (
    route_from_router,
    route_from_researcher,
    route_from_coder,
    route_from_analyst,
    route_from_writer,
    route_from_reviewer,
)


def build_graph() -> StateGraph:
    """Construct and compile the multi-agent LangGraph state machine.

    Graph Structure (6 nodes, 12 conditional edges):

        START → Router
        Router → Researcher | Coder | Analyst | Writer     (edges 1-4)
        Researcher → Analyst | Writer                       (edges 5-6)
        Coder → Analyst | Writer                            (edges 7-8)
        Analyst → Writer | Coder                            (edges 9-10)
        Writer → Reviewer                                   (edge 11)
        Reviewer → END | Writer                             (edge 12)

    Returns:
        Compiled LangGraph application ready to invoke.
    """
    graph = StateGraph(AgentState)

    # --- Add 6 nodes ---
    graph.add_node("router", router_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("coder", coder_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("writer", writer_node)
    graph.add_node("reviewer", reviewer_node)

    # --- Set entry point ---
    graph.set_entry_point("router")

    # --- Add 12 conditional edges ---

    # Edges 1-4: Router → (Researcher | Coder | Analyst | Writer)
    graph.add_conditional_edges(
        "router",
        route_from_router,
        {
            "researcher": "researcher",
            "coder": "coder",
            "analyst": "analyst",
            "writer": "writer",
        },
    )

    # Edges 5-6: Researcher → (Analyst | Writer)
    graph.add_conditional_edges(
        "researcher",
        route_from_researcher,
        {
            "analyst": "analyst",
            "writer": "writer",
        },
    )

    # Edges 7-8: Coder → (Analyst | Writer)
    graph.add_conditional_edges(
        "coder",
        route_from_coder,
        {
            "analyst": "analyst",
            "writer": "writer",
        },
    )

    # Edges 9-10: Analyst → (Writer | Coder)
    graph.add_conditional_edges(
        "analyst",
        route_from_analyst,
        {
            "writer": "writer",
            "coder": "coder",
        },
    )

    # Edge 11: Writer → Reviewer
    graph.add_conditional_edges(
        "writer",
        route_from_writer,
        {
            "reviewer": "reviewer",
        },
    )

    # Edge 12: Reviewer → (END | Writer)
    graph.add_conditional_edges(
        "reviewer",
        route_from_reviewer,
        {
            "__end__": END,
            "writer": "writer",
        },
    )

    return graph.compile()


# Singleton compiled graph
agent_graph = build_graph()


def get_graph_config() -> dict:
    """Return node and edge definitions for frontend visualization."""
    return {
        "nodes": [
            {"id": "router", "label": "Router", "type": "classifier", "model": "gpt-3.5-turbo"},
            {"id": "researcher", "label": "Researcher", "type": "tool_user", "model": "gpt-3.5-turbo"},
            {"id": "coder", "label": "Coder", "type": "tool_user", "model": "gpt-4"},
            {"id": "analyst", "label": "Analyst", "type": "reasoner", "model": "gpt-4"},
            {"id": "writer", "label": "Writer", "type": "synthesizer", "model": "gpt-3.5-turbo"},
            {"id": "reviewer", "label": "Reviewer", "type": "gate", "model": "gpt-3.5-turbo"},
        ],
        "edges": [
            {"id": "e1", "source": "router", "target": "researcher", "label": "needs research"},
            {"id": "e2", "source": "router", "target": "coder", "label": "needs code"},
            {"id": "e3", "source": "router", "target": "analyst", "label": "needs analysis"},
            {"id": "e4", "source": "router", "target": "writer", "label": "simple query"},
            {"id": "e5", "source": "researcher", "target": "analyst", "label": "complex results"},
            {"id": "e6", "source": "researcher", "target": "writer", "label": "ready to write"},
            {"id": "e7", "source": "coder", "target": "analyst", "label": "needs interpretation"},
            {"id": "e8", "source": "coder", "target": "writer", "label": "ready to write"},
            {"id": "e9", "source": "analyst", "target": "writer", "label": "analysis complete"},
            {"id": "e10", "source": "analyst", "target": "coder", "label": "needs computation"},
            {"id": "e11", "source": "writer", "target": "reviewer", "label": "draft ready"},
            {"id": "e12", "source": "reviewer", "target": "writer", "label": "needs revision"},
        ],
    }
