# Multi-Agent AI Workflow Orchestrator — Complete Project Context

> **Purpose of this file:** Single-source context document for any AI agent to understand the full project. Drop this file into any new conversation to get complete context.

---

## 1. PROJECT OVERVIEW

**Name:** Multi-Agent AI Workflow Orchestrator
**Author:** Gaurab Rana
**Purpose:** Portfolio project for Cognizant ACE (12-18 LPA) — demonstrates multi-agent AI orchestration, LLM tool-calling, semantic caching, and real-time visualization.
**GitHub:** https://github.com/gaurabrana07/agent-orchestrator
**Live:** https://agent-orchestrator.vercel.app

### Resume Claims (must be backed by code)
1. Architected a LangGraph DAG with **6 specialized node actors** and **12 conditional routing edges**
2. Integrated dynamic LLM tool-calling for web search and Python REPL — avg tool latency **< 1.5s**
3. Semantic caching + model cascading — saves **~3,500 tokens per complex query**
4. React + FastAPI dashboard with React Flow — real-time agent execution graph visualization

---

## 2. TECH STACK

| Layer | Technology | Version |
|-------|-----------|---------|
| **Orchestration** | LangGraph | ≥0.2 |
| **LLM Framework** | LangChain + LangChain-OpenAI | ≥0.3 |
| **LLM Models** | GPT-3.5-turbo (cheap), GPT-4 (smart) | — |
| **Backend** | FastAPI + Uvicorn | 0.115 |
| **Config** | Pydantic Settings + python-dotenv | — |
| **Logging** | structlog (JSON) | ≥24.0 |
| **Search Tool** | Tavily API | ≥0.5 |
| **Caching** | Sentence Transformers (all-MiniLM-L6-v2) + numpy | — |
| **Token Counting** | tiktoken | ≥0.7 |
| **Frontend** | React 18 + Vite 5 | — |
| **Styling** | Tailwind CSS v4 (Vite plugin) | — |
| **Graph Viz** | @xyflow/react (React Flow) | ≥12 |
| **Icons** | lucide-react | — |
| **Markdown** | react-markdown | ≥10 |
| **Python** | 3.12 | — |
| **Node.js** | 22.11 (Vite 5 compat, NOT Vite 8) | — |

---

## 3. ARCHITECTURE

### 3.1 Graph Structure (6 Nodes, 12 Edges)

```
START → Router
Router → Researcher | Coder | Analyst | Writer     (edges 1-4)
Researcher → Analyst | Writer                       (edges 5-6)
Coder → Analyst | Writer                            (edges 7-8)
Analyst → Writer | Coder                            (edges 9-10)
Writer → Reviewer                                   (edge 11)
Reviewer → END | Writer                             (edge 12)
```

### 3.2 Node Details

| Node | Role | Model | Temp | Tools | System Prompt Summary |
|------|------|-------|------|-------|-----------------------|
| **Router** | Intent classifier → routes to specialist | gpt-3.5-turbo | 0 | None | Classify as: research, code, analyze, simple |
| **Researcher** | Web search + summarization | gpt-3.5-turbo | 0 | Tavily Search | Formulate queries, extract relevant info, cite sources |
| **Coder** | Code gen + sandboxed execution | gpt-4 | 0 | Python REPL | Write Python, use print(), no forbidden imports, retry on fail |
| **Analyst** | Chain-of-thought reasoning | gpt-4 | 0.1 | Calculator | Context→Key Factors→Analysis→Conclusion structure |
| **Writer** | Synthesize final Markdown response | gpt-3.5-turbo | 0.3 | None | Merge research+code+analysis into polished response |
| **Reviewer** | QA gate with max 2 retries | gpt-3.5-turbo | 0 | None | Check accuracy/completeness, approve or send back |

### 3.3 Routing Logic (edges.py)

| Function | From | To | Condition |
|----------|------|----|-----------|
| `route_from_router` | Router | Researcher/Coder/Analyst/Writer | Based on `state.intent` |
| `route_from_researcher` | Researcher | Analyst/Writer | Analysis keywords in query → Analyst; else → Writer |
| `route_from_coder` | Coder | Analyst/Writer | Interpretation keywords → Analyst; else → Writer |
| `route_from_analyst` | Analyst | Writer/Coder | Code-needed markers in analysis + no code_output → Coder; else → Writer |
| `route_from_writer` | Writer | Reviewer | Always |
| `route_from_reviewer` | Reviewer | END/Writer | `needs_revision` + revision_count < 2 → Writer; else → END |

