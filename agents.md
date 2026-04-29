# 🤖 Multi-Agent AI Workflow Orchestrator — Agent Architecture

## Project Overview

**Goal:** Build a production-grade multi-agent orchestration system using LangGraph that demonstrates mastery of agentic AI, tool-calling, state management, and real-time visualization.

**Resume Claims to Back:**
- 6 specialized node actors in a directed acyclic graph
- 12 conditional routing edges
- Dynamic LLM tool-calling (web search + Python REPL)
- Semantic caching + model cascading (~3,500 token savings/query)
- Tool round-trip latency < 1.5 seconds
- Streamlit + FastAPI dashboard with real-time graph visualization

**Stack:** Python, LangGraph, LangChain, FastAPI, React (Vite), TailwindCSS, React Flow

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                     REACT FRONTEND                           │
│  ┌─────────────┐ ┌──────────────┐ ┌────────────────────┐    │
│  │ Chat Panel   │ │ Agent Graph  │ │ State Inspector    │    │
│  │ (SSE stream) │ │ (React Flow) │ │ (live transitions) │    │
│  └──────┬───────┘ └──────┬───────┘ └────────┬───────────┘    │
│         └────────────────┼──────────────────┘                │
└──────────────────────────┼───────────────────────────────────┘
                           │ SSE / REST
┌──────────────────────────┼───────────────────────────────────┐
│                    FASTAPI BACKEND                            │
│  ┌────────────┐  ┌───────┴──────┐  ┌──────────────────┐     │
│  │ /api/chat   │  │ /api/stream  │  │ /api/graph-state │     │
│  └─────┬──────┘  └──────┬───────┘  └─────────┬────────┘     │
│        └────────────────┼─────────────────────┘              │
│                         ▼                                     │
│  ┌───────────────────────────────────────────────────────┐   │
│  │              LANGGRAPH STATE MACHINE                    │   │
│  │                                                         │   │
│  │   ┌─────────┐    ┌────────────┐    ┌──────────┐       │   │
│  │   │ ROUTER  │───▶│ RESEARCHER │───▶│ ANALYST  │       │   │
│  │   │ (node 1)│    │  (node 2)  │    │ (node 4) │       │   │
│  │   └────┬────┘    └────────────┘    └────┬─────┘       │   │
│  │        │         ┌────────────┐         │             │   │
│  │        ├────────▶│   CODER    │◀────────┤             │   │
│  │        │         │  (node 3)  │         │             │   │
│  │        │         └────────────┘         │             │   │
│  │        │         ┌────────────┐    ┌────▼─────┐       │   │
│  │        ├────────▶│   WRITER   │◀───│ REVIEWER │       │   │
│  │        │         │  (node 5)  │───▶│ (node 6) │──▶END│   │
│  │        │         └────────────┘    └──────────┘       │   │
│  └───────────────────────────────────────────────────────┘   │
│                         │                                     │
│  ┌──────────────────────┼────────────────────────────────┐   │
│  │              OPTIMIZATION LAYER                        │   │
│  │  ┌─────────────────┐  ┌──────────────────┐           │   │
│  │  │ Semantic Cache   │  │ Model Cascading  │           │   │
│  │  │ (embedding sim)  │  │ (3.5→4 escalate) │           │   │
│  │  └─────────────────┘  └──────────────────┘           │   │
│  └───────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌───────────────────────────────────────────────────────┐   │
│  │                  TOOL LAYER                            │   │
│  │  ┌──────────┐  ┌─────────────┐  ┌──────────────┐    │   │
│  │  │ Tavily   │  │ Python REPL │  │ Calculator   │    │   │
│  │  │ Search   │  │ (sandboxed) │  │              │    │   │
│  │  └──────────┘  └─────────────┘  └──────────────┘    │   │
│  └───────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘

(Dashboard features integrated into React frontend:
 Real-time agent graph • State transitions • Token usage
 Execution timeline • Reasoning steps • Cost tracker)
