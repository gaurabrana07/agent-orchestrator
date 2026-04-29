# 📋 Implementation Plan — Multi-Agent AI Workflow Orchestrator

**Timeline:** 3 days  
**Status:** 🔄 Phase 1  

---

## Phase 1: Backend Core (Day 1, First Half)

### 1.1 Project Scaffold
- [ ] Initialize Python project with `pyproject.toml` or `requirements.txt`
- [ ] Create directory structure (`app/`, `agents/`, `nodes/`, `tools/`, `cache/`, `models/`, `api/`, `utils/`)
- [ ] Create `config.py` with Pydantic Settings (API keys, model names, cache thresholds)
- [ ] Create `.env.example` with all required env vars
- [ ] Create `main.py` with FastAPI app, CORS, lifespan events
- [ ] Test: `uvicorn app.main:app` starts without errors

### 1.2 Agent State & Graph Skeleton
- [ ] Define `AgentState` TypedDict in `agents/state.py`
- [ ] Create `agents/graph.py` with LangGraph `StateGraph`
- [ ] Add 6 placeholder node functions (return state unchanged)
- [ ] Add 12 conditional edge functions in `agents/edges.py`
- [ ] Compile graph and verify it runs end-to-end with a dummy query
- [ ] Test: Graph traverses Router → Writer → Reviewer → END for simple input

### 1.3 Tool Wrappers
- [ ] Implement `tools/web_search.py` — Tavily search with error handling + latency tracking
- [ ] Implement `tools/python_repl.py` — Sandboxed exec with timeout + output capture
- [ ] Implement `tools/calculator.py` — Safe math evaluation
- [ ] Test: Each tool works standalone with sample inputs

### 1.4 API Routes
- [ ] `POST /api/chat` — sync endpoint, returns full response JSON
- [ ] `POST /api/stream` — SSE endpoint, streams node transitions + final response
- [ ] `GET /api/graph-state` — returns current agent state snapshot
- [ ] `GET /api/graph-config` — returns node/edge definitions for frontend graph
- [ ] `GET /api/metrics` — returns token usage, latency, cache stats
- [ ] `GET /health` — simple health check
- [ ] Define Pydantic schemas in `api/schemas.py`
- [ ] Test: `curl POST /api/chat -d '{"query": "hello"}'` returns a response

**Phase 1 Exit Criteria:** FastAPI server runs. `/api/chat` sends query through LangGraph and returns a response.

---

## Phase 2: Agent Node Implementations (Day 1 Second Half + Day 2 First Half)

### 2.1 Router Node (Node 1)
- [ ] System prompt: classify intent as `research`, `code`, `analyze`, `simple`
- [ ] Output: sets `intent` field in state
- [ ] Uses GPT-3.5 (fast, cheap)
- [ ] Handles multi-intent queries (e.g., "research X and code Y")
- [ ] Test: 10 diverse queries → correct classification

### 2.2 Researcher Node (Node 2)
- [ ] System prompt: given query, use Tavily to search and extract relevant info
- [ ] Calls `web_search` tool, parses results
- [ ] Stores `search_results` in state
- [ ] Tracks latency per search call
- [ ] Test: "latest AI news" → returns relevant search results

### 2.3 Coder Node (Node 3)
- [ ] System prompt: generate and execute Python code
- [ ] Calls `python_repl` tool with generated code
- [ ] Handles execution errors gracefully (retry once)
- [ ] Stores `code_output` in state
- [ ] Uses GPT-4 (complex reasoning)
- [ ] Test: "calculate fibonacci of 20" → correct output

### 2.4 Analyst Node (Node 4)
- [ ] System prompt: analyze data/context with chain-of-thought reasoning
- [ ] Can use calculator tool for numeric analysis
- [ ] Stores `analysis` in state
- [ ] Uses GPT-4
- [ ] Test: "compare React vs Angular" → structured analysis

### 2.5 Writer Node (Node 5)
- [ ] System prompt: synthesize all available state (search_results, code_output, analysis) into final response
- [ ] Markdown-formatted output
- [ ] Stores `draft_response` in state
- [ ] Uses GPT-3.5
- [ ] Test: Given populated state → clean, readable response

### 2.6 Reviewer Node (Node 6)
- [ ] System prompt: review draft for accuracy, completeness, formatting
- [ ] Sets `review_status` to `"approved"` or `"needs_revision"`
- [ ] If revision needed, increments `revision_count` (max 2)
- [ ] After max retries → approve anyway with disclaimer
- [ ] Test: Good response → approved. Bad response → revision requested.

### 2.7 Edge Routing Logic
- [ ] `route_from_router()` — 4-way split based on `intent`
- [ ] `route_from_researcher()` — to analyst or writer based on complexity
- [ ] `route_from_coder()` — to analyst or writer based on output type
- [ ] `route_from_analyst()` — to writer or coder (loop back)
- [ ] `route_from_writer()` — always to reviewer
- [ ] `route_from_reviewer()` — to END or back to writer
- [ ] Test: Different queries take different paths through the graph

**Phase 2 Exit Criteria:** All 6 nodes produce meaningful output. Routing works correctly for 5 demo queries.

---

## Phase 3: Optimization Layer (Day 2 Second Half)

### 3.1 Semantic Cache
- [ ] Load `all-MiniLM-L6-v2` sentence transformer for embeddings
- [ ] On new query: embed → check cosine similarity against cached queries
- [ ] If similarity > 0.92 → return cached response (CACHE HIT)
- [ ] Otherwise → execute graph, cache result
- [ ] Log token savings per cache hit
- [ ] Test: Same query twice → second is instant. Similar query → cache hit.