### 3.4 Shared State (AgentState TypedDict)

```python
messages: Annotated[list[BaseMessage], add_messages]  # Chat history
query: str                    # Original user query
intent: str                   # Router classification: research|code|analyze|simple
search_results: list[str]     # Web search results from Researcher
code_output: str              # Python REPL output from Coder
analysis: str                 # Reasoning output from Analyst
draft_response: str           # Final response from Writer
review_status: str            # "approved" or "needs_revision"
revision_count: int           # Max 2 revisions
active_node: str              # Currently executing node (for frontend)
execution_path: list[str]     # Ordered list of visited nodes
token_usage: dict             # Per-model token counts
cache_hit: bool               # Whether served from cache
latency_ms: dict              # Per-tool latency measurements
error: str                    # Error message if any
```

---

## 4. TOOLS

### 4.1 Tavily Web Search (`tools/web_search.py`)
- Async function `web_search(query, max_results=5) → {results: list[str], latency_ms: float}`
- Returns formatted `**Title**\nContent\nSource: URL` strings
- Graceful fallback if TAVILY_API_KEY missing

### 4.2 Python REPL (`tools/python_repl.py`)
- Async function `python_repl(code) → {output: str, success: bool, latency_ms: float}`
- Sandboxed: blocks `os, subprocess, shutil, pathlib, socket, http, urllib, requests`
- Captures stdout/stderr, max 5000 chars output, 10s timeout
- Falls back to eval() on last line if no print output