```

---

## 🎯 6 Specialized Node Actors

| # | Node | Role | LLM | Tools |
|---|------|------|-----|-------|
| 1 | **Router** | Intent classification + routing | GPT-3.5 (fast) | None |
| 2 | **Researcher** | Web search + info gathering | GPT-3.5 | Tavily Search |
| 3 | **Coder** | Code generation + execution | GPT-4 | Python REPL |
| 4 | **Analyst** | Data reasoning + chain-of-thought | GPT-4 | Calculator |
| 5 | **Writer** | Response synthesis + formatting | GPT-3.5 | None |
| 6 | **Reviewer** | QA check, fact verification, retry | GPT-3.5 | None |

---

## 🔀 12 Conditional Routing Edges

| # | From | To | Condition |
|---|------|----|-----------|
| 1 | Router | Researcher | Query needs web info |
| 2 | Router | Coder | Query needs code execution |
| 3 | Router | Analyst | Query needs reasoning/analysis |
| 4 | Router | Writer | Simple query, direct answer |
| 5 | Researcher | Analyst | Search results need analysis |
| 6 | Researcher | Writer | Search results ready for synthesis |
| 7 | Coder | Analyst | Code output needs interpretation |
| 8 | Coder | Writer | Code output ready for synthesis |
| 9 | Analyst | Writer | Analysis complete |
| 10 | Analyst | Coder | Analysis needs computation (loop) |
| 11 | Writer | Reviewer | Draft response ready |
| 12 | Reviewer | END / Writer | Approved → END / Needs revision → Writer |

---

## 🛠️ Build Agents (How WE Build This Project)

### Controller Agent (Orchestrator)

**Role:** Coordinates all build agents, manages milestones, tracks blockers.

```
CONTROLLER ─┬─▶ AGENT A: Backend Core          [P0 — Phase 1]
             ├─▶ AGENT B: Agent Nodes            [P0 — Phase 2]
             ├─▶ AGENT C: Optimization Layer     [P1 — Phase 3]
             ├─▶ AGENT D: Frontend + Dashboard   [P1 — Phase 4]
             └─▶ AGENT E: Deploy + Polish        [P2 — Phase 5]
