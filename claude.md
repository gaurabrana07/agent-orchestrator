# 🧠 Claude.md — AI Pair Programming Instructions

## Project Context

**Project:** Multi-Agent AI Workflow Orchestrator  
**Owner:** Gaurab Rana  
**Purpose:** Portfolio project for Cognizant ACE 12-18 LPA (Senior Associate track)  
**Deadline:** Must be live within 3 days  

This project MUST match the resume bullet points exactly. Every metric claimed on the resume must be demonstrable in the code.

---

## Resume Claims to Validate

```
1. "Architected a multi-agent state machine using LangGraph, designing a directed 
    acyclic graph with 6 specialized node actors and 12 conditional routing edges."
   → Build exactly 6 nodes and 12 edges in LangGraph StateGraph

2. "Integrated dynamic LLM tool-calling for web search and Python REPL execution, 
    maintaining an average tool round-trip latency of under 1.5 seconds."
   → Use Tavily + Python REPL tools. Instrument latency.

3. "Optimized API costs by implementing semantic caching and model cascading, 
    reducing average prompt token consumption by roughly 3,500 tokens per complex query."
   → Implement embedding-based cache + GPT-3.5/GPT-4 cascading. Log savings.

4. "Built a React and FastAPI dashboard to visualize real-time agent execution
    graphs, state transitions, and intermediate reasoning steps for debugging."
   → Build React dashboard with React Flow for graph viz + state inspector.
```

---

## Tech Stack (Non-Negotiable)

| Layer | Technology | Why |
|-------|-----------|-----|
| Orchestration | **LangGraph** (latest) | Resume says LangGraph |
| LLM Framework | **LangChain** | Tool integrations |
| Backend | **FastAPI** | Resume says FastAPI |
| Frontend | **React + Vite** | Unified: chat + agent graph + dashboard |
| Styling | **TailwindCSS** | Modern, clean UI |
| Graph Viz | **React Flow** | Agent graph visualization |
| Search Tool | **Tavily** | Best LangChain integration |
| LLM Provider | **OpenAI** (GPT-3.5 + GPT-4) | Model cascading needs 2 tiers |
| Deployment | **Vercel** (frontend) + **Railway/Render** (backend) | Free tier compatible |

---

## Code Standards

### Python (Backend)
- **Python 3.11+**
- **Type hints everywhere** — use `TypedDict` for state, `Pydantic` for API schemas
- **Async where possible** — FastAPI async endpoints, async LLM calls
- **Structured logging** — JSON logs with `structlog` or `loguru`
- **Error handling** — every tool call wrapped in try/except
- **Environment variables** — never hardcode API keys, use `.env`

### React (Frontend)
- **Vite + React 18+**
- **TailwindCSS** — no CSS modules, no styled-components
- **React Flow** — for agent graph visualization
- **SSE** — `EventSource` for streaming responses
- **Functional components only** — hooks, no class components
- **Clean file structure** — one component per file

### General
- **Every function must have a docstring**
- **No magic numbers** — use constants or config
- **No unused imports**
- **Git commits** — conventional commits (`feat:`, `fix:`, `docs:`)

---

## Architecture Rules

### LangGraph State Machine
```python
# MUST use this exact state structure
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    query: str
    intent: str                    # router classification
    search_results: list[str]      # researcher output
    code_output: str               # coder output
    analysis: str                  # analyst output
    draft_response: str            # writer output
    review_status: str             # "approved" | "needs_revision"
    revision_count: int            # max 2 retries
    active_node: str               # for frontend visualization
    execution_path: list[str]      # ordered list of visited nodes
    token_usage: dict              # {model: tokens_used}
    cache_hit: bool                # whether semantic cache was used
    latency_ms: dict               # {tool_name: latency}
```

### Node Pattern (Every Node Must Follow)
```python
async def node_name(state: AgentState) -> dict:
    """
    [Node description]
    
    Input: what this node reads from state
    Output: what this node writes to state
    Tools: what tools this node can call
    """
    # 1. Read from state
    # 2. Build prompt
    # 3. Call LLM (with tools if needed)
    # 4. Track latency + tokens
    # 5. Return state update dict
```

### Edge Pattern (Conditional Routing)
```python
def route_from_node(state: AgentState) -> str:
    """Returns the next node name based on state."""
    # Must return one of the valid node names
```

---

## Optimization Requirements

### Semantic Cache
- Use `sentence-transformers` to embed queries
- Store in memory dict: `{embedding: response}`
- Cosine similarity threshold: **0.92** for cache hit
- Log: `"CACHE HIT: saved ~{tokens} tokens"`
- Must save ~3,500 tokens on repeated/similar queries

### Model Cascading
- **Tier 1 (cheap):** GPT-3.5-turbo for Router, Writer, Reviewer
- **Tier 2 (smart):** GPT-4 for Coder, Analyst, complex queries
- Router detects complexity → escalates if needed
- Log: `"MODEL CASCADE: {model} selected for {reason}"`

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat` | Send query, get full response |
| POST | `/api/stream` | Send query, get SSE stream |
| GET | `/api/graph-state` | Get current graph state |
| GET | `/api/graph-config` | Get node/edge definitions for visualization |
| GET | `/api/metrics` | Get token usage, latency, cache stats |
| GET | `/health` | Health check |

---

## Frontend Requirements

### Chat Interface
- Message input with send button
- Streaming response display (SSE)
- Show which agent is currently active
- Show execution path after completion

### Agent Graph Visualization (React Flow)
- 6 nodes positioned in logical layout
- Edges show conditional routing paths
- Active node highlighted (pulsing animation)
- Completed nodes show green checkmark
- Edge labels show routing conditions

### State Inspector
- Collapsible panel showing current `AgentState`
- Updated in real-time as agents execute
- Show intermediate reasoning steps
- Token usage bar chart

---

## Demo Queries (Must Work Perfectly)

1. **"What is the latest news about AI regulation?"** → Router → Researcher → Writer → Reviewer → END
2. **"Calculate the compound interest on $10,000 at 5% for 3 years"** → Router → Coder → Writer → Reviewer → END
3. **"Analyze the pros and cons of microservices vs monolith"** → Router → Analyst → Writer → Reviewer → END
4. **"Research quantum computing and write a summary with code examples"** → Router → Researcher → Analyst → Coder → Writer → Reviewer → END
5. **"What is 2+2?"** → Router → Writer → END (simple, no specialist needed)

---

## What NOT to Do

- ❌ Don't use LangChain's `AgentExecutor` — use **LangGraph** directly
- ❌ Don't hardcode API keys anywhere
- ❌ Don't skip error handling on tool calls
- ❌ Don't use synchronous LLM calls in async endpoints
- ❌ Don't build without type hints
- ❌ Don't skip the semantic cache — it's a core resume claim
- ❌ Don't deploy without a README with architecture diagram
- ❌ Don't use class-based React components

---

## Build Order

```
Phase 1 → Backend scaffold + LangGraph skeleton + tool wrappers
Phase 2 → All 6 node implementations + edge routing
Phase 3 → Semantic cache + model cascading + metrics
Phase 4 → React frontend + Streamlit dashboard
Phase 5 → Docker + deploy + README + demo
```

Always implement Phase N fully before starting Phase N+1.
Test each phase independently before moving forward.