### 4.3 Calculator (`tools/calculator.py`)
- Async function `calculator(expression) → {result: str, success: bool, latency_ms: float}`
- AST-based safe eval — only allows arithmetic operators (+, -, *, /, //, %, **)
- No exec/eval vulnerability

---

## 5. OPTIMIZATION LAYER

### 5.1 Semantic Cache (`cache/semantic_cache.py`)
- **Model:** all-MiniLM-L6-v2 (lazy-loaded)
- **Threshold:** cosine similarity ≥ 0.92 (configurable via `CACHE_SIMILARITY_THRESHOLD`)
- **Max entries:** 100 (LRU eviction)
- Functions: `lookup(query)`, `store(query, response, tokens)`, `get_stats()`, `clear()`
- Saves ~3,500 tokens per cache hit

### 5.2 Model Cascading (`models/cascading.py`)
- **Tier 1 (cheap):** GPT-3.5-turbo → Router, Researcher, Writer, Reviewer
- **Tier 2 (smart):** GPT-4 → Coder, Analyst
- **Dynamic escalation:** Writer/Reviewer upgrade to GPT-4 if query has complexity indicators (>50 words or keywords like "step by step", "system design", etc.)
- Function: `get_model_for_node(node_name, query, force_tier)` → ChatOpenAI instance
- Tracks usage stats per model

### 5.3 Token Tracker (`utils/token_tracker.py`)
- Uses tiktoken for accurate token counting
- `estimate_query_tokens(state)` → per-node + total breakdown
- Maintains rolling log of last 50 queries

### 5.4 Latency Tracker (`utils/latency.py`)
- `LatencyTracker` context manager for any operation
- `get_latency_stats()` → per-operation avg/min/max/count

---

## 6. API LAYER

### 6.1 Endpoints (prefix: `/api`)

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat` | Full query→response (checks cache first, then runs graph) |
| POST | `/api/stream` | SSE stream of node transitions + final response |
| GET | `/api/graph-config` | Returns 6 nodes + 12 edges for React Flow visualization |
| GET | `/api/metrics` | Aggregated stats: queries, tokens, cache rate, latency, model usage |
| GET | `/health` | Health check (root level, not under /api) |

### 6.2 Schemas (`api/schemas.py`)

- **ChatRequest:** `{query: str}` (1-2000 chars)
- **ChatResponse:** `{response, query, intent, execution_path, token_usage, latency_ms, cache_hit, error}`
- **StreamEvent:** `{event, node, data, execution_path}` — event types: node_update, done, error
- **GraphConfig:** `{nodes: list[dict], edges: list[dict]}`
- **MetricsResponse:** `{total_queries, total_tokens, avg_latency_ms, cache_hit_rate, model_usage, recent_queries}`

### 6.3 Config (`config.py`)
- Pydantic Settings with `model_config = {"env_file": ".env"}`
- `@lru_cache` on `get_settings()` — **requires server restart to pick up .env changes**
- CORS origins parsed from comma-separated string

---

## 7. FRONTEND

### 7.1 Stack
- **Vite 5** (NOT Vite 8 — Node 22.11 compat)
- **React 18**
- **Tailwind CSS v4** via `@tailwindcss/vite` plugin
- **@xyflow/react** for graph visualization
- **lucide-react** for icons (note: `Github` icon does NOT exist, use `ExternalLink`)
- **react-markdown** for rendering LLM responses

### 7.2 Components

| File | Purpose |
|------|---------|
| `App.jsx` | Main layout: header + chat panel (left) + graph/metrics panel (right, collapsible) |
| `ChatInterface.jsx` | Message list + input bar + preset query buttons + loading indicator |
| `MessageBubble.jsx` | User/assistant message rendering with Markdown + meta badges (intent, path, cache) |
| `AgentGraph.jsx` | React Flow graph — 6 custom `AgentNode` components with icons, animated edges |
| `StateViewer.jsx` | Metrics dashboard — stat cards (queries, cache rate, latency, model ratio) + recent queries |

### 7.3 Hooks & Lib

| File | Purpose |
|------|---------|
| `hooks/useChat.js` | Chat state management: messages, loading, activeNode, executionPath, lastMeta. Supports both stream and non-stream modes. |
| `lib/api.js` | API client: `sendChat()`, `streamChat()`, `getGraphConfig()`, `getMetrics()`, `healthCheck()` |

### 7.4 Vite Config
- Proxy: `/api` and `/health` → `http://localhost:8001`
- Dev server: port 5173

### 7.5 Styling
- Dark theme: `bg-[#0f172a]` (slate-900 family)
- Custom animations: `pulse-glow` for active nodes, `fade-in` for messages
- React Flow overrides for dark theme

---

## 8. PROJECT STRUCTURE

```
agent-orchestrator/
├── README.md
├── .gitignore
├── agents.md                     # Agent architecture doc
├── claude.md                     # AI assistant instructions
├── IMPLEMENTATION_PLAN.md        # 5-phase build plan
├── PROJECT_CONTEXT.md            # THIS FILE
│
├── backend/
│   ├── .env                      # Real API keys (gitignored)
│   ├── .env.example              # Template with placeholders
│   ├── requirements.txt          # Python deps (pinned ranges)
│   ├── test_phase1.py            # Smoke test script
│   └── app/
│       ├── __init__.py
│       ├── main.py               # FastAPI app + lifespan + CORS + structlog
│       ├── config.py             # Pydantic Settings + lru_cache
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── state.py          # AgentState TypedDict
│       │   ├── edges.py          # 12 routing functions
│       │   ├── graph.py          # LangGraph StateGraph build + compile + graph config
│       │   ├── nodes/
│       │   │   ├── __init__.py
│       │   │   ├── router.py     # Intent classification (GPT-3.5)
│       │   │   ├── researcher.py # Web search + summarize (GPT-3.5 + Tavily)
│       │   │   ├── coder.py      # Code gen + REPL execution (GPT-4 + retry)
│       │   │   ├── analyst.py    # Chain-of-thought reasoning (GPT-4)
│       │   │   ├── writer.py     # Response synthesis (GPT-3.5)
│       │   │   └── reviewer.py   # QA gate with max 2 retries (GPT-3.5)
│       │   └── tools/
│       │       ├── __init__.py
│       │       ├── web_search.py # Tavily wrapper
│       │       ├── python_repl.py# Sandboxed exec
│       │       └── calculator.py # AST-based safe math
│       ├── cache/
│       │   ├── __init__.py
│       │   └── semantic_cache.py # Embedding similarity cache
│       ├── models/
│       │   ├── __init__.py
│       │   └── cascading.py      # GPT-3.5/GPT-4 model selection + escalation
│       ├── api/
│       │   ├── __init__.py
│       │   ├── routes.py         # POST /chat, /stream; GET /graph-config, /metrics
│       │   └── schemas.py        # Pydantic request/response models
│       └── utils/
│           ├── __init__.py
│           ├── token_tracker.py  # tiktoken-based counting
│           └── latency.py        # LatencyTracker context manager
│
└── frontend/
    ├── package.json
    ├── vite.config.js            # Tailwind plugin + proxy to :8001
    ├── index.html
    └── src/
        ├── main.jsx
        ├── index.css             # Tailwind v4 + dark theme + animations
        ├── App.jsx               # Main layout
        ├── components/
        │   ├── ChatInterface.jsx
        │   ├── MessageBubble.jsx
        │   ├── AgentGraph.jsx
        │   └── StateViewer.jsx
        ├── hooks/
        │   └── useChat.js
        └── lib/
            └── api.js
```

---

## 9. ENVIRONMENT VARIABLES (.env)

```
OPENAI_API_KEY=sk-...          # Required
TAVILY_API_KEY=tvly-...        # Required for web search
ROUTER_MODEL=gpt-3.5-turbo
RESEARCHER_MODEL=gpt-3.5-turbo
CODER_MODEL=gpt-4
ANALYST_MODEL=gpt-4
WRITER_MODEL=gpt-3.5-turbo
REVIEWER_MODEL=gpt-3.5-turbo
CACHE_SIMILARITY_THRESHOLD=0.92
CACHE_ENABLED=true
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

---

## 10. HOW TO RUN

```bash
# Backend
cd backend
cp .env.example .env           # Add real API keys
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8001 --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev                    # http://localhost:5173 (proxied to :8001)
```

**Important:** Settings use `@lru_cache` — you must restart the backend after changing `.env`.

---

## 11. KNOWN ISSUES & GOTCHAS

1. **`Github` icon doesn't exist in lucide-react** — use `ExternalLink` instead
2. **Vite 8 requires Node ≥22.12** — project uses Vite 5 for Node 22.11 compat
3. **`__init__.py` files must be empty** — earlier they got corrupted with XML content
4. **Port 8000 may be occupied** by another FastAPI app — use port 8001
5. **Config is cached via lru_cache** — server restart required after .env changes
6. **Stream endpoint runs graph twice** (once for streaming, once for final state) — should be optimized
7. **Model cascading module (`cascading.py`) exists but nodes don't use it yet** — nodes directly instantiate ChatOpenAI instead of calling `get_model_for_node()`
8. **LatencyTracker exists but isn't wired into nodes yet** — nodes track latency manually via `time.perf_counter()`

---

## 12. PENDING WORK

### Must-Do
- [ ] Wire `get_model_for_node()` from `cascading.py` into all 6 nodes (replace direct ChatOpenAI instantiation)
- [ ] Wire `LatencyTracker` into nodes for consistent latency tracking
- [ ] Fix SSE stream to avoid running graph twice
- [ ] Git init + push to GitHub
- [ ] Deploy frontend to Vercel, backend to Railway/Render
- [ ] Add real OpenAI API key to deployed backend

### Nice-to-Have
- [ ] Add error boundary in React frontend
- [ ] Add typing indicators in chat during streaming
- [ ] Persist metrics to SQLite instead of in-memory
- [ ] Add rate limiting middleware
- [ ] Write unit tests for edge routing logic
- [ ] Add loading skeleton for graph config fetch

---

## 13. DEMO QUERIES (test all routing paths)

| Query | Expected Path | Tests |
|-------|---------------|-------|
| "What is 2 + 2?" | Router → Writer → Reviewer | Simple intent, direct answer |
| "What are the latest AI regulations in the EU?" | Router → Researcher → Writer → Reviewer | Research intent, web search |
| "Calculate compound interest on $10,000 at 5% for 3 years" | Router → Coder → Writer → Reviewer | Code intent, Python REPL |
| "Analyze pros and cons of microservices vs monolith" | Router → Analyst → Writer → Reviewer | Analyze intent, chain-of-thought |
| "Research and compare React vs Vue in 2024" | Router → Researcher → Analyst → Writer → Reviewer | Research + analysis combo |