```

---

### Agent A: Backend Core (Phase 1 — Day 1)

**Objective:** Set up FastAPI server, LangGraph skeleton, tool integrations

| Sub-Agent | Task | Deliverable | Priority |
|-----------|------|-------------|----------|
| A1: FastAPI Setup | Project scaffold, CORS, SSE endpoint, env config | `backend/app/main.py`, `config.py` | 🔴 P0 |
| A2: State Schema | Define `AgentState` TypedDict for LangGraph | `backend/app/agents/state.py` | 🔴 P0 |
| A3: Graph Skeleton | Create LangGraph `StateGraph` with 6 nodes + edges | `backend/app/agents/graph.py` | 🔴 P0 |
| A4: Tool Integration | Tavily search, Python REPL, Calculator wrappers | `backend/app/agents/tools/` | 🔴 P0 |
| A5: API Routes | `/chat`, `/stream`, `/graph-state` endpoints | `backend/app/api/routes.py` | 🔴 P0 |

**Exit Criteria:** `POST /api/chat` returns a response routed through the graph.

---

### Agent B: Agent Nodes (Phase 2 — Day 1-2)

**Objective:** Implement all 6 specialized agents with proper prompts and tool-calling

| Sub-Agent | Task | Deliverable | Priority |
|-----------|------|-------------|----------|
| B1: Router Node | Intent classifier with multi-label routing | `nodes/router.py` | 🔴 P0 |
| B2: Researcher Node | Tavily search + context extraction | `nodes/researcher.py` | 🔴 P0 |
| B3: Coder Node | Python REPL execution with error handling | `nodes/coder.py` | 🔴 P0 |
| B4: Analyst Node | Chain-of-thought reasoning + calculator | `nodes/analyst.py` | 🟡 P1 |
| B5: Writer Node | Multi-source synthesis + Markdown formatting | `nodes/writer.py` | 🔴 P0 |
| B6: Reviewer Node | Fact-check + quality gate + retry logic | `nodes/reviewer.py` | 🟡 P1 |
| B7: Edge Logic | All 12 conditional routing functions | `agents/edges.py` | 🔴 P0 |

**Exit Criteria:** All 6 nodes execute correctly. Router picks the right path for different query types.

---

### Agent C: Optimization Layer (Phase 3 — Day 2)

**Objective:** Implement cost-saving features that justify resume claims

| Sub-Agent | Task | Deliverable | Priority |
|-----------|------|-------------|----------|
| C1: Semantic Cache | Embedding-based query similarity cache | `cache/semantic_cache.py` | 🔴 P0 |
| C2: Model Cascading | Try GPT-3.5 first → escalate to GPT-4 if needed | `models/cascading.py` | 🔴 P0 |
| C3: Token Tracking | Count tokens per query, log savings | `utils/token_tracker.py` | 🟡 P1 |
| C4: Latency Monitor | Measure tool round-trip times, log < 1.5s | `utils/latency.py` | 🟡 P1 |

**Exit Criteria:** Cache hit reduces token usage. Cascading uses cheaper model when possible. Metrics logged.

---

### Agent D: Frontend + Dashboard (Phase 4 — Day 2-3)

**Objective:** Build React chat UI + Streamlit debugging dashboard

| Sub-Agent | Task | Deliverable | Priority |
|-----------|------|-------------|----------|
| D1: React Scaffold | Vite + React + TailwindCSS + React Flow setup | `frontend/` | 🔴 P0 |
| D2: Chat Interface | Message input, streaming response, SSE connection | `ChatInterface.jsx` | 🔴 P0 |
| D3: Agent Graph Viz | React Flow graph showing active nodes + transitions | `AgentGraph.jsx` | 🔴 P0 |
| D4: State Inspector | Live state viewer showing agent reasoning steps | `StateViewer.jsx` | 🟡 P1 |
| D5: Metrics Dashboard | Execution timeline, token usage, cost tracker (React page) | `frontend/src/pages/Dashboard.jsx` | 🟡 P1 |

**Exit Criteria:** User can chat, see streaming response, watch agent graph animate, and view metrics dashboard.

---

### Agent E: Deploy + Polish (Phase 5 — Day 3)

**Objective:** Production-ready deploy, documentation, and demo

| Sub-Agent | Task | Deliverable | Priority |
|-----------|------|-------------|----------|
| E1: Docker | Dockerfiles for backend + frontend, docker-compose | `Dockerfile`, `docker-compose.yml` | 🟡 P1 |
| E2: Deployment | Deploy frontend (Vercel), backend (Railway/Render) | Live URLs | 🔴 P0 |
| E3: README | Architecture diagram, setup guide, screenshots, demo GIF | `README.md` | 🔴 P0 |
| E4: GitHub | Clean repo, proper .gitignore, environment setup docs | GitHub repo | 🔴 P0 |
| E5: Demo Queries | 5 curated demo queries that showcase all agents | `demo_queries.md` | 🟡 P1 |

**Exit Criteria:** Live at `agent-orchestrator.vercel.app`. GitHub repo clean. README impressive.

---

## 📁 Project Directory Structure

```
agent-orchestrator/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application
│   │   ├── config.py               # Settings, env vars
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── graph.py            # LangGraph DAG definition
│   │   │   ├── state.py            # AgentState TypedDict
│   │   │   ├── edges.py            # 12 conditional routing functions
│   │   │   ├── nodes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py       # Node 1: Intent classifier
│   │   │   │   ├── researcher.py   # Node 2: Web search agent
│   │   │   │   ├── coder.py        # Node 3: Python REPL agent
│   │   │   │   ├── analyst.py      # Node 4: Reasoning agent
│   │   │   │   ├── writer.py       # Node 5: Response synthesizer
│   │   │   │   └── reviewer.py     # Node 6: QA gate
│   │   │   └── tools/
│   │   │       ├── __init__.py
│   │   │       ├── web_search.py   # Tavily search wrapper
│   │   │       ├── python_repl.py  # Sandboxed code execution
│   │   │       └── calculator.py   # Math tool
│   │   ├── cache/
│   │   │   ├── __init__.py
│   │   │   └── semantic_cache.py   # Embedding similarity cache
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── cascading.py        # GPT-3.5 → GPT-4 escalation
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py           # API endpoints
│   │   │   └── schemas.py          # Pydantic models
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── token_tracker.py    # Token counting
│   │       └── latency.py          # Latency monitoring
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx
│   │   │   ├── AgentGraph.jsx
│   │   │   ├── StateViewer.jsx
│   │   │   └── MessageBubble.jsx
│   │   ├── hooks/
│   │   │   └── useSSE.js
│   │   └── lib/
│   │       └── api.js
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
├── agents.md                       # This file
├── claude.md                       # AI assistant instructions
├── IMPLEMENTATION_PLAN.md          # Phased build plan
├── README.md
├── docker-compose.yml
└── .gitignore
```

---

## 📊 Success Metrics (Must Match Resume)

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Node actors | 6 specialized | Count unique node functions |
| Conditional edges | 12 routing paths | Count edge functions in graph |
| Tool latency | < 1.5s avg | Instrument tool calls with timers |
| Token savings | ~3,500/query with cache | Compare cached vs uncached |
| Semantic cache | Hit rate > 40% | Log cache hits/misses |
| Model cascading | GPT-3.5 handles 60%+ | Log model selection |

---

## ⏰ Timeline

| Day | Focus | Agents | Milestone |
|-----|-------|--------|-----------|
| Day 1 | Backend + Agents | A + B (partial) | API returns routed responses |
| Day 2 | Agents + Optimization | B (complete) + C | All 6 nodes + caching + cascading |
| Day 2.5 | React Frontend | D | Chat + Graph Viz + Dashboard |
| Day 3 | Frontend + Deploy | D + E | Live site + clean repo |