### 3.2 Model Cascading
- [ ] Define model tiers: `{router: gpt-3.5, researcher: gpt-3.5, coder: gpt-4, analyst: gpt-4, writer: gpt-3.5, reviewer: gpt-3.5}`
- [ ] Router complexity scoring: if complex → escalate writer/reviewer to GPT-4
- [ ] Log model selection per node
- [ ] Calculate token cost savings vs all-GPT-4 baseline
- [ ] Test: Simple query uses 100% GPT-3.5. Complex query uses GPT-4 for 2+ nodes.

### 3.3 Metrics & Monitoring
- [ ] Token counter: track `prompt_tokens` + `completion_tokens` per node per query
- [ ] Latency tracker: measure wall-clock time for each tool call and LLM call
- [ ] Execution path logger: record ordered list of visited nodes
- [ ] Aggregate metrics endpoint (`/api/metrics`)
- [ ] Test: After 5 queries, metrics endpoint shows meaningful data

**Phase 3 Exit Criteria:** Cache reduces tokens on repeated queries. Cascading uses cheap model when possible. Metrics tracked.

---

## Phase 4: Frontend + Dashboard (Day 2-3)

### 4.1 React Scaffold
- [ ] `npm create vite@latest frontend -- --template react`
- [ ] Install: `tailwindcss`, `@tailwindcss/vite`, `@xyflow/react`, `lucide-react`
- [ ] Configure Tailwind, set up base layout
- [ ] Create routing: main chat page + dashboard page
- [ ] Set up API client (`lib/api.js`) pointing to FastAPI backend

### 4.2 Chat Interface
- [ ] Message list component (user + assistant messages)
- [ ] Input bar with send button
- [ ] SSE connection for streaming responses
- [ ] Show "Agent X is thinking..." indicator with current active node
- [ ] Show execution path badges after response completes
- [ ] Dark mode by default (modern look)

### 4.3 Agent Graph Visualization
- [ ] React Flow canvas with 6 nodes in logical layout
- [ ] Custom node component with icon + label
- [ ] Edges with labels showing routing conditions
- [ ] Active node: pulsing blue border
- [ ] Completed node: green background
- [ ] Animate edges as agents transition
- [ ] Positioned in sidebar or toggleable panel

### 4.4 State Inspector Panel
- [ ] Collapsible side panel
- [ ] Shows real-time `AgentState` fields
- [ ] Highlighted changes per transition
- [ ] Token usage mini bar chart
- [ ] Execution timeline (which node, how long)

### 4.5 Streamlit Dashboard
- [ ] Separate Streamlit app for debugging
- [ ] Real-time execution graph (using `graphviz` or `st.graphviz_chart`)
- [ ] Token usage over time chart
- [ ] Cache hit rate chart
- [ ] Latency breakdown per tool
- [ ] Model usage distribution (3.5 vs 4)
- [ ] Query history table

**Phase 4 Exit Criteria:** User can chat in React UI, see graph animate, and inspect state. Streamlit shows metrics.

---

## Phase 5: Deploy + Polish (Day 3)

### 5.1 Docker
- [ ] `backend/Dockerfile` — Python 3.11-slim, pip install, uvicorn
- [ ] `frontend/Dockerfile` — Node 20, npm build, serve static
- [ ] `docker-compose.yml` — both services + env vars
- [ ] Test: `docker compose up` works locally

### 5.2 Deployment
- [ ] Deploy frontend to **Vercel** (agent-orchestrator.vercel.app)
- [ ] Deploy backend to **Railway** or **Render** (free tier)
- [ ] Configure CORS for production URLs
- [ ] Set environment variables on hosting platform
- [ ] Test: Live site works end-to-end

### 5.3 README
- [ ] Project title + badges (Python, React, LangGraph)
- [ ] Architecture diagram (from agents.md)
- [ ] Features list with screenshots
- [ ] Tech stack table
- [ ] Quick start guide (local dev)
- [ ] Environment variables table
- [ ] Demo GIF or video link
- [ ] API documentation
- [ ] Agent descriptions

### 5.4 GitHub Polish
- [ ] Clean `.gitignore` (no `.env`, `__pycache__`, `node_modules`)
- [ ] Proper repo description + topics
- [ ] License file (MIT)
- [ ] All demo queries tested and working
- [ ] No hardcoded credentials anywhere

### 5.5 Demo Prep
- [ ] Test all 5 demo queries on live site
- [ ] Screenshot key states for README
- [ ] Record 30-second demo flow
- [ ] Prepare 3-minute interview walkthrough script

**Phase 5 Exit Criteria:** Live at production URL. GitHub repo polished. README with screenshots. All demos work.

---

## 🔑 API Keys Required

| Service | Key Name | Free Tier? | How to Get |
|---------|----------|------------|------------|
| OpenAI | `OPENAI_API_KEY` | Pay-as-you-go | platform.openai.com |
| Tavily | `TAVILY_API_KEY` | 1000 free searches/mo | tavily.com |

> **Note:** If OpenAI costs are a concern, can substitute with **Groq** (free, fast) for GPT-3.5 equivalent or **Google Gemini** (free tier). The model cascading would then be Groq (cheap) → OpenAI GPT-4 (smart).

---

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| API key costs | Medium | Use Groq free tier for 3.5, minimize GPT-4 calls |
| LangGraph complexity | High | Start with 3 nodes, add incrementally |
| Streamlit + React both | Medium | Streamlit is simpler, build last if time-crunched |
| Tool latency > 1.5s | Low | Tavily is fast; REPL has timeout |
| Deployment issues | Medium | Test Docker locally first |

---

## Current Status

- [x] Planning complete (agents.md, claude.md, this file)
- [ ] Phase 1: Backend Core
- [ ] Phase 2: Agent Nodes
- [ ] Phase 3: Optimization Layer
- [ ] Phase 4: Frontend + Dashboard
- [ ] Phase 5: Deploy + Polish
